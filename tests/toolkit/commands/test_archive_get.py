"""`lmt archive get` with the Wayback Machine: the bytes of a capture, and its text."""

from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.models.timestamps import iso

from tests.toolkit.commands.archive_run import (
    AVAILABLE,
    CDX,
    PLAYBACK,
    run,
    text_of,
    wayback,
)
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.wayback_machine import (
    API_TIME,
    DAY,
    EXCLUDED,
    GEOCITIES,
    GONE,
    GONE_TIME,
    IMAGE,
    IMAGE_TIME,
    NEAREST,
    NO_PAGE,
    OLD_TIME,
    REDIRECT_TIME,
    TIME,
    WWW,
    YAHOO,
    YAHOO_TIME,
)

ONLY = ("--in", "wayback")
PAGE = wayback("playback-page").content
CAPTURE = f"{PLAYBACK}{TIME}id_/http"
REDIRECTED = f"{PLAYBACK}{NEAREST}"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def add_capture(web: FakeWeb) -> None:
    """Add the playback of example.com: a redirect to the URL of the capture."""
    web.add(PLAYBACK, wayback("playback"))
    web.add(CAPTURE, wayback("playback-page"))


def add_geocities(web: FakeWeb) -> None:
    """Add GeoCities on 2009-01-08: the capture of www is a redirect to Yahoo.

    The availability API gives a capture of 2007, so the CDX query comes next.
    """
    web.add(AVAILABLE, wayback("available-geocities"))
    web.add(CDX, wayback("cdx-closest-geocities"))
    web.add(PLAYBACK, wayback("playback-geocities"))
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{WWW}", wayback("playback-geocities-www"))


def test_get_writes_the_original_bytes_of_the_nearest_capture(web: FakeWeb) -> None:
    """The availability API gives the time, and `id_` gives the original bytes."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    code, envelope = run("get", "example.com", *ONLY, "--at", DAY)

    assert code == 0
    result = envelope["result"]
    path = Path(str(result["path"]))
    assert path.read_bytes() == PAGE
    assert path.suffix == ".html"
    assert path.parent.name == "files"
    archives = result.pop("archives")
    assert archives["wayback"] == {"state": "complete", "count": 1, "error": None}
    assert archives["commoncrawl"]["state"] == "not_asked"
    assert result == {
        "archive": "wayback",
        "requested": iso(DAY),
        "timestamp": "2005-06-01T23:33:18Z",
        "url": "http://example.com/",
        "status": 200,
        "mime": "text/html",
        "charset": "ascii",
        "size": len(PAGE),
        "truncated": None,
        "path": str(path),
        "text_path": None,
        "playback_url": "https://web.archive.org/web/20050601233318id_/http://example.com/",
    }
    assert "-wayback-" in path.name
    assert envelope["files"] == [str(path)]
    assert envelope["warnings"] == []
    assert web.to(AVAILABLE)[0].url.params["timestamp"] == DAY
    assert web.to(PLAYBACK)[0].url.path == "/web/20050601233318id_/example.com"


def test_the_availability_api_is_on_archive_org(web: FakeWeb) -> None:
    """Trap: `web.archive.org/wayback/available` gives 404, so use archive.org."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    run("get", "example.com", *ONLY, "--at", DAY)

    assert web.requests[0].url.host == "archive.org"
    assert web.requests[0].url.path == "/wayback/available"


def test_the_cdx_query_asks_for_the_closest_capture(web: FakeWeb) -> None:
    """Trap: with no `sort=closest` and `closest=`, the CDX gives the newest capture.

    The CDX query comes when the API finds nothing. The API found nothing for a URL
    with parentheses that the CDX found.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-closest"))
    add_capture(web)

    code, envelope = run("get", "example.com", *ONLY, "--at", "20050601")

    assert code == 0
    assert envelope["result"]["timestamp"] == iso(TIME)
    params = web.to(CDX)[0].url.params
    assert params["sort"] == "closest"
    assert params["closest"] == "20050601"
    assert params["limit"] == "1"


def test_an_availability_answer_outside_the_requested_time_goes_to_the_cdx(
    web: FakeWeb,
) -> None:
    """Trap: the API skips each capture that is not status 200, such as a redirect."""
    add_geocities(web)
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}", wayback("playback-yahoo"))
    web.add(f"{PLAYBACK}{YAHOO_TIME}", wayback("playback-yahoo-page"))

    code, _envelope = run("get", GEOCITIES, *ONLY, "--at", REDIRECT_TIME)

    assert code == 0
    assert web.to(CDX)[0].url.params["closest"] == REDIRECT_TIME
    assert web.to(PLAYBACK)[0].url.path == f"/web/{REDIRECT_TIME}id_/{GEOCITIES}"


def test_when_the_cdx_finds_nothing_the_capture_of_the_api_stays(
    web: FakeWeb,
) -> None:
    """A capture outside the requested time is better than no capture.

    The archive redirects the time of the API to the nearest capture, and a warning
    gives the distance to the requested time.
    """
    web.add(AVAILABLE, wayback("available-geocities"))
    web.add(CDX, wayback("cdx-empty"))
    web.add(PLAYBACK, wayback("playback-geocities-2007"))
    web.add(f"{PLAYBACK}{API_TIME}id_/{WWW}", wayback("playback-geocities-2007-www"))
    web.add(f"{PLAYBACK}{OLD_TIME}", wayback("playback-geocities-2007-page"))

    lines, errors = text_of("get", GEOCITIES, *ONLY, "--at", REDIRECT_TIME)

    assert f"at {iso(OLD_TIME)}" in lines[0]
    assert (
        f"warning: the capture at {iso(OLD_TIME)} is not at the requested time "
        f"{iso(REDIRECT_TIME)}: the distance is 403 days, 15:38:07." in errors
    )


def test_latest_with_an_availability_answer_sends_no_cdx_query(web: FakeWeb) -> None:
    """The newest capture of the API has no requested time to be outside of."""
    web.add(AVAILABLE, wayback("available-latest"))
    add_capture(web)

    code, envelope = run("get", "example.com", *ONLY, "--at", "latest")

    assert code == 0
    assert web.to(CDX) == []
    assert envelope["warnings"] == []


def test_an_availability_answer_with_a_time_out_is_not_a_missing_capture(
    web: FakeWeb,
) -> None:
    """The API can give 200 with an empty result and an error, so the CDX follows.

    The test makes the answer with the error by hand, because the API gives it
    rarely.
    """
    timed_out = json_answer(
        {"archived_snapshots": {}, "error": {"code": "timeout", "message": "5.0 s"}}
    )
    web.add(AVAILABLE, timed_out)
    web.add(CDX, wayback("cdx-closest"))
    add_capture(web)

    code, _envelope = run("get", "example.com", *ONLY, "--at", DAY)

    assert code == 0
    assert len(web.to(CDX)) == 1


def test_a_failed_availability_api_does_not_stop_the_command(web: FakeWeb) -> None:
    """The CDX query is the next route, and a warning names the failure.

    The test makes the HTML answer with status 200 by hand: a block page gives it.
    """
    web.add(AVAILABLE, html_answer(200))
    web.add(CDX, wayback("cdx-closest"))
    add_capture(web)

    code, envelope = run("get", "example.com", *ONLY, "--at", DAY)

    assert code == 0
    assert "availability API" in str(envelope["warnings"])


def test_a_page_with_no_capture_gives_an_empty_result(web: FakeWeb) -> None:
    """No capture is not an error: the exit code is 0, and no file stays."""
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-empty"))

    code, envelope = run("get", NO_PAGE, *ONLY, "--at", "2005")

    assert code == 0
    assert envelope["result"]["path"] is None
    assert envelope["summary"] == f"no capture of {NO_PAGE}"
    assert web.to(PLAYBACK) == []
    assert not any(Path("files").iterdir())


def test_latest_asks_for_the_newest_capture(web: FakeWeb) -> None:
    """With `latest`, the API has no timestamp, and the CDX gives the last row."""
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-latest"))
    add_capture(web)

    code, envelope = run("get", "example.com", *ONLY, "--at", "latest")

    assert code == 0
    assert envelope["result"]["requested"] == "latest"
    assert envelope["warnings"] == []
    assert "timestamp" not in web.to(AVAILABLE)[0].url.params
    params = web.to(CDX)[0].url.params
    assert params["limit"] == "-1"
    assert "sort" not in params


def test_when_each_list_fails_the_playback_url_is_the_last_route(
    web: FakeWeb,
) -> None:
    """The `id_` URL with the requested time still finds the nearest capture.

    Trap: the loose timestamp redirects, so the result gives the time and the URL
    of the capture that came back. The test makes the 504 answers by hand.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, wayback("playback-redirect"))
    web.add(REDIRECTED, wayback("playback-redirected"))

    code, envelope = run("get", "example.com", *ONLY, "--at", "2005")

    assert code == 0
    result = envelope["result"]
    assert result["timestamp"] == "2006-01-01T06:43:48Z"
    assert result["url"] == "http://www.example.com/"
    assert "CDX" in str(envelope["warnings"])


def test_a_redirect_capture_gives_a_warning_with_its_target(web: FakeWeb) -> None:
    """Trap: `id_` of a redirect capture goes to the capture of another address."""
    add_geocities(web)
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}", wayback("playback-yahoo"))
    web.add(f"{PLAYBACK}{YAHOO_TIME}", wayback("playback-yahoo-page"))

    code, envelope = run("get", GEOCITIES, *ONLY, "--at", REDIRECT_TIME)

    assert code == 0
    assert envelope["result"]["url"] == YAHOO
    redirect_warning = (
        f"the capture of {WWW} at {iso(REDIRECT_TIME)} is a redirect with status 301, "
        f"so the file holds the capture of {YAHOO} at {iso(YAHOO_TIME)}."
    )
    distance_warning = (
        f"the capture at {iso(YAHOO_TIME)} is not at the requested time "
        f"{iso(REDIRECT_TIME)}: the distance is 0:01:46."
    )
    assert envelope["warnings"] == [redirect_warning, distance_warning]


def test_a_redirect_capture_with_no_capture_of_its_target_names_the_target(
    web: FakeWeb,
) -> None:
    """No capture of the target is not a dead end for the address that redirects.

    The target gets the recorded 404 of a page with no capture.
    """
    add_geocities(web)
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}", wayback("playback-no-capture"))

    code, envelope = run("get", GEOCITIES, *ONLY, "--at", REDIRECT_TIME)

    assert code == 0
    assert envelope["result"]["path"] is None
    warning = (
        f"the capture of {WWW} at {iso(REDIRECT_TIME)} is a redirect with status 301 "
        f"to {YAHOO}, and the archive has no capture of that address. "
        f"Search for {YAHOO} in other archives."
    )
    assert envelope["warnings"] == [warning]


@pytest.mark.parametrize(
    ("requested", "timestamp", "distance"),
    [
        ("2016", "20170301000000", "59 days, 0:00:01"),
        ("201605", "20160408000000", "23 days, 0:00:00"),
        ("201602", "20160301000000", "0:00:01"),
    ],
)
def test_the_distance_goes_to_the_nearer_edge_of_the_requested_period(
    web: FakeWeb, requested: str, timestamp: str, distance: str
) -> None:
    """A loose timestamp is a period, so the distance is to its first or last second.

    The test makes the CDX rows by hand, because it needs a capture at a set
    distance from each period.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, json_answer([["timestamp"], [timestamp]]))
    web.add(PLAYBACK, wayback("playback-page"))

    _code, envelope = run("get", "example.com", *ONLY, "--at", requested)

    warning = (
        f"the capture at {iso(timestamp)} is not at the requested time "
        f"{iso(requested)}: the distance is {distance}."
    )
    assert envelope["warnings"] == [warning]


def test_get_of_an_excluded_site_stops_before_the_playback_url(web: FakeWeb) -> None:
    """Trap: the last route must not write the 403 page of an excluded site."""
    web.add(AVAILABLE, wayback("available-excluded"))
    web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run("get", EXCLUDED, *ONLY, "--at", "2015")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "site_excluded"
    assert web.to(PLAYBACK) == []
    assert not any(Path("files").iterdir())


def test_on_the_last_route_a_404_with_no_memento_is_no_capture(
    web: FakeWeb,
) -> None:
    """A 404 that is not an archived page means that there is no capture.

    The test makes the 504 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, wayback("playback-no-capture"))

    code, envelope = run("get", NO_PAGE, *ONLY, "--at", "latest")

    assert code == 0
    assert envelope["result"]["path"] is None
    assert not any(Path("files").iterdir())


@pytest.mark.parametrize(
    ("refused", "error_code"),
    [
        (wayback("cdx-excluded"), "site_excluded"),
        (html_answer(451), "http_status"),
    ],
)
def test_on_the_last_route_a_refusal_is_not_a_capture(
    web: FakeWeb, refused: httpx.Response, error_code: str
) -> None:
    """Only an archived page has the header of its time.

    The playback answers come by hand, and the first one has the recorded headers of
    the CDX server for an excluded site.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, refused)

    code, envelope = run("get", EXCLUDED, *ONLY, "--at", "latest")

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == error_code
    assert not any(Path("files").iterdir())


def test_an_excluded_target_of_a_redirect_gives_its_own_name(web: FakeWeb) -> None:
    """The first site is not excluded. The test makes the refusal by hand."""
    add_geocities(web)
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}", wayback("cdx-excluded"))

    _code, envelope = run("get", GEOCITIES, *ONLY, "--at", REDIRECT_TIME)

    assert envelope["error"]["code"] == "site_excluded"
    assert YAHOO in envelope["error"]["message"]


def test_an_archived_page_that_gave_404_is_a_capture(web: FakeWeb) -> None:
    """The archive keeps the body of a 404 page, and the command writes it.

    The API gives only captures with status 200, so the CDX finds the 404 capture.
    """
    web.add(AVAILABLE, wayback("available-gone"))
    web.add(CDX, wayback("cdx-closest-gone"))
    web.add(PLAYBACK, wayback("playback-archived-404"))

    code, envelope = run("get", GONE, *ONLY, "--at", GONE_TIME)

    assert code == 0
    assert envelope["result"]["status"] == httpx.codes.NOT_FOUND


def test_text_also_writes_the_text_of_the_page(web: FakeWeb) -> None:
    """The text file has the words of the page, with no markup."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    _code, envelope = run("get", "example.com", *ONLY, "--at", DAY, "--text")

    text_path = Path(str(envelope["result"]["text_path"]))
    text = text_path.read_text(encoding="utf-8")
    assert text.startswith("Example Web Page\nYou have reached this web page")
    assert "<" not in text
    assert envelope["files"] == [envelope["result"]["path"], str(text_path)]


def test_text_of_a_binary_capture_gives_a_warning_and_no_file(web: FakeWeb) -> None:
    """An image has no text."""
    web.add(AVAILABLE, wayback("available-image"))
    web.add(PLAYBACK, wayback("playback-image"))

    _code, envelope = run("get", IMAGE, *ONLY, "--at", IMAGE_TIME, "--text")

    result = envelope["result"]
    assert Path(str(result["path"])).read_bytes().startswith(b"\xff\xd8\xff")
    assert str(result["path"]).endswith(".jpg")
    assert result["text_path"] is None
    assert "no text" in str(envelope["warnings"])


def test_out_writes_the_capture_and_its_text_to_the_given_path(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The user can name the file, and the text file goes next to it."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)
    out = tmp_path / "copies" / "page.html"

    _code, envelope = run(
        "get", "example.com", *ONLY, "--at", DAY, "--text", "--out", str(out)
    )

    assert out.read_bytes() == PAGE
    assert envelope["result"]["text_path"] == str(out.with_name("page.html.txt"))


def test_the_plain_text_of_get_names_the_capture_and_the_file(web: FakeWeb) -> None:
    """A person sees the time of the capture and the path."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    lines, _errors = text_of("get", "example.com", *ONLY, "--at", DAY)

    assert lines[0] == (
        "The capture of example.com in the Wayback Machine at 2005-06-01T23:33:18Z "
        "(status 200, text/html, "
        f"{len(PAGE)} bytes) is in:"
    )
    assert lines[1].endswith(".html")


def test_a_path_that_cannot_be_written_has_its_own_code(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A file stands where the folder must be."""
    (tmp_path / "taken").write_text("x", encoding="utf-8")
    out = tmp_path / "taken" / "page.html"

    code, envelope = run("get", "example.com", *ONLY, "--at", DAY, "--out", str(out))

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "not_writable"
    assert web.requests == []


def test_with_no_capture_the_file_of_the_user_stays(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A 404 with no capture does not replace or remove the file at --out.

    The test makes the 504 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, wayback("playback-no-capture"))
    out = tmp_path / "mine.html"
    out.write_text("keep", encoding="utf-8")

    code, envelope = run("get", NO_PAGE, *ONLY, "--at", "2005", "--out", str(out))

    assert code == 0
    assert envelope["result"]["path"] is None
    assert out.read_text(encoding="utf-8") == "keep"
    assert [path.name for path in tmp_path.iterdir() if path.is_file()] == [out.name]


def test_an_error_during_the_download_leaves_no_file(web: FakeWeb) -> None:
    """After a failed download, the files of the investigation have no new file.

    The test makes the 503 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-closest"))
    web.add(PLAYBACK, *[html_answer(503)] * 5)

    code, _envelope = run("get", "example.com", *ONLY, "--at", "2005")

    assert code == ServiceFailedError.exit_code
    assert not any(Path("files").iterdir())


@pytest.mark.parametrize(
    "requested", ["May 2005", "20050231", "200", "2005060123331800"]
)
def test_a_time_that_does_not_exist_is_a_usage_error(
    web: FakeWeb, requested: str
) -> None:
    """Click stops the command before a request."""
    result = CliRunner().invoke(main, ["archive", "get", "a.com", "--at", requested])

    assert result.exit_code == InvalidInputError.exit_code
    assert "is not a real date or time" in result.stderr
    assert web.requests == []
