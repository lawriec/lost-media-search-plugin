"""The web search through the local SearXNG."""

import difflib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from lost_media_toolkit.client import http, ports
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.services import (
    searxng_google,
    searxng_results,
    searxng_server,
)
from lost_media_toolkit.services.searxng_settings import LARGE_INDEXES, REGION_ENGINES

ALL_LANGUAGES = "all"
PROXY_SCHEMES = ("socks5h", "http", "https")
# Bing gives a page with no results when a request names a country that is not the
# country of the IP address.
NO_REGION_ENGINES = ("bing",)
# SearXNG tells that this engine has a time range, but it leaves out the year.
NO_YEAR_ENGINES = ("yahoo",)
# Yandex gives only the pages of the site that the query removes.
REVERSED_SITE_ENGINES = ("yandex",)
REMOVED_SITE = re.compile(r"(?<!\S)-site:")
PROXY_REASONS = ("connection error", "proxy error")
SEARCH_POLICY = http.HostPolicy(connect=10, read=30, interval=2)
NOT_DONE = searxng_server.NOT_DONE
RESTART = "run `lmt search --stop`, then run the command again."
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


def checked_proxy(region: str) -> str | None:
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


def _refuse_computed(data: object) -> None:
    """Stop when SearXNG computed an answer from the query and asked no engine."""
    if _rows(data, "answers"):
        message = "SearXNG reads the query as a command, such as a sum of numbers."
        raise InvalidInputError(
            message,
            not_done="no engine got the query.",
            next_step="put a word of the query in quotation marks.",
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
    name stays. The engines of a region are off in SearXNG.
    """
    local = REGION_ENGINES.get(query.region or "", ())
    enabled = [
        name
        for name, engine in engines.items()
        if (engine["enabled"] or name in local)
        and query.category in engine["categories"]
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
    if engine["name"] in REVERSED_SITE_ENGINES and REMOVED_SITE.search(query.text):
        return "it reads -site: as site:"
    return None


def _left_out(query: Query) -> str:
    """Give the text for an engine that SearXNG left out with no reason."""
    page = f" for page {query.page}" if query.page > 1 else ""
    return f"SearXNG did not ask it{page}"


def _refuse_options(
    failed: Mapping[str, str], *, not_done: str, kind: str = "engine"
) -> None:
    message = f"no {kind} can do this search: {reasons(failed)}."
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


class EnginesFailedError(ServiceFailedError):
    """Each engine that can show an empty result failed."""

    code = "engines_failed"

    def __init__(
        self, message: str, failed: Mapping[str, str], *, next_step: str
    ) -> None:
        """Keep the reason of each engine."""
        not_done = "there are no results from this search."
        super().__init__(message, not_done=not_done, next_step=next_step)
        self.failed = failed


def reasons(failed: Mapping[str, str]) -> str:
    """Give the engines that gave no answer, with each reason one time."""
    names: dict[str, list[str]] = {}
    for name, reason in failed.items():
        names.setdefault(reason, []).append(name)
    return "; ".join(f"{', '.join(each)} ({reason})" for reason, each in names.items())


def _stop_with_a_false_empty_result(
    query: Query,
    answered: list[str],
    refused: Mapping[str, str],
    failed: Mapping[str, str],
    proxy: str | None,
) -> None:
    """Stop when an empty result does not show that there is no page.

    In a plain search, only a large index can show it: a small index has only a
    small part of the web, and Wikipedia answers with nothing for a query that is no
    title. `refused` has only the engines that SearXNG asked, and `failed` has all.
    """
    kind = "engine"
    if query.category == "general" and not query.engines:
        kind = "large index of the web"
        failed = {
            name: failed[name] for name in sorted(LARGE_INDEXES) if name in failed
        }
        if not set(LARGE_INDEXES).isdisjoint(answered):
            return
    elif answered:
        return
    if query.page > 1 and set(failed).isdisjoint(refused):
        not_done = "there are no results from this search."
        _refuse_options(failed, not_done=not_done, kind=kind)
    if (
        proxy is not None
        and refused
        and not answered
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
    message = f"each {kind} failed{route}: {reasons(failed)}."
    next_step = "select other engines with --engines, or try again in some minutes."
    if set(failed) == set(searxng_google.ended(failed)):
        next_step = "select other engines, for example `--engines yandex,yahoo`."
    raise EnginesFailedError(message, failed, next_step=next_step)


def search(query: Query, *, probe: bool = False) -> Found:
    """Search the web through the local SearXNG.

    A region gives its language to each engine, and adds its own engines. A region
    with a proxy has its own process, and the command first checks that the proxy
    answers. `probe` is for a check, which sends each request one time. Its text is
    the control query, so an empty answer of Google needs no second query.
    """
    _refuse_commands(query.text)
    _refuse_engines_with_no_region(query)
    region = query.region
    proxy = None if region is None else checked_proxy(region)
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
        by_category = all(engines[name]["enabled"] for name in asked)
        named = able if query.engines or failed or not by_category else []
        data, answered = _send(client, url, query, language, named)
        rows = _rows(data, "results")
        refused = dict(_rows(data, "unresponsive_engines"))

        def ask(engine: str) -> tuple[bool, dict[str, str]]:
            if probe:
                return False, {}
            control = Query(searxng_google.CONTROL_QUERY)
            try:
                given, _ = _send(client, url, control, ALL_LANGUAGES, [engine])
            except ToolkitError as error:
                return False, {engine: error.message}
            return bool(_rows(given, "results")), dict(
                _rows(given, "unresponsive_engines")
            )

        # An empty page after the first one is usually only the end of the list.
        if query.page == 1 or not rows:
            refused |= searxng_google.false_answers(answered, rows, ask)
    answered = [name for name in answered if name not in refused]
    searxng_google.warn(refused)
    if not answered and not refused:
        _refuse_computed(data)
    failed |= refused
    failed |= {
        engine: _left_out(query)
        for engine in asked
        if engine not in failed and engine not in answered
    }
    if not rows:
        _stop_with_a_false_empty_result(query, answered, refused, failed, proxy)
    return Found(
        language=language,
        proxy=None if proxy is None else config.mask(proxy),
        results=searxng_results.ordered(rows),
        answered=answered,
        failed=failed,
        suggestions=_rows(data, "suggestions"),
    )
