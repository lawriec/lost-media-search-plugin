"""The HTTP client of a service check: one attempt, and a refusal that has a name."""

import httpx
import pytest
from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
)


class OneAnswer:
    """A transport that gives one answer, and counts the requests and the waits."""

    def __init__(self, answer: httpx.Response | Exception) -> None:
        """Keep the answer."""
        self.answer = answer
        self.requests: list[httpx.Request] = []
        self.waits: list[float] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Give the answer, or raise it."""
        self.requests.append(request)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def probe(self) -> http.Client:
        """Make the client of a service check."""
        return http.Client(
            probe=True,
            transport=httpx.MockTransport(self.handle),
            sleep=self.waits.append,
            pace=lambda _host, _interval: None,
        )


@pytest.mark.parametrize(
    ("answer", "error", "message"),
    [
        (
            httpx.Response(504),
            ServiceFailedError,
            "example.org gave 504 Gateway Timeout to one request.",
        ),
        (
            httpx.Response(429),
            RateLimitedError,
            "example.org gave 429 Too Many Requests to one request.",
        ),
        (
            httpx.ConnectError("refused"),
            ServiceFailedError,
            "example.org did not answer: ConnectError: refused.",
        ),
    ],
)
def test_a_probe_sends_one_request_and_does_not_wait(
    answer: httpx.Response | Exception, error: type[Exception], message: str
) -> None:
    """A check shows the state of this moment, and it must end soon."""
    web = OneAnswer(answer)

    with web.probe() as client, pytest.raises(error) as caught:
        client.get("https://example.org/")

    assert str(caught.value) == message
    assert len(web.requests) == 1
    assert web.waits == []


def test_a_probe_waits_a_short_time_for_a_slow_host() -> None:
    """A query of the Wayback Machine can take a minute, and a check cannot."""
    web = OneAnswer(httpx.Response(200))

    with web.probe() as client:
        client.get("https://web.archive.org/cdx/search/cdx")
        client.get("https://example.org/", policy=http.HostPolicy(read=3))

    limits = [request.extensions["timeout"]["read"] for request in web.requests]
    assert limits == [http.PROBE_READ, 3]


@pytest.mark.parametrize(
    ("answer", "sign"),
    [
        (httpx.Response(401), "gave 401 Unauthorized for"),
        (httpx.Response(403), "gave 403 Forbidden for"),
        (
            httpx.Response(403, headers={"cf-mitigated": "challenge"}),
            "gave 403 Forbidden, with a challenge for a browser, for",
        ),
    ],
)
def test_a_refusal_is_not_a_failure_of_the_service(
    answer: httpx.Response, sign: str
) -> None:
    """The service works for other clients, so a later attempt does not help."""
    answer.request = httpx.Request("GET", "https://example.org/")

    with pytest.raises(ServiceRefusedError) as caught:
        http.check_ok(answer)

    assert sign in caught.value.message
    assert (caught.value.code, caught.value.exit_code) == ("http_status", 4)


@pytest.mark.parametrize(
    ("status", "headers"),
    [
        (503, {"cf-mitigated": "challenge"}),
        (202, {"x-amzn-waf-action": "challenge"}),
        (405, {"x-amzn-waf-action": "captcha"}),
    ],
)
def test_a_challenge_is_a_refusal_with_each_status_and_gets_no_retry(
    status: int, headers: dict[str, str]
) -> None:
    """A retry cannot do the work of a browser, also with the normal client.

    The headers are those of Cloudflare and of the firewall of Amazon.
    """
    web = OneAnswer(httpx.Response(status, headers=headers))
    transport = httpx.MockTransport(web.handle)

    with (
        http.Client(transport=transport, sleep=web.waits.append) as client,
        pytest.raises(ServiceRefusedError, match="with a challenge for a browser"),
    ):
        http.json_body(client.get("https://example.org/"))

    assert len(web.requests) == 1


@pytest.mark.parametrize(
    "error",
    [httpx.TooManyRedirects("more than 20"), httpx.DecodingError("not gzip")],
)
def test_an_answer_that_httpx_cannot_read_is_an_error_of_the_service(
    error: httpx.RequestError,
) -> None:
    """The same request gives the same answer, so there is no retry."""
    web = OneAnswer(error)

    with web.probe() as client, pytest.raises(ServiceFailedError) as caught:
        client.get("https://example.org/")

    assert caught.value.code == "bad_answer"
    assert "example.org gave an answer that is not readable" in caught.value.message


def test_a_page_that_does_not_exist_is_not_a_refusal() -> None:
    """The status 404 says nothing about the client."""
    answer = httpx.Response(404, request=httpx.Request("GET", "https://example.org/"))

    with pytest.raises(ServiceFailedError) as caught:
        http.check_ok(answer)

    assert not isinstance(caught.value, ServiceRefusedError)
