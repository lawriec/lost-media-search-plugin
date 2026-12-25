"""A thread of Reddit, from its captures in the Wayback Machine.

Reddit gives a program no thread, so the reader sends Reddit no request.
"""

import re

import httpx
from bs4 import BeautifulSoup

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import WAYBACK, Capture
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    InvalidInputError,
    ServiceFailedError,
)
from lost_media_toolkit.models.threads import (
    Span,
    Thread,
    ThreadPage,
    ThreadReading,
    after_the_end,
    form_changed,
)
from lost_media_toolkit.services import reddit_page, wayback_machine
from lost_media_toolkit.services.reddit_page import HOME, ThreadForm
from lost_media_toolkit.services.site_captures import SiteCaptures

SITE = "reddit"
NAMES = (".reddit.com", ".redd.it")
THREAD = re.compile(
    r"/(?P<board>(?:r|u|user)/[\w-]+)/comments/(?P<id>[0-9a-z]+)(?:/.*)?"
)
# The archive keeps the two sites apart.
HOSTS = ("www.reddit.com", "old.reddit.com")
# What follows the ID in the address of a full thread. A longer path is the address of
# one comment, or of the data of the page.
WHOLE_THREAD = re.compile(r"(?:/[^/.]*)?/?")
# The capture that `lmt doctor` reads.
CHECKED_AT = "20250403010931"
CHECKED_ID = "1bq1m72"
CHECKED = (
    f"https://old.reddit.com/r/lostmedia/comments/{CHECKED_ID}/"
    "partially_lost_kids_in_the_hall_sketch_that_was/"
)


def is_site(host: str) -> bool:
    """Tell if this reader reads a host."""
    return f".{host}".endswith(NAMES)


def check(client: http.Client) -> None:
    """Read one capture for `lmt doctor`, or raise."""
    address = wayback_machine.playback_url(CHECKED_AT, CHECKED)
    response = http.check_ok(client.get(address))
    soup = BeautifulSoup(response.text, "html.parser")
    if reddit_page.read_thread(soup, CHECKED, CHECKED_ID, address) is None:
        raise form_changed(
            address, "the capture shows no thread", reddit_page.NEXT_STEP
        )


def thread_url(url: httpx.URL) -> str | None:
    """Give the address of a thread with no title, or None for another page."""
    parts = THREAD.fullmatch(url.path)
    return None if parts is None else f"{HOME}{_place(parts)}"


def _place(parts: re.Match[str]) -> str:
    # Reddit has the same page at the two forms of the address of a profile.
    board = re.sub("^u/", "user/", parts["board"])
    return f"/{board}/comments/{parts['id']}/"


def thread(client: http.Client, url: httpx.URL, span: Span) -> ThreadReading:
    """Read the newest capture that holds the comments of a thread.

    With no such capture, the newest one with only the first post is the result.
    """
    parts = _parts(url, span)
    place = _place(parts)
    address = f"{HOME}{place}"
    archive = SiteCaptures(client)
    captures = _captures(archive, place)

    without = None
    for found, time in archive.pages(
        captures,
        lambda soup, capture: reddit_page.read_thread(
            soup, address, parts["id"], capture
        ),
    ):
        if found is None:
            continue
        if len(found.posts) > 1 or found.count == 0:
            return _reading(parts, address, found, time)
        without = without or (found, time)
    if without is None:
        raise archive.problem or _no_capture(address, archive.tried, len(captures))
    if len(captures) > archive.tried:
        terminal.warn(
            f"the command tried {archive.tried} of {len(captures)} captures of the "
            "full thread, so another one can have the comments."
        )
    reading = _reading(parts, address, *without)
    reading.failure = archive.limit
    return reading


def _parts(url: httpx.URL, span: Span) -> re.Match[str]:
    """Give the subreddit and the ID of a thread, or stop before the first request."""
    parts = THREAD.fullmatch(url.path)
    if parts is None:
        message = f"{url} is not the full address of a thread of Reddit."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step=f"give an address such as {HOME}/r/lostmedia/comments/1bq1m72/, "
            "with the subreddit and the ID. A short address does not name the "
            "subreddit, so ask the user for the full one, or search for the title "
            "with `lmt forum search --site reddit`.",
            code="invalid_input",
        )
    if not span.archive:
        message = (
            "a thread of Reddit comes only from captures, which --no-archive stops."
        )
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step="run the command with no --no-archive.",
            code="invalid_input",
        )
    if span.first > 1:
        raise after_the_end(str(url), span.first, 1)
    return parts


def _captures(archive: SiteCaptures, place: str) -> list[Capture]:
    """Give the captures of the full thread on the two sites, the newest one first."""
    # With a slash at its end, the prefix can leave out the address with no title.
    prefix = place.rstrip("/")
    rows = [
        row for host in HOSTS for row in archive.newest_first(f"https://{host}{prefix}")
    ]
    whole = [row for row in rows if _is_whole(row.url, prefix)]
    return sorted(whole, key=lambda each: each.timestamp, reverse=True)


def _is_whole(address: str, place: str) -> bool:
    try:
        path = httpx.URL(address).path
    except httpx.InvalidURL:
        return False
    # The list of the archive does not separate the two letter cases.
    same = path.lower().startswith(place.lower())
    return same and WHOLE_THREAD.fullmatch(path, len(place)) is not None


def _reading(
    parts: re.Match[str], address: str, found: ThreadForm, time: str
) -> ThreadReading:
    """Give the thread, with a warning when the capture does not hold each comment."""
    count = len(found.posts) - 1
    is_complete = count >= found.count
    if not is_complete:
        held = f"only {count}" if count else "none"
        terminal.warn(
            f"Reddit counts {found.count} comments, and the capture holds {held} of "
            f"them. Look for more with `{_list_command(address)}`: a capture of one "
            "comment has the comments near it."
        )
    first = found.posts[0]
    facts = Thread(
        site=SITE,
        id=parts["id"],
        url=address,
        title=found.title,
        author=first.author,
        created=first.created,
        last_post=max(post.created for post in found.posts) if is_complete else None,
        reply_count=found.count,
        board=parts["board"],
    )
    page = ThreadPage(1, found.posts, WAYBACK, time)
    return ThreadReading(facts, 1, [page], has_pages=False)


def _list_command(address: str) -> str:
    return f"lmt archive list {address.rstrip('/')} --match prefix"


def _no_capture(address: str, tried: int, count: int) -> ServiceFailedError:
    message = f"the Wayback Machine has no capture of the full thread {address}."
    if count:
        message = (
            f"the command tried {tried} of {count} captures of {address}, and none of "
            "them holds the thread."
        )
    return ServiceFailedError(
        message,
        not_done="the command read no post. It does not mean that the thread is gone.",
        next_step="give the link to the user, and ask for the text of the thread with "
        "its comments. Until you have it, record the thread as a blind spot. Another "
        f"capture, or one of a single comment, can exist: `{_list_command(address)}`.",
        code="no_capture",
    )
