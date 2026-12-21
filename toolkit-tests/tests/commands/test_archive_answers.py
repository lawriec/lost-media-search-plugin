"""Answers of the archives that the commands cannot read, and rare cases."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.commands.test_commoncrawl import COLLINFO, OLD, collinfo, index, line, lines
from tests.commands.test_commoncrawl import run as commoncrawl
from tests.commands.test_wayback import AVAILABLE, CDX, PLAYBACK
from tests.commands.test_wayback import run as wayback
from tests.fake_web import FakeWeb, html_answer, json_answer
from tests.recorded import answer as recorded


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
    """The command does not guess the rows of a strange answer.

    The test makes the answers by hand, because the service does not give them.
    """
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
    web.add(AVAILABLE, recorded("wayback-machine/available-none"))
    web.add(CDX, recorded("wayback-machine/cdx-empty"))
    out = tmp_path / "mine.html"
    out.write_text("keep", encoding="utf-8")

    code, _envelope = wayback("example.com", "--get", "2005", "--out", str(out))

    assert code == 0
    assert out.read_text(encoding="utf-8") == "keep"


def test_with_out_the_last_route_with_no_capture_keeps_the_file_of_the_user(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A 404 with no capture does not replace or remove the file at --out.

    The test makes the 504 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, recorded("wayback-machine/available-none"))
    web.add(CDX, *[html_answer(504)] * 5)
    web.add(PLAYBACK, recorded("wayback-machine/playback-no-capture"))
    out = tmp_path / "mine.html"
    out.write_text("keep", encoding="utf-8")

    code, envelope = wayback("example.com", "--get", "2005", "--out", str(out))

    assert code == 0
    assert envelope["result"] is None
    assert out.read_text(encoding="utf-8") == "keep"
    assert [path.name for path in tmp_path.iterdir() if path.is_file()] == [out.name]


def test_an_error_during_get_leaves_no_file(web: FakeWeb) -> None:
    """After a failed download, the files of the investigation have no new file.

    The test makes the 503 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, recorded("wayback-machine/available-none"))
    web.add(CDX, recorded("wayback-machine/cdx-closest"))
    web.add(PLAYBACK, *[html_answer(503)] * 5)

    code, _envelope = wayback("example.com", "--get", "2005")

    assert code == ServiceFailedError.exit_code
    assert not any(Path("files").iterdir())


def many_crawls(count: int) -> httpx.Response:
    """Give a list of crawls, one for each year from 2013."""
    return json_answer(
        [
            {
                "id": f"CC-MAIN-{2013 + number}",
                "cdx-api": f"https://{index(f'CC-MAIN-{2013 + number}')}",
                "from": f"{2013 + number}-01-01T00:00:00",
                "to": f"{2013 + number}-02-01T00:00:00",
            }
            for number in range(count)
        ]
    )


def test_the_loop_stops_after_three_crawls_fail_one_after_the_other(
    web: FakeWeb,
) -> None:
    """An index that fails for each query does not keep the command for hours."""
    web.add(COLLINFO, many_crawls(5))
    web.add(index("CC-MAIN-2013"), lines(line("20130101000000")))
    for year in (2014, 2015, 2016):
        web.add(index(f"CC-MAIN-{year}"), *[html_answer(504)] * 5)

    code, envelope = commoncrawl("vine.co/")

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["crawls_failed"] == ["CC-MAIN-2014", "CC-MAIN-2015", "CC-MAIN-2016"]
    assert result["crawls_not_searched"] == ["CC-MAIN-2017"]
    assert web.to(index("CC-MAIN-2017")) == []
    assert "CC-MAIN-2017" in str(envelope["warnings"])


def test_a_crawl_that_answers_starts_the_count_of_failures_again(
    web: FakeWeb,
) -> None:
    """Only failures one after the other stop the loop."""
    web.add(COLLINFO, many_crawls(5))
    for year in (2013, 2014, 2016, 2017):
        web.add(index(f"CC-MAIN-{year}"), *[html_answer(504)] * 5)
    web.add(index("CC-MAIN-2015"), lines(line("20150101000000")))

    code, envelope = commoncrawl("vine.co/")

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["crawls_searched"] == ["CC-MAIN-2015"]
    assert result["crawls_not_searched"] == []


def test_a_bad_crawl_list_is_not_kept_in_the_cache(web: FakeWeb) -> None:
    """The next call reads the list again, and does not fail for 7 days."""
    web.add(COLLINFO, json_answer([]), collinfo())
    web.add(index(OLD), lines(line("20080601000000")))

    first, _envelope = commoncrawl("vine.co/", "--crawl", OLD)
    second, _envelope = commoncrawl("vine.co/", "--crawl", OLD)

    assert first == ServiceFailedError.exit_code
    assert second == 0


@pytest.mark.parametrize(
    "fields",
    [{"offset": "x"}, {"length": ""}, {"timestamp": None}, {"timestamp": "2008"}],
)
def test_an_index_line_with_bad_values_fails_the_crawl(
    web: FakeWeb, fields: dict[str, object]
) -> None:
    """A capture needs a full timestamp, an offset and a length."""
    web.add(COLLINFO, collinfo())
    web.add(index(OLD), lines({**line("20080601000000"), **fields}))

    assert_bad_answer(*commoncrawl("vine.co/", "--crawl", OLD))
