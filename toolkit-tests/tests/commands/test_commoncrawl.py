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
    RateLimitedError,
    ServiceFailedError,
)

from tests.fake_web import FakeWeb, html_answer, json_answer, rows_of

INDEX = "index.commoncrawl.org/"
COLLINFO = "index.commoncrawl.org/collinfo.json"
OLD, MIDDLE, NEW = "CC-MAIN-2008-2009", "CC-MAIN-2012", "CC-MAIN-2016-07"
CRAWLS = {
    NEW: ("2016-02-05T00:00:00", "2016-02-16T00:00:00"),
    MIDDLE: ("2012-01-27T00:00:00", "2012-06-05T00:00:00"),
    OLD: ("2008-05-09T05:37:12", "2009-01-09T20:58:29"),
}
EIGHT_DAYS = 8 * 24 * 3600


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with the list of crawls, newest first as the server gives it."""
    fake = FakeWeb.install(monkeypatch, tmp_path / "state")
    fake.add(COLLINFO, collinfo())
    return fake


def collinfo() -> httpx.Response:
    """Give the list of crawls."""
    return json_answer(
        [
            {
                "id": crawl,
                "name": crawl,
                "cdx-api": f"https://index.commoncrawl.org/{crawl}-index",
                "from": first,
                "to": last,
            }
            for crawl, (first, last) in CRAWLS.items()
        ]
    )


def index(crawl: str) -> str:
    """Give the route of the index of one crawl."""
    return f"{INDEX}{crawl}-index"


def line(
    timestamp: str, url: str = "http://www.geocities.com/Area51/"
) -> dict[str, object]:
    """Give one line of the index."""
    return {
        "urlkey": "com,geocities)/area51",
        "timestamp": timestamp,
        "url": url,
        "mime": "text/html",
        "status": "200",
        "digest": "D",
        "length": "300",
        "offset": "1000",
        "filename": f"crawl-002/{timestamp[:4]}/a.arc.gz",
    }


def lines(*rows: dict[str, object]) -> httpx.Response:
    """Give an index answer: one JSON object on each line."""
    body = "".join(json.dumps(row) + "\n" for row in rows)
    return httpx.Response(
        200, content=body.encode(), headers={"Content-Type": "text/x-ndjson"}
    )


def no_captures() -> httpx.Response:
    """Give the 404 of the index for a page with no captures."""
    return json_answer({"message": "No Captures found for: x"}, status=404)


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
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(index(MIDDLE), no_captures())
    web.add(index(NEW), lines(line("20160210000000")))

    code, envelope = run("geocities.com/Area51/")

    assert code == 0
    result = result_of(envelope)
    assert result["crawls_searched"] == [OLD, MIDDLE, NEW]
    assert result["crawls_failed"] == []
    assert result["captures"] == [
        {
            "crawl": OLD,
            "timestamp": "20080601000000",
            "url": "http://www.geocities.com/Area51/",
            "mime": "text/html",
            "status": "200",
            "filename": "crawl-002/2008/a.arc.gz",
            "offset": 1000,
            "length": 300,
        },
        {
            "crawl": NEW,
            "timestamp": "20160210000000",
            "url": "http://www.geocities.com/Area51/",
            "mime": "text/html",
            "status": "200",
            "filename": "crawl-002/2016/a.arc.gz",
            "offset": 1000,
            "length": 300,
        },
    ]


def test_the_loop_stops_at_the_limit(web: FakeWeb) -> None:
    """The newer crawls get no query when the limit is full."""
    web.add(index(OLD), lines(line("20080601000000"), line("20080602000000")))

    _code, envelope = run("geocities.com/Area51/", "--limit", "2")

    assert result_of(envelope)["crawls_searched"] == [OLD]
    assert web.to(index(MIDDLE)) == []
    assert web.to(index(OLD))[0].url.params["limit"] == "2"


def test_the_range_of_years_selects_the_crawls(web: FakeWeb) -> None:
    """Trap: another tool ignored the range, so the range must limit the queries."""
    web.add(index(MIDDLE), lines(line("20120301000000")))

    _code, envelope = run("geocities.com/Area51/", "--from", "2010", "--to", "2013")

    assert result_of(envelope)["crawls_searched"] == [MIDDLE]
    assert web.to(index(OLD)) == []
    assert web.to(index(NEW)) == []


def test_a_crawl_option_selects_only_that_crawl(web: FakeWeb) -> None:
    """The user can name crawls, and the order is still the oldest first."""
    web.add(index(OLD), no_captures())
    web.add(index(NEW), no_captures())

    _code, envelope = run("vine.co/", "--crawl", NEW, "--crawl", OLD)

    assert result_of(envelope)["crawls_searched"] == [OLD, NEW]


def test_each_index_query_is_a_paged_query(web: FakeWeb) -> None:
    """Trap: a query can give 504 again and again where the paged query passes."""
    for crawl in CRAWLS:
        web.add(index(crawl), no_captures())

    run("vine.co/")

    assert [request.url.params["page"] for request in web.to(INDEX + "CC")] == [
        "0",
        "0",
        "0",
    ]


def test_a_prefix_query_reads_each_page_of_the_index(web: FakeWeb) -> None:
    """The number of pages comes first, then each page in turn."""
    web.add(
        index(OLD),
        json_answer({"pages": 2, "pageSize": 5, "blocks": 7}),
        lines(line("20080601000000")),
        lines(line("20080602000000")),
    )

    _code, envelope = run("geocities.com/Area51/", "--match", "prefix", "--crawl", OLD)

    sent = [request.url.params for request in web.to(index(OLD))]
    assert sent[0]["showNumPages"] == "true"
    assert sent[0]["matchType"] == "prefix"
    assert [params["page"] for params in sent[1:]] == ["0", "1"]
    timestamps = [row["timestamp"] for row in rows_of(envelope, "captures")]
    assert timestamps == ["20080601000000", "20080602000000"]


def test_a_404_means_no_captures_and_not_an_error(web: FakeWeb) -> None:
    """Trap: the index gives 404 for a page that it does not have."""
    for crawl in CRAWLS:
        web.add(index(crawl), no_captures())

    code, envelope = run("never.example/")

    assert code == 0
    assert rows_of(envelope, "captures") == []
    assert result_of(envelope)["crawls_failed"] == []
    assert envelope["summary"] == "no captures of never.example/ in 3 crawls"


def test_a_504_at_10_seconds_often_passes_on_retry(web: FakeWeb) -> None:
    """Trap: the time limit of the index server gives 504, and a retry passes."""
    web.add(index(OLD), html_answer(504), lines(line("20080601000000")))

    code, envelope = run("geocities.com/Area51/", "--crawl", OLD)

    assert code == 0
    assert len(rows_of(envelope, "captures")) == 1
    assert web.waits == [2.0]


def test_the_filters_use_the_common_crawl_names(web: FakeWeb) -> None:
    """Trap: the names are `status:` and `mime:`, not the Wayback names."""
    web.add(index(OLD), no_captures())

    run("vine.co/", "--crawl", OLD, "--mime", "text/html", "--status", "200")

    filters = web.to(index(OLD))[0].url.params.get_list("filter")
    assert filters == ["mime:text/html", "status:200"]


def test_failed_crawls_are_named_and_the_others_still_count(web: FakeWeb) -> None:
    """The command gives the results of the other crawls, with a warning."""
    web.add(index(OLD), *[html_answer(504)] * 5)
    web.add(index(MIDDLE), lines(line("20120301000000")))
    web.add(index(NEW), no_captures())

    code, envelope = run("geocities.com/Area51/")

    assert code == 0
    result = result_of(envelope)
    assert result["crawls_failed"] == [OLD]
    assert result["crawls_searched"] == [MIDDLE, NEW]
    assert OLD in str(envelope["warnings"])


def test_when_each_crawl_fails_the_exit_code_is_4(web: FakeWeb) -> None:
    """With no answer from any crawl, there is no result to give."""
    web.add(index(OLD), *[html_answer(504)] * 5)

    code, envelope = run("vine.co/", "--crawl", OLD)

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "each_crawl_failed"


def test_an_html_page_in_place_of_the_lines_is_a_failed_crawl(web: FakeWeb) -> None:
    """The command checks each line before it uses it."""
    web.add(index(OLD), html_answer(200))

    code, _envelope = run("vine.co/", "--crawl", OLD)

    assert code == ServiceFailedError.exit_code


def test_a_rate_limit_keeps_the_captures_of_the_crawls_before(web: FakeWeb) -> None:
    """Exit code 5 comes with the partial result."""
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(index(MIDDLE), httpx.Response(429, headers={"Retry-After": "900"}))

    code, envelope = run("geocities.com/Area51/")

    assert code == RateLimitedError.exit_code
    partial = result_of(envelope)
    assert partial["crawls_searched"] == [OLD]
    assert len(rows_of(envelope, "captures")) == 1


def test_each_request_is_paced_for_its_host(web: FakeWeb) -> None:
    """The index has an interval of 1 s."""
    web.add(index(OLD), no_captures())

    run("vine.co/", "--crawl", OLD)

    assert ("index.commoncrawl.org", 1) in web.paced


def test_the_list_of_crawls_is_kept_for_7_days(web: FakeWeb, tmp_path: Path) -> None:
    """A second call reads the cache, and a cache of 8 days is read again."""
    web.add(index(OLD), no_captures(), no_captures(), no_captures())
    web.add(COLLINFO, collinfo())

    run("vine.co/", "--crawl", OLD)
    run("vine.co/", "--crawl", OLD)
    cache = tmp_path / "state" / "cache" / "collinfo.json"
    old = time.time() - EIGHT_DAYS
    os.utime(cache, (old, old))
    run("vine.co/", "--crawl", OLD)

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
    web.add(index(OLD), lines(line("20080601000000")))

    result = CliRunner().invoke(
        main, ["commoncrawl", "geocities.com/Area51/", "--crawl", OLD]
    )

    assert result.stdout.splitlines() == [
        "1 capture of geocities.com/Area51/ in 1 crawl:",
        f"{OLD} 20080601000000 200 text/html http://www.geocities.com/Area51/",
    ]
