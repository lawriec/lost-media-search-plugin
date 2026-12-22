"""A file at a web address, which PyAV reads as a local file.

ffmpeg has its own HTTP client, but it uses one proxy also after a redirect, and it
reads only some variables of the environment.
"""

import re
from collections.abc import Iterator

import httpx

from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)

TIMEOUT = httpx.Timeout(60.0, connect=10.0)
CHUNK = 1 << 16
# To read this number of bytes is faster than a new request.
NEAR = 1 << 18
TOTAL = re.compile(r"/(\d+)$")
NOT_DONE = "the command stopped before the next frame."


def unreadable(url: str, reason: str) -> ServiceFailedError:
    """Give the error for a video at a web address that cannot be read."""
    message = f"the video in {url} cannot be read: {reason}."
    return ServiceFailedError(
        message,
        code="video_not_read",
        not_done=NOT_DONE,
        next_step="check the URL, or download the file, and run the command on the "
        "file.",
    )


def _refused(url: str, response: httpx.Response) -> ToolkitError:
    if response.status_code != httpx.codes.TOO_MANY_REQUESTS:
        return unreadable(url, f"{response.status_code} {response.reason_phrase}")
    message = f"the server of {url} limits the requests (429)."
    return RateLimitedError(
        message,
        code="rate_limited",
        not_done=NOT_DONE,
        next_step="wait, then download the file, and run the command on the file.",
    )


class WebFile:
    """The bytes at a web address. A seek starts a new request at its place.

    PyAV can treat an exception of `read` as the end of the file. So a failure ends
    the file, and goes to the list `failures`, which the caller checks.
    """

    _chunks: Iterator[bytes]

    def __init__(
        self, session: httpx.Client, url: str, failures: list[ToolkitError]
    ) -> None:
        """Send the first request, which gives the size and the last address."""
        self._session = session
        self._failures = failures
        self._place = 0
        self._size: int | None = None
        self._in_parts = False
        self._response: httpx.Response | None = None
        self._chunks = iter(())
        self._rest = b""
        # PyAV reads the name, for example to find the other files of a playlist.
        self.name = url
        self._request()

    def seekable(self) -> bool:
        """Tell if the server gives a part of the file, and the size of the file."""
        return self._in_parts and self._size is not None

    def tell(self) -> int:
        """Give the place of the next byte."""
        return self._place

    def seek(self, offset: int, whence: int = 0) -> int:
        """Go to a place from the start, from the current place or from the end."""
        place = offset + (0, self._place, self._size or 0)[whence]
        step = place - self._place
        if 0 <= step <= NEAR:
            while step and (data := self.read(step)):
                step -= len(data)
        else:
            self.close()
        self._place = place
        return place

    def read(self, size: int) -> bytes:
        """Give at most this number of bytes, and none at the end of the file."""
        if self._response is None and self._place != self._size:
            self._request()
        if self._failures or self._place == self._size:
            return b""
        try:
            self._rest = self._rest or next(self._chunks, b"")
        except httpx.TransportError as error:
            self._fail(f"{type(error).__name__}: {error}")
        data, self._rest = self._rest[:size], self._rest[size:]
        self._place += len(data)
        return data

    def close(self) -> None:
        """Close the connection of the last request."""
        if self._response is not None:
            self._response.close()
        self._response, self._chunks, self._rest = None, iter(()), b""

    def _fail(self, reason: str) -> None:
        self._failures.append(unreadable(self.name, reason.removesuffix(".")))

    def _request(self) -> None:
        place = {"Range": f"bytes={self._place}-", "Accept-Encoding": "identity"}
        try:
            request = self._session.build_request(
                "GET", self.name, headers=place, timeout=TIMEOUT
            )
            response = self._session.send(request, stream=True)
        except ToolkitError as error:
            self._failures.append(error)
            return
        except (httpx.RequestError, httpx.InvalidURL) as error:
            self._fail(f"{type(error).__name__}: {error}")
            return
        self._response = response
        self._chunks = response.iter_raw(CHUNK)
        self._in_parts = response.status_code == httpx.codes.PARTIAL_CONTENT
        if not response.is_success:
            self._failures.append(_refused(self.name, response))
        elif self._place and not self._in_parts:
            self._fail("the server does not give a part of the file")
        elif self._size is None:
            total = TOTAL.search(response.headers.get("Content-Range", ""))
            length = total[1] if total else response.headers.get("Content-Length")
            self._size = int(length) if length else None
        self.name = str(response.url)
