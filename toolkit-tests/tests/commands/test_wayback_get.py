"""The command `lmt wayback --get`: the bytes of one capture, and its text."""

from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.commands.test_wayback import (
    AVAILABLE,
    CDX,
    FIELDS,
    PLAYBACK,
    ROW,
    excluded,
    result_of,
    run,
)
from tests.fake_web import FakeWeb, html_answer, json_answer

PAGE = b"<html><body><h1>Show</h1><p>r\xe9sum\xe9</p></body></html>"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def available(timestamp: str | None) -> httpx.Response:
    """Give an answer of the availability API, with or without a capture."""
    snapshots = (
        {
            "closest": {
                "available": True,
                "url": f"http://web.archive.org/web/{timestamp}/http://example.com:80/",
                "timestamp": timestamp,
                "status": "200",
            }
        }
        if timestamp
        else {}
    )
    return json_answer({"url": "example.com", "archived_snapshots": snapshots})


def playback(
    body: bytes,
    *,
    status: int = 200,
    content_type: str = "text/html; charset=windows-1252",
    memento: bool = True,
) -> httpx.Response:
    """Give an archived page as the `id_` playback gives it."""
    headers = {"Content-Type": content_type}
    if memento:
        headers["Memento-Datetime"] = "Wed, 01 Jun 2005 23:33:18 GMT"
    return httpx.Response(status, content=body, headers=headers)


def redirect(timestamp: str) -> httpx.Response:
    """Give the redirect from a loose timestamp to the nearest capture."""
    location = f"https://{PLAYBACK}{timestamp}id_/http://www.example.com/"
    return httpx.Response(302, headers={"Location": location})


def test_get_writes_the_original_bytes_of_the_nearest_capture(web: FakeWeb) -> None:
    """The availability API gives the time, and `id_` gives the original bytes."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("example.com", "--get", "2005")

    assert code == 0
    result = result_of(envelope)
    path = Path(str(result["path"]))
    assert path.read_bytes() == PAGE
    assert path.suffix == ".html"
    assert path.parent.name == "files"
    assert result == {
        "requested": "2005",
        "timestamp": "20050601233318",
        "original": "example.com",
        "statuscode": 200,
        "mimetype": "text/html",
        "length": len(PAGE),
        "path": str(path),
        "text_path": None,
    }
    assert envelope["files"] == [str(path)]
    assert envelope["warnings"] == []
    assert web.to(AVAILABLE)[0].url.params["timestamp"] == "2005"
    assert web.to(PLAYBACK)[0].url.path == "/web/20050601233318id_/example.com"


def test_the_availability_api_is_on_archive_org(web: FakeWeb) -> None:
    """Trap: `web.archive.org/wayback/available` gives 404, so use archive.org."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(PAGE))

    run("example.com", "--get", "2005")

    assert web.requests[0].url.host == "archive.org"
    assert web.requests[0].url.path == "/wayback/available"


def test_the_cdx_query_finds_what_the_availability_api_does_not(
    web: FakeWeb,
) -> None:
    """Trap: the API found nothing for a URL with parentheses that the CDX found."""
    url = "example.com/wiki/Show_(1987)"
    row = ["20050601233318", f"http://{url}", "text/html", "200", "D", "9"]
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([FIELDS, row]))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run(url, "--get", "20050601")

    assert code == 0
    assert result_of(envelope)["timestamp"] == "20050601233318"


def test_the_cdx_query_asks_for_the_closest_capture(web: FakeWeb) -> None:
    """Trap: with no `sort=closest` and `closest=`, the CDX gives the newest capture."""
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([FIELDS, ROW]))
    web.add(PLAYBACK, playback(PAGE))

    run("example.com", "--get", "20050601")

    params = web.to(CDX)[0].url.params
    assert params["sort"] == "closest"
    assert params["closest"] == "20050601"
    assert params["limit"] == "1"


def test_an_availability_answer_outside_the_requested_time_goes_to_the_cdx(
    web: FakeWeb,
) -> None:
    """Trap: the API skips each capture that is not status 200, such as a redirect."""
    row = ["20090108185234", "http://www.geocities.com/", "text/html", "301", "D", "9"]
    web.add(AVAILABLE, available("20071202031442"))
    web.add(CDX, json_answer([FIELDS, row]))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("geocities.com", "--get", "20090108185234")

    assert code == 0
    assert web.to(CDX)[0].url.params["closest"] == "20090108185234"
    assert result_of(envelope)["timestamp"] == "20090108185234"


def test_when_the_cdx_finds_nothing_the_capture_of_the_api_stays(
    web: FakeWeb,
) -> None:
    """A capture outside the requested time is better than no capture."""
    web.add(AVAILABLE, available("20071202031442"))
    web.add(CDX, json_answer([]))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("geocities.com", "--get", "20090108185234")

    assert code == 0
    assert result_of(envelope)["timestamp"] == "20071202031442"
    assert "20071202031442" in str(envelope["warnings"])


def test_latest_with_an_availability_answer_sends_no_cdx_query(web: FakeWeb) -> None:
    """The newest capture of the API has no requested time to be outside of."""
    web.add(AVAILABLE, available("20250101000000"))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("example.com", "--get", "latest")

    assert code == 0
    assert web.to(CDX) == []
    assert envelope["warnings"] == []


def test_an_availability_answer_with_a_time_out_is_not_a_missing_capture(
    web: FakeWeb,
) -> None:
    """The API can give 200 with an empty result and an error, so the CDX follows."""
    timed_out = json_answer(
        {"archived_snapshots": {}, "error": {"code": "timeout", "message": "5.0 s"}}
    )
    web.add(AVAILABLE, timed_out)
    web.add(CDX, json_answer([FIELDS, ROW]))
    web.add(PLAYBACK, playback(PAGE))

    code, _envelope = run("example.com", "--get", "2005")

    assert code == 0
    assert len(web.to(CDX)) == 1


def test_a_failed_availability_api_does_not_stop_the_command(web: FakeWeb) -> None:
    """The CDX query is the next route, and a warning names the failure."""
    web.add(AVAILABLE, html_answer(200))
    web.add(CDX, json_answer([FIELDS, ROW]))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("example.com", "--get", "2005")

    assert code == 0
    assert "availability API" in str(envelope["warnings"])


def test_a_page_with_no_capture_gives_an_empty_result(web: FakeWeb) -> None:
    """No capture is not an error: the exit code is 0, and no file stays."""
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([]))

    code, envelope = run("example.com/never", "--get", "2005")

    assert code == 0
    assert envelope["result"] is None
    assert envelope["summary"] == "no capture of example.com/never"
    assert web.to(PLAYBACK) == []
    assert not any(Path("files").iterdir())


def test_latest_asks_for_the_newest_capture(web: FakeWeb) -> None:
    """With `latest`, the API has no timestamp, and the CDX gives the last row."""
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([FIELDS, ROW]))
    web.add(PLAYBACK, playback(PAGE))

    code, envelope = run("example.com", "--get", "latest")

    assert code == 0
    assert result_of(envelope)["requested"] == "latest"
    assert envelope["warnings"] == []
    assert "timestamp" not in web.to(AVAILABLE)[0].url.params
    params = web.to(CDX)[0].url.params
    assert params["limit"] == "-1"
    assert "sort" not in params


def test_a_loose_timestamp_gives_the_time_of_the_capture_that_came_back(
    web: FakeWeb,
) -> None:
    """Trap: a loose timestamp redirects to the nearest capture."""
    web.add(AVAILABLE, available("2005"))
    web.add(PLAYBACK, redirect("20060101064348"))
    web.add(f"{PLAYBACK}20060101064348", playback(PAGE))

    _code, envelope = run("example.com", "--get", "2005")

    result = result_of(envelope)
    assert result["timestamp"] == "20060101064348"
    assert result["original"] == "http://www.example.com/"


def test_a_capture_outside_the_requested_time_gives_a_warning_with_the_distance(
    web: FakeWeb,
) -> None:
    """Trap: the nearest capture that came back can be more than one year away."""
    row = ["20071202031427", "http://www.geocities.com/", "text/html", "200", "D", "9"]
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([FIELDS, row]))
    web.add(PLAYBACK, playback(PAGE))

    result = CliRunner().invoke(
        main, ["wayback", "geocities.com", "--get", "20090108185234"]
    )

    assert result.exit_code == 0
    assert (
        "warning: the capture at 20071202031427 is not at the requested time "
        "20090108185234: the distance is 403 days, 15:38:07." in result.stderr
    )


def add_redirect_capture(web: FakeWeb) -> None:
    """Add the route of `example.com` to its redirect capture at 20090108185234.

    The capture of `http://www.example.com/` is a 301 to `http://example.org/`.
    """
    redirect_capture = httpx.Response(
        301,
        headers={
            "Location": f"https://{PLAYBACK}20090108185234id_/http://example.org/",
            "Memento-Datetime": "Thu, 08 Jan 2009 18:52:34 GMT",
        },
    )
    web.add(AVAILABLE, available("20090108185234"))
    web.add(f"{PLAYBACK}20090108185234id_/example.com", redirect("20090108185234"))
    web.add(f"{PLAYBACK}20090108185234id_/http://www.example.com/", redirect_capture)


def test_a_redirect_capture_gives_a_warning_with_its_target(web: FakeWeb) -> None:
    """Trap: `id_` of a redirect capture goes to the capture of another address."""
    add_redirect_capture(web)
    nearest = f"https://{PLAYBACK}20090108185420id_/http://example.org/"
    web.add(
        f"{PLAYBACK}20090108185234id_/http://example.org/",
        httpx.Response(302, headers={"Location": nearest}),
    )
    web.add(f"{PLAYBACK}20090108185420id_/http://example.org/", playback(PAGE))

    code, envelope = run("example.com", "--get", "20090108185234")

    assert code == 0
    assert result_of(envelope)["original"] == "http://example.org/"
    redirect_warning = (
        "the capture of http://www.example.com/ at 20090108185234 is a redirect "
        "with status 301, so the file holds the capture of http://example.org/ "
        "at 20090108185420."
    )
    distance_warning = (
        "the capture at 20090108185420 is not at the requested time "
        "20090108185234: the distance is 0:01:46."
    )
    assert envelope["warnings"] == [redirect_warning, distance_warning]


def test_a_redirect_capture_with_no_capture_of_its_target_names_the_target(
    web: FakeWeb,
) -> None:
    """No capture of the target is not a dead end for the address that redirects."""
    add_redirect_capture(web)
    web.add(
        f"{PLAYBACK}20090108185234id_/http://example.org/",
        playback(b"not found", status=404, memento=False),
    )

    code, envelope = run("example.com", "--get", "20090108185234")

    assert code == 0
    assert envelope["result"] is None
    warning = (
        "the capture of http://www.example.com/ at 20090108185234 is a redirect "
        "with status 301 to http://example.org/, and the archive has no capture "
        "of that address. Search for http://example.org/ in other archives."
    )
    assert envelope["warnings"] == [warning]


@pytest.mark.parametrize(
    ("requested", "timestamp", "distance"),
    [
        ("2016", "20170301000000", "59 days, 0:00:01"),
        ("201605", "20160408000000", "23 days, 0:00:00"),
        ("2016022", "20160301000000", "0:00:01"),
    ],
)
def test_the_distance_goes_to_the_nearer_edge_of_the_requested_period(
    web: FakeWeb, requested: str, timestamp: str, distance: str
) -> None:
    """A loose timestamp is a period, so the distance is to its first or last second."""
    row = [timestamp, "http://example.com/", "text/html", "200", "D", "9"]
    web.add(AVAILABLE, available(None))
    web.add(CDX, json_answer([FIELDS, row]))
    web.add(PLAYBACK, playback(PAGE))

    _code, envelope = run("example.com", "--get", requested)

    warning = (
        f"the capture at {timestamp} is not at the requested time {requested}: "
        f"the distance is {distance}."
    )
    assert envelope["warnings"] == [warning]


def test_when_each_list_fails_the_playback_url_is_the_last_route(
    web: FakeWeb,
) -> None:
    """The `id_` URL with the requested time still finds the nearest capture."""
    web.add(AVAILABLE, available(None))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, redirect("20050601233318"))
    web.add(f"{PLAYBACK}20050601233318", playback(PAGE))

    code, envelope = run("example.com", "--get", "2005")

    assert code == 0
    assert result_of(envelope)["timestamp"] == "20050601233318"
    assert "CDX" in str(envelope["warnings"])


def test_get_of_an_excluded_site_stops_before_the_playback_url(web: FakeWeb) -> None:
    """Trap: the last route must not write the 403 page of an excluded site."""
    upstream = {"code": "upstream_error", "message": "query failed with 403"}
    web.add(AVAILABLE, json_answer({"archived_snapshots": {}, "error": upstream}))
    web.add(CDX, excluded())

    code, envelope = run("dramafever.com", "--get", "2015")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "site_excluded"
    assert web.to(PLAYBACK) == []
    assert not any(Path("files").iterdir())


def test_on_the_last_route_a_404_with_no_memento_is_no_capture(
    web: FakeWeb,
) -> None:
    """A 404 that is not an archived page means that there is no capture."""
    web.add(AVAILABLE, available(None))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, playback(b"not found", status=404, memento=False))

    code, envelope = run("example.com", "--get", "latest")

    assert code == 0
    assert envelope["result"] is None
    assert not any(Path("files").iterdir())


def test_an_archived_page_that_gave_404_is_a_capture(web: FakeWeb) -> None:
    """The archive keeps the body of a 404 page, and the command writes it."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(b"<p>gone</p>", status=404))

    code, envelope = run("example.com", "--get", "2005")

    assert code == 0
    assert result_of(envelope)["statuscode"] == httpx.codes.NOT_FOUND


def test_text_also_writes_the_text_of_the_page(web: FakeWeb) -> None:
    """The text file has the words of the page, in the charset of the page."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(PAGE))

    _code, envelope = run("example.com", "--get", "2005", "--text")

    text_path = Path(str(result_of(envelope)["text_path"]))
    assert text_path.read_text(encoding="utf-8") == "Show\nrésumé\n"
    assert envelope["files"] == [result_of(envelope)["path"], str(text_path)]


def test_text_of_a_binary_capture_gives_a_warning_and_no_file(web: FakeWeb) -> None:
    """An image has no text."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(b"\xff\xd8\xff", content_type="image/jpeg"))

    _code, envelope = run("example.com/a.jpg", "--get", "2005", "--text")

    result = result_of(envelope)
    assert str(result["path"]).endswith(".jpg")
    assert result["text_path"] is None
    assert "no text" in str(envelope["warnings"])


def test_out_writes_the_capture_and_its_text_to_the_given_path(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The user can name the file, and the text file goes next to it."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(PAGE))
    out = tmp_path / "copies" / "page.html"

    _code, envelope = run("example.com", "--get", "2005", "--text", "--out", str(out))

    assert out.read_bytes() == PAGE
    assert result_of(envelope)["text_path"] == str(out.with_name("page.html.txt"))


def test_the_plain_text_of_get_names_the_capture_and_the_file(web: FakeWeb) -> None:
    """A person sees the time of the capture and the path."""
    web.add(AVAILABLE, available("20050601233318"))
    web.add(PLAYBACK, playback(PAGE))

    result = CliRunner().invoke(main, ["wayback", "example.com", "--get", "2005"])

    lines = result.stdout.splitlines()
    assert lines[0] == (
        "The capture of example.com at 20050601233318 (status 200, text/html, "
        f"{len(PAGE)} bytes) is in:"
    )
    assert lines[1].endswith(".html")
