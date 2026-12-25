"""The captures of a community site in the Wayback Machine, for its reader.

A capture can hold an error page or another form of the page, so a reader tries more
than one.
"""

from collections.abc import Callable, Iterator, Sequence

import httpx
from bs4 import BeautifulSoup

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import Capture, Question
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceRefusedError,
    ToolkitError,
)
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import wayback_machine

MOST_CAPTURES = 5000
# The most captures of one page that a reader tries, and which ones of a long list, from
# the newest one. The steps grow, because the newest ones can all hold one error page.
MOST_TRIED = 5
PLACES = (0, 1, 3, 7, 15)


def _some(captures: Sequence[Capture]) -> list[Capture]:
    """Give the captures to try, and in a short list more of the newest ones."""
    places = [place for place in PLACES if place < len(captures)]
    rest = [place for place in range(len(captures)) if place not in places]
    chosen = sorted([*places, *rest[: MOST_TRIED - len(places)]])
    return [captures[place] for place in chosen]


class SiteCaptures:
    """The captures that one call of a command reads.

    After a refusal or a rate limit, the archive gets no more requests. `problem` is
    the last error, `no_list` is the last one of a list, and `limit` is the last rate
    limit. `tried` counts the captures.
    """

    def __init__(self, client: http.Client, *, works: bool = True) -> None:
        """Keep the client. With `works` off, the archive gets no request."""
        self._client = client
        self._works = works
        self.problem: ToolkitError | None = None
        self.no_list: ToolkitError | None = None
        self.limit: RateLimitedError | None = None
        self.tried = 0

    def newest_first(self, prefix: str) -> list[Capture]:
        """Give the good captures of each address that starts with `prefix`."""
        if not self._works:
            return []
        question = Question(prefix, match="prefix", status=httpx.codes.OK)
        try:
            rows, more = wayback_machine.list_captures(
                self._client, question, MOST_CAPTURES
            )
        except ToolkitError as error:
            terminal.warn(f"the archive gave no list of captures: {error.message}")
            self._note(error)
            self.no_list = error
            return []
        if more is not None:
            terminal.warn(
                f"the archive has more than {MOST_CAPTURES} captures below {prefix}, "
                "and the command knows only the first ones, so a newer one can exist."
            )
        return sorted(rows, key=lambda each: each.timestamp, reverse=True)

    def pages[T](
        self, captures: Sequence[Capture], read: Callable[[BeautifulSoup, str], T]
    ) -> Iterator[tuple[T, str]]:
        """Read some of the captures, and give each good page with its time.

        `read` gets the page and the address of the capture, for its errors.
        """
        for each in _some(captures):
            if not self._works:
                return
            self.tried += 1
            address = wayback_machine.playback_url(each.timestamp, each.url)
            try:
                response = http.check_ok(self._client.get(address))
                found = read(BeautifulSoup(response.text, "html.parser"), address)
            except ToolkitError as error:
                time = iso(each.timestamp)
                terminal.warn(
                    f"the capture of {each.url} at {time} is not readable: "
                    f"{error.message}"
                )
                self._note(error)
                continue
            yield found, iso(each.timestamp)

    def _note(self, error: ToolkitError) -> None:
        self.problem = error
        if isinstance(error, (RateLimitedError, ServiceRefusedError)):
            self._works = False
        if isinstance(error, RateLimitedError):
            self.limit = error
