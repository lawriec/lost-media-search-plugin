"""The HTTP client: User-Agent, time limits, retries, Retry-After and pacing."""

import json
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import override

import httpx
import pytest
from lost_media_toolkit.client import http, policies
from lost_media_toolkit.client.policies import DEFAULT_POLICY
from lost_media_toolkit.models.config import VERSION
from lost_media_toolkit.models.errors import RateLimitedError, ServiceFailedError

Handler = Callable[[httpx.Request], httpx.Response]


class Recorder:
    """A fake clock that records each wait and each pace call."""

    def __init__(self) -> None:
        """Start with no waits."""
        self.waits: list[float] = []
        self.paced: list[tuple[str, float]] = []

    def sleep(self, seconds: float) -> None:
        """Keep the wait, and do not sleep."""
        self.waits.append(seconds)

    def pace(self, host: str, interval: float) -> None:
        """Keep the host and its interval."""
        self.paced.append((host, interval))


def client(handler: Handler, recorder: Recorder) -> http.Client:
    """Make a client with a fake transport, no jitter and no real waits."""
    return http.Client(
        transport=httpx.MockTransport(handler),
        sleep=recorder.sleep,
        jitter=lambda low, _high: low,
        pace=recorder.pace,
    )


def answers(*responses: httpx.Response | Exception) -> Handler:
    """Give each response in turn, or raise each exception in turn."""
    queue = list(responses)

    def handle(request: httpx.Request) -> httpx.Response:
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        item.request = request
        return item

    return handle


def test_each_request_names_the_toolkit_and_its_version() -> None:
    """The User-Agent holds no name or address of a person."""
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="ok")

    with client(handle, Recorder()) as session:
        response = session.get("https://example.org/a", params={"q": "x"})

    assert response.text == "ok"
    assert seen[0].headers["User-Agent"] == f"lost-media-toolkit/{VERSION}"
    assert seen[0].url.params["q"] == "x"


def test_the_time_limits_come_from_the_host() -> None:
    """The archive hosts have their own time limits."""
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200)

    with client(handle, Recorder()) as session:
        session.get("https://web.archive.org/cdx/search/cdx")
        session.get("https://example.org/")

    assert seen[0].extensions["timeout"] == {
        "connect": 10.0,
        "read": 70.0,
        "write": 70.0,
        "pool": 70.0,
    }
    assert seen[1].extensions["timeout"]["read"] == DEFAULT_POLICY.read


def test_a_host_with_an_interval_is_paced_before_each_request() -> None:
    """The client asks for pacing before each request to a host with an interval."""
    recorder = Recorder()
    handler = answers(httpx.Response(200), httpx.Response(200))

    with client(handler, recorder) as session:
        session.get("https://index.commoncrawl.org/collinfo.json")
        session.get("https://example.org/")

    assert recorder.paced == [("index.commoncrawl.org", 1.0)]


def test_a_policy_of_the_caller_replaces_the_policy_of_the_host() -> None:
    """A command can give its own limits, for example for an upload."""
    recorder = Recorder()
    policy = http.HostPolicy(connect=5, read=120, interval=2)

    with client(answers(httpx.Response(200)), recorder) as session:
        session.get("http://127.0.0.1:8888/search", policy=policy)

    assert recorder.paced == [("127.0.0.1", 2)]


@pytest.mark.parametrize("status", sorted(http.RETRY_STATUSES))
def test_a_retry_status_is_sent_again_with_a_wait_that_doubles(
    status: int, capsys: pytest.CaptureFixture[str]
) -> None:
    """The wait starts at 2 s and doubles, and each retry is one line on stderr."""
    recorder = Recorder()
    handler = answers(
        httpx.Response(status), httpx.Response(status), httpx.Response(200)
    )

    with client(handler, recorder) as session:
        response = session.get("https://example.org/")

    assert response.status_code == httpx.codes.OK
    assert recorder.waits == [2.0, 4.0]
    lines = capsys.readouterr().err.splitlines()
    assert lines[0].startswith(f"retry 1 of 4 for example.org in 2.0 s: {status}")


def test_the_wait_has_jitter_and_stops_at_60_seconds() -> None:
    """Jitter adds up to a quarter of the wait, and no wait is longer than 60 s."""
    recorder = Recorder()
    session = http.Client(
        transport=httpx.MockTransport(answers(*[httpx.Response(503)] * 5)),
        sleep=recorder.sleep,
        jitter=lambda _low, high: high,
        pace=recorder.pace,
    )

    with session, pytest.raises(ServiceFailedError):
        session.get("https://example.org/")

    assert recorder.waits == [2.5, 5.0, 10.0, 20.0]


def test_a_service_that_fails_after_the_retries_stops_with_exit_code_4() -> None:
    """After 4 retries the command stops."""
    recorder = Recorder()

    with (
        client(answers(*[httpx.Response(502)] * 5), recorder) as session,
        pytest.raises(ServiceFailedError) as caught,
    ):
        session.get("https://example.org/")

    assert len(recorder.waits) == DEFAULT_POLICY.tries - 1
    assert caught.value.message == "example.org gave 502 Bad Gateway after 4 retries."


def test_a_rate_limit_after_the_retries_stops_with_exit_code_5() -> None:
    """429 after each retry is a rate limit."""
    with (
        client(answers(*[httpx.Response(429)] * 5), Recorder()) as session,
        pytest.raises(RateLimitedError) as caught,
    ):
        session.get("https://example.org/")

    assert "after 4 retries" in caught.value.message


def test_a_connection_error_is_sent_again() -> None:
    """A connection error or a time-out is a reason for a retry."""
    recorder = Recorder()
    handler = answers(httpx.ConnectError("refused"), httpx.Response(200))

    with client(handler, recorder) as session:
        assert session.get("https://example.org/").status_code == httpx.codes.OK

    assert recorder.waits == [2.0]


def test_a_host_that_never_answers_stops_with_exit_code_4() -> None:
    """The message names the host that the command cannot reach."""
    errors = [httpx.ReadTimeout("slow")] * 5

    with (
        client(answers(*errors), Recorder()) as session,
        pytest.raises(ServiceFailedError) as caught,
    ):
        session.get("https://example.org/")

    assert caught.value.code == "no_answer"
    assert caught.value.message.startswith("example.org did not answer: ReadTimeout")


def test_retry_after_in_seconds_replaces_the_wait() -> None:
    """The client obeys Retry-After."""
    recorder = Recorder()
    handler = answers(
        httpx.Response(429, headers={"Retry-After": "7"}), httpx.Response(200)
    )

    with client(handler, recorder) as session:
        session.get("https://example.org/")

    assert recorder.waits == [7.0]


def test_a_retry_after_over_120_seconds_stops_at_once_with_exit_code_5() -> None:
    """A long wait is a limit for the day, so the command stops."""
    recorder = Recorder()
    handler = answers(httpx.Response(429, headers={"Retry-After": "3600"}))

    with (
        client(handler, recorder) as session,
        pytest.raises(RateLimitedError) as caught,
    ):
        session.get("https://example.org/")

    assert recorder.waits == []
    assert "3600 s" in caught.value.message


def test_retry_after_can_be_a_date() -> None:
    """Retry-After can give an HTTP date."""
    response = httpx.Response(
        503, headers={"Retry-After": "Wed, 21 Dec 2026 10:00:30 GMT"}
    )
    now = datetime(2026, 12, 21, 10, 0, 0, tzinfo=UTC)

    assert policies.retry_after(response, now=now) == pytest.approx(30.0)


@pytest.mark.parametrize("value", ["", "soon", "Wed, 99 Foo 2026"])
def test_a_retry_after_that_does_not_parse_is_none(value: str) -> None:
    """A bad header gives the normal wait."""
    response = httpx.Response(503, headers={"Retry-After": value})

    assert policies.retry_after(response) is None


def test_a_retry_after_in_the_past_is_no_wait() -> None:
    """A date in the past gives a wait of 0."""
    response = httpx.Response(
        503, headers={"Retry-After": "Mon, 01 Jan 2001 00:00:00 GMT"}
    )

    assert policies.retry_after(response) == 0.0


def test_another_error_status_comes_back_with_no_retry() -> None:
    """404 can mean "no captures", so the command decides."""
    recorder = Recorder()

    with client(answers(httpx.Response(404)), recorder) as session:
        response = session.get("https://example.org/")

    assert response.status_code == httpx.codes.NOT_FOUND
    assert recorder.waits == []


def test_check_ok_gives_a_success_and_an_allowed_status() -> None:
    """A status in `allow` is not an error."""
    request = httpx.Request("GET", "https://example.org/")
    found = httpx.Response(200, request=request)
    missing = httpx.Response(404, request=request)

    assert http.check_ok(found) is found
    assert http.check_ok(missing, allow=(404,)) is missing


def test_check_ok_stops_at_another_status() -> None:
    """The message gives the host, the status and the URL."""
    response = httpx.Response(
        403, request=httpx.Request("GET", "https://example.org/x")
    )

    with pytest.raises(ServiceFailedError) as caught:
        http.check_ok(response)

    assert (
        caught.value.message
        == "example.org gave 403 Forbidden for https://example.org/x."
    )


def test_json_body_gives_the_data() -> None:
    """A JSON response gives its data."""
    response = httpx.Response(
        200, json={"a": 1}, request=httpx.Request("GET", "https://example.org/")
    )

    assert http.json_body(response) == {"a": 1}


@pytest.mark.parametrize(
    ("headers", "body"),
    [
        ({"Content-Type": "text/html"}, b"<html>busy</html>"),
        ({"Content-Type": "application/json"}, b"{broken"),
        ({}, b"{}"),
    ],
)
def test_json_body_stops_when_the_body_is_not_json(
    headers: dict[str, str], body: bytes
) -> None:
    """An error page in HTML is not parsed as data."""
    response = httpx.Response(
        200,
        headers=headers,
        content=body,
        request=httpx.Request("GET", "https://example.org/"),
    )

    with pytest.raises(ServiceFailedError) as caught:
        http.json_body(response)

    assert caught.value.code == "not_json"


def test_download_writes_the_body_to_a_file(tmp_path: Path) -> None:
    """A large body goes to a file a part at a time."""
    body = b"x" * (http.CHUNK * 2 + 5)
    path = tmp_path / "files" / "capture.bin"

    with client(answers(httpx.Response(200, content=body)), Recorder()) as session:
        session.download("https://data.commoncrawl.org/a.warc.gz", path)

    assert path.read_bytes() == body


def test_download_stops_at_an_error_status_and_writes_nothing(tmp_path: Path) -> None:
    """A failed download leaves no file."""
    path = tmp_path / "capture.bin"

    with (
        client(answers(httpx.Response(404)), Recorder()) as session,
        pytest.raises(ServiceFailedError),
    ):
        session.download("https://example.org/a", path)

    assert not path.exists()


def test_download_writes_the_body_of_a_status_that_the_caller_allows(
    tmp_path: Path,
) -> None:
    """An archived copy of a page that gave 404 is a body to keep."""
    path = tmp_path / "capture.html"

    with client(answers(httpx.Response(404, content=b"gone")), Recorder()) as session:
        response = session.download("https://example.org/a", path, allow=(404,))

    assert response.status_code == httpx.codes.NOT_FOUND
    assert path.read_bytes() == b"gone"


class BrokenBody(httpx.SyncByteStream):
    """A body that sends one part, then times out."""

    @override
    def __iter__(self) -> Iterator[bytes]:
        """Give one part, then raise a time-out."""
        yield b"part"
        message = "the body stopped"
        raise httpx.ReadTimeout(message)


def test_a_time_out_while_the_body_arrives_is_sent_again() -> None:
    """A slow body is a time-out, so the client tries again."""
    recorder = Recorder()
    handler = answers(
        httpx.Response(200, stream=BrokenBody()), httpx.Response(200, text="ok")
    )

    with client(handler, recorder) as session:
        response = session.get("https://web.archive.org/cdx/search/cdx")

    assert response.text == "ok"
    assert recorder.waits == [2.0]


def test_a_body_that_never_arrives_stops_with_exit_code_4() -> None:
    """After the retries, a body that times out is a service failure."""
    bodies = [httpx.Response(200, stream=BrokenBody()) for _ in range(5)]

    with (
        client(answers(*bodies), Recorder()) as session,
        pytest.raises(ServiceFailedError) as caught,
    ):
        session.get("https://example.org/")

    assert caught.value.code == "no_answer"


def test_a_proxy_error_stops_at_once_with_exit_code_4() -> None:
    """A set-up error such as a bad proxy gets no retry."""
    recorder = Recorder()

    with (
        client(answers(httpx.ProxyError("refused")), recorder) as session,
        pytest.raises(ServiceFailedError) as caught,
    ):
        session.get("https://example.org/")

    assert recorder.waits == []
    assert caught.value.message.startswith("example.org did not answer: ProxyError")


def test_a_download_that_stops_is_sent_again_and_leaves_no_part(tmp_path: Path) -> None:
    """The file appears only when the full body arrived."""
    path = tmp_path / "capture.bin"
    handler = answers(
        httpx.Response(200, stream=BrokenBody()), httpx.Response(200, content=b"full")
    )

    with client(handler, Recorder()) as session:
        session.download("https://example.org/a", path)

    assert path.read_bytes() == b"full"
    assert [p.name for p in tmp_path.iterdir()] == ["capture.bin"]


def test_a_download_that_never_ends_leaves_no_file(tmp_path: Path) -> None:
    """After the retries, there is no partial file."""
    path = tmp_path / "capture.bin"
    bodies = [httpx.Response(200, stream=BrokenBody()) for _ in range(5)]

    with (
        client(answers(*bodies), Recorder()) as session,
        pytest.raises(ServiceFailedError),
    ):
        session.download("https://example.org/a", path)

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "value", ["Wed, 21 Dec 2026 10:00:30 -0000", "Wed, 21 Dec 2026 10:00:30 GMT"]
)
def test_a_retry_after_date_with_no_zone_is_utc(value: str) -> None:
    """A date with the zone -0000 does not stop the command."""
    response = httpx.Response(503, headers={"Retry-After": value})
    now = datetime(2026, 12, 21, 10, 0, 0, tzinfo=UTC)

    assert policies.retry_after(response, now=now) == pytest.approx(30.0)


def test_a_retry_after_with_a_digit_that_is_not_ascii_is_none() -> None:
    """Only the digits 0 to 9 make a number of seconds."""
    response = httpx.Response(503, headers=[(b"Retry-After", "²".encode("latin-1"))])

    assert policies.retry_after(response) is None


def test_post_sends_json_and_gives_the_response() -> None:
    """A service that takes a question gets it as a JSON body."""
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"answer": "yes"})

    response = client(handle, Recorder()).post(
        "https://example.com/ask", body={"q": "é"}, headers={"x-key": "k"}
    )

    assert response.json() == {"answer": "yes"}
    assert seen[0].method == "POST"
    assert seen[0].headers["x-key"] == "k"
    assert json.loads(seen[0].content) == {"q": "é"}


def test_post_sends_a_file_and_its_length_again_after_a_failure(tmp_path: Path) -> None:
    """A retry of an upload sends each byte of the file, and not only the rest."""
    path = tmp_path / "clip.wav"
    path.write_bytes(b"0123456789" * 20_000)
    bodies = []

    def handle(request: httpx.Request) -> httpx.Response:
        bodies.append((request.read(), request.headers["content-length"]))
        return httpx.Response(503 if len(bodies) == 1 else 200)

    client(handle, Recorder()).post("https://example.com/up", body=path)

    assert bodies == [(path.read_bytes(), "200000")] * 2


def test_a_refusal_that_the_caller_knows_stops_with_no_retry() -> None:
    """A caller reads the body of a retry status and can stop at once."""
    recorder = Recorder()

    def refused(response: httpx.Response) -> None:
        raise RateLimitedError(
            response.text, not_done="x.", next_step="y.", code="rate_limited"
        )

    with pytest.raises(RateLimitedError, match="daily quota"):
        client(answers(httpx.Response(429, text="daily quota")), recorder).post(
            "https://example.com/ask", body={}, refused=refused
        )

    assert recorder.waits == []


def test_a_response_tells_how_many_attempts_it_took() -> None:
    """A paid request that went out more than one time can cost more."""
    sent = client(answers(httpx.Response(503), httpx.Response(200)), Recorder())

    response = sent.post("https://example.com/ask", body={})

    assert http.attempts(response) == 1 + 1


DATA_FILE = "https://data.commoncrawl.org/cc-index/cluster.idx"


def test_a_host_with_its_own_rules_gets_fewer_and_later_tries() -> None:
    """Common Crawl asks for 10 s or more after a 503."""
    recorder = Recorder()

    with (
        client(answers(*[httpx.Response(503)] * 3), recorder) as session,
        pytest.raises(RateLimitedError) as caught,
    ):
        session.get(DATA_FILE)

    assert recorder.waits == [10.0, 20.0]
    assert "after 2 retries" in caught.value.message


def test_a_host_with_a_least_wait_gets_no_request_before_it() -> None:
    """A Retry-After can be shorter than the rule of the host."""
    recorder = Recorder()
    early = httpx.Response(503, headers={"Retry-After": "1"})

    with client(answers(early, httpx.Response(206)), recorder) as session:
        session.get(DATA_FILE)

    assert recorder.waits == [10.0]


def test_a_403_of_the_data_host_is_a_rate_limit_with_no_retry() -> None:
    """The network of the host blocks a client that asks too much."""
    recorder = Recorder()

    with (
        client(answers(httpx.Response(403)), recorder) as session,
        pytest.raises(RateLimitedError) as caught,
    ):
        session.get(DATA_FILE)

    assert recorder.waits == []
    assert "gave 403 Forbidden for too many requests" in caught.value.message


def test_a_part_of_a_file_comes_with_a_range_request() -> None:
    """The two ends of the range are in the part."""
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(206, content=b"part")

    with client(handle, Recorder()) as session:
        response = session.get_part(DATA_FILE, 10, 13)

    assert response.content == b"part"
    assert seen[0].headers["Range"] == "bytes=10-13"


def test_a_full_file_in_place_of_a_part_is_not_read() -> None:
    """A proxy can take the range out, and the file can have gigabytes."""

    def endless() -> Iterator[bytes]:
        raise AssertionError
        yield b""

    with (
        client(answers(httpx.Response(200, content=endless())), Recorder()) as session,
        pytest.raises(ServiceFailedError) as caught,
    ):
        session.get_part(DATA_FILE, 0, 9)

    assert caught.value.code == "no_range"
