"""The API of a MediaWiki site: its address, the pace, the errors and the long lists.

An error of the API comes with the status 200, in the field `error` of the answer.
"""

import json
import re
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, fields
from typing import Any
from urllib.parse import quote

import httpx

from lost_media_toolkit.client import http, state
from lost_media_toolkit.client.policies import HostPolicy
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    SAME_COMMAND,
    InvalidInputError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)

TEMPORARY = frozenset(
    {"FailedToCallUnifiedSearch", "cirrussearch-too-busy-error", "maxlag"}
)
FANDOM = ("fandom.com", "wikia.com", "wikia.org")
WIKIMEDIA = re.compile(
    r"(.+\.)?(wiki(pedia|media|data|source|quote|news|books|versity|voyage)"
    r"|wiktionary|mediawiki)\.org"
)
SCRIPT = "/api.php"
PATHS = (f"/w{SCRIPT}", SCRIPT)
# These errors of an address tell that no API is there.
NO_API = frozenset({"bad_answer", "http_status", "not_json"})
CACHE = "cache"
CACHE_NAME = "wikis.json"
KEPT_SECONDS = 30 * 24 * 3600
FOLDER = "wiki"
FORM = {"format": "json", "formatversion": "2"}
SITE = {"action": "query", "meta": "siteinfo", "siprop": "general|namespaces"}
CATEGORIES = 14
ADDRESS_ADVICE = (
    "give the host of the wiki, such as lostmediawiki.com or "
    "lostmedia.fandom.com/es, or the full address of its api.php."
)
# The characters that MediaWiki keeps in the address of an article.
KEPT_IN_AN_ADDRESS = ";@$!*(),/~:"


def _error_of(data: object) -> dict[str, Any] | None:
    error = data.get("error") if isinstance(data, dict) else None
    return error if isinstance(error, dict) else None


def _temporary(response: httpx.Response) -> str | None:
    """Give the temporary error in the field `error` of an answer, or None."""
    try:
        error = _error_of(json.loads(response.read()))
    except ValueError:
        return None
    if error is None or error.get("code") not in TEMPORARY:
        return None
    return f"{error['code']}: {error.get('info')}"


POLICY = HostPolicy(connect=10, read=45, interval=5, temporary=_temporary)


@dataclass(frozen=True)
class Wiki:
    """A wiki: the address of its API, and the facts that its answers do not repeat.

    `name` is the host that answered, with its language part. `article` is the
    address of an article, with $1 in the place of the title. `site` is the ID of a
    Wikimedia wiki in Wikidata. `category` is the word before the name of a category
    in the language of the wiki.
    """

    name: str
    api: str
    article: str
    site: str
    language: str
    category: str

    def url_of(self, title: str) -> str:
        """Give the address of an article."""
        name = quote(title.replace(" ", "_"), safe=KEPT_IN_AN_ADDRESS)
        return self.article.replace("$1", name)


def is_wikimedia(host: str) -> bool:
    """Tell if a host is a wiki of Wikimedia, such as Wikipedia or Wikidata."""
    return WIKIMEDIA.fullmatch(host) is not None


def _bad_answer(host: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"{host} gave JSON that is not an answer of a wiki.",
        not_done="the command got no data from this request.",
        next_step="check the address of the wiki, or try again later.",
        code="bad_answer",
    )


def _send(client: http.Client, api: str, params: dict[str, str]) -> httpx.Response:
    lag = {"maxlag": "5"} if is_wikimedia(httpx.URL(api).host) else {}
    return client.get(api, params={**params, **FORM, **lag}, policy=POLICY)


def _data_of(response: httpx.Response, allow: tuple[str, ...] = ()) -> dict[str, Any]:
    """Give the answer of the API, or stop at its error."""
    host = response.url.host
    data = http.json_body(response)
    if not isinstance(data, dict):
        raise _bad_answer(host)
    error = _error_of(data)
    if error is not None and error.get("code") not in allow:
        message = f"{host} gave the error {error.get('code')}: {error.get('info')}"
        advice = "correct the words, the title or the number that the error names."
        if error.get("code") in TEMPORARY:
            advice = f"{SAME_COMMAND} some minutes later."
        raise ServiceFailedError(
            message,
            not_done="the command got no data from this request.",
            next_step=advice,
            code="wiki_error",
        )
    return data


def ask(
    client: http.Client,
    api: str,
    params: dict[str, str],
    *,
    allow: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Send one request to an API, and give its answer, or stop at its error.

    The answer has the field `error` only for a code in `allow`.
    """
    response = _send(client, api, params)
    try:
        return _data_of(response, allow)
    except ServiceFailedError as error:
        if error.code in NO_API:
            _forget(api)
        raise


def open_wiki(client: http.Client, typed: str) -> Wiki:
    """Find the API of a wiki from its host, or from the address of its api.php.

    The state folder keeps the answer for 30 days.
    """
    base, paths = _places(typed)
    kept = _kept().get(base)
    if kept is not None:
        return Wiki(**kept["wiki"])
    refusal = None
    for path in paths:
        response = _send(client, f"{base}{path}", SITE)
        try:
            wiki = _wiki_of(_data_of(response), response.url)
        except ServiceFailedError as error:
            if error.code not in NO_API:
                raise
            if isinstance(error, ServiceRefusedError):
                refusal = error
        else:
            _keep({base: {"at": time.time(), "wiki": asdict(wiki)}})
            return wiki
    if refusal is not None:
        raise refusal
    message = f"{base} has no API of a wiki at {' or '.join(paths)}."
    raise InvalidInputError(
        message,
        not_done="the command did not read the wiki.",
        next_step=ADDRESS_ADVICE,
        code="no_wiki_api",
    )


def _places(typed: str) -> tuple[str, tuple[str, ...]]:
    """Give the base address of a wiki, and the paths where its API can be."""
    text = typed.strip()
    try:
        url = httpx.URL(text if "://" in text else f"https://{text}")
    except httpx.InvalidURL:
        url = httpx.URL("")
    if url.scheme not in {"http", "https"} or not url.host or " " in text:
        message = f"'{typed}' is not the address of a wiki."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step=ADDRESS_ADVICE,
            code="no_wiki_api",
        )
    path = url.path.rstrip("/")
    base = f"{url.scheme}://{url.netloc.decode()}"
    if path.endswith(SCRIPT):
        return f"{base}{path.removesuffix(SCRIPT)}", (SCRIPT,)
    is_fandom = url.host.endswith(FANDOM)
    return f"{base}{path}", PATHS[::-1] if is_fandom else PATHS


def query_of(data: dict[str, Any], api: str) -> dict[str, Any]:
    """Give the main part of an answer, or stop when it has none."""
    query = data.get("query")
    if not isinstance(query, dict):
        raise _bad_answer(httpx.URL(api).host)
    return query


def _wiki_of(data: dict[str, Any], url: httpx.URL) -> Wiki:
    query = data.get("query")
    facts = query.get("general") if isinstance(query, dict) else None
    if not isinstance(facts, dict):
        raise _bad_answer(url.host)
    names = data["query"].get("namespaces", {}).get(str(CATEGORIES), {})
    folder = url.path.removesuffix(SCRIPT)
    server = facts["server"]
    return Wiki(
        name=f"{url.host}{folder.removesuffix('/w')}",
        api=str(url.copy_with(query=None)),
        article=f"{'https:' if server.startswith('//') else ''}{server}"
        f"{facts['articlepath']}",
        site=facts["wikiid"],
        language=facts["lang"],
        category=names.get("name", "Category"),
    )


def read_kept(name: str) -> dict[str, Any]:
    """Give a record of the cache folder, or an empty one when there is none."""
    data = state.read_json(state.state_dir() / CACHE / name)
    return data if isinstance(data, dict) else {}


def write_kept(name: str, data: dict[str, Any]) -> None:
    """Write a record to the cache folder."""
    state.write_json(state.ensure(CACHE) / name, data)


def _kept() -> dict[str, dict[str, Any]]:
    """Give the kept wikis that are not too old, by their base address.

    An entry of another version of the toolkit can have other fields.
    """
    oldest = time.time() - KEPT_SECONDS
    names = {each.name for each in fields(Wiki)}
    return {
        base: entry
        for base, entry in read_kept(CACHE_NAME).items()
        if entry["at"] > oldest and set(entry["wiki"]) == names
    }


def _keep(new: dict[str, dict[str, Any]], *, without: str = "") -> None:
    """Add wikis to the kept ones, and remove the one with the API `without`."""
    with state.held("wikis"):
        kept = {
            base: entry
            for base, entry in _kept().items()
            if entry["wiki"]["api"] != without
        }
        write_kept(CACHE_NAME, {**kept, **new})


def _forget(api: str) -> None:
    """Forget the wiki of an API that does not answer, because it can have moved."""
    _keep({}, without=api)


def next_place(data: dict[str, Any]) -> dict[str, str] | None:
    """Give the parameters for the next part of an answer, or None at its end."""
    place = data.get("continue")
    return place and {name: str(value) for name, value in place.items()}


@dataclass
class Listing:
    """One long list of a wiki, and how to read a part of it.

    `size` is the parameter for the number of rows, and `most` is the largest number
    of one request. `rows_of` takes the rows out of an answer, and it can send more
    requests to complete them. `about` is the question, so that a key of another
    question does not continue this list. `allow` holds the errors of the API
    that `rows_of` reads itself.
    """

    wiki: Wiki
    params: dict[str, str]
    size: str
    rows_of: Callable[[dict[str, Any]], list[dict[str, Any]]]
    most: int
    about: tuple[str, ...]
    allow: tuple[str, ...] = ()

    def _question(self) -> list[str]:
        return [self.wiki.api, *self.about]

    def key_of(self, place: dict[str, str]) -> str:
        """Keep the place of the next part in the state folder, and give its key."""
        kept = {"question": self._question(), "place": place}
        return state.keep_next_part(FOLDER, kept)

    def place_of(self, key: str | None) -> dict[str, str]:
        """Give the place that a key names, or stop when it is from another list.

        The end of `continue` names the parts of the answer that are complete. With no
        name there, the wiki gives the facts of the page again.
        """
        if key is None:
            return {}
        kept = state.next_part(FOLDER, key)
        if isinstance(kept, dict) and kept["question"] == self._question():
            place = kept["place"]
            before = place.get("continue", "").rpartition("||")[0]
            return {**place, "continue": f"{before}||"}
        message = f"there is no next part of this list with the key '{key}'."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step="give the same wiki, words and options as in the command that "
            "gave the key, or leave out --resume. A key stays for 30 days.",
            code="resume_not_found",
        )


@dataclass
class Found:
    """The rows of a list so far. `failure` is the error that stopped the read."""

    rows: list[dict[str, Any]] = field(default_factory=list)
    first: dict[str, Any] = field(default_factory=dict)
    resume_key: str | None = None
    failure: ToolkitError | None = None


@dataclass(frozen=True)
class Part:
    """The part of a list to read: the most rows, and the key where it starts."""

    limit: int
    key: str | None


def read_list(client: http.Client, listing: Listing, wanted: Part) -> Found:
    """Read a part of a list, with one request or more.

    An error after the first part keeps the rows, with the key of the next part.
    """
    found = Found()
    place = listing.place_of(wanted.key)
    left = wanted.limit
    while left > 0:
        size = {listing.size: str(min(left, listing.most))}
        try:
            params = {**listing.params, **size, **place}
            data = ask(client, listing.wiki.api, params, allow=listing.allow)
            rows = listing.rows_of(data)
        except ToolkitError as error:
            if not found.rows:
                raise
            found.failure = error
            break
        found.first = found.first or data
        found.rows += rows
        left -= max(len(rows), 1)
        following = next_place(data)
        if following is None:
            return found
        place = following
    found.resume_key = listing.key_of(place)
    return found
