"""The lists of a wiki: a search, a category, the history and the logs of a title."""

import functools
import itertools
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Literal, override

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem
from lost_media_toolkit.models.timestamps import (
    first_second,
    iso,
    iso_time,
    last_second,
)
from lost_media_toolkit.services import wiki_api
from lost_media_toolkit.services.wiki_api import CATEGORIES, Found, Listing, Part, Wiki
from lost_media_toolkit.services.wiki_pages import (
    PAGES,
    Texts,
    plain_text,
    read,
    text_of,
)

ROWS = 500
NO_TITLE_SEARCH = "search-title-disabled"
CHECKED = {
    "Wikipedia": "https://en.wikipedia.org/w/api.php",
    "Lost Media Wiki": "https://lostmediawiki.com/w/api.php",
    "Lost Media Archive": "https://lostmediaarchive.fandom.com/api.php",
}
INSTEAD = (
    "Read an archived copy of the page with `lmt archive get`. If this fails, open the "
    "page in the harness browser, or with `lmt browser` when the harness has none. "
    "If this fails too, give the link to the user."
)

type Kind = Literal["text", "titles", "prefix"]
type Row = dict[str, Any]


def _ids(rows: Iterable[Row]) -> str:
    return "|".join(str(row["pageid"]) for row in rows)


def _without_ids(rows: list[Row]) -> list[Row]:
    return [
        {name: value for name, value in row.items() if name != "pageid"} for row in rows
    ]


def _complete(
    client: http.Client, wiki: Wiki, rows: list[Row], texts: Texts | None
) -> None:
    """Give each found page its current title, its size and its time.

    A wiki can rename a page, and the old title is then a redirect.
    """
    for batch in itertools.batched(rows, PAGES, strict=False):
        wanted = {"pageids": _ids(batch), "redirects": "1"}
        got = read(client, wiki, wanted, text=texts is not None)
        for row in batch:
            old = row["title"]
            title = got.end_of(old)
            if title != old:
                row.update(
                    title=title, url=wiki.url_of(title), found_as=old, snippet=None
                )
            page = got.pages.get(title, {})
            if "revisions" in page:
                newest = page["revisions"][0]
                row.update(size=newest["size"], timestamp=newest["timestamp"])
                if texts is not None:
                    texts.of[title] = text_of(newest)


def _old_titles(rows: list[Row]) -> list[Row]:
    """Give the pages that can be a redirect: its text starts with "#REDIRECT"."""
    return [row for row in rows if (row["snippet"] or "").startswith("#")]


def _found_page(wiki: Wiki, page: Row) -> Row:
    title = page.get("title") or f"{wiki.category}:{page['category']}"
    snippet = plain_text(page.get("snippet", ""))
    return {
        "title": title,
        "url": wiki.url_of(title),
        "found_as": page.get("redirecttitle"),
        "snippet": snippet or None,
        "size": page.get("size"),
        "timestamp": page.get("timestamp"),
        "pageid": page.get("pageid"),
    }


@dataclass(frozen=True)
class Search:
    """The question of `lmt wiki search`."""

    words: str
    kind: Kind
    namespace: int
    text: bool


def search(
    client: http.Client, wiki: Wiki, asked: Search, wanted: Part
) -> tuple[Found, Texts]:
    """Search the text or the titles of a wiki."""
    texts = Texts()
    if asked.kind == "prefix" and asked.namespace == CATEGORIES:
        # A category can have members and no page, and only this list gives each one.
        name, size, params = "allcategories", "aclimit", {"acprefix": asked.words}
    elif asked.kind == "prefix":
        name, size = "allpages", "aplimit"
        params = {"apprefix": asked.words, "apnamespace": str(asked.namespace)}
    else:
        name, size = "search", "srlimit"
        params = {
            "srsearch": asked.words,
            "srwhat": "title" if asked.kind == "titles" else "text",
            "srnamespace": str(asked.namespace),
            "srprop": "size|timestamp|snippet|redirecttitle",
        }

    def rows_of(data: dict[str, Any]) -> list[Row]:
        if "error" in data:
            raise _no_title_search(wiki)
        rows = [_found_page(wiki, page) for page in data["query"][name]]
        if name != "allcategories":
            is_known = asked.kind == "text" and not asked.text
            unknown = _old_titles(rows) if is_known else rows
            _complete(client, wiki, unknown, texts if asked.text else None)
        return _without_ids(rows)

    listing = Listing(
        wiki=wiki,
        params={"action": "query", "list": name, **params},
        size=size,
        rows_of=rows_of,
        most=ROWS if asked.kind == "text" and not asked.text else PAGES,
        about=("search", *params.values()),
        allow=(NO_TITLE_SEARCH,),
    )
    return wiki_api.read_list(client, listing, wanted), texts


def _no_title_search(wiki: Wiki) -> InvalidInputError:
    message = f"{wiki.name} refuses a search in only the titles."
    advice = "give --prefix with the start of the title"
    if wiki_api.is_wikimedia(httpx.URL(wiki.api).host):
        advice += ", or put `intitle:` before a word of the search in the text"
    return InvalidInputError(
        message,
        not_done="the command got no titles.",
        next_step=f"{advice}.",
        code="title_search_off",
    )


def category(
    client: http.Client,
    wiki: Wiki,
    name: str,
    wanted: Part,
    *,
    text: bool,
) -> tuple[Found, Texts]:
    """Give the pages of a category, and with `text` also their texts."""
    texts = Texts()
    word = name.partition(":")[0].strip().lower()
    is_full = ":" in name and word in {"category", wiki.category.lower()}
    title = name if is_full else f"Category:{name}"
    params = {"cmtitle": title, "cmprop": "ids|title"}
    if text:
        params["cmtype"] = "page"

    def rows_of(data: dict[str, Any]) -> list[Row]:
        rows = [
            {
                "title": page["title"],
                "url": wiki.url_of(page["title"]),
                "namespace": page["ns"],
                "pageid": page["pageid"],
            }
            for page in data["query"]["categorymembers"]
        ]
        if rows and text:
            pages = read(client, wiki, {"pageids": _ids(rows)}, text=True).pages
            texts.of |= {
                title: text_of(page["revisions"][0])
                for title, page in pages.items()
                if "revisions" in page
            }
        return _without_ids(rows)

    listing = Listing(
        wiki=wiki,
        params={"action": "query", "list": "categorymembers", **params},
        size="cmlimit",
        rows_of=rows_of,
        most=PAGES if text else ROWS,
        about=("category", *params.values()),
    )
    return wiki_api.read_list(client, listing, wanted), texts


@dataclass(frozen=True)
class Period:
    """The first and the last time of a list, as timestamps of 4 to 14 digits."""

    since: str | None
    until: str | None

    @override
    def __str__(self) -> str:
        """Give the period as words for the summary, or no text for all times."""
        first = f" from {iso(self.since)}" if self.since is not None else ""
        last = f" up to {iso(self.until)}" if self.until is not None else ""
        return first + last

    def params(self, prefix: str, *, newest: bool) -> dict[str, str]:
        """Give the parameters `start` and `end` of a list, in the order of its rows."""
        first = iso_time(first_second(self.since)) if self.since is not None else None
        last = iso_time(last_second(self.until)) if self.until is not None else None
        start, end = (last, first) if newest else (first, last)
        edges = {f"{prefix}start": start, f"{prefix}end": end}
        return {name: value for name, value in edges.items() if value is not None}


@dataclass(frozen=True)
class History:
    """The question of `lmt wiki history`."""

    title: str
    period: Period
    newest: bool


@dataclass(frozen=True)
class Logs:
    """The question of `lmt wiki log`."""

    title: str
    period: Period
    kind: str | None


def facts_of(answer: Row) -> Row:
    """Give the facts of the page of a history. A title of another wiki has none."""
    return next(iter(answer["query"].get("pages", [])), {})


def history(
    client: http.Client,
    wiki: Wiki,
    asked: History,
    wanted: Part,
) -> Found:
    """Give the revisions of a title, also when the title is a redirect."""
    params = {
        "titles": asked.title,
        "rvprop": "ids|timestamp|user|comment|size",
        "rvdir": "older" if asked.newest else "newer",
    }
    times = asked.period.params("rv", newest=asked.newest)
    listing = Listing(
        wiki=wiki,
        params={"action": "query", "prop": "revisions|info", **params, **times},
        size="rvlimit",
        rows_of=lambda data: facts_of(data).get("revisions", []),
        most=ROWS,
        about=("history", *params.values(), *itertools.chain(*times.items())),
    )
    found = wiki_api.read_list(client, listing, wanted)
    sizes = {row["revid"]: row["size"] for row in found.rows} | {0: 0}
    found.rows = [
        {
            "revision": row["revid"],
            "timestamp": row["timestamp"],
            "user": row.get("user"),
            "comment": row.get("comment"),
            "size": row["size"],
            "change": row["size"] - sizes[row["parentid"]]
            if row["parentid"] in sizes
            else None,
        }
        for row in found.rows
    ]
    return found


def log(
    client: http.Client,
    wiki: Wiki,
    asked: Logs,
    wanted: Part,
) -> Found:
    """Give the entries of the logs for a title, the newest first."""
    params = {"letitle": asked.title, "leprop": "type|timestamp|user|comment|details"}
    if asked.kind is not None:
        params["letype"] = asked.kind
    times = asked.period.params("le", newest=True)
    names = ("type", "action", "timestamp", "user", "comment")
    listing = Listing(
        wiki=wiki,
        params={"action": "query", "list": "logevents", **params, **times},
        size="lelimit",
        rows_of=lambda data: [
            {name: entry.get(name) for name in names}
            | {"moved_to": entry.get("params", {}).get("target_title")}
            for entry in data["query"]["logevents"]
        ],
        most=ROWS,
        about=("log", *params.values(), *itertools.chain(*times.items())),
    )
    return wiki_api.read_list(client, listing, wanted)


def check_wiki(name: str, api: str) -> Check:
    """Send one search to the API of a wiki, for `lmt doctor`."""
    host = httpx.URL(api).host
    params = {"action": "query", "list": "search", "srsearch": "cartoon"}
    params |= {"srlimit": "1", "srprop": ""}
    try:
        with http.Client(probe=True) as client:
            data = wiki_api.ask(client, api, params)
        if data.get("query") is None:
            message = f"{host} gave an answer with no result."
            raise ServiceFailedError(
                message,
                not_done="the check got no data.",
                next_step="try again later.",
                code="bad_answer",
            )
    except ToolkitError as error:
        return service_problem(name, error, hosts=host, instead=INSTEAD)
    return Check(name, "ok", f"{host} gives a result.")


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of each wiki for `lmt doctor`."""
    return [
        DoctorCheck((name,), functools.partial(check_wiki, name, api))
        for name, api in CHECKED.items()
    ]
