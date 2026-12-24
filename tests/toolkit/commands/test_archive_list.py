"""`lmt archive list` with the Wayback Machine."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
)

from tests.toolkit.commands.archive_run import (
    CDX,
    passed,
    run,
    text_of,
    times,
    wayback,
)
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.wayback_machine import (
    EXCLUDED,
    EXTENSIONS,
    FIELDS,
    FOLDER,
    WORD,
)

PREFIX_SECONDS = 70
ONLY = ("--in", "wayback")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def table(*rows: tuple[str, str, str, str, str]) -> httpx.Response:
    """Give a CDX answer: the key, the time, the address, the type and the digest."""
    made = [
        [key, time, url, mime, "200" if mime != "warc/revisit" else "-", digest, "9"]
        for key, time, url, mime, digest in rows
    ]
    return json_answer([FIELDS.split(","), *made])


def test_the_list_gives_each_capture_with_its_playback_url(web: FakeWeb) -> None:
    """Each capture has the shared fields and a playback URL with `id_`."""
    web.add(CDX, wayback("cdx-one"))

    result = passed("list", "example.com", *ONLY, "--from", "20050601", "--to", "2005")

    assert result["count"] == len(result["captures"])
    assert result["resume_key"] is None
    assert result["archives"]["wayback"] == {
        "state": "complete",
        "count": result["count"],
        "error": None,
    }
    assert result["archives"]["commoncrawl"]["state"] == "not_asked"
    assert result["captures"][1] == {
        "archive": "wayback",
        "timestamp": "2005-06-01T23:33:18Z",
        "url": "http://example.com:80/",
        "mime": "text/html",
        "status": 200,
        "digest": "EF7YLJGKQUMLJFP3F7A7LBALC65T5W2O",
        "record_size": 536,
        "playback_url": "https://web.archive.org/web/20050601233318id_/http://example.com:80/",
    }
    params = web.to(CDX)[0].url.params
    assert params["url"] == "example.com"
    assert params["fl"] == FIELDS
    assert params["limit"] == "1000"
    assert params["showResumeKey"] == "true"


def test_the_plain_text_gives_the_state_and_one_line_for_each_capture(
    web: FakeWeb,
) -> None:
    """A person sees what the list covers, then the captures."""
    web.add(CDX, wayback("cdx-one"))

    lines, _errors = text_of("list", "example.com", *ONLY, "--from", "20050601")

    assert lines == [
        "2 captures of example.com from 2005-06-01.",
        "Wayback Machine: 2 captures, complete.",
        "Common Crawl: not asked.",
        "2005-06-01T00:54:50Z wayback 200 text/html http://example.com:80/",
        "2005-06-01T23:33:18Z wayback 200 text/html http://example.com:80/",
    ]


def test_a_page_with_no_capture_gives_an_empty_result_and_not_an_error(
    web: FakeWeb,
) -> None:
    """The CDX server gives an empty list, and the exit code is 0."""
    web.add(CDX, wayback("cdx-empty"))

    code, envelope = run("list", "example.com/none", *ONLY)

    assert code == 0
    assert envelope["result"]["captures"] == []
    assert envelope["summary"] == "0 captures of example.com/none"


def test_the_options_go_to_the_cdx_query(web: FakeWeb) -> None:
    """Trap: a second `filter=` must not replace the first."""
    web.add(CDX, wayback("cdx-empty"))
    options = {
        "--from": "2005",
        "--to": "2006-11-30",
        "--match": "prefix",
        "--collapse": "urlkey",
        "--limit": "50",
        "--mime": "image/svg+xml",
        "--status": "200",
    }

    passed(
        "list", "a.com/a/", *ONLY, *[text for pair in options.items() for text in pair]
    )

    params = web.to(CDX)[0].url.params
    assert params["from"] == "2005"
    assert params["to"] == "20061130"
    assert params["matchType"] == "prefix"
    assert params["collapse"] == "urlkey"
    assert params["limit"] == "50"
    filters = params.get_list("filter")
    assert filters == [r"mimetype:image/svg\+xml", "statuscode:200"]


def test_an_extension_goes_out_as_a_filter_on_the_url_key(web: FakeWeb) -> None:
    """The recorded query shows that the server accepts the alternation."""
    web.add(CDX, wayback("cdx-extension"))

    result = passed(
        "list", FOLDER, *ONLY, "--match", "prefix", "--ext", ".JPG,gif", "--limit", "3"
    )

    assert web.to(CDX)[0].url.params["filter"] == EXTENSIONS
    assert result["count"] == len(result["captures"]) > 0
    assert all(row["url"].endswith(".jpg") for row in result["captures"])


def test_a_word_goes_out_as_a_filter_on_the_url_key(web: FakeWeb) -> None:
    """Trap: the URL key has small letters, so the word goes out in small letters."""
    web.add(CDX, wayback("cdx-word"))

    result = passed(
        "list", FOLDER, *ONLY, "--match", "prefix", "--word", "Meditate", "--limit", "3"
    )

    assert web.to(CDX)[0].url.params["filter"] == WORD
    assert result["count"] == len(result["captures"]) > 0


def test_a_word_with_other_characters_goes_out_in_its_two_forms(web: FakeWeb) -> None:
    """The word is plain text, so a point is a point and not a pattern.

    The test makes the rows by hand, to show each form of the word.
    """
    web.add(
        CDX,
        table(
            (
                "com,a)/caf%c3%a9.x",
                "2005",
                "http://a.com/Caf%C3%A9.x",
                "text/html",
                "A",
            ),
            ("com,a)/cafe.x", "2005", "http://a.com/cafe.x", "text/html", "B"),
        ),
    )

    result = passed("list", "a.com", *ONLY, "--match", "host", "--word", "É.x")

    assert web.to(CDX)[0].url.params["filter"] == (
        r"urlkey:[^)]*\).*(%c3%a9\.x|é\.x).*"
    )
    assert [row["digest"] for row in result["captures"]] == ["A"]


def test_the_host_name_is_not_a_place_for_the_word(web: FakeWeb) -> None:
    """The word must be in the path or in the query.

    The test makes the rows by hand, because the server also has this rule.
    """
    web.add(
        CDX,
        table(
            ("com,cat)/", "2005", "http://cat.com/", "text/html", "A"),
            ("com,cat)/?q=cat", "2005", "http://cat.com/?q=Cat", "text/html", "B"),
        ),
    )

    result = passed("list", "cat.com", *ONLY, "--match", "host", "--word", "cat")

    assert [row["digest"] for row in result["captures"]] == ["B"]


def test_an_extension_can_be_at_the_end_of_the_path_or_of_the_address(
    web: FakeWeb,
) -> None:
    """A download script has the name of the file in its query.

    The test makes the rows by hand, because one real page does not have each form.
    """
    addresses = ["a.SWF", "get?f=a.swf", "a.swf?v=1", "a.swf.html", "swf"]
    rows = [
        (f"com,a)/{number}", "2005", f"http://a.com/{name}", "text/html", name)
        for number, name in enumerate(addresses)
    ]
    web.add(CDX, table(*rows))

    result = passed("list", "a.com", *ONLY, "--match", "host", "--ext", "swf")

    assert [row["digest"] for row in result["captures"]] == addresses[:3]


def test_collapse_by_digest_is_for_each_address(web: FakeWeb) -> None:
    """Trap: the server compares only lines that are next to each other.

    A row with no digest is equal to no other row. The test makes the rows by hand,
    because the recorded pages do not have each case.
    """
    page, other = ("com,a)/", "http://a.com/"), ("com,a)/b", "http://a.com/b")
    web.add(
        CDX,
        table(
            (page[0], "2005", page[1], "text/html", "A"),
            (page[0], "2006", page[1], "text/html", "B"),
            (page[0], "2007", page[1], "text/html", "A"),
            (other[0], "2005", other[1], "text/html", "A"),
            (other[0], "2006", other[1], "text/html", "-"),
            (other[0], "2007", other[1], "text/html", "-"),
        ),
    )

    result = passed("list", "a.com", *ONLY, "--match", "host", "--collapse", "digest")

    assert times(result) == ["2005", "2006", "2005", "2006", "2007"]
    assert "collapse" not in web.to(CDX)[0].url.params


def test_collapse_of_one_address_also_goes_to_the_server(web: FakeWeb) -> None:
    """It makes the answer small, and the lines of one address are in order."""
    web.add(CDX, wayback("cdx-one"))

    result = passed("list", "example.com", *ONLY, "--collapse", "digest")

    assert web.to(CDX)[0].url.params["collapse"] == "digest"
    assert result["count"] == len({row["digest"] for row in result["captures"]})


def test_a_revisit_has_no_status(web: FakeWeb) -> None:
    """The server gives `-` for it. The test makes the row by hand."""
    web.add(CDX, table(("com,a)/", "2005", "http://a.com/", "warc/revisit", "A")))

    lines, _errors = text_of("list", "a.com", *ONLY)

    assert lines[-1] == "2005 wayback - warc/revisit http://a.com/"


def test_the_next_part_uses_the_resume_key_of_the_server(web: FakeWeb) -> None:
    """Trap: a large prefix needs `showResumeKey`, and not an offset."""
    web.add(CDX, wayback("cdx-list"), wayback("cdx-one"))

    code, envelope = run("list", "example.com", *ONLY, "--limit", "3")
    key = envelope["result"]["resume_key"]
    rest = passed("list", "--resume", key, "--limit", "7")

    assert code == 0
    assert envelope["result"]["archives"]["wayback"]["state"] == "more"
    assert envelope["summary"].endswith("Wayback Machine: there is more")
    assert key in envelope["warnings"][0]
    sent = [request.url.params for request in web.to(CDX)]
    assert sent[1]["resumeKey"] == wayback("cdx-list").json()[-1][0]
    assert sent[1]["url"] == "example.com"
    assert sent[1]["limit"] == "7"
    assert rest["resume_key"] is None
    assert rest["archives"]["wayback"]["state"] == "complete"


def test_an_html_error_page_is_retried_and_then_the_list_arrives(
    web: FakeWeb,
) -> None:
    """Trap: 503 and 504 come with HTML bodies, and a retry often passes.

    The test makes the error pages by hand, because the service gives them rarely.
    """
    web.add(CDX, html_answer(503), html_answer(504), wayback("cdx-one"))

    passed("list", "example.com", *ONLY)

    assert web.waits == [2.0, 4.0]


@pytest.mark.parametrize(
    ("answered", "code"),
    [
        (html_answer(200), "not_json"),
        (json_answer({"rows": []}), "bad_answer"),
        (json_answer([["timestamp"], "20050101000000"]), "bad_answer"),
        (json_answer([["timestamp"], [2005]]), "bad_answer"),
        (json_answer([["timestamp", "original"], ["2005"]]), "bad_answer"),
    ],
)
def test_an_answer_that_is_not_a_table_stops_with_exit_code_4(
    web: FakeWeb, answered: httpx.Response, code: str
) -> None:
    """The command does not guess the rows of a strange answer.

    The test makes the answers by hand: a proxy or a block page gives such a one.
    """
    web.add(CDX, answered)

    exit_code, envelope = run("list", "example.com", *ONLY)

    assert exit_code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == code
    assert envelope["result"] is None


def test_an_excluded_site_stops_with_the_code_site_excluded(web: FakeWeb) -> None:
    """Trap: 403 with 'Blocked Site Error' is a permanent exclusion, not a failure."""
    web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run("list", EXCLUDED, *ONLY)

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert error["code"] == "site_excluded"
    assert "excludes" in error["message"]
    assert "try again" not in error["next"]
    assert f'lmt archive list "{EXCLUDED}" --in commoncrawl' in error["next"]
    assert "archive.today for single pages" in error["next"]
    assert len(web.to(CDX)) == 1


def test_each_request_has_the_pace_and_the_time_limit_of_the_server(
    web: FakeWeb,
) -> None:
    """Trap: the limit is about 24 CDX requests a minute, and a prefix takes 60 s."""
    web.add(CDX, wayback("cdx-one"))

    passed("list", "example.com", *ONLY, "--match", "prefix")

    assert web.paced == [("web.archive.org", 2.5)]
    assert web.to(CDX)[0].extensions["timeout"]["read"] == PREFIX_SECONDS


def test_a_rate_limit_with_a_long_wait_stops_with_exit_code_5(web: FakeWeb) -> None:
    """Trap: the CDX server gives 429, and the command obeys Retry-After.

    The test makes the answer by hand, because a recording must not cause one.
    """
    web.add(CDX, httpx.Response(429, headers={"Retry-After": "600"}))

    code, _envelope = run("list", "example.com", *ONLY)

    assert code == RateLimitedError.exit_code
    assert web.waits == []


def test_a_short_retry_after_is_obeyed(web: FakeWeb) -> None:
    """The command waits the time that the service asks for, then continues.

    The test makes the answer by hand, because a recording must not cause one.
    """
    web.add(CDX, httpx.Response(429, headers={"Retry-After": "30"}), wayback("cdx-one"))

    passed("list", "example.com", *ONLY)

    assert web.waits == [30.0]


def test_a_period_that_starts_after_its_end_sends_no_request(web: FakeWeb) -> None:
    """The error names the two times in the form of the result."""
    code, envelope = run("list", "a.com", "--from", "2006", "--to", "20050601")

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "bad_range"
    assert "2006 is after the last time 2005-06-01" in envelope["error"]["message"]
    assert web.requests == []


@pytest.mark.parametrize(
    "args",
    [
        ("list", "a.com/*"),
        ("summary", "*.a.com"),
        ("list", "http://*.a.com/"),
        ("changes", "a.com/*"),
        ("get", "a.com/*"),
    ],
)
def test_an_address_with_a_star_is_not_a_page(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The option --match gives more than one address, and not a star."""
    code, envelope = run(*args)

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "not_a_page"
    assert web.requests == []


@pytest.mark.parametrize(
    "args",
    [
        ("list",),
        ("summary",),
        ("list", "a.com", "--crawl", "CC-MAIN-2016-50"),
        ("list", "a.com", "--in", "wayback", "--language", "jpn"),
        ("summary", "a.com", "--max-crawls", "3"),
        ("changes", "a.com", "--max-crawls", "3"),
        ("get", "a.com", "--crawl", "CC-MAIN-2016-50"),
        ("list", "a.com", "--resume", "0123abcd"),
        ("list", "--resume", "0123abcd", "--match", "host"),
        ("summary", "--resume", "0123abcd", "--in", "wayback"),
        (
            "changes",
            "a.com",
            "--in",
            "commoncrawl",
            "--crawl",
            "CC-MAIN-2016-50",
            "--from",
            "2016",
        ),
    ],
)
def test_options_that_do_not_go_together_are_a_usage_error(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The command sends no request, and the exit code is 2."""
    code, envelope = run(*args)

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "invalid_input"
    assert web.requests == []
