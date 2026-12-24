"""The community sites of `lmt forum`: which reader an address needs, and its lists.

Each site has one reader module and one entry in `SITES`. An entry with no `thread` or
no `board` has only `instead`, which tells the user the other way.
"""

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.models.threads import (
    Board,
    BoardPage,
    Span,
    Thread,
    ThreadReading,
)
from lost_media_toolkit.models.timestamps import first_second, iso_time, last_second
from lost_media_toolkit.services import fandom_discussions, proboards

NOTHING_SENT = "the command sent no request."


@dataclass(frozen=True)
class Site:
    """One community site: its name for a person, its hosts and its reader.

    `date_of` gives the date of a thread that sorts the boards of the site, and that
    a period filters.
    """

    name: str
    is_site: Callable[[str], bool]
    thread: Callable[[http.Client, httpx.URL, Span], ThreadReading] | None = None
    board: Callable[[http.Client, httpx.URL, int], BoardPage] | None = None
    date_of: Callable[[Thread], str | None] = lambda thread: thread.created
    instead: str = ""


SITES = (
    Site(
        "the forum of the Lost Media Wiki",
        proboards.is_site,
        proboards.thread,
        proboards.board,
        date_of=lambda thread: thread.last_post,
    ),
    Site(
        "the Discussions of Fandom",
        fandom_discussions.is_site,
        fandom_discussions.thread,
        fandom_discussions.board,
    ),
    Site(
        "Reddit",
        lambda host: f".{host}".endswith((".reddit.com", ".redd.it")),
        instead="look for a capture with `lmt archive list <address> --match prefix`, "
        "also at old.reddit.com, and read it with `lmt archive get`.",
    ),
)


@dataclass(frozen=True)
class Filter:
    """Which threads of a board to keep: words, a period, and the most threads."""

    words: str | None = None
    since: str | None = None
    until: str | None = None
    limit: int | None = None


@dataclass
class Listing:
    """The threads of a board so far. `failure` is the error that stopped the read.

    `is_cut` tells that the limit of the filter took threads of the read pages away.
    """

    board: Board | None = None
    threads: list[Thread] = field(default_factory=list)
    boards: tuple[Board, ...] = ()
    pages_read: list[int] = field(default_factory=list)
    more: bool = False
    is_cut: bool = False
    failure: ToolkitError | None = None


def site_of(address: str) -> tuple[Site, httpx.URL]:
    """Give the site of an address, or stop when no reader knows its host."""
    text = address.strip()
    try:
        url = httpx.URL(text if "://" in text else f"https://{text}")
    except httpx.InvalidURL:
        url = httpx.URL("")
    for site in SITES:
        if url.scheme in {"http", "https"} and site.is_site(url.host):
            return site, url
    message = f"lmt forum does not read '{address}'."
    raise InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step="give an address of forums.lostmediawiki.com or of the Discussions "
        "of a wiki of Fandom, such as lostmediaarchive.fandom.com/f. For another site, "
        "use `lmt browser`.",
        code="unknown_site",
    )


def _not_here(site: Site, command: str) -> InvalidInputError:
    message = f"lmt forum {command} does not work for {site.name}."
    return InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step=site.instead,
        code="not_for_this_site",
    )


def thread(address: str, span: Span) -> ThreadReading:
    """Read the posts of the thread at an address."""
    site, url = site_of(address)
    if site.thread is None:
        raise _not_here(site, "thread")
    with http.Client() as client:
        return site.thread(client, url, span)


def board(address: str, span: Span, wanted: Filter) -> Listing:
    """Read the pages of a board, and keep the threads that agree with the filter.

    A list is in the order of the date that filters it, so the reader stops at a page
    that is older than the period. An error after the first page keeps the threads.
    """
    site, url = site_of(address)
    if site.board is None:
        raise _not_here(site, "list")
    found = Listing()
    seen: set[str] = set()
    with http.Client() as client:
        for number in range(span.first, span.last + 1):
            try:
                page = site.board(client, url, number)
            except ToolkitError as error:
                if not found.pages_read:
                    raise
                found.failure, found.more = error, True
                break
            found.board, found.boards = page.board, page.boards or found.boards
            if page.board is not None:
                found.pages_read.append(number)
            # A new thread moves the others to the next page during the read.
            new = [each for each in page.threads if each.id not in seen]
            seen.update(each.id for each in new)
            found.threads += [
                each for each in new if _keeps(wanted, each, site.date_of(each))
            ]
            found.more = page.more and not _is_past(wanted, page, site)
            if not found.more or _is_full(wanted, found):
                break
    if wanted.limit is not None and len(found.threads) > wanted.limit:
        found.threads = found.threads[: wanted.limit]
        found.more = found.is_cut = True
    return found


def _is_full(wanted: Filter, found: Listing) -> bool:
    return wanted.limit is not None and len(found.threads) >= wanted.limit


def _keeps(wanted: Filter, thread: Thread, date: str | None) -> bool:
    text = _folded(f"{thread.title} {thread.first_words or ''}")
    words = _folded(wanted.words or "").split()
    return all(word in text for word in words) and _in_period(wanted, date or "")


def _folded(text: str) -> str:
    """Give a text with one form for an accent, and for capital and small letters."""
    return unicodedata.normalize("NFC", text).casefold()


def _in_period(wanted: Filter, date: str) -> bool:
    """Tell if a date is in the period, which includes its full last day."""
    first = wanted.since and iso_time(first_second(wanted.since))
    last = wanted.until and iso_time(last_second(wanted.until))
    return (not first or date >= first) and (not last or date <= last)


def _is_past(wanted: Filter, page: BoardPage, site: Site) -> bool:
    """Tell if a page ends before the period. A fixed thread can have each date."""
    dates = [site.date_of(each) or "" for each in page.threads if not each.sticky]
    if not wanted.since or not dates:
        return False
    return dates[-1] < iso_time(first_second(wanted.since))
