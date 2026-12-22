"""The web search through the local SearXNG, and the check of a region proxy."""

import difflib
import functools
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from lost_media_toolkit.client import http, ports, terminal
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, State, sentence
from lost_media_toolkit.services import searxng_server

ALL_LANGUAGES = "all"
PROXY_SCHEMES = ("socks5h", "http", "https")
# Bing gives a page with no results when a request names a country that is not the
# country of the IP address.
NO_REGION_ENGINES = ("bing",)
# SearXNG tells that this engine has a time range, but it leaves out the year.
NO_YEAR_ENGINES = ("yahoo",)
PROXY_REASONS = ("connection error", "proxy error")
SEARCH_POLICY = http.HostPolicy(connect=10, read=30, interval=2)
NOT_DONE = searxng_server.NOT_DONE
RESTART = "run `lmt search --stop`, then run the command again."
CHECK_QUERY = "lost media"
NO_ENGINE = "engines_failed"
INSTEAD = "Use the web search of the harness, and try `lmt search` again later."
# The reasons that SearXNG gives for an engine that refuses it.
REFUSED = re.compile(r"access denied|CAPTCHA|too many requests")
# These engines do not load with no contact address.
CONTACT_ENGINES = ("wikipedia", "wikidata", "openstreetmap")
# SearXNG reads such a word as its own command: another site, other engines,
# another language or another time limit.
COMMAND_WORD = re.compile(r"(?<!\S)(?:!\S+|:[^\W\d]\S*|<\d+(?!\S))")
ANSWERED = re.compile(r"total_\d+_([^;]+);")


@dataclass(frozen=True)
class Query:
    """The options of one search."""

    text: str
    region: str | None = None
    category: str = "general"
    engines: tuple[str, ...] = ()
    time_range: str | None = None
    page: int = 1


@dataclass(frozen=True)
class Found:
    """The answer of one search. `failed` gives the reason of each engine."""

    language: str
    proxy: str | None
    results: list[dict[str, Any]]
    answered: list[str]
    failed: dict[str, str]
    suggestions: list[str]


def _checked_proxy(region: str) -> str | None:
    """Give the proxy of the region when it answers, or None when there is none."""
    proxy = config.proxy(region)
    if proxy is None:
        return None
    variable = f"{config.PROXY_PREFIX}{region.upper()}"
    try:
        parts = urlsplit(proxy)
        host, port = parts.hostname, parts.port
    except ValueError:
        host = port = None
    # A character such as `#` in the password moves a part of it out of the host.
    if (
        host is None
        or port is None
        or parts.scheme not in PROXY_SCHEMES
        or parts.path.strip("/")
        or parts.query
        or parts.fragment
    ):
        message = f"{variable} is not the address of a proxy."
        raise SetupMissingError(
            message,
            not_done=NOT_DONE,
            next_step=f"set {variable} to an address such as "
            "socks5h://user:password@host:1080 or http://host:3128, "
            "with a special character of the password in its percent form.",
            code="bad_proxy",
        )
    reason = ports.refusal(host, port)
    if reason is not None:
        message = (
            f"the proxy for region '{region}' ({config.mask(proxy)}) "
            f"does not answer: {reason}."
        )
        raise ServiceFailedError(
            message,
            not_done=NOT_DONE,
            next_step=f"start the proxy, remove {variable}, or search with no region.",
            code="dead_proxy",
        )
    return proxy


def _refuse_engines_with_no_region(query: Query) -> None:
    named = [name for name in query.engines if name in NO_REGION_ENGINES]
    if query.region is not None and named:
        message = f"the engine {', '.join(named)} gives no results for a region."
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step="use other engines for the region, for example yahoo.",
            code="engine_without_region",
        )


def _refuse_commands(text: str) -> None:
    found = COMMAND_WORD.search(text)
    if found is not None:
        message = f"SearXNG reads the word '{found.group()}' as a command."
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step="put the word in quotation marks, or remove it.",
            code="query_is_a_command",
        )


def _bad_answer() -> ServiceFailedError:
    return ServiceFailedError(
        "the local SearXNG gave an answer that the command cannot read.",
        not_done="the command got no results.",
        next_step=RESTART,
        code="bad_answer",
    )


def _rows(data: object, name: str) -> list[Any]:
    rows = data.get(name) if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise _bad_answer()
    return rows


def _asked(engines: Mapping[str, dict[str, Any]], query: Query) -> list[str]:
    """Give the engines of the search, or stop at a name that SearXNG does not have.

    SearXNG leaves out an unknown name, and it uses its default engines when no
    name stays.
    """
    enabled = [
        name
        for name, engine in engines.items()
        if engine["enabled"] and query.category in engine["categories"]
    ]
    unknown = [name for name in query.engines if name not in engines]
    if unknown:
        near = [
            other
            for name in unknown
            for other in difflib.get_close_matches(name, engines)
        ]
        names = ", ".join(f"'{name}'" for name in unknown)
        message = f"the local SearXNG has no engine {names}."
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step=f"use a name such as: {', '.join(near or sorted(enabled))}.",
            code="unknown_engine",
        )
    return list(query.engines) or enabled


def _cannot(engine: dict[str, Any], query: Query) -> str | None:
    """Give the reason why the engine cannot do this search, or None."""
    if query.page > 1 and not engine["paging"]:
        return "it has no second page"
    if query.time_range is not None and not engine["time_range_support"]:
        return "it has no time range"
    if query.time_range == "year" and engine["name"] in NO_YEAR_ENGINES:
        return "it has no filter for a year"
    return None


def _left_out(query: Query) -> str:
    """Give the text for an engine that SearXNG left out with no reason."""
    page = f" for page {query.page}" if query.page > 1 else ""
    return f"SearXNG did not ask it{page}"


def _refuse_options(failed: Mapping[str, str], *, not_done: str) -> None:
    message = f"no engine can do this search: {reasons(failed)}."
    raise InvalidInputError(
        message,
        not_done=not_done,
        next_step="use other engines, a lower page, or no time range.",
        code="option_without_engine",
    )


def _send(
    client: http.Client, url: str, query: Query, language: str, engines: list[str]
) -> tuple[object, list[str]]:
    """Give the answer, and the engines that answered."""
    params: dict[str, str | int | list[str]] = {
        "q": query.text,
        "format": "json",
        "language": language,
        "pageno": query.page,
    }
    if engines:
        params["engines"] = ",".join(engines)
    else:
        params["categories"] = query.category
    if query.time_range is not None:
        params["time_range"] = query.time_range
    response = client.get(
        f"{url}/search", params=params, policy=SEARCH_POLICY, follow_redirects=False
    )
    timing = response.headers.get("server-timing", "")
    return http.json_body(response), sorted(ANSWERED.findall(timing))


def reasons(failed: Mapping[str, str]) -> str:
    """Give each engine with the reason why it gave no answer, as plain text."""
    return ", ".join(f"{name} ({reason})" for name, reason in failed.items())


def _stop_with_no_answer(
    refused: Mapping[str, str], failed: Mapping[str, str], proxy: str | None
) -> None:
    """Stop when no engine answered, because an empty result would be false.

    `refused` has only the engines that SearXNG asked, and `failed` has them all.
    """
    if (
        proxy is not None
        and refused
        and all(
            any(sign in reason for sign in PROXY_REASONS) for reason in refused.values()
        )
    ):
        message = (
            f"each engine failed to connect through the proxy {config.mask(proxy)}."
        )
        raise ServiceFailedError(
            message,
            not_done="there are no results, and no request went out directly.",
            next_step="check the proxy, its user name and its password, "
            "or search with no region.",
            code="proxy_failed",
        )
    route = "" if proxy is None else f" through the proxy {config.mask(proxy)}"
    message = f"each engine failed{route}: {reasons(failed)}."
    raise ServiceFailedError(
        message,
        not_done="there are no results from this search.",
        next_step="select other engines with --engines, or try again in some minutes.",
        code=NO_ENGINE,
    )


def _with_host(rows: list[Any]) -> list[dict[str, Any]]:
    good = [row for row in rows if urlsplit(row["url"]).netloc]
    broken = [row for row in rows if row not in good]
    if broken:
        names = sorted({name for row in broken for name in row["engines"]})
        terminal.warn(
            "The list leaves out each result that has no host in its address: "
            f"{len(broken)} from {', '.join(names)}."
        )
    return good


def search(query: Query, *, probe: bool = False) -> Found:
    """Search the web through the local SearXNG.

    A region gives its language to each engine. A region with a proxy has its own
    process, and the command first checks that the proxy answers. `probe` is for a
    check, which sends each request one time.
    """
    _refuse_commands(query.text)
    _refuse_engines_with_no_region(query)
    region = query.region
    proxy = None if region is None else _checked_proxy(region)
    language = ALL_LANGUAGES if region is None else config.REGIONS[region].language
    name = region if region is not None and proxy is not None else None
    port = searxng_server.ensure(name or searxng_server.DEFAULT, proxy)
    url = f"http://{ports.LOCAL}:{port}"
    with http.Client(probe=probe) as client:
        listed = _rows(http.json_body(client.get(f"{url}/config")), "engines")
        engines = {engine["name"]: engine for engine in listed}
        asked = _asked(engines, query)
        failed = {
            engine: reason
            for engine in asked
            if (reason := _cannot(engines[engine], query)) is not None
        }
        if len(failed) == len(asked):
            _refuse_options(failed, not_done=NOT_DONE)
        able = [engine for engine in asked if engine not in failed]
        named = able if query.engines or failed else []
        data, answered = _send(client, url, query, language, named)
    rows = _rows(data, "results")
    refused = dict(_rows(data, "unresponsive_engines"))
    failed |= refused
    failed |= {
        engine: _left_out(query)
        for engine in asked
        if engine not in failed and engine not in answered
    }
    # Wikipedia and Wikidata answer with nothing for a query that is no title.
    indexes = set(answered) - set(() if query.engines else CONTACT_ENGINES)
    if not rows and not indexes:
        if not refused and query.page > 1:
            _refuse_options(failed, not_done="no engine got the query.")
        _stop_with_no_answer(refused, failed, proxy)
    return Found(
        language=language,
        proxy=None if proxy is None else config.mask(proxy),
        results=[
            {
                "title": row["title"],
                "url": row["url"],
                "content": row.get("content", ""),
                "engines": row["engines"],
                "published": row.get("publishedDate"),
                "magnet": row.get("magnetlink") or None,
            }
            for row in _with_host(rows)
        ],
        answered=answered,
        failed=failed,
        suggestions=_rows(data, "suggestions"),
    )


def _check(name: str, query: Query) -> Check:
    try:
        found = search(query, probe=True)
    except ToolkitError as error:
        if error.code == NO_ENGINE:
            state: State = "refused" if REFUSED.search(error.message) else "down"
            return Check(name, state, error.message, INSTEAD)
        local = error.code == "no_answer"
        remedy = RESTART if local else error.next_step
        return Check(name, "fail", error.message, sentence(remedy))
    silent = f" No answer from {reasons(found.failed)}." if found.failed else ""
    return Check(name, "ok", f"answers from {', '.join(found.answered)}.{silent}")


def check_searxng() -> Check:
    """Start the default process, and send one query."""
    return _check("SearXNG", Query(CHECK_QUERY))


def check_proxy(region: str) -> Check:
    """Check the proxy of one region with TCP, then send one query through it."""
    variable = f"{config.PROXY_PREFIX}{region.upper()}"
    if region not in config.REGIONS:
        detail = f"'{region}' is not a region code."
        remedy = f"Remove {variable}, or give it a code of `lmt search --help`."
        return Check(variable, "fail", detail, remedy)
    return _check(variable, Query(CHECK_QUERY, region=region))


def check_contact() -> Check:
    """Tell if the engines that need a contact address are on."""
    names = ", ".join(CONTACT_ENGINES)
    if config.contact() is not None:
        detail = f"{config.CONTACT_VARIABLE} is set for the engines {names}."
        return Check("contact address", "ok", detail)
    return Check(
        "contact address",
        "skip",
        f"these engines of lmt search are off: {names}.",
        f"To turn them on, set {config.CONTACT_VARIABLE} to an e-mail address or a "
        "web page of the user. SearXNG then sends it to Wikipedia and Wikidata with "
        "each plain search, and to some other engines when --engines names them.",
    )


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of SearXNG, of each region proxy and of the contact address."""
    return [
        check_searxng,
        *(functools.partial(check_proxy, region) for region in config.proxies()),
        check_contact,
    ]
