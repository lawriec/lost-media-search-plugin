"""The text of the pages of a wiki: one page with its parts, or many pages."""

import html
import re
import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.services import wiki_api
from lost_media_toolkit.services.wiki_api import Wiki

# One request gives the text of at most 50 pages.
PAGES = 50
# A server can refuse an address of more than about 8,000 characters.
TITLE_CHARACTERS = 6000
MISSING = "missingtitle"
TAG = re.compile(r"<[^>]*>")

type Row = dict[str, Any]


@dataclass
class Texts:
    """The text of each page that a command read, by the title of the page."""

    of: dict[str, str] = field(default_factory=dict)

    def joined(self, wiki: Wiki) -> str:
        """Give all texts, each one below a line with its title and its address."""
        return "\n\n".join(
            f"===== {title} | {wiki.url_of(title)} =====\n{text}"
            for title, text in self.of.items()
        )


@dataclass
class Pages:
    """The pages that `lmt wiki page` read.

    `failure` is the error that stopped it, and `not_read` has the titles after it.
    """

    rows: list[Row] = field(default_factory=list)
    texts: Texts = field(default_factory=Texts)
    has_plain: bool = True
    failure: ToolkitError | None = None
    not_read: list[str] = field(default_factory=list)


@dataclass
class Batch:
    """The newest revisions of at most 50 pages, by the title of each page.

    `normal` gives the usual form of a typed title, and `targets` has each redirect.
    """

    pages: dict[str, Row] = field(default_factory=dict)
    normal: dict[str, str] = field(default_factory=dict)
    targets: dict[str, str] = field(default_factory=dict)

    def end_of(self, title: str) -> str:
        """Give the page at the end of a redirect, which can go to another redirect."""
        seen = set()
        while title in self.targets and title not in seen:
            seen.add(title)
            title = self.targets[title]
        return title


def plain_text(markup: str) -> str:
    """Give a short text of an answer with no HTML, on one line."""
    return " ".join(html.unescape(TAG.sub("", markup)).split())


def text_of(revision: Row) -> str:
    """Give the wikitext of a revision. A hidden revision has none."""
    return revision.get("slots", {}).get("main", {}).get("content", "")


def read(
    client: http.Client, wiki: Wiki, wanted: dict[str, str], *, text: bool
) -> Batch:
    """Read the newest revision of at most 50 pages.

    An answer that is too long comes in parts, and a page can be in several of them.
    A title of another wiki, such as "fr:Paris", gives no page.
    """
    params = {
        "action": "query",
        "prop": "revisions",
        "rvprop": f"ids|timestamp|size{'|content' if text else ''}",
        "rvslots": "main",
        **wanted,
    }
    got = Batch()
    place: dict[str, str] | None = {}
    while place is not None:
        data = wiki_api.ask(client, wiki.api, {**params, **place})
        part = data["query"]
        for name, titles in (("normalized", got.normal), ("redirects", got.targets)):
            titles |= {each["from"]: each["to"] for each in part.get(name, [])}
        # A page that somebody deleted since the search has only its number.
        for page in (each for each in part.get("pages", []) if "title" in each):
            got.pages.setdefault(page["title"], {}).update(page)
        place = wiki_api.next_place(data)
    return got


def pages(client: http.Client, wiki: Wiki, titles: Sequence[str]) -> Pages:
    """Give the texts of several pages, at most 50 with each request.

    There is one row for each title, in the same order. An error after the first
    request keeps the pages so far.
    """
    found = Pages()
    typed = list(dict.fromkeys(unicodedata.normalize("NFC", each) for each in titles))
    for batch in batches(typed):
        wanted = {"titles": "|".join(batch), "redirects": "1"}
        try:
            got = read(client, wiki, wanted, text=True)
        except ToolkitError as error:
            if not found.rows:
                raise
            found.failure = error
            found.not_read = typed[len(found.rows) :]
            return found
        for each in batch:
            usual = got.normal.get(each, each)
            title = got.end_of(usual)
            newest = got.pages.get(title, {}).get("revisions", [None])[0]
            text = "" if newest is None else text_of(newest)
            found.rows.append(
                {
                    **_page_row(wiki, title),
                    "redirected_from": None if title == usual else usual,
                    "missing": newest is None,
                    "revision": newest and newest["revid"],
                    "characters": len(text),
                }
            )
            if newest is not None:
                found.texts.of[title] = text
    return found


def batches(titles: Sequence[str]) -> Iterator[list[str]]:
    """Give the titles in parts that one request can hold."""
    batch: list[str] = []
    length = 0
    for title in titles:
        size = len(quote(title))
        if batch and (len(batch) == PAGES or length + size > TITLE_CHARACTERS):
            yield batch
            batch, length = [], 0
        batch.append(title)
        length += size
    yield batch


def _page_row(wiki: Wiki, title: str) -> Row:
    """Give the fields of a page. The lists stay null when the command read no list."""
    return {
        "title": title,
        "url": wiki.url_of(title),
        "redirected_from": None,
        "missing": False,
        "revision": None,
        "characters": 0,
        "sections": None,
        "external_links": None,
        "languages": None,
    }


@dataclass(frozen=True)
class Wanted:
    """One page to read: all of it or one section, now or in an old revision."""

    title: str
    section: int | None = None
    revision: int | None = None
    plain: bool = False


def page(
    client: http.Client,
    wiki: Wiki,
    wanted: Wanted,
) -> Pages:
    """Give the text of one page, with its sections, its links and its languages."""
    params = {
        "action": "parse",
        "prop": "wikitext|sections|externallinks|langlinks|revid",
        "redirects": "1",
    }
    if wanted.revision is None:
        params["page"] = wanted.title
    else:
        params["oldid"] = str(wanted.revision)
    if wanted.section is not None:
        params["section"] = str(wanted.section)
    answer = wiki_api.ask(client, wiki.api, params, allow=(MISSING,))
    if "error" in answer:
        return Pages([{**_page_row(wiki, wanted.title), "missing": True}])
    data = answer["parse"]
    name, text, has_plain = data["title"], data["wikitext"], True
    if wanted.plain:
        extract = _extract(client, wiki, name)
        has_plain = bool(extract)
        text = extract or text
    renamed = data.get("redirects", [])
    row = {
        **_page_row(wiki, name),
        "redirected_from": renamed[0]["from"] if renamed else None,
        "revision": data["revid"],
        "characters": len(text),
        "sections": [
            {
                "number": _number(each["index"], wanted.section),
                "level": int(each["level"]),
                "title": plain_text(each["line"]),
            }
            for each in data["sections"]
        ],
        "external_links": data["externallinks"],
        "languages": [
            {"language": each["lang"], "title": each["title"], "url": each["url"]}
            for each in data["langlinks"]
        ],
    }
    return Pages([row], Texts({name: text}), has_plain=has_plain)


def _number(index: str, section: int | None) -> str:
    """Give the number of a section in the full page.

    In the answer for one section, the numbers start again at 1. A section of a
    template has no number of the page.
    """
    return str(int(index) + section - 1) if section and index.isdecimal() else index


def _extract(client: http.Client, wiki: Wiki, title: str) -> str | None:
    """Give the text of a page with no markup, or None when the wiki has none."""
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": "1",
        "titles": title,
    }
    data = wiki_api.ask(client, wiki.api, params)
    return data["query"]["pages"][0].get("extract")
