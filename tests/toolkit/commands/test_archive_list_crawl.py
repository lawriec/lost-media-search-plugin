"""`lmt archive list` with Common Crawl.

`fake_crawls.py` makes the indexes: a real one has too many lines for a test. The list
of crawls is the recorded one.
"""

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

from tests.toolkit.commands.archive_run import (
    CDX,
    passed,
    read,
    reasons,
    run,
    text_of,
    times,
    wayback,
)
from tests.toolkit.fake_crawls import COLLINFO, DATA, FakeCrawls, line
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorded import json_of

ONLY = ("--in", "commoncrawl")
OLD, NEXT, LAST_OLD = "CC-MAIN-2008-2009", "CC-MAIN-2009-2010", "CC-MAIN-2012"
CRAWLS_OF_2013 = ["CC-MAIN-2013-20", "CC-MAIN-2013-48"]
PAGE = "com,a)/"


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host, where each crawl of 2008 to 2012 has one capture."""
    fake = FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state"))
    for crawl, year in ((OLD, "2008"), (NEXT, "2009"), (LAST_OLD, "2012")):
        fake.add(crawl, [[line(PAGE, f"{year}0601000000", "http://a.com/")]])
    return fake


def only(*crawls: str) -> list[str]:
    """Give the options that read only these crawls."""
    return [*ONLY, *(text for crawl in crawls for text in ("--crawl", crawl))]


def every_crawl() -> list[dict[str, str]]:
    """Give the recorded list of crawls, the oldest first."""
    crawls = json_of("common-crawl/collinfo")
    assert isinstance(crawls, list)
    return sorted(crawls, key=lambda crawl: crawl["from"])


def test_the_first_call_reads_one_crawl_of_each_year(crawls: FakeCrawls) -> None:
    """Trap: a dead site is only in old crawls, so the read is over all years.

    The index server gets only the request for the list of crawls.
    """
    result = passed("list", "a.com", *ONLY)

    years = {crawl["from"][:4] for crawl in every_crawl()}
    assert [crawl[8:12] for crawl in read(result)] == sorted(years)
    assert times(result) == [
        "2008-06-01T00:00:00Z",
        "2009-06-01T00:00:00Z",
        "2012-06-01T00:00:00Z",
    ]
    assert result["archives"]["commoncrawl"]["state"] == "more"
    not_read = reasons(result)
    assert len(not_read) == len(every_crawl()) - len(years)
    assert set(not_read.values()) == {"later"}
    hosts = [f"{one.url.host}{one.url.path}" for one in crawls.web.requests]
    assert [host for host in hosts if not host.startswith(DATA)] == [COLLINFO]


def test_a_capture_has_the_shared_fields_and_the_place_of_its_record(
    crawls: FakeCrawls,
) -> None:
    """The fields that only some crawls have are null in the others."""
    crawls.add(
        "CC-MAIN-2024-10",
        [
            [
                line(
                    PAGE,
                    "20240301000000",
                    "https://a.com/",
                    digest="D",
                    mime="unk",
                    mime_detected="text/html",
                    languages="jpn,eng",
                    charset="UTF-8",
                    truncated="length",
                    redirect="https://b.com/",
                )
            ]
        ],
    )

    result = passed("list", "a.com", *only("CC-MAIN-2024-10"))

    assert result["captures"] == [
        {
            "archive": "commoncrawl",
            "timestamp": "2024-03-01T00:00:00Z",
            "url": "https://a.com/",
            "mime": "unk",
            "status": 200,
            "digest": "D",
            "record_size": 900,
            "crawl": "CC-MAIN-2024-10",
            "filename": "crawl-data/file.warc.gz",
            "offset": 100,
            "mime_detected": "text/html",
            "languages": ["jpn", "eng"],
            "charset": "UTF-8",
            "redirect": "https://b.com/",
            "truncated": "length",
            "record_id": None,
        }
    ]
    assert result["archives"]["commoncrawl"] == {
        "state": "complete",
        "count": 1,
        "error": None,
        "crawls_read": [{"id": "CC-MAIN-2024-10", "captures": 1, "addresses": 1}],
        "crawls_not_read": [],
    }


def test_no_capture_names_what_each_archive_covered(crawls: FakeCrawls) -> None:
    """An empty list tells how many crawls the command read and did not read."""
    crawls.web.add(CDX, wayback("cdx-empty"))

    lines, errors = text_of("list", "none.example")

    years = {crawl["from"][:4] for crawl in every_crawl()}
    others = len(every_crawl()) - len(years)
    assert lines[:2] == [
        "0 captures of none.example.",
        "Wayback Machine: 0 captures, complete.",
    ]
    assert lines[2].startswith("Common Crawl: 0 captures, there is more. Crawls: ")
    assert "read (2008 to 20" in lines[2]
    assert f"{others} for a later part" in lines[2]
    assert lines[3].startswith("Next part: lmt archive list --resume ")
    assert "a limit stopped the read of Common Crawl" in errors


def test_the_two_archives_give_one_list_in_the_order_of_the_address(
    crawls: FakeCrawls,
) -> None:
    """The rows of one address stand together, in the order of time."""
    crawls.web.add(CDX, wayback("cdx-one"))
    crawls.add(
        OLD,
        [
            [
                line("com,example)/", "20050601120000", "http://example.com/"),
                line("com,example)/a", "20050101000000", "http://example.com/a"),
            ]
        ],
    )

    result = passed("list", "example.com", "--match", "host", "--from", "2005")

    assert [(row["archive"], row["timestamp"]) for row in result["captures"]] == [
        ("wayback", "2005-06-01T00:54:50Z"),
        ("commoncrawl", "2005-06-01T12:00:00Z"),
        ("wayback", "2005-06-01T23:33:18Z"),
        ("commoncrawl", "2005-01-01T00:00:00Z"),
    ]


@pytest.mark.parametrize(
    ("since", "until", "expected"),
    [("200906", "2012", [NEXT, LAST_OLD]), ("200906", "201001", [NEXT])],
)
def test_the_period_selects_the_crawls_and_their_captures(
    crawls: FakeCrawls, since: str, until: str, expected: list[str]
) -> None:
    """Trap: a crawl can have captures outside the period, and these go out."""
    crawls.add(
        NEXT,
        [[line(PAGE, f"{year}0601000000") for year in ("2008", "2009", "2011")]],
    )

    result = passed("list", "a.com", *ONLY, "--from", since, "--to", until)

    assert read(result) == expected
    assert times(result)[0] == "2009-06-01T00:00:00Z"
    assert "2008-06-01T00:00:00Z" not in times(result)


def test_a_period_with_no_crawl_gives_a_warning(crawls: FakeCrawls) -> None:
    """Common Crawl has no crawl of 2011, and that is not an error."""
    code, envelope = run("list", "a.com", *ONLY, "--from", "2011", "--to", "2011")

    assert code == 0
    assert envelope["result"]["captures"] == []
    assert envelope["warnings"] == ["Common Crawl has no crawl from 2011 to 2011."]
    assert crawls.parts == []


def test_an_open_period_names_its_open_side(crawls: FakeCrawls) -> None:
    """The warning has words for a side with no time."""
    assert crawls.crawls
    _code, before = run("list", "a.com", *ONLY, "--to", "2001")
    _code, after = run("list", "a.com", *ONLY, "--from", "2090")

    assert before["warnings"] == ["Common Crawl has no crawl from the start to 2001."]
    assert after["warnings"] == ["Common Crawl has no crawl from 2090 to now."]


def test_a_crawl_option_reads_only_that_crawl_in_the_order_of_time(
    crawls: FakeCrawls,
) -> None:
    """The user can name crawls, and the oldest one comes first."""
    result = passed("list", "a.com", *only(LAST_OLD, OLD))

    assert read(result) == [OLD, LAST_OLD]
    assert crawls.read() == [OLD, LAST_OLD]
    assert result["archives"]["commoncrawl"]["state"] == "complete"


@pytest.mark.parametrize(
    ("crawl", "hint"),
    [
        ("CC-MAIN-2013-99", "the crawls of 2013 are CC-MAIN-2013-20, CC-MAIN-2013-48."),
        ("CC-MAIN-2011-01", "the crawls are from CC-MAIN-2008-2009 to CC-MAIN-20"),
    ],
)
def test_a_crawl_that_does_not_exist_is_a_usage_error(
    crawls: FakeCrawls, crawl: str, hint: str
) -> None:
    """The message names the crawls of the same year."""
    code, envelope = run("list", "a.com", *only(crawl))

    assert code == InvalidInputError.exit_code
    error = envelope["error"]
    assert crawl in error["message"]
    assert hint in error["next"]
    assert "lmt archive crawls" in error["next"]
    assert crawls.parts == []


def test_the_number_of_crawls_is_the_number_of_the_user(crawls: FakeCrawls) -> None:
    """The first crawls of the years come first, also with a given number."""
    result = passed("list", "a.com", *ONLY, "--max-crawls", "2")

    assert read(result) == [OLD, NEXT]
    assert crawls.read() == [OLD, NEXT]


def test_each_request_is_paced_for_its_host(crawls: FakeCrawls) -> None:
    """The index server gets one request in 1 s, and the data host one in 0.5 s."""
    passed("list", "a.com", *only(OLD))

    assert crawls.web.paced[0] == ("index.commoncrawl.org", 1)
    assert set(crawls.web.paced[1:]) == {("data.commoncrawl.org", 0.5)}


def test_the_filters_work_for_the_rows_of_common_crawl(crawls: FakeCrawls) -> None:
    """The type can be the one of the server or the one that the crawler found."""
    pages = [
        line("com,a)/1.swf", "20240301000000", "http://a.com/1.swf", mime="x/y"),
        line("com,a)/2.swf", "20240301000000", "http://a.com/2.swf", status="404"),
        line("com,a)/3.swf", "20240301000000", "http://a.com/3.swf", languages="jpn"),
        line(
            "com,a)/4.swf",
            "20240301000000",
            "http://a.com/4.swf",
            mime="x/y",
            mime_detected="text/html",
            languages="eng,jpn",
        ),
        line("com,a)/5.gif", "20240301000000", "http://a.com/5.gif", languages="jpn"),
    ]
    crawls.add("CC-MAIN-2024-10", [pages])
    asked = ("list", "a.com", "--match", "host", *only("CC-MAIN-2024-10"))

    def urls(*filters: str) -> list[str]:
        return [row["url"][13:14] for row in passed(*asked, *filters)["captures"]]

    assert urls("--mime", "text/HTML") == ["2", "3", "4", "5"]
    assert urls("--status", "200", "--ext", "swf") == ["1", "3", "4"]
    assert urls("--language", "jpn", "--ext", "swf") == ["3", "4"]


def test_a_crawl_with_no_types_keeps_its_rows_and_a_warning_tells_it(
    crawls: FakeCrawls,
) -> None:
    """Trap: two crawls of 2015 have no status and no type in their index."""
    crawls.add(
        "CC-MAIN-2015-06",
        [[line(PAGE, "20150201000000", mime="", status="")]],
    )

    code, envelope = run(
        "list", "a.com", *only("CC-MAIN-2015-06"), "--status", "200", "--mime", "a/b"
    )

    assert code == 0
    assert times(envelope["result"]) == ["2015-02-01T00:00:00Z"]
    assert "CC-MAIN-2015-06 give no status and no type" in envelope["warnings"][0]


def test_a_crawl_before_the_language_field_is_not_read_for_a_language(
    crawls: FakeCrawls,
) -> None:
    """The crawls before 2018-34 have no field for it, and the result says so."""
    code, envelope = run(
        "list", "a.com", *only(OLD, "CC-MAIN-2024-10"), "--language", "jpn"
    )

    assert code == 0
    assert crawls.read() == ["CC-MAIN-2024-10"]
    assert reasons(envelope["result"]) == {OLD: "no_language"}
    assert "did not read 1 of them" in envelope["warnings"][0]


def test_a_missing_or_damaged_index_fails_only_its_crawl(crawls: FakeCrawls) -> None:
    """The other crawls still count, and the state tells that the read is not full."""
    crawls.crawls[OLD] = {}
    crawls.crawls[NEXT]["cdx-00000.gz"] = b"x"

    code, envelope = run("list", "a.com", *only(OLD, NEXT, LAST_OLD))

    assert code == 0
    result = envelope["result"]
    assert read(result) == [LAST_OLD]
    assert reasons(result) == {OLD: "failed", NEXT: "failed"}
    assert result["archives"]["commoncrawl"]["state"] == "more"
    assert [warning[:32] for warning in envelope["warnings"]] == [
        f"the crawl {OLD} fail",
        f"the crawl {NEXT} fail",
    ]


def test_when_each_crawl_fails_the_exit_code_is_4(crawls: FakeCrawls) -> None:
    """With no answer, the command cannot say that there is no capture."""
    crawls.crawls[OLD] = {}

    code, envelope = run("list", "a.com", *only(OLD))

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "each_crawl_failed"


@pytest.mark.parametrize(
    "fields",
    [{"offset": "x"}, {"length": ""}, {"url": None}, {"filename": None}],
)
def test_a_line_with_no_place_of_its_record_fails_the_crawl(
    crawls: FakeCrawls, fields: dict[str, str | None]
) -> None:
    """A capture needs its address, its file, an offset and a length."""
    key, timestamp, usual = line(PAGE, "20080601000000")
    crawls.add(OLD, [[(key, timestamp, {**usual, **fields})]])

    code, envelope = run("list", "a.com", *only(OLD))

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "each_crawl_failed"


def test_an_address_whose_query_has_another_key_is_still_found(
    crawls: FakeCrawls,
) -> None:
    """Trap: a wrong key looks like no capture.

    The key of the index has a parameter that the toolkit does not expect, so the
    command compares the addresses of the path.
    """
    wanted = "http://a.com/v?b=1&id=X&c=2"
    crawls.add(
        OLD,
        [
            [
                line("com,a)/v?odd", "20080601000000", wanted),
                line("com,a)/v?other", "20080701000000", "http://a.com/v?id=Y"),
            ]
        ],
    )

    result = passed("list", "a.com/v?id=X&c=2&b=1", *only(OLD))

    assert times(result) == ["2008-06-01T00:00:00Z"]


def test_the_exact_key_of_a_query_needs_no_comparison(crawls: FakeCrawls) -> None:
    """The read of the path is only for an address with no line."""
    crawls.add(
        OLD,
        [
            [
                line("com,a)/v?id=x", "20080601000000", "http://a.com/v?id=X"),
                line("com,a)/v?z", "20080701000000", "http://a.com/v?id=X"),
            ]
        ],
    )

    assert times(passed("list", "a.com/v?id=X", *only(OLD))) == ["2008-06-01T00:00:00Z"]


def test_a_path_that_is_too_large_to_compare_gives_one_warning(
    crawls: FakeCrawls,
) -> None:
    """The warning says that the archive can have a capture under another key."""
    many = [[line(f"com,a)/v?{number:03}", "20080601000000")] for number in range(90)]
    for crawl in (OLD, NEXT):
        crawls.add(crawl, many)

    code, envelope = run("list", "a.com/v?id=X", *only(OLD, NEXT))

    assert code == 0
    assert envelope["result"]["captures"] == []
    [warning] = envelope["warnings"]
    assert "no line of Common Crawl has the exact form" in warning


def test_the_later_form_of_an_old_russian_address_is_found(
    crawls: FakeCrawls,
) -> None:
    """Trap: a byte that is not UTF-8 has another form in the later crawls."""
    url = "http://a.com/%C0%E2"
    crawls.add(OLD, [[line("com,a)/%c0%e2", "20080601000000", url)]])
    crawls.add(NEXT, [[line("com,a)/%25c0%25e2", "20090801000000", url)]])

    result = passed("list", "a.com/%C0%E2", *only(OLD, NEXT))

    assert sorted(times(result)) == ["2008-06-01T00:00:00Z", "2009-08-01T00:00:00Z"]


@pytest.mark.parametrize(("status", "waits"), [(403, []), (503, [10.0, 20.0])])
def test_a_refusal_keeps_the_captures_of_the_crawls_before(
    crawls: FakeCrawls, status: int, waits: list[float]
) -> None:
    """Trap: a 403 of the data host is a rate limit, and it gets no retry.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    refuse_from(crawls, NEXT, html_answer(status))

    code, envelope = run("list", "a.com", *only(OLD, NEXT, LAST_OLD))

    assert code == RateLimitedError.exit_code
    error, result = envelope["error"], envelope["result"]
    assert error["code"] == "rate_limited"
    assert times(result) == ["2008-06-01T00:00:00Z"]
    assert result["archives"]["commoncrawl"]["state"] == "stopped"
    assert reasons(result) == {NEXT: "refused", LAST_OLD: "refused"}
    assert crawls.web.waits == waits
    assert result["resume_key"] is not None


def refuse_from(
    crawls: FakeCrawls, crawl: str, answered: httpx.Response | Exception
) -> None:
    """Make the data host refuse each request from this crawl on."""
    refused = []

    def handle(request: httpx.Request) -> httpx.Response:
        if refused or crawl in request.url.path:
            refused.append(request)
            if isinstance(answered, Exception):
                raise answered
            return httpx.Response(answered.status_code, headers=answered.headers)
        return crawls.handle(request)

    crawls.web.serve(DATA, handle)


def test_the_text_of_a_refusal_shows_the_captures_before_the_error(
    crawls: FakeCrawls,
) -> None:
    """A person sees the partial list and the command for the next part.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    refuse_from(crawls, NEXT, html_answer(403))

    result = CliRunner().invoke(main, ["archive", "list", "a.com", *only(OLD, NEXT)])

    assert result.exit_code == RateLimitedError.exit_code
    assert "stopped before the end. Crawls: 1 read (2008), 1 refused." in result.stdout
    assert "Next part: lmt archive list --resume " in result.stdout
    assert "2008-06-01T00:00:00Z commoncrawl:CC-MAIN-2008-2009 200" in result.stdout
    assert "error: data.commoncrawl.org gave 403" in result.stderr


def test_a_refusal_with_the_other_archive_is_a_warning(crawls: FakeCrawls) -> None:
    """The exit code is 0, because the Wayback Machine answered.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    crawls.web.add(CDX, wayback("cdx-one"))
    refuse_from(crawls, OLD, html_answer(403))

    code, envelope = run("list", "example.com", "--from", "2008", "--to", "2009")

    assert code == 0
    result = envelope["result"]
    assert result["archives"]["commoncrawl"]["state"] == "failed"
    assert result["archives"]["commoncrawl"]["error"]["code"] == "rate_limited"
    assert result["archives"]["wayback"]["state"] == "complete"
    assert envelope["warnings"][0].startswith("Common Crawl: data.commoncrawl.org gave")


def test_an_excluded_site_with_the_other_archive_is_a_warning(
    crawls: FakeCrawls,
) -> None:
    """The rows of Common Crawl arrive, and the warning names the other archives."""
    crawls.web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run("list", "a.com", "--from", "2008", "--to", "2008")

    assert code == 0
    result = envelope["result"]
    assert result["archives"]["wayback"]["state"] == "excluded"
    assert times(result) == ["2008-06-01T00:00:00Z"]
    assert "Arquivo.pt" in envelope["warnings"][0]
    assert result["resume_key"] is None


@pytest.mark.parametrize("status", [404, 403])
def test_when_each_archive_fails_the_error_names_the_two(
    crawls: FakeCrawls, status: int
) -> None:
    """One cause that is no rate limit gives the code each_archive_failed.

    The test makes the answers of the data host by hand, because a recording must not
    cause a refusal.
    """
    crawls.web.add(CDX, wayback("cdx-excluded"))
    refuse_from(crawls, OLD, html_answer(status))

    code, envelope = run("list", "a.com", "--from", "2008", "--to", "2008")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert error["code"] == "each_archive_failed"
    assert "Wayback Machine: " in error["message"]
    assert "Common Crawl: " in error["message"]


def test_when_each_archive_has_a_rate_limit_the_code_is_rate_limited(
    crawls: FakeCrawls,
) -> None:
    """The agent waits, because no archive failed in another way.

    The test makes the two answers by hand, because a recording must not cause a
    refusal.
    """
    crawls.web.add(CDX, *[html_answer(429)] * 5)
    refuse_from(crawls, OLD, html_answer(403))

    code, envelope = run("list", "a.com", "--from", "2008", "--to", "2008")

    assert code == RateLimitedError.exit_code
    error = envelope["error"]
    assert error["code"] == "rate_limited"
    assert "Wayback Machine: " in error["message"]
    assert "Common Crawl: " in error["message"]


def test_a_dead_proxy_stops_at_the_first_crawl(crawls: FakeCrawls) -> None:
    """The next crawl cannot answer either.

    The test makes the error by hand, because a proxy gives it and not the service.
    """
    dead = NetworkBlockedError(
        "x.", not_done="x.", next_step="start the proxy.", code="dead_proxy"
    )
    refuse_from(crawls, OLD, dead)

    code, envelope = run("list", "a.com", *only(OLD, NEXT))

    assert code == NetworkBlockedError.exit_code
    assert envelope["error"]["code"] == "dead_proxy"
    assert crawls.read() == []
