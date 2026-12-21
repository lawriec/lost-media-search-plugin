"""Answers of the archives that the commands cannot read, and rare cases."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.errors import ServiceFailedError

from tests.fake_web import FakeWeb, json_answer
from tests.test_commoncrawl import COLLINFO, OLD, collinfo, index, line, lines
from tests.test_commoncrawl import run as commoncrawl
from tests.test_wayback import AVAILABLE, CDX
from tests.test_wayback import run as wayback


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def assert_bad_answer(code: int, envelope: dict[str, object]) -> None:
    """Check that the command stopped at an answer that it cannot read."""
    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] in {"bad_answer", "each_crawl_failed"}


@pytest.mark.parametrize(
    "data",
    [{"rows": []}, [["timestamp"], "20050101000000"], [["timestamp"], [2005]]],
)
def test_a_cdx_answer_that_is_not_a_table_stops_with_exit_code_4(
    web: FakeWeb, data: object
) -> None:
    """The command does not guess the rows of a strange answer."""
    web.add(CDX, json_answer(data))

    assert_bad_answer(*wayback("example.com"))


@pytest.mark.parametrize(
    "data",
    [
        [],
        {"crawls": []},
        ["CC-MAIN-2008-2009"],
        [{"id": "CC-MAIN-2008-2009", "cdx-api": "https://x/"}],
    ],
)
def test_a_crawl_list_that_cannot_be_read_stops_with_exit_code_4(
    web: FakeWeb, data: object
) -> None:
    """Each crawl needs its ID, its index and its dates."""
    web.add(COLLINFO, json_answer(data))

    assert_bad_answer(*commoncrawl("vine.co/"))


def test_an_index_line_that_is_not_an_object_fails_the_crawl(web: FakeWeb) -> None:
    """A line of JSON that is not an object is not a capture."""
    web.add(COLLINFO, collinfo())
    web.add(index(OLD), httpx.Response(200, content=b'["a"]\n'))

    assert_bad_answer(*commoncrawl("vine.co/", "--crawl", OLD))


def test_empty_lines_of_the_index_are_not_captures(web: FakeWeb) -> None:
    """The index can end its answer with an empty line."""
    web.add(COLLINFO, collinfo())
    answer = lines(line("20080601000000"))
    web.add(index(OLD), httpx.Response(200, content=answer.content + b"\n\n"))

    code, envelope = commoncrawl("geocities.com/Area51/", "--crawl", OLD)

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["count"] == 1


def test_a_prefix_with_no_pages_gives_no_captures(web: FakeWeb) -> None:
    """A 404 for the number of pages means that the crawl has no captures."""
    web.add(COLLINFO, collinfo())
    web.add(index(OLD), json_answer({"message": "No Captures"}, status=404))

    code, envelope = commoncrawl("vine.co/", "--crawl", OLD, "--match", "domain")

    assert code == 0
    assert len(web.to(index(OLD))) == 1
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["captures"] == []


def test_a_page_count_that_is_not_a_number_fails_the_crawl(web: FakeWeb) -> None:
    """The command does not guess the number of pages."""
    web.add(COLLINFO, collinfo())
    web.add(index(OLD), json_answer({"blocks": 3}))

    assert_bad_answer(*commoncrawl("vine.co/", "--crawl", OLD, "--match", "host"))


def test_with_out_and_no_capture_the_file_of_the_user_stays(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The command never removes a file that it did not write."""
    web.add(AVAILABLE, json_answer({"archived_snapshots": {}}))
    web.add(CDX, json_answer([]))
    out = tmp_path / "mine.html"
    out.write_text("keep", encoding="utf-8")

    code, _envelope = wayback("example.com", "--get", "2005", "--out", str(out))

    assert code == 0
    assert out.read_text(encoding="utf-8") == "keep"
