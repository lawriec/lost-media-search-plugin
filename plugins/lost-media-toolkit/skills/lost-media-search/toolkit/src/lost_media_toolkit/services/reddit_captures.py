"""A thread of Reddit, from its captures in the Wayback Machine.

Reddit gives a program no thread, so the reader sends Reddit no request.
"""

import re

import httpx
from bs4 import BeautifulSoup

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import Capture
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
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
NOTHING_SENT = "the command sent no request."


def is_site(host: str) -> bool:
    """Tell if this reader reads a host."""
    return f".{host}".endswith(NAMES)


def check(client: http.Client) -> None:
    """Read one capture for `lmt doctor`, or raise."""
    address = wayback_machine.playback_url(CHECKED_AT, CHECKED)
    response = http.check_ok(client.get(address))
    soup = BeautifulSoup(response.text, "html.parser")
    if reddit_page.read_thread(soup, address, CHECKED_ID) is None:
        raise form_changed(address, "the capture shows no thread")


def thread_url(url: httpx.URL) -> str | None:
    """Give the address of a thread with no title, or None for another page."""
    parts = THREAD.fullmatch(url.path)
    return None if parts is None else f"{HOME}{_place(parts)}"


def _place(parts: re.Match[str]) -> str:
    return f"/{parts['board']}/comments/{parts['id']}/"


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
        captures, lambda soup: reddit_page.read_thread(soup, address, parts["id"])
    ):
        if found is None:
            continue
        if len(found.posts) > 1 or found.count == 0:
            return _reading(parts, address, found, time)
        without = without or (found, time)
    if without is not None:
        return _reading(parts, address, *without)
    raise archive.problem or _no_capture(address, len(captures))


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
        message = "Reddit reads only from captures, so --no-archive leaves nothing."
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
    rows = [
        row for host in HOSTS for row in archive.newest_first(f"https://{host}{place}")
    ]
    whole = [row for row in rows if _is_whole(row.url, place.rstrip("/"))]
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
            f"them. Look for more with `lmt archive list {address} --match prefix`: a "
            "capture of one comment has the comments near it."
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
        replies=found.count,
        board=parts["board"],
    )
    return ThreadReading(facts, 1, [ThreadPage(1, found.posts, "wayback", time)])


def _no_capture(address: str, count: int) -> ServiceFailedError:
    what = "no good capture that holds" if count else "no capture of"
    return ServiceFailedError(
        f"the Wayback Machine has {what} the full thread {address}.",
        not_done="the command read no post. It does not mean that the thread is gone.",
        next_step="give the link to the user, and ask for the text of the thread with "
        "its comments. A capture of one comment can exist: "
        f"`lmt archive list {address} --match prefix`.",
        code="no_capture",
    )
