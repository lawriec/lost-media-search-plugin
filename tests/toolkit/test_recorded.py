"""The recorded answers of the real services, and the task that records them."""

import base64
import json
from datetime import date
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.client import http
from lost_media_toolkit.models import config

from tests.toolkit import recorded
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.record import record
from tests.toolkit.recorded import Recorder, Request

DAY = date(2026, 12, 21)
NOT_FOUND = 404
FOUND = 302


def response(
    url: str,
    *,
    status: int = 200,
    headers: dict[str, str] | None = None,
    body: bytes = b"[]",
) -> httpx.Response:
    """Give a response to a GET request for `url`, as the service sent it."""
    return httpx.Response(
        status,
        headers=headers or {"Content-Type": "application/json"},
        content=body,
        request=httpx.Request("GET", url),
    )


def test_a_record_says_its_service_its_request_and_its_date() -> None:
    """The file tells where the answer came from, and when."""
    made = recorded.as_record(
        "Wayback Machine", response("https://archive.org/wayback/available?url=a"), DAY
    )

    assert made["service"] == "Wayback Machine"
    assert made["recorded"] == "2026-12-21"
    assert made["request"] == {
        "method": "GET",
        "url": "https://archive.org/wayback/available?url=a",
    }
    assert made["response"] == {
        "status": 200,
        "headers": {"content-type": "application/json"},
        "text": "[]",
    }


def test_a_record_keeps_only_the_headers_that_the_toolkit_reads() -> None:
    """A cookie or a server name can identify a person or a session."""
    headers = {
        "Content-Type": "text/html",
        "Set-Cookie": "session=abc",
        "Memento-Datetime": "Wed, 01 Jun 2005 23:33:18 GMT",
        "Server": "host-17",
    }

    made = recorded.as_record("S", response("https://a.org/", headers=headers), DAY)

    assert made["response"]["headers"] == {
        "content-type": "text/html",
        "memento-datetime": "Wed, 01 Jun 2005 23:33:18 GMT",
    }


@pytest.mark.parametrize(
    ("url", "kept"),
    [
        ("http://127.0.0.1:8888/search", {"server-timing": "a;dur=1"}),
        ("https://a.org/", {}),
    ],
)
def test_only_the_local_searxng_keeps_its_timing(
    url: str, kept: dict[str, str]
) -> None:
    """A site on the web can put the ID of a request in this header."""
    sent = response(url, headers={"Server-Timing": "a;dur=1"})

    made = recorded.as_record("S", sent, DAY)

    assert made["response"]["headers"] == kept


def test_a_record_hides_each_secret_and_the_home_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A key in the URL or in the body, and the home folder, never go to a file."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-secret-123")
    home = str(Path.home())
    body = f"key k-secret-123 in {home}/media".encode()

    made = recorded.as_record(
        "S",
        response("https://a.org/v1?key=abc&q=1&token=t", body=body),
        DAY,
    )

    assert (
        made["request"]["url"] == "https://a.org/v1?key=%2A%2A%2A&q=1&token=%2A%2A%2A"
    )
    assert made["response"]["text"] == "key *** in ~/media"


def test_a_secret_parameter_is_hidden_in_any_case_and_in_a_redirect() -> None:
    """A parameter name can be in upper case, and a Location header can hold a key."""
    sent = response(
        "https://a.org/v1?API_KEY=abc",
        status=302,
        headers={"Location": "https://b.org/v1?Key=abc&q=1"},
        body=b"",
    )

    made = recorded.as_record("S", sent, DAY)

    assert made["request"]["url"] == "https://a.org/v1?API_KEY=%2A%2A%2A"
    assert made["response"]["headers"]["location"] == (
        "https://b.org/v1?Key=%2A%2A%2A&q=1"
    )


def test_a_record_gives_the_range_of_its_request() -> None:
    """A Range request gets only a part of a file, so the record says which part."""
    request = httpx.Request(
        "GET",
        "https://a.org/file.gz",
        headers={"Range": "bytes=0-9", "User-Agent": "lmt"},
    )
    sent = httpx.Response(206, content=b"0123456789", request=request)

    made = recorded.as_record("S", sent, DAY)

    assert made["request"]["headers"] == {"range": "bytes=0-9"}


def test_a_binary_body_is_kept_in_base64() -> None:
    """A body that is not UTF-8 text keeps each byte."""
    body = b"GIF89a\xff\x00"

    made = recorded.as_record("S", response("https://a.org/x.gif", body=body), DAY)

    assert made["response"]["base64"] == base64.b64encode(body).decode()
    assert "text" not in made["response"]


def test_an_answer_gives_the_status_the_headers_and_the_body(tmp_path: Path) -> None:
    """A test reads a recorded file as the response of the service."""
    path = tmp_path / "service" / "one.json"
    made = recorded.as_record(
        "S",
        response("https://a.org/", status=NOT_FOUND, body=b"\x00\xff"),
        DAY,
    )
    recorded.write(path, made)

    answer = recorded.answer("service/one", folder=tmp_path)

    assert answer.status_code == NOT_FOUND
    assert answer.headers["content-type"] == "application/json"
    assert answer.content == b"\x00\xff"
    assert path.read_text(encoding="utf-8").endswith("}\n")


def test_record_sends_each_request_and_writes_each_answer(tmp_path: Path) -> None:
    """The task asks the service for each request of a recorder.

    The task does not follow a redirect, so the fake web has no answer for its target.
    """
    web = FakeWeb()
    moved = response(
        "https://a.org/page",
        status=FOUND,
        headers={"Location": "https://a.org/target"},
        body=b"",
    )
    web.add("a.org/page", moved)
    web.add("a.org/list", response("https://a.org/list?n=1"))
    recorder = Recorder(
        "Service",
        "service",
        (
            Request("page", "https://a.org/page"),
            Request(
                "list",
                "https://a.org/list",
                params={"n": "1", "filter": ["a:1", "b:2"]},
                headers={"Range": "bytes=0-9"},
            ),
        ),
    )
    client = http.Client(
        transport=httpx.MockTransport(web.handle), pace=lambda _host, _wait: None
    )

    with client:
        paths, failed = record(recorder, client, folder=tmp_path, today=DAY)

    assert [path.name for path in paths] == ["page.json", "list.json"]
    assert failed == []
    assert recorded.answer("service/page", folder=tmp_path).status_code == FOUND
    sent = web.to("a.org/list")[0]
    assert sent.url.params["n"] == "1"
    assert sent.url.params.get_list("filter") == ["a:1", "b:2"]
    assert sent.headers["Range"] == "bytes=0-9"


def test_a_failed_request_keeps_its_old_file_and_the_others_continue(
    tmp_path: Path,
) -> None:
    """A service can fail for some minutes, and the next run records the rest."""
    web = FakeWeb()
    web.add("a.org/busy", *[httpx.ConnectError("refused")] * 5)
    web.add("a.org/list", response("https://a.org/list"))
    old = tmp_path / "service" / "busy.json"
    old.parent.mkdir()
    old.write_text("old", encoding="utf-8")
    recorder = Recorder(
        "Service",
        "service",
        (Request("busy", "https://a.org/busy"), Request("list", "https://a.org/list")),
    )
    client = http.Client(
        transport=httpx.MockTransport(web.handle),
        sleep=lambda _seconds: None,
        pace=lambda _host, _wait: None,
    )

    with client:
        paths, failed = record(recorder, client, folder=tmp_path, today=DAY)

    assert [path.name for path in paths] == ["list.json"]
    assert len(failed) == 1
    assert failed[0].startswith("service/busy: ")
    assert old.read_text(encoding="utf-8") == "old"


def test_a_step_that_needs_a_failed_answer_is_also_a_failure(tmp_path: Path) -> None:
    """The requests after it continue."""
    web = FakeWeb()
    web.add("a.org/3", response("https://a.org/3"))
    recorder = Recorder(
        "Service",
        "service",
        (
            lambda got: Request("second", got["first"].headers["location"]),
            Request("third", "https://a.org/3"),
        ),
    )

    with http.Client(transport=httpx.MockTransport(web.handle)) as client:
        paths, failed = record(recorder, client, folder=tmp_path, today=DAY)

    assert [path.name for path in paths] == ["third.json"]
    assert failed == ["service: a step has no answer of an earlier step: 'first'"]


def test_record_sends_a_body_and_uses_an_earlier_answer(tmp_path: Path) -> None:
    """The address of an upload is in the answer of the request before it."""
    web = FakeWeb()
    started = response(
        "https://a.org/start",
        headers={"X-Goog-Upload-Url": "https://a.org/up?upload_id=abc&n=1"},
    )
    web.add("a.org/start", started)
    web.add("a.org/up", response("https://a.org/up"))
    recorder = Recorder(
        "Service",
        "service",
        (
            Request("start", "https://a.org/start", body={"q": "x"}),
            lambda got: Request(
                "finish", got["start"].headers["x-goog-upload-url"], body={}
            ),
        ),
    )
    client = http.Client(
        transport=httpx.MockTransport(web.handle), pace=lambda _host, _wait: None
    )

    with client:
        record(recorder, client, folder=tmp_path, today=DAY)

    sent = web.to("a.org")
    assert [(each.method, each.content) for each in sent] == [
        ("POST", b'{"q":"x"}'),
        ("POST", b"{}"),
    ]
    text = (tmp_path / "service" / "start.json").read_text(encoding="utf-8")
    assert "upload_id=%2A%2A%2A&n=1" in text
    assert "abc" not in text


def test_a_record_gives_the_json_body_of_its_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The answer of a service depends on the body, so the record shows it."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-secret-123")
    request = httpx.Request(
        "POST", "https://a.org/ask", json={"q": "é", "k": "k-secret-123"}
    )
    sent = httpx.Response(200, content=b"{}", request=request)

    made = recorded.as_record("S", sent, DAY)

    assert made["request"] == {
        "method": "POST",
        "url": "https://a.org/ask",
        "body": {"q": "é", "k": "***"},
    }


def recorded_files() -> list[Path]:
    """Give each file of the recordings folder."""
    return sorted(recorded.RECORDINGS.rglob("*.json"))


def test_there_are_recorded_files() -> None:
    """The check below reads each file, so it must find some."""
    assert recorded_files()


@pytest.mark.parametrize("path", recorded_files(), ids=lambda path: path.stem)
def test_each_recorded_file_says_its_service_its_request_and_its_date(
    path: Path,
) -> None:
    """The task wrote each file, so it has no secret parameter and no home folder."""
    data = json.loads(path.read_text(encoding="utf-8"))
    url = httpx.URL(data["request"]["url"])

    assert data["service"]
    date.fromisoformat(data["recorded"])
    assert url.scheme == "https" or url.host == "127.0.0.1"
    for name in recorded.SECRET_PARAMS & set(url.params):
        assert url.params[name] == config.HIDDEN
    assert set(data["response"]["headers"]) <= set(recorded.KEPT_HEADERS)
    assert str(Path.home()) not in path.read_text(encoding="utf-8")


def test_a_local_service_starts_and_gives_the_address_of_its_requests(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A service on this computer has a new port at each start."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add("127.0.0.1/search", httpx.Response(200, content=b"{}"))
    recorder = Recorder(
        "Local",
        "local",
        (Request("one", "/search", {"q": "a"}),),
        start=lambda: "http://127.0.0.1:40001",
    )

    with http.Client() as client:
        paths, failed = record(recorder, client, folder=tmp_path, today=DAY)

    assert (paths, failed) == ([tmp_path / "local" / "one.json"], [])
    assert str(web.requests[0].url) == "http://127.0.0.1:40001/search?q=a"
