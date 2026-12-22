"""The one HTTP client of the toolkit: User-Agent, time limits, retries and pacing."""

import email.utils
import math
import os
import random
import tempfile
import time
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Self

import httpx

from lost_media_toolkit.client import ports, state, terminal
from lost_media_toolkit.models.config import VERSION
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
)

USER_AGENT = f"lost-media-toolkit/{VERSION}"
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
REFUSALS = frozenset({401, 403})
# The headers of Cloudflare and of the firewall of Amazon.
CHALLENGES = ("cf-mitigated", "x-amzn-waf-action")
MAX_RETRIES = 4
PROBE_READ = 20.0
FIRST_WAIT = 2.0
MAX_WAIT = 60.0
MAX_RETRY_AFTER = 120.0
JITTER = 0.25
CHUNK = 1 << 16
RETRY_ERRORS = (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError)


@dataclass(frozen=True)
class HostPolicy:
    """The time limits of one host, and the minimum interval between its requests.

    `temporary` is the status and a part of the body of a temporary error, for a
    host that gives such an error with a status that is not a retry status.
    """

    connect: float = 10.0
    read: float = 30.0
    interval: float = 0.0
    temporary: tuple[int, bytes] | None = None

    def is_temporary(self, response: httpx.Response) -> bool:
        """Tell if the same request can get an answer later."""
        if response.status_code in RETRY_STATUSES:
            return True
        if self.temporary is None:
            return False
        status, text = self.temporary
        return response.status_code == status and text in response.read()


ARCHIVE_ORG = HostPolicy(connect=10, read=70, interval=2.5)
POLICIES: Mapping[str, HostPolicy] = {
    "web.archive.org": ARCHIVE_ORG,
    "archive.org": ARCHIVE_ORG,
    # The index gives a closed connection of its own storage as a 400.
    "index.commoncrawl.org": HostPolicy(
        connect=10, read=30, interval=1, temporary=(400, b"Connection reset by peer")
    ),
    "data.commoncrawl.org": HostPolicy(connect=10, read=60, interval=0.5),
}
DEFAULT_POLICY = HostPolicy()

type Params = Mapping[str, str | int | list[str]]
type Refused = Callable[[httpx.Response], None]


class _FileBody:
    """The bytes of a file as a request body. Each attempt reads all of them."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def __iter__(self) -> Iterator[bytes]:
        with self._path.open("rb") as file:
            while chunk := file.read(CHUNK):
                yield chunk


def _retry_each(_: httpx.Response) -> None:
    """Refuse nothing, so that each retry status gets its retries."""


def attempts(response: httpx.Response) -> int:
    """Give how many times the client sent the request of this response."""
    return response.extensions["attempts"]


def retry_after(
    response: httpx.Response, *, now: datetime | None = None
) -> float | None:
    """Give the wait of a Retry-After header in seconds, or None when there is none."""
    value = response.headers.get("Retry-After", "").strip()
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return max(0.0, (when - (now or datetime.now(UTC))).total_seconds())


def is_challenge(response: httpx.Response) -> bool:
    """Tell if the answer is a test that only a browser can pass."""
    return any(name in response.headers for name in CHALLENGES)


def check_ok(
    response: httpx.Response, *, allow: tuple[int, ...] = ()
) -> httpx.Response:
    """Give the response when its status is a success or in `allow`, or else stop."""
    challenge = is_challenge(response)
    if not challenge and (response.is_success or response.status_code in allow):
        return response
    message = (
        f"{response.url.host} gave {response.status_code} {response.reason_phrase}"
        f"{', with a challenge for a browser,' if challenge else ''} "
        f"for {response.url}."
    )
    refused = challenge or response.status_code in REFUSALS
    raise (ServiceRefusedError if refused else ServiceFailedError)(
        message,
        not_done="the command got no data from this request.",
        next_step="check the URL, or try again later.",
        code="http_status",
    )


def json_body(response: httpx.Response) -> object:
    """Give the JSON body of a successful response, or stop when it is not JSON.

    A service can give an error page in HTML, so the function checks the type first.
    """
    check_ok(response)
    content_type = response.headers.get("Content-Type", "")
    if "json" in content_type:
        try:
            return response.json()
        except ValueError as error:
            raise _not_json(response, content_type) from error
    raise _not_json(response, content_type)


def _not_json(response: httpx.Response, content_type: str) -> ServiceFailedError:
    message = f"{response.url.host} gave '{content_type or 'no type'}' and not JSON."
    return ServiceFailedError(
        message,
        not_done="the command got no data from this request.",
        next_step="try again later. The service can be under too much load.",
        code="not_json",
    )


class Client:
    """The HTTP client that each command uses for the services of the web."""

    def __init__(
        self,
        *,
        probe: bool = False,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[float, float], float] = random.uniform,
        pace: Callable[[str, float], None] = state.pace,
    ) -> None:
        """Make the client. The tests give a transport and a sleep that do no I/O.

        `probe` is for a check of a service: the client sends each request one
        time, and it waits a short time for the answer.
        """
        self._retries = 0 if probe else MAX_RETRIES
        self._longest = PROBE_READ if probe else math.inf
        self._client = httpx.Client(
            transport=transport,
            headers={"User-Agent": USER_AGENT},
            follow_redirects=True,
            # A proxy variable of the environment is for the network, and a proxy
            # cannot reach a process on this computer.
            mounts={f"all://{ports.LOCAL}": None},
        )
        self._sleep = sleep
        self._jitter = jitter
        self._pace = pace

    def __enter__(self) -> Self:
        """Give the client for a `with` block."""
        return self

    def __exit__(self, *_: object) -> None:
        """Close the connections at the end of a `with` block."""
        self._client.close()

    def get(
        self,
        url: str,
        *,
        params: Params | None = None,
        headers: Mapping[str, str] | None = None,
        policy: HostPolicy | None = None,
        follow_redirects: bool = True,
    ) -> httpx.Response:
        """Send a GET request with pacing and retries, and give the response.

        A status that is not a retry status, and not the temporary error of the
        host, comes back as it is.
        `check_ok` and `json_body` check it.
        """
        request = self._request(url, params=params, headers=headers, policy=policy)
        return self._send(request, policy, _read, follow_redirects=follow_redirects)

    def post(
        self,
        url: str,
        *,
        body: object,
        headers: Mapping[str, str] | None = None,
        policy: HostPolicy | None = None,
        refused: Refused = _retry_each,
    ) -> httpx.Response:
        """Send a POST request with the bytes of a file, or with JSON data.

        A `Path` in `body` names the file, and other data goes out as JSON.
        `refused` gets each response with a retry status, or with the temporary
        error of the host, before the wait. It raises an error when a retry cannot
        help, for example at a daily limit.
        """
        sent = dict(headers or {})
        file = body if isinstance(body, Path) else None
        if file is not None:
            sent["Content-Length"] = str(file.stat().st_size)
        request = self._client.build_request(
            "POST",
            url,
            json=body if file is None else None,
            content=None if file is None else _FileBody(file),
            headers=sent,
            timeout=self._timeout(policy or _policy(url)),
        )
        return self._send(
            request, policy, _read, refused=lambda response: refused(_read(response))
        )

    def download(
        self,
        url: str,
        path: Path,
        *,
        headers: Mapping[str, str] | None = None,
        policy: HostPolicy | None = None,
        allow: tuple[int, ...] = (),
    ) -> httpx.Response:
        """Write the body of a GET request to `path`, a part at a time.

        The status is a success or in `allow`.
        The file appears only when the full body arrived.
        """
        request = self._request(url, params=None, headers=headers, policy=policy)
        path.parent.mkdir(parents=True, exist_ok=True)

        def write(response: httpx.Response) -> httpx.Response:
            check_ok(response, allow=allow)
            handle, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
            temporary = Path(name)
            try:
                with os.fdopen(handle, "wb") as file:
                    for chunk in response.iter_bytes(CHUNK):
                        file.write(chunk)
                state.replace(temporary, path)
            except BaseException:
                temporary.unlink()
                raise
            return response

        return self._send(request, policy, write)

    def _request(
        self,
        url: str,
        *,
        params: Params | None,
        headers: Mapping[str, str] | None,
        policy: HostPolicy | None,
    ) -> httpx.Request:
        return self._client.build_request(
            "GET",
            url,
            params=params,
            headers=headers,
            timeout=self._timeout(policy or _policy(url)),
        )

    def _timeout(self, rules: HostPolicy) -> httpx.Timeout:
        return httpx.Timeout(min(rules.read, self._longest), connect=rules.connect)

    def _tried(self) -> str:
        return f"after {self._retries} retries" if self._retries else "to one request"

    def _send[T](
        self,
        request: httpx.Request,
        policy: HostPolicy | None,
        use: Callable[[httpx.Response], T],
        *,
        follow_redirects: bool = True,
        refused: Refused = _retry_each,
    ) -> T:
        host = request.url.host
        rules = policy or _policy(str(request.url))
        attempt = -1
        while True:
            attempt += 1
            if rules.interval:
                self._pace(host, rules.interval)
            try:
                response = self._client.send(
                    request, stream=True, follow_redirects=follow_redirects
                )
                try:
                    response.extensions["attempts"] = attempt + 1
                    if is_challenge(response) or not rules.is_temporary(response):
                        return use(response)
                    refused(response)
                finally:
                    response.close()
            except RETRY_ERRORS as error:
                if attempt == self._retries:
                    raise _no_answer(host, error) from error
                self._wait(attempt, host, f"{type(error).__name__}: {error}", None)
                continue
            except httpx.RequestError as error:
                raise _no_answer(host, error) from error
            reason = f"{response.status_code} {response.reason_phrase}"
            asked = retry_after(response)
            if asked is not None and asked > MAX_RETRY_AFTER:
                raise _limit(host, reason, f"and asked for a wait of {asked:.0f} s")
            if attempt == self._retries:
                if response.status_code == httpx.codes.TOO_MANY_REQUESTS:
                    raise _limit(host, reason, self._tried())
                message = f"{host} gave {reason} {self._tried()}."
                raise ServiceFailedError(
                    message,
                    not_done="the command got no data from this request.",
                    next_step="try again later.",
                    code="http_status",
                )
            self._wait(attempt, host, reason, asked)

    def _wait(self, attempt: int, host: str, reason: str, asked: float | None) -> None:
        if asked is None:
            base = min(MAX_WAIT, FIRST_WAIT * 2**attempt)
            asked = min(MAX_WAIT, base + self._jitter(0, base * JITTER))
        retry = f"retry {attempt + 1} of {MAX_RETRIES}"
        terminal.progress(f"{retry} for {host} in {asked:.1f} s: {reason}")
        self._sleep(asked)


def _policy(url: str) -> HostPolicy:
    return POLICIES.get(httpx.URL(url).host, DEFAULT_POLICY)


def _read(response: httpx.Response) -> httpx.Response:
    response.read()
    return response


def _no_answer(host: str, error: httpx.RequestError) -> ServiceFailedError:
    silent = isinstance(error, httpx.TransportError)
    problem = "did not answer" if silent else "gave an answer that is not readable"
    message = f"{host} {problem}: {type(error).__name__}: {error}."
    return ServiceFailedError(
        message,
        not_done="the command got no data from this request.",
        next_step="check the network access to this host and the proxy variables, "
        "or try again later.",
        code="no_answer" if silent else "bad_answer",
    )


def _limit(host: str, reason: str, detail: str) -> RateLimitedError:
    message = f"{host} gave {reason} {detail}."
    return RateLimitedError(
        message,
        not_done="the command stopped at this request.",
        next_step="wait, then run the same command again.",
        code="rate_limited",
    )
