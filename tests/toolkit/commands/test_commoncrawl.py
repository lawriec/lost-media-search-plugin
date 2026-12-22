"""The command `lmt commoncrawl`: the captures of a page in the Common Crawl index."""

import json
import os
import time
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
)

from tests.toolkit.fake_web import FakeWeb, html_answer, rows_of
from tests.toolkit.recorded import answer
from tests.toolkit.recorders.common_crawl import (
    BORDER,
    FIRST_PAGE_CAPTURES,
    GNU,
    LATER,
    LATER_MIME,
    LATER_PREFIX,
    LIMIT,
    MIDDLE,
    NO_PAGE,
    OLD,
    PREFIX,
    PREFIX_FILTERS,
)

INDEX = "index.commoncrawl.org/"
COLLINFO = "index.commoncrawl.org/collinfo.json"
EIGHT_DAYS = 8 * 24 * 3600
GNU_CRAWLS = {OLD: "index-gnu-2008", MIDDLE: "index-gnu-2009", LATER: "index-gnu-2012"}


def common_crawl(name: str) -> httpx.Response:
    """Give a recorded answer of Common Crawl."""
    return answer(f"common-crawl/{name}")


def lines_of(name: str) -> list[dict[str, object]]:
    """Give the lines of a recorded index answer: one JSON object on each line."""
    return [json.loads(text) for text in common_crawl(name).text.splitlines()]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with the recorded list of crawls."""
    fake = FakeWeb.install(monkeypatch, tmp_path / "state")
    fake.add(COLLINFO, common_crawl("collinfo"))
    return fake


def index(crawl: str) -> str:
    """Give the route of the index of one crawl."""
    return f"{INDEX}{crawl}-index"


def add_gnu(web: FakeWeb, *crawls: str) -> None:
    """Add the number of pages and the captures of the GNU home page in each crawl."""
    for crawl in crawls:
        web.add(index(crawl), one_page(), common_crawl(GNU_CRAWLS[crawl]))


def one_page() -> httpx.Response:
    """Give the recorded number of pages of an address with captures on one page."""
    return common_crawl("index-gnu-pages")


def add_prefix(web: FakeWeb) -> None:
    """Add the number of pages and the two pages of the prefix query of 2008."""
    web.add(
        index(OLD),
        common_crawl("index-pages"),
        common_crawl("index-page-0"),
        common_crawl("index-page-1"),
    )


def no_captures() -> httpx.Response:
    """Give the recorded answer of the index for an address with no captures."""
    return common_crawl("index-none-pages")


def run(*args: str) -> tuple[int, dict[str, object]]:
    """Run `lmt commoncrawl` with --json, and give the exit code and the envelope."""
    result = CliRunner().invoke(main, ["commoncrawl", *args, "--json"])
    return result.exit_code, json.loads(result.stdout)


def result_of(envelope: dict[str, object]) -> dict[str, object]:
    """Give the result of an envelope."""
    result = envelope["result"]
    assert isinstance(result, dict)
    return result


def test_the_list_loops_over_each_crawl_from_the_oldest(web: FakeWeb) -> None:
    """Trap: a dead site is only in old crawls, so each crawl in the range counts."""
    add_gnu(web, OLD, MIDDLE, LATER)

    code, envelope = run(GNU, "--to", "2012")

    assert code == 0
    result = result_of(envelope)
    assert result["crawls_searched"] == [OLD, MIDDLE, LATER]
    assert result["crawls_failed"] == []
    captures = rows_of(envelope, "captures")
    assert [(row["crawl"], row["timestamp"]) for row in captures] == [
        (crawl, line["timestamp"])
        for crawl, name in GNU_CRAWLS.items()
        for line in lines_of(name)
    ]
    assert captures[0] == {
        "crawl": OLD,
        "timestamp": "20080513121136",
        "url": "http://www.gnu.org/home.fr.html",
        "mime": "text/html",
        "status": "200",
        "filename": "crawl-001/2008/06/25/9/1214441694763_9.arc.gz",
        "offset": 46747870,
        "length": 8048,
    }


def test_the_loop_stops_at_the_limit(web: FakeWeb) -> None:
    """The newer crawls get no query when the limit is full."""
    add_gnu(web, OLD)
    limit = str(len(lines_of("index-gnu-2008")))

    _code, envelope = run(GNU, "--to", "2012", "--limit", limit)

    assert result_of(envelope)["crawls_searched"] == [OLD]
    assert web.to(index(MIDDLE)) == []
    assert web.to(index(OLD))[1].url.params["limit"] == limit


def test_the_range_of_years_selects_the_crawls(web: FakeWeb) -> None:
    """Trap: another tool ignored the range, so the range must limit the queries."""
    add_gnu(web, LATER)

    _code, envelope = run(GNU, "--from", "2011", "--to", "2012")

    assert result_of(envelope)["crawls_searched"] == [LATER]
    assert web.to(index(OLD)) == []
    assert web.to(index(MIDDLE)) == []


def test_a_crawl_option_selects_only_that_crawl(web: FakeWeb) -> None:
    """The user can name crawls, and the order is still the oldest first."""
    add_gnu(web, OLD, LATER)

    _code, envelope = run(GNU, "--crawl", LATER, "--crawl", OLD)

    assert result_of(envelope)["crawls_searched"] == [OLD, LATER]
    assert web.to(index(MIDDLE)) == []


def test_each_index_query_is_a_paged_query(web: FakeWeb) -> None:
    """Trap: a query can give 504 again and again where the paged query passes."""
    add_gnu(web, OLD, MIDDLE, LATER)

    run(GNU, "--to", "2012")

    sent = [request.url.params for request in web.to(INDEX + "CC")]
    assert [params.get("page") for params in sent] == [None, "0"] * 3
    assert [params.get("showNumPages") for params in sent] == ["true", None] * 3


def test_an_exact_query_reads_each_page_of_the_index(web: FakeWeb) -> None:
    """Trap: the captures of one address can start on the second page.

    The address is the first line of a block of the index, and the index counts
    the block before it also.
    """
    web.add(
        index(OLD),
        common_crawl("index-border-pages"),
        common_crawl("index-border-page-0"),
        common_crawl("index-border-page-1"),
    )

    code, envelope = run(BORDER, "--crawl", OLD)

    assert code == 0
    assert common_crawl("index-border-page-0").status_code == httpx.codes.NOT_FOUND
    assert [row["timestamp"] for row in rows_of(envelope, "captures")] == [
        line["timestamp"] for line in lines_of("index-border-page-1")
    ]


def test_a_prefix_query_reads_each_page_of_the_index(web: FakeWeb) -> None:
    """The number of pages comes first, then each page in turn.

    The second page asks only for the rest of the limit.
    """
    add_prefix(web)

    _code, envelope = run(
        PREFIX,
        "--match",
        "prefix",
        "--crawl",
        OLD,
        "--mime",
        "text/html",
        "--status",
        "301",
    )

    sent = [request.url.params for request in web.to(index(OLD))]
    assert sent[0]["showNumPages"] == "true"
    assert sent[0]["matchType"] == "prefix"
    assert [params["page"] for params in sent[1:]] == ["0", "1"]
    assert sent[2]["limit"] == str(LIMIT - FIRST_PAGE_CAPTURES)
    timestamps = [row["timestamp"] for row in rows_of(envelope, "captures")]
    assert timestamps == [
        line["timestamp"]
        for name in ("index-page-0", "index-page-1")
        for line in lines_of(name)
    ]


def test_a_filtered_query_continues_after_a_page_with_no_match(web: FakeWeb) -> None:
    """Trap: the number of pages does not depend on the filters.

    The first page is a 404 when no capture on it agrees with the filters, and
    the matches are on a later page.
    """
    web.add(
        index(OLD),
        common_crawl("index-later-pages"),
        common_crawl("index-later-page-0"),
        common_crawl("index-later-page-1"),
    )

    code, envelope = run(
        LATER_PREFIX, "--match", "prefix", "--crawl", OLD, "--mime", LATER_MIME
    )

    assert code == 0
    assert common_crawl("index-later-page-0").status_code == httpx.codes.NOT_FOUND
    assert [row["url"] for row in rows_of(envelope, "captures")] == [
        line["url"] for line in lines_of("index-later-page-1")
    ]


def test_a_404_means_no_captures_and_not_an_error(web: FakeWeb) -> None:
    """Trap: the index gives 404 for a page with no capture that agrees.

    The test puts the recorded number of pages of another address before the
    404, because this address has 0 pages, and then the command asks for none.
    """
    for crawl in (OLD, MIDDLE, LATER):
        web.add(index(crawl), one_page(), common_crawl("index-none"))

    code, envelope = run(NO_PAGE, "--to", "2012")

    assert code == 0
    assert rows_of(envelope, "captures") == []
    assert result_of(envelope)["crawls_failed"] == []
    assert envelope["summary"] == f"no captures of {NO_PAGE} in 3 crawls"


def test_a_504_at_10_seconds_often_passes_on_retry(web: FakeWeb) -> None:
    """Trap: the time limit of the index server gives 504, and a retry passes.

    The test makes the 504 answer by hand, because the service gives it at random.
    """
    web.add(index(OLD), html_answer(504))
    add_gnu(web, OLD)

    code, envelope = run(GNU, "--crawl", OLD)

    assert code == 0
    assert len(rows_of(envelope, "captures")) == len(lines_of("index-gnu-2008"))
    assert web.waits == [2.0]


def reset() -> httpx.Response:
    """Give the 400 of the index when its own storage closes the connection."""
    text = (
        "Error: ('Connection aborted.', "
        "ConnectionResetError(104, 'Connection reset by peer'))"
    )
    return httpx.Response(400, text=text)


def test_a_400_for_a_closed_connection_passes_on_retry(web: FakeWeb) -> None:
    """Trap: the index gives a temporary error of its storage as a 400.

    It can come for the number of pages and for a page. The test makes the 400
    answers by hand, with the text of the service, because the service gives them
    at random.
    """
    web.add(index(OLD), reset(), one_page(), reset(), common_crawl("index-gnu-2008"))

    code, envelope = run(GNU, "--crawl", OLD)

    assert code == 0
    assert len(rows_of(envelope, "captures")) == len(lines_of("index-gnu-2008"))
    assert web.waits == [2.0, 2.0]


def test_another_400_is_not_sent_again(web: FakeWeb) -> None:
    """A query that the index refuses gets the same answer again.

    The test makes the answer by hand, because the command sends no such query.
    """
    web.add(index(OLD), httpx.Response(400, text="Error: Page 7 invalid"))

    code, _envelope = run(GNU, "--crawl", OLD)

    assert code == ServiceFailedError.exit_code
    assert web.waits == []


def test_the_filters_use_the_common_crawl_names(web: FakeWeb) -> None:
    """Trap: the names are `status:` and `mime:`, not the Wayback names."""
    add_prefix(web)

    run(
        PREFIX,
        "--match",
        "prefix",
        "--crawl",
        OLD,
        "--mime",
        "text/html",
        "--status",
        "301",
    )

    for request in web.to(index(OLD)):
        assert request.url.params.get_list("filter") == PREFIX_FILTERS


def test_failed_crawls_are_named_and_the_others_still_count(web: FakeWeb) -> None:
    """The command gives the results of the other crawls, with a warning.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    web.add(index(OLD), *[html_answer(504)] * 5)
    add_gnu(web, MIDDLE, LATER)

    code, envelope = run(GNU, "--to", "2012")

    assert code == 0
    result = result_of(envelope)
    assert result["crawls_failed"] == [OLD]
    assert result["crawls_searched"] == [MIDDLE, LATER]
    assert OLD in str(envelope["warnings"])


def test_when_each_crawl_fails_the_exit_code_is_4(web: FakeWeb) -> None:
    """With no answer from any crawl, there is no result to give.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    web.add(index(OLD), *[html_answer(504)] * 5)

    code, envelope = run(GNU, "--crawl", OLD)

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "each_crawl_failed"


def test_a_dead_proxy_stops_at_the_first_crawl(web: FakeWeb) -> None:
    """The proxy is on the way to each crawl, so the next one cannot help."""
    message = "the proxy does not answer."
    web.add(
        index(OLD),
        NetworkBlockedError(
            message, not_done="x.", next_step="start the proxy.", code="dead_proxy"
        ),
    )

    code, envelope = run(GNU, "--to", "2012")

    assert code == NetworkBlockedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "dead_proxy"


def test_an_html_page_in_place_of_the_lines_is_a_failed_crawl(web: FakeWeb) -> None:
    """The command checks each line before it uses it.

    The test makes the HTML page by hand, because the service gives it rarely.
    """
    web.add(index(OLD), one_page(), html_answer(200))

    code, _envelope = run(GNU, "--crawl", OLD)

    assert code == ServiceFailedError.exit_code


def test_a_rate_limit_keeps_the_captures_of_the_crawls_before(web: FakeWeb) -> None:
    """Exit code 5 comes with the partial result.

    The test makes the 429 answer by hand, because the service gives it rarely.
    """
    add_gnu(web, OLD)
    web.add(index(MIDDLE), httpx.Response(429, headers={"Retry-After": "900"}))

    code, envelope = run(GNU, "--to", "2012")

    assert code == RateLimitedError.exit_code
    partial = result_of(envelope)
    assert partial["crawls_searched"] == [OLD]
    assert len(rows_of(envelope, "captures")) == len(lines_of("index-gnu-2008"))


def test_each_request_is_paced_for_its_host(web: FakeWeb) -> None:
    """The index has an interval of 1 s."""
    web.add(index(OLD), no_captures())

    run(NO_PAGE, "--crawl", OLD)

    assert ("index.commoncrawl.org", 1) in web.paced


def test_the_list_of_crawls_is_kept_for_7_days(web: FakeWeb, tmp_path: Path) -> None:
    """A second call reads the cache, and a cache of 8 days is read again."""
    web.add(index(OLD), no_captures(), no_captures(), no_captures())
    web.add(COLLINFO, common_crawl("collinfo"))

    run(NO_PAGE, "--crawl", OLD)
    run(NO_PAGE, "--crawl", OLD)
    cache = tmp_path / "state" / "cache" / "collinfo.json"
    old = time.time() - EIGHT_DAYS
    os.utime(cache, (old, old))
    run(NO_PAGE, "--crawl", OLD)

    assert [request.url.path for request in web.to(COLLINFO)] == [
        "/collinfo.json",
        "/collinfo.json",
    ]


@pytest.mark.parametrize(
    "args",
    [
        ("--crawl", "CC-MAIN-1999-01"),
        ("--crawl", OLD, "--from", "2008"),
        ("--from", "2013", "--to", "2010"),
        ("--from", "2030"),
        ("--text",),
        ("--out", "page.html"),
        ("--get", "2008", "--limit", "5"),
        ("--get", "2008", "--from", "2008"),
    ],
)
def test_inputs_that_cannot_work_are_a_usage_error(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The command sends no index query, and the exit code is 2."""
    code, envelope = run("vine.co/", *args)

    assert code == InvalidInputError.exit_code
    assert envelope["ok"] is False
    assert web.to(INDEX + "CC") == []


def test_the_plain_text_gives_one_line_for_each_capture(web: FakeWeb) -> None:
    """A person sees the crawl, the time, the status, the type and the URL."""
    add_gnu(web, OLD)

    result = CliRunner().invoke(main, ["commoncrawl", GNU, "--crawl", OLD])

    assert result.stdout.splitlines() == [
        f"3 captures of {GNU} in 1 crawl:",
        f"{OLD} 20080513121136 200 text/html http://www.gnu.org/home.fr.html",
        f"{OLD} 20080704065823 200 text/html http://gnu.org/home.fr.html",
        f"{OLD} 20081120193848 200 text/html http://www.gnu.org./home.fr.html",
    ]
