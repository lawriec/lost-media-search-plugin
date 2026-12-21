"""The command `lmt wayback --get`: the bytes of one capture, and its text."""

from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.toolkit.commands.test_wayback import (
    AVAILABLE,
    CDX,
    FIELDS,
    PLAYBACK,
    result_of,
    run,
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

    code, envelope = run("example.com", "--get", DAY)

    assert code == 0
    result = result_of(envelope)
    path = Path(str(result["path"]))
    assert path.read_bytes() == PAGE
    assert path.suffix == ".html"
    assert path.parent.name == "files"
    assert result == {
        "requested": DAY,
        "timestamp": "20050601233318",
        "original": "http://example.com/",
        "statuscode": 200,
        "mimetype": "text/html",
        "length": len(PAGE),
        "path": str(path),
        "text_path": None,
    }
    assert envelope["files"] == [str(path)]
    assert envelope["warnings"] == []
    assert web.to(AVAILABLE)[0].url.params["timestamp"] == DAY
    assert web.to(PLAYBACK)[0].url.path == "/web/20050601233318id_/example.com"


def test_the_availability_api_is_on_archive_org(web: FakeWeb) -> None:
    """Trap: `web.archive.org/wayback/available` gives 404, so use archive.org."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    run("example.com", "--get", DAY)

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

    code, envelope = run("example.com", "--get", "20050601")

    assert code == 0
    assert result_of(envelope)["timestamp"] == TIME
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

    code, _envelope = run(GEOCITIES, "--get", REDIRECT_TIME)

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

    result = CliRunner().invoke(main, ["wayback", GEOCITIES, "--get", REDIRECT_TIME])

    assert result.exit_code == 0
    assert f"at {OLD_TIME}" in result.stdout
    assert (
        f"warning: the capture at {OLD_TIME} is not at the requested time "
        f"{REDIRECT_TIME}: the distance is 403 days, 15:38:07." in result.stderr
    )


def test_latest_with_an_availability_answer_sends_no_cdx_query(web: FakeWeb) -> None:
    """The newest capture of the API has no requested time to be outside of."""
    web.add(AVAILABLE, wayback("available-latest"))
    add_capture(web)

    code, envelope = run("example.com", "--get", "latest")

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

    code, _envelope = run("example.com", "--get", DAY)

    assert code == 0
    assert len(web.to(CDX)) == 1


def test_a_failed_availability_api_does_not_stop_the_command(web: FakeWeb) -> None:
    """The CDX query is the next route, and a warning names the failure.

    The test makes the HTML answer with status 200 by hand: a block page gives it.
    """
    web.add(AVAILABLE, html_answer(200))
    web.add(CDX, wayback("cdx-closest"))
    add_capture(web)

    code, envelope = run("example.com", "--get", DAY)

    assert code == 0
    assert "availability API" in str(envelope["warnings"])


def test_a_page_with_no_capture_gives_an_empty_result(web: FakeWeb) -> None:
    """No capture is not an error: the exit code is 0, and no file stays."""
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-empty"))

    code, envelope = run(NO_PAGE, "--get", "2005")

    assert code == 0
    assert envelope["result"] is None
    assert envelope["summary"] == f"no capture of {NO_PAGE}"
    assert web.to(PLAYBACK) == []
    assert not any(Path("files").iterdir())


def test_latest_asks_for_the_newest_capture(web: FakeWeb) -> None:
    """With `latest`, the API has no timestamp, and the CDX gives the last row."""
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, wayback("cdx-latest"))
    add_capture(web)

    code, envelope = run("example.com", "--get", "latest")

    assert code == 0
    assert result_of(envelope)["requested"] == "latest"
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

    code, envelope = run("example.com", "--get", "2005")

    assert code == 0
    result = result_of(envelope)
    assert result["timestamp"] == "20060101064348"
    assert result["original"] == "http://www.example.com/"
    assert "CDX" in str(envelope["warnings"])


def test_a_redirect_capture_gives_a_warning_with_its_target(web: FakeWeb) -> None:
    """Trap: `id_` of a redirect capture goes to the capture of another address."""
    add_geocities(web)
    web.add(f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}", wayback("playback-yahoo"))
    web.add(f"{PLAYBACK}{YAHOO_TIME}", wayback("playback-yahoo-page"))

    code, envelope = run(GEOCITIES, "--get", REDIRECT_TIME)

    assert code == 0
    assert result_of(envelope)["original"] == YAHOO
    redirect_warning = (
        f"the capture of {WWW} at {REDIRECT_TIME} is a redirect with status 301, "
        f"so the file holds the capture of {YAHOO} at {YAHOO_TIME}."
    )
    distance_warning = (
        f"the capture at {YAHOO_TIME} is not at the requested time "
        f"{REDIRECT_TIME}: the distance is 0:01:46."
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

    code, envelope = run(GEOCITIES, "--get", REDIRECT_TIME)

    assert code == 0
    assert envelope["result"] is None
    warning = (
        f"the capture of {WWW} at {REDIRECT_TIME} is a redirect with status 301 "
        f"to {YAHOO}, and the archive has no capture of that address. "
        f"Search for {YAHOO} in other archives."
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
    """A loose timestamp is a period, so the distance is to its first or last second.

    The test makes the CDX rows by hand, because it needs a capture at a set
    distance from each period.
    """
    row = [timestamp, "http://example.com/", "text/html", "200", "D", "9"]
    web.add(AVAILABLE, wayback("available-none"))
    web.add(CDX, json_answer([FIELDS, row]))
    web.add(PLAYBACK, wayback("playback-page"))

    _code, envelope = run("example.com", "--get", requested)

    warning = (
        f"the capture at {timestamp} is not at the requested time {requested}: "
        f"the distance is {distance}."
    )
    assert envelope["warnings"] == [warning]


def test_get_of_an_excluded_site_stops_before_the_playback_url(web: FakeWeb) -> None:
    """Trap: the last route must not write the 403 page of an excluded site."""
    web.add(AVAILABLE, wayback("available-excluded"))
    web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run(EXCLUDED, "--get", "2015")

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

    code, envelope = run(NO_PAGE, "--get", "latest")

    assert code == 0
    assert envelope["result"] is None
    assert not any(Path("files").iterdir())


def test_an_archived_page_that_gave_404_is_a_capture(web: FakeWeb) -> None:
    """The archive keeps the body of a 404 page, and the command writes it.

    The API gives only captures with status 200, so the CDX finds the 404 capture.
    """
    web.add(AVAILABLE, wayback("available-gone"))
    web.add(CDX, wayback("cdx-closest-gone"))
    web.add(PLAYBACK, wayback("playback-archived-404"))

    code, envelope = run(GONE, "--get", GONE_TIME)

    assert code == 0
    assert result_of(envelope)["statuscode"] == httpx.codes.NOT_FOUND


def test_text_also_writes_the_text_of_the_page(web: FakeWeb) -> None:
    """The text file has the words of the page, with no markup."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    _code, envelope = run("example.com", "--get", DAY, "--text")

    text_path = Path(str(result_of(envelope)["text_path"]))
    text = text_path.read_text(encoding="utf-8")
    assert text.startswith("Example Web Page\nYou have reached this web page")
    assert "<" not in text
    assert envelope["files"] == [result_of(envelope)["path"], str(text_path)]


def test_text_of_a_binary_capture_gives_a_warning_and_no_file(web: FakeWeb) -> None:
    """An image has no text."""
    web.add(AVAILABLE, wayback("available-image"))
    web.add(PLAYBACK, wayback("playback-image"))

    _code, envelope = run(IMAGE, "--get", IMAGE_TIME, "--text")

    result = result_of(envelope)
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

    _code, envelope = run("example.com", "--get", DAY, "--text", "--out", str(out))

    assert out.read_bytes() == PAGE
    assert result_of(envelope)["text_path"] == str(out.with_name("page.html.txt"))


def test_the_plain_text_of_get_names_the_capture_and_the_file(web: FakeWeb) -> None:
    """A person sees the time of the capture and the path."""
    web.add(AVAILABLE, wayback("available"))
    add_capture(web)

    result = CliRunner().invoke(main, ["wayback", "example.com", "--get", DAY])

    lines = result.stdout.splitlines()
    assert lines[0] == (
        "The capture of example.com at 20050601233318 (status 200, text/html, "
        f"{len(PAGE)} bytes) is in:"
    )
    assert lines[1].endswith(".html")
