"""Answers of the archives that the commands cannot read, and rare cases."""

import json
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.toolkit.commands.test_commoncrawl import (
    COLLINFO,
    common_crawl,
    index,
    lines_of,
    no_captures,
    one_page,
)
from tests.toolkit.commands.test_commoncrawl import run as commoncrawl
from tests.toolkit.commands.test_wayback import AVAILABLE, CDX, PLAYBACK
from tests.toolkit.commands.test_wayback import run as wayback
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import answer as recorded
from tests.toolkit.recorders.common_crawl import GNU, NO_DOMAIN, NO_PAGE, OLD

CRAWLS_OF_2013_AND_2014 = (
    "CC-MAIN-2013-20",
    "CC-MAIN-2013-48",
    "CC-MAIN-2014-10",
    "CC-MAIN-2014-15",
    "CC-MAIN-2014-23",
)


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
    """Each crawl needs its ID, its index and its dates.

    The test makes the lists by hand, because the service does not give them.
    """
    web.add(COLLINFO, json_answer(data))

    assert_bad_answer(*commoncrawl(GNU))


def ndjson(*rows: object) -> httpx.Response:
    """Give an index answer with one JSON value on each line."""
    body = "".join(json.dumps(row) + "\n" for row in rows)
    return httpx.Response(
        200, content=body.encode(), headers={"Content-Type": "text/x-ndjson"}
    )


def test_an_index_line_that_is_not_an_object_fails_the_crawl(web: FakeWeb) -> None:
    """A line of JSON that is not an object is not a capture.

    The test makes the line by hand, because the service does not give it.
    """
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(OLD), one_page(), ndjson(["a"]))

    assert_bad_answer(*commoncrawl(GNU, "--crawl", OLD))


def test_empty_lines_of_the_index_are_not_captures(web: FakeWeb) -> None:
    """The index can end its answer with an empty line.

    The test adds the empty lines by hand, because the recorded answer has none.
    """
    web.add(COLLINFO, common_crawl("collinfo"))
    recorded_lines = common_crawl("index-gnu-2008")
    web.add(
        index(OLD),
        one_page(),
        httpx.Response(
            200,
            content=recorded_lines.content + b"\n\n",
            headers=recorded_lines.headers,
        ),
    )

    code, envelope = commoncrawl(GNU, "--crawl", OLD)

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["count"] == len(lines_of("index-gnu-2008"))


def test_a_prefix_with_no_pages_gives_no_captures(web: FakeWeb) -> None:
    """The index gives 0 pages for a domain with no captures, and no page query."""
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(OLD), common_crawl("index-pages-none"))

    code, envelope = commoncrawl(NO_DOMAIN, "--crawl", OLD, "--match", "domain")

    assert code == 0
    assert len(web.to(index(OLD))) == 1
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["captures"] == []


def test_a_404_for_the_number_of_pages_gives_no_captures(web: FakeWeb) -> None:
    """A 404 for the number of pages means that the crawl has no captures.

    The test gives the recorded 404 of a page query, because the service gave
    0 pages and not a 404 for a domain with no captures.
    """
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(OLD), common_crawl("index-none"))

    code, envelope = commoncrawl(NO_DOMAIN, "--crawl", OLD, "--match", "domain")

    assert code == 0
    assert len(web.to(index(OLD))) == 1
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["captures"] == []


def test_a_page_count_that_is_not_a_number_fails_the_crawl(web: FakeWeb) -> None:
    """The command does not guess the number of pages.

    The test makes the answer by hand, because the service does not give it.
    """
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(OLD), json_answer({"blocks": 3}))

    assert_bad_answer(*commoncrawl(GNU, "--crawl", OLD, "--match", "host"))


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


def crawl_options(*crawls: str) -> list[str]:
    """Give a `--crawl` option for each crawl."""
    return [option for crawl in crawls for option in ("--crawl", crawl)]


def test_the_loop_stops_after_three_crawls_fail_one_after_the_other(
    web: FakeWeb,
) -> None:
    """An index that fails for each query does not keep the command for hours.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    first, *failing, last = CRAWLS_OF_2013_AND_2014
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(first), no_captures())
    for crawl in failing:
        web.add(index(crawl), *[html_answer(504)] * 5)

    code, envelope = commoncrawl(NO_PAGE, *crawl_options(*CRAWLS_OF_2013_AND_2014))

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["crawls_failed"] == failing
    assert result["crawls_not_searched"] == [last]
    assert web.to(index(last)) == []
    assert last in str(envelope["warnings"])


def test_a_crawl_that_answers_starts_the_count_of_failures_again(
    web: FakeWeb,
) -> None:
    """Only failures one after the other stop the loop.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    answering = CRAWLS_OF_2013_AND_2014[2]
    web.add(COLLINFO, common_crawl("collinfo"))
    for crawl in CRAWLS_OF_2013_AND_2014:
        if crawl != answering:
            web.add(index(crawl), *[html_answer(504)] * 5)
    web.add(index(answering), no_captures())

    code, envelope = commoncrawl(NO_PAGE, *crawl_options(*CRAWLS_OF_2013_AND_2014))

    assert code == 0
    result = envelope["result"]
    assert isinstance(result, dict)
    assert result["crawls_searched"] == [answering]
    assert result["crawls_not_searched"] == []


def test_a_bad_crawl_list_is_not_kept_in_the_cache(web: FakeWeb) -> None:
    """The next call reads the list again, and does not fail for 7 days.

    The test makes the empty list by hand, because the service does not give it.
    """
    web.add(COLLINFO, json_answer([]), common_crawl("collinfo"))
    web.add(index(OLD), no_captures())

    first, _envelope = commoncrawl(NO_PAGE, "--crawl", OLD)
    second, _envelope = commoncrawl(NO_PAGE, "--crawl", OLD)

    assert first == ServiceFailedError.exit_code
    assert second == 0


@pytest.mark.parametrize(
    "fields",
    [{"offset": "x"}, {"length": ""}, {"timestamp": None}, {"timestamp": "2008"}],
)
def test_an_index_line_with_bad_values_fails_the_crawl(
    web: FakeWeb, fields: dict[str, object]
) -> None:
    """A capture needs a full timestamp, an offset and a length.

    The test changes a recorded line by hand, because the service does not give
    these values.
    """
    web.add(COLLINFO, common_crawl("collinfo"))
    web.add(index(OLD), one_page(), ndjson({**lines_of("index-gnu-2008")[0], **fields}))

    assert_bad_answer(*commoncrawl(GNU, "--crawl", OLD))
