"""The forum of the Lost Media Wiki, which runs on ProBoards: its boards and threads.

A page of a thread that does not open comes from the Wayback Machine. A page
that opens with an unknown form stops the reader, and the archive does not hide it.
"""

import re
from dataclasses import replace

import httpx
from bs4 import BeautifulSoup

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import Capture, Question
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)
from lost_media_toolkit.models.threads import (
    Board,
    BoardPage,
    MissingPage,
    Post,
    Span,
    Thread,
    ThreadPage,
    ThreadReading,
    after_the_end,
    not_found,
)
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import proboards_page, wayback_machine
from lost_media_toolkit.services.proboards_page import (
    HOME,
    HOST,
    SITE,
    ThreadForm,
    address_of,
)

THREAD = re.compile(r"/thread/(?P<id>[0-9]+)(?:/.*)?")
BOARD = re.compile(r"/board/(?P<id>[0-9]+)(?:/.*)?")
CAPTURED = re.compile(r"/thread/[0-9]+/[^/]*")
BOARDS = tuple(
    Board(SITE, number, f"{HOME}/board/{number}/{path}", name)
    for number, path, name in (
        ("2", "lost-media", "Lost media"),
        ("7", "media", "Found media"),
        ("10", "lesser-media", "Lesser known media"),
        ("6", "unidentified-media", "Unidentified media"),
    )
)
MOST_CAPTURES = 5000
# Which captures of one page the reader tries, from the newest one. The steps become
# larger, because the newest captures of a deleted thread can all hold an error page.
TRIED = (0, 1, 3, 7, 15)
# A capture of a page that is much later than the known ones is no sign of a longer
# thread, because the forum gives its last page for each large number.
GAP = 10
# The live site is out of use for this call after this number of failures in a row.
FAILURES = 2


def is_site(host: str) -> bool:
    """Tell if this reader reads a host."""
    return host == HOST


def _wrong_address(url: httpx.URL, example: str) -> InvalidInputError:
    message = f"{url} is not the address that this command needs."
    return InvalidInputError(
        message,
        not_done="the command sent no request.",
        next_step=f"give an address such as {HOME}{example}.",
        code="invalid_input",
    )


def _get(client: http.Client, address: str, number: int) -> BeautifulSoup:
    """Give one live page, or stop when the forum does not have it."""
    response = http.check_ok(client.get(address, params={"page": number}))
    soup = BeautifulSoup(response.text, "html.parser")
    problem = proboards_page.problem(soup)
    if problem is None:
        return soup
    if "could not be found" in problem:
        raise not_found(address, problem)
    message = f"{address} gave a message in place of the page: {problem}"
    raise ServiceRefusedError(
        message,
        not_done="the command did not read this page.",
        next_step="open the address in a browser, or read a capture with "
        f'`lmt archive list "{address}" --match prefix`.',
        code="bad_answer",
    )


class _Reader:
    """The pages of one thread, from the forum or from the Wayback Machine."""

    def __init__(self, client: http.Client, number: str, *, archive: bool) -> None:
        self._client = client
        self.address = f"{HOME}/thread/{number}"
        self._prefix = f"{self.address}/"
        self._has_archive = archive
        self._archive_works = archive
        self._captures: dict[int, list[Capture]] | None = None
        self._failures = 0
        self.problem: ToolkitError | None = None
        self.limit: RateLimitedError | None = None

    @property
    def is_live(self) -> bool:
        """Tell if the reader still sends requests to the forum."""
        return self._failures < FAILURES

    def page(self, number: int) -> tuple[ThreadForm, str | None] | None:
        """Give a page, with the time of its capture when it is not from the forum."""
        live = self._live(number) if self.is_live else None
        return self._archived(number) if live is None else (live, None)

    def _live(self, number: int) -> ThreadForm | None:
        """Give a page of the forum, or None when it does not open.

        After a refusal, the reader sends the forum no more requests.
        """
        try:
            soup = _get(self._client, self.address, number)
        except (ServiceRefusedError, RateLimitedError, InvalidInputError) as error:
            self._failures = FAILURES
            self._note(error)
        except ToolkitError as error:
            self._failures += 1
            self._note(error)
        else:
            self._failures = 0
            return proboards_page.read_thread(soup, self.address)
        return None

    def _note(self, error: ToolkitError) -> None:
        self.problem = error
        if isinstance(error, RateLimitedError):
            self.limit = error

    def _captures_of(self, number: int) -> list[Capture]:
        """Give the good captures of a page, the newest one first.

        Almost each capture has the words of the title in its address, and one
        request gives the captures of all pages.
        """
        if self._captures is None:
            self._captures = {}
            for row in self._listed():
                try:
                    url = httpx.URL(row.url)
                except httpx.InvalidURL:
                    continue
                page = url.params.get("page", "1")
                if CAPTURED.fullmatch(url.path) and page.isdecimal():
                    self._captures.setdefault(int(page), []).append(row)
        return self._captures.get(number, [])

    def _listed(self) -> list[Capture]:
        if not self._archive_works:
            return []
        question = Question(self._prefix, match="prefix", status=httpx.codes.OK)
        try:
            rows, _more = wayback_machine.list_captures(
                self._client, question, MOST_CAPTURES
            )
        except ToolkitError as error:
            terminal.warn(f"the archive gave no list of captures: {error.message}")
            self._stop_archive(error)
            return []
        return sorted(rows, key=lambda each: each.timestamp, reverse=True)

    def _stop_archive(self, error: ToolkitError) -> None:
        """Send the archive no more requests after a refusal or a rate limit."""
        if isinstance(error, (RateLimitedError, ServiceRefusedError)):
            self._archive_works = False
        if isinstance(error, RateLimitedError):
            self.limit = error

    def _archived(self, number: int) -> tuple[ThreadForm, str | None] | None:
        """Give a page from its newest good capture, and the time of the capture.

        The forum gives an error page with a good status, so a capture can hold one.
        """
        captures = self._captures_of(number)
        for each in [captures[place] for place in TRIED if place < len(captures)]:
            if not self._archive_works:
                break
            address = wayback_machine.playback_url(each.timestamp, each.url)
            try:
                response = http.check_ok(self._client.get(address))
                soup = BeautifulSoup(response.text, "html.parser")
                found = proboards_page.read_thread(soup, self.address)
            except ToolkitError as error:
                terminal.warn(
                    f"the capture of page {number} at {iso(each.timestamp)} is not "
                    f"readable: {error.message}"
                )
                self._stop_archive(error)
                continue
            if found.number == number:
                return found, iso(each.timestamp)
        return None

    def count_with_captures(self, count: int) -> int:
        """Give the number of pages, also from the captures of later pages."""
        self._captures_of(count)
        for number in sorted(self._captures or {}):
            if count < number <= count + GAP:
                count = number
        return count

    def warn_of_later(self, count: int) -> None:
        """Name the captures of page numbers that are far after the known pages."""
        later = [number for number in sorted(self._captures or {}) if number > count]
        if later:
            terminal.warn(
                f"the archive also has captures of page {', '.join(map(str, later))}. "
                "Read one with --page, but the number can be wrong."
            )

    def missing(self, number: int) -> MissingPage:
        """Give the reason why a page is missing."""
        reasons = [] if self.problem is None else [self.problem.message]
        if self._has_archive and self._captures_of(number):
            reasons.append("The command found no good capture of it in the archive.")
        elif self._has_archive:
            reasons.append("The archive gave no capture of it.")
        return MissingPage(number, " ".join(reasons))


def thread(client: http.Client, url: httpx.URL, span: Span) -> ThreadReading:
    """Read the pages of a thread, and name each page that no source gives."""
    parts = THREAD.fullmatch(url.path)
    if parts is None:
        raise _wrong_address(url, "/thread/<number>")
    reader = _Reader(client, parts["id"], archive=span.archive)
    reading = ThreadReading(Thread(SITE, parts["id"], reader.address, ""), 0)
    is_sure = _read_pages(reader, reading, span)
    if not reading.pages:
        raise (
            reading.failure
            or reader.problem
            or after_the_end(reader.address, span.first, reading.page_count)
        )
    reading.pages = _with_quoted_posts(reading.pages)
    if not is_sure:
        terminal.warn(
            "the forum did not give the number of the pages. page_count comes from "
            "captures, so the thread can have more pages."
        )
        reader.warn_of_later(reading.page_count)
    if reading.failure is None and (reading.missing or not is_sure):
        reading.failure = reader.limit
    if reader.problem is not None:
        message = reader.problem.message
        terminal.warn(f"the forum did not give each page: {message}")
    return reading


def _read_pages(reader: _Reader, reading: ThreadReading, span: Span) -> bool:
    """Read each page of the span, up to the last one of the thread.

    A capture can be older than the newest pages, so its count of the pages ends the
    read only when the forum gives nothing more. The answer tells if the number of
    the pages is from the forum.
    """
    is_sure = False
    for number in range(span.first, span.last + 1):
        is_known = 0 < reading.page_count < number
        if is_known and (is_sure or not reader.is_live):
            break
        try:
            got = reader.page(number)
        except ServiceFailedError as error:
            reading.stop(number, span.last, error)
            break
        if got is None and is_known:
            break
        if got is None:
            count = number if is_sure else reader.count_with_captures(number)
            has_more = count > number or bool(reading.pages)
            reading.missing.append(reader.missing(number))
            reading.page_count = max(reading.page_count, count)
            if not has_more:
                break
            continue
        page, time = got
        if page.number != number:
            reading.page_count, is_sure = page.number, True
            break
        if time is None:
            source, is_sure = "live", True
            reading.page_count = page.count
        else:
            source = "wayback"
        if not is_sure:
            count = reader.count_with_captures(page.count)
            reading.page_count = max(reading.page_count, count)
        reading.pages.append(ThreadPage(number, page.posts, source, time))
        reading.thread = _with(reading, page)
    return is_sure


def _with_quoted_posts(pages: list[ThreadPage]) -> list[ThreadPage]:
    """Give each quote the address of its post in this thread, when a page has it."""
    known = {
        address_of(f"/post/{post.id}/thread"): post.url
        for page in pages
        for post in page.posts
    }

    def linked(post: Post) -> Post:
        quotes = (
            replace(each, post_url=known.get(each.post_url or "", each.post_url))
            for each in post.quotes
        )
        return replace(post, quotes=tuple(quotes))

    return [
        replace(page, posts=tuple(linked(post) for post in page.posts))
        for page in pages
    ]


def _with(reading: ThreadReading, page: ThreadForm) -> Thread:
    """Add the facts of the thread that a page holds."""
    facts = replace(reading.thread, title=page.title, board=page.board)
    if page.number == 1:
        first = page.posts[0]
        facts = replace(facts, author=first.author, created=first.created)
    if page.number == reading.page_count:
        last = page.posts[-1]
        facts = replace(facts, last_post=last.created, replies=last.number - 1)
    return facts


def board(client: http.Client, url: httpx.URL, number: int) -> BoardPage:
    """Read one page of a board, or give the boards for the address of the forum."""
    if url.path in {"", "/"}:
        return BoardPage(None, boards=BOARDS)
    parts = BOARD.fullmatch(url.path)
    if parts is None:
        raise _wrong_address(url, "/board/2")
    address = f"{HOME}/board/{parts['id']}"
    soup = _get(client, address, number)
    page = proboards_page.read_board(soup, address)
    if page.number != number:
        raise after_the_end(address, number, page.number)
    this = Board(SITE, parts["id"], address, page.name)
    return BoardPage(this, page.threads, more=page.number < page.count)
