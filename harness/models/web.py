"""The HTTP client of the harness: its name, its pace and its time limits."""

import socket
import threading
import time
from dataclasses import dataclass
from types import TracebackType
from typing import Self

import httpx

USER_AGENT = "lost-media-toolkit"
TIME_LIMITS = httpx.Timeout(30, connect=10)
NO_HOST = frozenset({socket.EAI_NONAME, socket.EAI_NODATA})
CHALLENGE_HEADERS = (
    ("cf-mitigated", {"challenge"}),
    ("x-amzn-waf-action", {"challenge", "captcha"}),
)

# A real page with content can have the same tool in a form far down.
CHALLENGE_PAGE = 1 << 14
CHALLENGE_MARKS = (
    b"<altcha-widget",
    b'namedItem("solution")',
    b"complete the security check to access",
)


class NoAnswerError(Exception):
    """A site gave no answer. The text gives the reason."""


class NoHostError(NoAnswerError):
    """DNS has no address for the host name."""


@dataclass(frozen=True)
class Answer:
    """The answer of a site.

    `url` is the address that answered, which is a different one after a redirect.
    `challenge` is true for a page that asks for a browser or a person.
    """

    status: int
    url: str
    challenge: bool


@dataclass
class Turn:
    """The turn of one host: its lock, and the time from which it is free."""

    lock: threading.Lock
    free_at: float = 0.0


class PacedTransport(httpx.HTTPTransport):
    """Send the requests to one host one after the other, with a wait between them.

    The client sends each redirect as a new request, so a redirect also waits.
    """

    def __init__(self, wait: float) -> None:
        """Keep the wait in seconds."""
        super().__init__()
        self._wait = wait
        self._turns: dict[str, Turn] = {}

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        """Wait for the turn of the host, then send the request."""
        turn = self._turns.setdefault(request.url.host, Turn(threading.Lock()))
        with turn.lock:
            rest = turn.free_at - time.monotonic()
            if rest > 0:
                time.sleep(rest)
            try:
                return super().handle_request(request)
            finally:
                turn.free_at = time.monotonic() + self._wait


def is_challenge(response: httpx.Response) -> bool:
    """Tell if a site asks for a browser or a person, in its headers or its page."""
    if any(response.headers.get(name) in values for name, values in CHALLENGE_HEADERS):
        return True
    if response.is_client_error:
        return False
    start = next(response.iter_bytes(CHALLENGE_PAGE), b"")
    return any(mark in start for mark in CHALLENGE_MARKS)


def has_no_host(error: BaseException | None) -> bool:
    """Tell if DNS has no address for the host, from the causes of `error`."""
    while error is not None:
        if isinstance(error, socket.gaierror):
            return error.errno in NO_HOST
        error = error.__cause__ or error.__context__
    return False


class Web:
    """Send requests to web sites, each one with the name of the product."""

    def __init__(self, wait: float) -> None:
        """Open the client, with the wait in seconds between two requests to a host."""
        self._client = httpx.Client(
            headers={"User-Agent": USER_AGENT},
            transport=PacedTransport(wait),
            timeout=TIME_LIMITS,
            follow_redirects=True,
        )

    def __enter__(self) -> Self:
        """Give the client."""
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        """Close each connection."""
        self._client.close()

    def get(self, url: str) -> Answer:
        """Send one request to `url`, and read only the start of the body."""
        try:
            with self._client.stream("GET", url) as response:
                return Answer(
                    response.status_code, str(response.url), is_challenge(response)
                )
        except (httpx.HTTPError, httpx.InvalidURL, UnicodeError) as error:
            if has_no_host(error):
                raise NoHostError from error
            raise NoAnswerError(str(error) or type(error).__name__) from error
