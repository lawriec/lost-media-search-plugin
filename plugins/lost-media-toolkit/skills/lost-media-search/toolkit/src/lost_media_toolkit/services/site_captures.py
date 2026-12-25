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
# Which captures of one page a reader tries when it has more, from the newest one. The
# steps grow, because the newest ones can all hold the same error page.
TRIED = (0, 1, 3, 7, 15)


class SiteCaptures:
    """The captures that one call of a command reads.

    After a refusal or a rate limit, the archive gets no more requests. `problem` is
    the last error, and `limit` is the last rate limit.
    """

    def __init__(self, client: http.Client, *, works: bool = True) -> None:
        """Keep the client. With `works` off, the archive gets no request."""
        self._client = client
        self._works = works
        self.problem: ToolkitError | None = None
        self.limit: RateLimitedError | None = None

    def newest_first(self, prefix: str) -> list[Capture]:
        """Give the good captures of each address that starts with `prefix`."""
        if not self._works:
            return []
        question = Question(prefix, match="prefix", status=httpx.codes.OK)
        try:
            rows, _more = wayback_machine.list_captures(
                self._client, question, MOST_CAPTURES
            )
        except ToolkitError as error:
            terminal.warn(f"the archive gave no list of captures: {error.message}")
            self._note(error)
            return []
        return sorted(rows, key=lambda each: each.timestamp, reverse=True)

    def pages[T](
        self, captures: Sequence[Capture], read: Callable[[BeautifulSoup], T]
    ) -> Iterator[tuple[T, str]]:
        """Read some of the captures, and give each good page with its time."""
        is_short = len(captures) <= len(TRIED)
        tried = (
            captures
            if is_short
            else [captures[place] for place in TRIED if place < len(captures)]
        )
        for each in tried:
            if not self._works:
                return
            address = wayback_machine.playback_url(each.timestamp, each.url)
            try:
                response = http.check_ok(self._client.get(address))
                found = read(BeautifulSoup(response.text, "html.parser"))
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
