"""The archive commands against the real Wayback Machine and Common Crawl."""

import io
import json
import zlib
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import http
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.services import common_crawl
from warcio.archiveiterator import ArchiveIterator

from tests.toolkit.fake_web import rows_of

pytestmark = pytest.mark.live

WAYBACK_CAPTURE = "20050601233318"
OLDEST_CRAWL = "CC-MAIN-2008-2009"
WARC_PATHS = "crawl-data/CC-MAIN-2016-07/warc.paths.gz"
START = "bytes=0-1000000"
NEVER_CAPTURED = "lost-media-toolkit.invalid/never-captured"
EXCLUDED_SITE = "dramafever.com"
REDIRECT_CAPTURE = "20090108185234"


@pytest.fixture(autouse=True)
def state_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep the pacing and the cache of these tests apart from the user's."""
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "state"))


def lmt(*args: str) -> dict[str, object]:
    """Run a command with --json, check that it passed, and give its result."""
    result = CliRunner().invoke(main, [*args, "--json"])
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    return envelope


def result_of(envelope: dict[str, object]) -> dict[str, object]:
    """Give the result of an envelope."""
    result = envelope["result"]
    assert isinstance(result, dict)
    return result


def text_of(result: dict[str, object]) -> str:
    """Give the text file of a capture."""
    return Path(str(result["text_path"])).read_text(encoding="utf-8")


def test_wayback_lists_and_gets_a_known_capture_of_example_com() -> None:
    """The capture of 2005-06-01 is in the list, and its text is the old page."""
    listed = lmt("wayback", "example.com", "--from", "20050601", "--to", "20050602")
    timestamps = [row["timestamp"] for row in rows_of(listed, "captures")]
    assert WAYBACK_CAPTURE in timestamps

    got = result_of(lmt("wayback", "example.com", "--get", WAYBACK_CAPTURE, "--text"))

    assert got["timestamp"] == WAYBACK_CAPTURE
    assert got["statuscode"] == httpx.codes.OK
    assert "You have reached this web page" in text_of(got)


def test_wayback_gives_an_empty_result_for_a_page_with_no_capture() -> None:
    """No capture is a result with exit code 0."""
    listed = lmt("wayback", NEVER_CAPTURED)
    got = lmt("wayback", NEVER_CAPTURED, "--get", "2005")

    assert result_of(listed)["captures"] == []
    assert got["result"] is None


def test_wayback_stops_with_site_excluded_for_an_excluded_site() -> None:
    """The Wayback Machine excludes dramafever.com, and a retry does not help."""
    result = CliRunner().invoke(main, ["wayback", EXCLUDED_SITE, "--json"])
    error = json.loads(result.stdout)["error"]

    assert result.exit_code == ServiceFailedError.exit_code
    assert error["code"] == "site_excluded"


def test_wayback_names_the_redirect_capture_of_geocities() -> None:
    """The capture of geocities.com at this time is a 301 to geocities.yahoo.com."""
    got = lmt("wayback", "geocities.com", "--get", REDIRECT_CAPTURE)

    assert result_of(got)["original"] == "http://geocities.yahoo.com/"
    assert f"at {REDIRECT_CAPTURE} is a redirect with status 301" in str(
        got["warnings"]
    )


def test_commoncrawl_finds_and_gets_a_capture_of_a_dead_site() -> None:
    """vine.co closed in 2017, and the crawls of 2016 still hold it."""
    listed = lmt(
        "commoncrawl", "vine.co/", "--from", "2016", "--to", "2016", "--limit", "1"
    )
    capture = rows_of(listed, "captures")[0]

    got = result_of(
        lmt(
            "commoncrawl",
            "vine.co/",
            "--get",
            str(capture["timestamp"]),
            "--crawl",
            str(capture["crawl"]),
            "--text",
        )
    )

    assert got["format"] == "warc"
    assert got["timestamp"] == capture["timestamp"]
    assert "Vine" in text_of(got)


def test_commoncrawl_reads_an_arc_record_of_2008() -> None:
    """The oldest crawl holds GeoCities in ARC records."""
    listed = lmt(
        "commoncrawl",
        "geocities.com",
        "--match",
        "domain",
        "--crawl",
        OLDEST_CRAWL,
        "--status",
        "200",
        "--mime",
        "text/html",
        "--limit",
        "1",
    )
    capture = rows_of(listed, "captures")[0]

    got = result_of(
        lmt(
            "commoncrawl",
            str(capture["url"]),
            "--get",
            str(capture["timestamp"]),
            "--crawl",
            OLDEST_CRAWL,
            "--text",
        )
    )

    assert got["format"] == "arc"
    assert got["status"] == httpx.codes.OK
    assert text_of(got)


def test_commoncrawl_gives_an_empty_result_for_a_page_with_no_capture() -> None:
    """A 404 of the index is a result with exit code 0."""
    listed = lmt("commoncrawl", NEVER_CAPTURED, "--from", "2026")

    assert result_of(listed)["captures"] == []


def first_response(client: http.Client) -> dict[str, object]:
    """Give the place of the first response record of the first file of a crawl."""
    paths = client.get(f"{common_crawl.DATA_URL}{WARC_PATHS}", headers={"Range": START})
    filename = zlib.decompressobj(wbits=31).decompress(paths.content).split(b"\n")[0]
    start = client.get(
        f"{common_crawl.DATA_URL}{filename.decode()}", headers={"Range": START}
    )
    records = ArchiveIterator(io.BytesIO(start.content))
    for record in records:
        offset = records.get_record_offset()
        records.read_to_end(record)
        if record.rec_type == "response":
            length = records.get_record_length()
            return {"filename": filename.decode(), "offset": offset, "length": length}
    message = "the start of the file has no response record"
    raise AssertionError(message)


def test_commoncrawl_reads_a_real_warc_record_with_a_range_request() -> None:
    """The record fetch works on the data host, also when the index does not answer."""
    with http.Client() as client:
        capture = first_response(client)
        record = common_crawl.fetch(client, capture)

    assert record.format == "warc"
    assert isinstance(record.status, int)
    assert record.body
