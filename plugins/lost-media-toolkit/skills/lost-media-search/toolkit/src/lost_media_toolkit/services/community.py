"""The community sites of `lmt forum`: which reader an address needs, and its lists.

Each site has one reader module and one entry in `SITES`. An entry with no `board` has
`instead`, which tells the user the other way.
"""

import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models import prices
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    InvalidInputError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)
from lost_media_toolkit.models.search import Found, Query, Row
from lost_media_toolkit.models.threads import (
    Board,
    BoardPage,
    Span,
    Thread,
    ThreadReading,
)
from lost_media_toolkit.models.timestamps import first_second, iso_time, last_second
from lost_media_toolkit.services import (
    fandom_discussions,
    kagi,
    proboards,
    reddit_captures,
)
from lost_media_toolkit.services.ledger import Ledger


@dataclass(frozen=True)
class Site:
    """One community site: its name for a person, its hosts and its reader.

    `thread_url` gives the address of a thread that this reader reads, and None for
    another page. `date_of` gives the date of a thread that sorts the boards of the
    site, and that a period filters.
    """

    name: str
    is_site: Callable[[str], bool]
    thread_url: Callable[[httpx.URL], str | None]
    thread: Callable[[http.Client, httpx.URL, Span], ThreadReading]
    board: Callable[[http.Client, httpx.URL, int], BoardPage] | None = None
    date_of: Callable[[Thread], str | None] = lambda thread: thread.created
    instead: str = ""


SITES = (
    Site(
        "the forum of the Lost Media Wiki",
        proboards.is_site,
        proboards.thread_url,
        proboards.thread,
        proboards.board,
        date_of=lambda thread: thread.last_post,
    ),
    Site(
        "the Discussions of Fandom",
        fandom_discussions.is_site,
        fandom_discussions.thread_url,
        fandom_discussions.thread,
        fandom_discussions.board,
    ),
    Site(
        "Reddit",
        reddit_captures.is_site,
        reddit_captures.thread_url,
        reddit_captures.thread,
        instead="find the threads of a subreddit with `lmt forum search <words> --site "
        "reddit.com/r/lostmedia`. Reddit gives a program no list.",
    ),
)

# The part of each site that a search reads, by its short name.
PLACES = {
    "forum": proboards.HOST,
    "fandom": f"{fandom_discussions.ARCHIVE}/f",
    "reddit": "reddit.com/r/lostmedia",
}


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
        host = url.host
    except (httpx.InvalidURL, UnicodeError):
        # The host of an address can also be damaged in its form for other alphabets.
        url, host = httpx.URL(""), ""
    for site in SITES:
        if url.scheme in {"http", "https"} and site.is_site(host):
            return site, url
    message = f"lmt forum does not read '{address}'."
    raise InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step="give an address of forums.lostmediawiki.com, of the Discussions of "
        "a wiki of Fandom, such as lostmediaarchive.fandom.com/f, or of Reddit. For "
        "another site, search with `lmt search --site`, and read with `lmt browser`.",
        code="unknown_site",
    )


def _no_list(site: Site) -> InvalidInputError:
    message = f"lmt forum list does not work for {site.name}."
    return InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step=site.instead,
        code="not_for_this_site",
    )


def thread(address: str, span: Span) -> ThreadReading:
    """Read the posts of the thread at an address."""
    site, url = site_of(address)
    with http.Client() as client:
        return site.thread(client, url, span)


def board(address: str, span: Span, wanted: Filter) -> Listing:
    """Read the pages of a board, and keep the threads that agree with the filter.

    A list is in the order of the date that filters it, so the reader stops at a page
    that is older than the period. An error after the first page keeps the threads.
    """
    site, url = site_of(address)
    if site.board is None:
        raise _no_list(site)
    found = Listing()
    seen: set[str] = set()
    with http.Client() as client:
        for number in range(span.first, span.last + 1):
            try:
                page = site.board(client, url, number)
            except ToolkitError as error:
                if not found.pages_read:
                    raise
                # The list can end before the page that the site named as the next one.
                found.more = error.code != "invalid_input"
                found.failure = error if found.more else None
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


@dataclass
class SiteSearch:
    """The pages that a search found in each place.

    `failure` is the error that stopped the search, or else the first one.
    """

    found: dict[str, list[Row]] = field(default_factory=dict)
    not_read: list[str] = field(default_factory=list)
    failure: ToolkitError | None = None


def thread_url(address: str) -> str | None:
    """Give the address that `thread` reads for a found page, or None."""
    try:
        site, url = site_of(address)
    except InvalidInputError:
        return None
    return site.thread_url(url)


def search(query: Query, places: Sequence[str], ledger: Ledger) -> SiteSearch:
    """Send one paid search for each place, and keep the good ones after an error.

    The cost limit stops all of them before the first one. A service that fails can
    answer the next search, and after each other error no more searches go out.
    """
    ledger.check(prices.kagi().usd * len(places))
    results = SiteSearch()
    is_open = True
    for place in places:
        if not is_open:
            results.not_read.append(place)
            continue
        paid: list[Found] = []
        try:
            found = kagi.search(replace(query, sites=(place,)), ledger, paid)
        except ToolkitError as error:
            if paid:
                results.found[place] = _pages(paid[0])
            else:
                results.not_read.append(place)
            is_open = isinstance(error, ServiceFailedError) and not isinstance(
                error, ServiceRefusedError
            )
            if results.failure is None or not is_open:
                results.failure = error
        else:
            results.found[place] = _pages(found)
    return results


def _pages(found: Found) -> list[Row]:
    """Give each page one time, because the service can give it in two groups."""
    pages: dict[str, Row] = {}
    for row in (*found.results, *found.videos, *found.archived):
        pages.setdefault(row.url, row)
    return list(pages.values())
