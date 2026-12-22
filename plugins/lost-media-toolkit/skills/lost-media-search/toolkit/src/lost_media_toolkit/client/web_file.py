"""A file at a web address, which PyAV reads as a local file.

ffmpeg has its own HTTP client, but it uses one proxy also after a redirect, and it
reads only some variables of the environment.
"""

import re
from collections.abc import Iterator
from dataclasses import dataclass

import httpx

from lost_media_toolkit.client import terminal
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
# A signed address can be valid for a short time only.
EXPIRED = (httpx.codes.UNAUTHORIZED, httpx.codes.FORBIDDEN, httpx.codes.GONE)
NOT_DONE = "the command stopped before the next frame."


def unreadable(url: str, reason: str) -> ServiceFailedError:
    """Give the error for a video at a web address that cannot be read."""
    message = f"the video in {url} cannot be read: {reason}."
    return ServiceFailedError(
        message,
        code="video_not_read",
        not_done=NOT_DONE,
        next_step="check the URL and the proxy variables, or download the file, and "
        "run the command on the file.",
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


@dataclass(frozen=True)
class Part:
    """A part of a playlist, which can start and end at places in its file."""

    start: int = 0
    end: int | None = None


class WebFile:
    """The bytes at a web address. A seek starts a new request at its place.

    PyAV can treat an exception of `read` as the end of the file. So a failure ends
    the file, and goes to the list `failures`, which the caller checks.
    """

    _chunks: Iterator[bytes]

    def __init__(
        self,
        session: httpx.Client,
        url: str,
        failures: list[ToolkitError],
        part: Part | None = None,
    ) -> None:
        """Send the first request, which gives the size and the last address."""
        self._session = session
        self._url = url
        self._failures = failures
        self._part = part
        self._place = part.start if part is not None else 0
        self._size = part.end if part is not None else None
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
        if self._failures or self._at_end():
            return b""
        if self._response is None:
            self._request()
        if not self._rest:
            self._rest = self._next()
        if not self._rest and self._size is not None and not self._failures:
            # The server gave only a part of the bytes that the request asked for.
            self._request()
            self._rest = self._next()
            if not self._rest and not self._failures:
                self._fail("the answer ends before the end of the file")
        left = size if self._size is None else min(size, self._size - self._place)
        data, self._rest = self._rest[:left], self._rest[left:]
        self._place += len(data)
        return data

    def close(self) -> None:
        """Close the connection of the last request."""
        if self._response is not None:
            self._response.close()
        self._response, self._chunks, self._rest = None, iter(()), b""

    def _at_end(self) -> bool:
        # The index of a damaged film can name a place after its end.
        return self._size is not None and self._place >= self._size

    def _next(self) -> bytes:
        try:
            return next(self._chunks, b"")
        except httpx.RequestError as error:
            self._fail(f"{type(error).__name__}: {error}")
            return b""

    def _fail(self, reason: str) -> None:
        self._failures.append(unreadable(self._url, reason.removesuffix(".")))

    def _send(self, address: str) -> httpx.Response:
        last = (
            "" if self._part is None or self._part.end is None else self._part.end - 1
        )
        place = {
            "Range": f"bytes={self._place}-{last}",
            "Accept-Encoding": "identity",
        }
        request = self._session.build_request(
            "GET", address, headers=place, timeout=TIMEOUT
        )
        return self._session.send(request, stream=True)

    def _request(self) -> None:
        self.close()
        try:
            response = self._send(self.name)
            if response.status_code in EXPIRED and self.name != self._url:
                response.close()
                response = self._send(self._url)
        except ToolkitError as error:
            self._failures.append(error)
        except (httpx.RequestError, httpx.InvalidURL) as error:
            self._fail(f"{type(error).__name__}: {error}")
        else:
            self._use(response)

    def _use(self, response: httpx.Response) -> None:
        self._response = response
        self.name = str(response.url)
        part = response.status_code == httpx.codes.PARTIAL_CONTENT
        limited = response.status_code == httpx.codes.TOO_MANY_REQUESTS
        if self._part is not None and response.is_error and not limited:
            # ffmpeg goes on to the next part, and a playlist can have a dead quality.
            terminal.warn(
                f"{self._url} gave {response.status_code}: this part is empty."
            )
            self._size = self._place
        elif not response.is_success:
            self._failures.append(_refused(self._url, response))
        elif self._place and not part:
            self._fail("the server does not give a part of the file")
        elif "Content-Encoding" in response.headers:
            # The size and the places are the ones of the compressed bytes.
            self._chunks = response.iter_bytes(CHUNK)
        else:
            self._chunks = response.iter_raw(CHUNK)
            self._in_parts = part or response.headers.get("Accept-Ranges") == "bytes"
            if self._size is None:
                total = TOTAL.search(response.headers.get("Content-Range", ""))
                size = total[1] if total else response.headers.get("Content-Length")
                self._size = int(size) if size else None
