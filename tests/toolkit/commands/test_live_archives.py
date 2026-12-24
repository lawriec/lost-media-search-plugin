"""`lmt archive` against the real Wayback Machine and the real Common Crawl."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.models.timestamps import iso

from tests.toolkit.commands.archive_run import passed, read, run, times
from tests.toolkit.recorders.common_crawl import GNU, GNU_TIME, OLD

pytestmark = pytest.mark.live

IN_WAYBACK = ("--in", "wayback")
IN_CRAWLS = ("--in", "commoncrawl")
WAYBACK_CAPTURE = "2005-06-01T23:33:18Z"
NEVER_CAPTURED = "lost-media-toolkit.invalid/never-captured"
EXCLUDED_SITE = "dramafever.com"
REDIRECT_CAPTURE = "2009-01-08T18:52:34Z"
MANY = 1000
CHANGED = "www.gnu.org/graphics/meditate.html"


@pytest.fixture(autouse=True)
def state_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep the pacing and the cache of these tests apart from the user's."""
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "state"))


def text_file(result: dict[str, Any]) -> str:
    """Give the text file of a capture."""
    return Path(result["text_path"]).read_text(encoding="utf-8")


def test_the_wayback_machine_lists_and_gets_a_known_capture() -> None:
    """The capture of 2005-06-01 is in the list, and its text is the old page."""
    period = ("--from", "20050601", "--to", "20050602")
    assert WAYBACK_CAPTURE in times(passed("list", "example.com", *IN_WAYBACK, *period))

    got = passed("get", "example.com", *IN_WAYBACK, "--at", WAYBACK_CAPTURE, "--text")

    assert got["timestamp"] == WAYBACK_CAPTURE
    assert got["status"] == httpx.codes.OK
    assert "You have reached this web page" in text_file(got)


def test_common_crawl_lists_and_gets_an_arc_record_of_2008() -> None:
    """The oldest crawl has the French page of GNU."""
    listed = passed("list", GNU, *IN_CRAWLS, "--crawl", OLD)
    assert iso(GNU_TIME) in times(listed)

    got = passed("get", GNU, *IN_CRAWLS, "--at", GNU_TIME, "--text")

    assert got["format"] == "arc"
    assert got["timestamp"] == iso(GNU_TIME)
    assert "GNU" in text_file(got)


def test_common_crawl_lists_and_gets_a_warc_record_of_a_dead_site() -> None:
    """vine.co closed in 2017, and the crawls of 2016 still hold it."""
    crawl = ("--crawl", "CC-MAIN-2016-07")
    [capture] = passed("list", "vine.co", *IN_CRAWLS, *crawl, "--limit", "1")[
        "captures"
    ]

    got = passed("get", "vine.co", *IN_CRAWLS, "--at", capture["timestamp"], "--text")

    assert got["format"] == "warc"
    assert got["timestamp"] == capture["timestamp"]
    assert "Vine" in text_file(got)


def test_an_address_with_no_capture_names_what_each_archive_covered() -> None:
    """No capture is a result with exit code 0."""
    listed = passed("list", NEVER_CAPTURED, "--from", "2008", "--to", "2012")
    got = passed("get", NEVER_CAPTURED, "--at", "2009")

    assert listed["captures"] == []
    assert listed["archives"]["wayback"]["state"] == "complete"
    assert read(listed) == [OLD, "CC-MAIN-2009-2010", "CC-MAIN-2012"]
    assert got["path"] is None


def test_an_excluded_site_has_its_own_code() -> None:
    """The Wayback Machine excludes dramafever.com, and a retry does not help."""
    code, envelope = run("list", EXCLUDED_SITE, *IN_WAYBACK)

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "site_excluded"


def test_the_redirect_capture_of_geocities_is_named() -> None:
    """The capture of geocities.com at this time is a 301 to geocities.yahoo.com."""
    code, envelope = run("get", "geocities.com", *IN_WAYBACK, "--at", REDIRECT_CAPTURE)

    assert code == 0
    assert envelope["result"]["url"] == "http://geocities.yahoo.com/"
    assert f"at {REDIRECT_CAPTURE} is a redirect with status 301" in str(
        envelope["warnings"]
    )


def test_the_summary_of_a_folder_of_geocities() -> None:
    """The counts are the start of a large list, so the command needs no limit."""
    result = passed("summary", "geocities.com/Area51/", *IN_CRAWLS, "--crawl", OLD)

    counts = result["counts"]["commoncrawl"]
    assert counts["captures"] > MANY
    assert counts["by_year"].keys() <= {"2008", "2009"}


def test_the_changes_of_a_page() -> None:
    """The page of 2004 has a link that the page of 2001 has not."""
    result = passed("changes", CHANGED, *IN_WAYBACK, "--to", "2004", "--limit", "2")

    assert result["compared"] == len(result["versions"])
    assert result["versions"][-1]["links_added"]["count"] > 0


def test_the_crawls_have_the_oldest_one_first() -> None:
    """The index server gives the list."""
    result = CliRunner().invoke(main, ["archive", "crawls", "--json"])

    envelope = json.loads(result.stdout)
    assert envelope["warnings"] == []
    assert envelope["result"]["crawls"][0]["id"] == OLD
