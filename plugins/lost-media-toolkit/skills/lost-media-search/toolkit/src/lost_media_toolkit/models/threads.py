"""The boards, the threads and the posts of a community site, in one form for each site.

A field that a site does not give is None. A date is ISO 8601 in UTC.
"""

from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from urllib.parse import urljoin

from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.timestamps import iso_time

FIRST_WORDS = 200

# The Lost Media Wiki and its forum give `lmt browser` no page.
FIND_THE_PAGE = (
    "look for a capture with `lmt archive list`, or open the page in the browser of "
    "the harness. In the repo of the toolkit, the live tests "
    "(tests/toolkit/commands/test_live_forum.py) show if the site changed."
)
# What a parser raises when an answer does not have a part, or is much too deep.
FORM_ERRORS = (
    AttributeError,
    IndexError,
    KeyError,
    RecursionError,
    TypeError,
    ValueError,
)


@dataclass(frozen=True)
class Board:
    """A part of a community site that holds threads."""

    site: str
    id: str | None
    url: str
    name: str
    thread_count: int | None = None


@dataclass(frozen=True)
class Thread:
    """One thread. `reply_count` does not count the first post."""

    site: str
    id: str
    url: str
    title: str
    author: str | None = None
    created: str | None = None
    last_post: str | None = None
    reply_count: int | None = None
    board: str | None = None
    first_words: str | None = None
    sticky: bool | None = None


@dataclass(frozen=True)
class Quote:
    """A part of another post, with no text of a quote inside it."""

    author: str | None
    post_url: str | None
    text: str
    links: tuple[str, ...] = ()
    images: tuple[str, ...] = ()


@dataclass(frozen=True)
class Post:
    """One post. `text` is the new text only, and a removed post has none.

    `reply_to` is the number of the post that this one answers, when the site gives it.
    """

    number: int
    id: str | None
    url: str
    author: str | None
    created: str
    edited: str | None = None
    text: str = ""
    quotes: tuple[Quote, ...] = ()
    links: tuple[str, ...] = ()
    images: tuple[str, ...] = ()
    removed: bool = False
    reply_to: int | None = None


@dataclass(frozen=True)
class ThreadPage:
    """One page of a thread that a reader read.

    A page of a capture has the archive and the time of the capture.
    """

    number: int
    posts: tuple[Post, ...]
    archive: str | None = None
    timestamp: str | None = None


@dataclass(frozen=True)
class MissingPage:
    """One page of a thread that no source gave, and the reason.

    `code` is the code of the error, or None when each source answered.
    """

    number: int
    reason: str
    code: str | None


@dataclass(frozen=True)
class Span:
    """The pages to read: the number of the first one, and the most pages.

    `archive` permits a capture for a page that the site does not give.
    """

    first: int
    most: int
    archive: bool = True

    @property
    def last(self) -> int:
        """Give the number of the last page."""
        return self.first + self.most - 1


@dataclass
class ThreadReading:
    """What a reader got of one thread. `failure` is the error that stopped it.

    `has_pages` is false for a site that gives each thread as one page.
    """

    thread: Thread
    page_count: int
    pages: list[ThreadPage] = field(default_factory=list)
    missing: list[MissingPage] = field(default_factory=list)
    failure: ToolkitError | None = None
    has_pages: bool = True

    def stop(self, number: int, last: int, error: ToolkitError) -> None:
        """Name each page from `number` that an error did not give.

        A changed form and a rate limit are also the error of the command, because
        the user must do something before the next call.
        """
        self.page_count = max(self.page_count, number)
        self.missing += [
            MissingPage(each, error.message, error.code)
            for each in range(number, min(last, self.page_count) + 1)
        ]
        if error.code == "form_changed" or isinstance(error, RateLimitedError):
            self.failure = error


@dataclass(frozen=True)
class BoardPage:
    """One page of a board. `board` is None when the address names no board.

    `boards` holds the boards of the site, when the address names no single one.
    """

    board: Board | None
    threads: tuple[Thread, ...] = ()
    boards: tuple[Board, ...] = ()
    more: bool = False


def utc(seconds: float) -> str:
    """Give a time in seconds from 1970 as ISO 8601 in UTC."""
    return iso_time(datetime.fromtimestamp(seconds, UTC))


def full_address(page: str, link: str) -> str:
    """Give the full address of a link on a page. A damaged link stays as it is."""
    try:
        return urljoin(page, link)
    except ValueError:
        return link


def first_words(text: str) -> str:
    """Give the start of a text on one line."""
    words = " ".join(text.split())
    return words if len(words) <= FIRST_WORDS else f"{words[:FIRST_WORDS]}..."


def form_changed(
    url: str, detail: str, next_step: str = FIND_THE_PAGE
) -> ServiceFailedError:
    """Give the error for a page that opens and has another form."""
    return ServiceFailedError(
        f"{url} opened, and the reader does not know its form: {detail}.",
        not_done="the command did not read this page. It is not an empty result.",
        next_step=next_step,
        code="form_changed",
    )


@contextmanager
def known_form(url: str, next_step: str = FIND_THE_PAGE) -> Generator[None]:
    """Stop with `form_changed` when a parser does not find a part of an answer."""
    try:
        yield
    except FORM_ERRORS as error:
        detail = f"{type(error).__name__}: {error}"
        raise form_changed(url, detail, next_step) from error


def not_found(url: str, reason: str, *, captures: bool = True) -> InvalidInputError:
    """Give the error for a thread or a board that the site does not have.

    `captures` tells if the Wayback Machine keeps the pages of the site.
    """
    step = (
        f'look for a capture with `lmt archive list "{url}" --match prefix`.'
        if captures
        else "ask the user for a copy. No archive has the threads of this site."
    )
    return InvalidInputError(
        f"{url} does not exist: {reason}",
        not_done="the command read no posts and no threads.",
        next_step=f"check the address. A person can also delete a thread, so {step}",
        code="not_found",
    )


def after_the_end(url: str, page: int, last: int) -> InvalidInputError:
    """Give the error for a first page that is after the last one."""
    return InvalidInputError(
        f"{url} has no page {page}: its last page is {last}.",
        not_done="the command read no page.",
        next_step=f"give a --page from 1 to {last}.",
        code="invalid_input",
    )
