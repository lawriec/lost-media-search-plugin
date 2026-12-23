"""The one HTTP client of the toolkit: User-Agent, time limits, retries and pacing."""

import email.utils
import math
import os
import random
import tempfile
import time
from collections.abc import Callable, Iterator, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Self

import httpx

from lost_media_toolkit.client import network, state, terminal
from lost_media_toolkit.client.policies import RETRY_STATUSES, HostPolicy, policy_of
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
)

REFUSALS = frozenset({401, 403})
# The headers of Cloudflare and of the firewall of Amazon.
CHALLENGES = ("cf-mitigated", "x-amzn-waf-action")
PROBE_READ = 20.0
MAX_WAIT = 60.0
MAX_RETRY_AFTER = 120.0
JITTER = 0.25
CHUNK = 1 << 16
RETRY_ERRORS = (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError)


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
        self._probe = probe
        self._longest = PROBE_READ if probe else math.inf
        self._client = network.session(transport)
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

        A status that is not a retry status, and not a rate limit of the host,
        comes back as it is.
        `check_ok` and `json_body` check it.
        """
        request = self._request(url, params=params, headers=headers, policy=policy)
        return self._send(request, policy, _read, follow_redirects=follow_redirects)

    def get_part(self, url: str, first: int, last: int) -> httpx.Response:
        """Get the bytes from `first` to `last` of a file, with a Range request.

        A server that ignores the range stops the command before the full file
        arrives. The caller checks each other status.
        """
        headers = {"Range": f"bytes={first}-{last}"}
        request = self._request(url, params=None, headers=headers, policy=None)
        return self._send(request, None, _read_part)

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
        `refused` gets each response with a retry status before the wait. It raises
        an error when a retry cannot help, for example at a daily limit.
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
            timeout=self._timeout(policy or policy_of(url)),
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
            timeout=self._timeout(policy or policy_of(url)),
        )

    def _timeout(self, rules: HostPolicy) -> httpx.Timeout:
        return httpx.Timeout(min(rules.read, self._longest), connect=rules.connect)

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
        rules = policy or policy_of(str(request.url))
        retries = 0 if self._probe else rules.tries - 1
        tried = f"after {retries} retries" if retries else "to one request"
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
                    status = response.status_code
                    _check_limit(rules, response)
                    reason = _problem(rules, response)
                    is_last = attempt == retries and status not in RETRY_STATUSES
                    if reason is None or is_last:
                        return use(response)
                    refused(response)
                finally:
                    response.close()
            except RETRY_ERRORS as error:
                if attempt == retries:
                    raise _no_answer(host, error) from error
                cause = f"{type(error).__name__}: {error}"
                self._wait(attempt, host, rules, cause, None)
                continue
            except httpx.RequestError as error:
                raise _no_answer(host, error) from error
            asked = retry_after(response)
            if asked is not None and asked > MAX_RETRY_AFTER:
                raise _limit(host, reason, f"and asked for a wait of {asked:.0f} s")
            if attempt == retries:
                if status in rules.limits:
                    raise _limit(host, reason, tried)
                message = f"{host} gave {reason} {tried}."
                raise ServiceFailedError(
                    message,
                    not_done="the command got no data from this request.",
                    next_step="try again later.",
                    code="http_status",
                )
            self._wait(attempt, host, rules, reason, asked)

    def _wait(
        self,
        attempt: int,
        host: str,
        rules: HostPolicy,
        reason: str,
        asked: float | None,
    ) -> None:
        if asked is None:
            base = min(MAX_WAIT, rules.first_wait * 2**attempt)
            asked = min(MAX_WAIT, base + self._jitter(0, base * JITTER))
        asked = max(asked, rules.least_wait)
        retry = f"retry {attempt + 1} of {rules.tries - 1}"
        terminal.progress(f"{retry} for {host} in {asked:.1f} s: {reason}")
        self._sleep(asked)


def _read(response: httpx.Response) -> httpx.Response:
    response.read()
    return response


def _read_part(response: httpx.Response) -> httpx.Response:
    """Read the answer of a Range request, and never a full file."""
    if response.status_code == httpx.codes.OK:
        message = f"{response.url.host} gave a full file and not a part of it."
        raise ServiceFailedError(
            message,
            not_done="the command did not read the file, which can be very large.",
            next_step="look for a proxy that changes the requests, or try again later.",
            code="no_range",
        )
    return _read(response)


def _check_limit(rules: HostPolicy, response: httpx.Response) -> None:
    """Stop at a rate limit that a retry does not repair."""
    if response.status_code in rules.limits - RETRY_STATUSES:
        host = response.request.url.host
        raise _limit(host, _reason(response), "for too many requests")


def _problem(rules: HostPolicy, response: httpx.Response) -> str | None:
    """Give the reason to send a request again, or None when the answer is final."""
    if is_challenge(response) or response.status_code not in RETRY_STATUSES:
        return rules.temporary(response)
    return _reason(response)


def _reason(response: httpx.Response) -> str:
    return f"{response.status_code} {response.reason_phrase}"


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
