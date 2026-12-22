"""The command `lmt wayback`: the captures of a page in the Wayback Machine."""

import json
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

from tests.toolkit.fake_web import FakeWeb, html_answer, rows_of
from tests.toolkit.recorded import answer, json_of
from tests.toolkit.recorders.wayback_machine import EXCLUDED

CDX = "web.archive.org/cdx/search/cdx"
AVAILABLE = "archive.org/wayback/available"
PLAYBACK = "web.archive.org/web/"
PREFIX_SECONDS = 70
CAPTURES_OF_ONE_DAY = 2
FIELDS = ["timestamp", "original", "mimetype", "statuscode", "digest", "length"]


def wayback(name: str) -> httpx.Response:
    """Give a recorded answer of the Wayback Machine."""
    return answer(f"wayback-machine/{name}")


def resume_key(name: str) -> str:
    """Give the resume key at the end of a recorded CDX list."""
    rows = json_of(f"wayback-machine/{name}")
    assert isinstance(rows, list)
    return rows[-1][0]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def run(*args: str) -> tuple[int, dict[str, object]]:
    """Run `lmt wayback` with --json, and give the exit code and the envelope."""
    result = CliRunner().invoke(main, ["wayback", *args, "--json"])
    return result.exit_code, json.loads(result.stdout)


def result_of(envelope: dict[str, object]) -> dict[str, object]:
    """Give the result of an envelope."""
    result = envelope["result"]
    assert isinstance(result, dict)
    return result


def test_the_list_gives_each_capture_with_its_playback_url(web: FakeWeb) -> None:
    """Each capture has its fields and a playback URL with `id_`, with no toolbar."""
    web.add(CDX, wayback("cdx-one"))

    code, envelope = run("example.com", "--from", "20050601", "--to", "20050601")

    assert code == 0
    result = result_of(envelope)
    assert result["count"] == CAPTURES_OF_ONE_DAY
    assert result["resume_key"] is None
    assert rows_of(envelope, "captures")[1] == {
        "timestamp": "20050601233318",
        "original": "http://example.com:80/",
        "mimetype": "text/html",
        "statuscode": "200",
        "digest": "EF7YLJGKQUMLJFP3F7A7LBALC65T5W2O",
        "length": "536",
        "playback_url": "https://web.archive.org/web/20050601233318id_/http://example.com:80/",
    }
    params = web.to(CDX)[0].url.params
    assert params["url"] == "example.com"
    assert params["output"] == "json"
    assert params["fl"] == ",".join(FIELDS)


def test_the_plain_text_gives_one_line_for_each_capture(web: FakeWeb) -> None:
    """A person sees the time, the status, the type and the URL of each capture."""
    web.add(CDX, wayback("cdx-one"))

    result = CliRunner().invoke(main, ["wayback", "example.com"])

    assert result.stdout.splitlines() == [
        "2 captures of example.com in the Wayback Machine:",
        "20050601005450 200 text/html http://example.com:80/",
        "20050601233318 200 text/html http://example.com:80/",
    ]


def test_a_page_with_no_capture_gives_an_empty_result_and_not_an_error(
    web: FakeWeb,
) -> None:
    """The CDX server gives an empty list, and the exit code is 0."""
    web.add(CDX, wayback("cdx-empty"))

    code, envelope = run("example.com/lmt-never-archived-page")

    assert code == 0
    assert envelope["ok"] is True
    assert rows_of(envelope, "captures") == []
    assert envelope["summary"] == "no captures of example.com/lmt-never-archived-page"


def test_both_filters_go_out_with_the_wayback_names(web: FakeWeb) -> None:
    """Trap: a second `filter=` must not replace the first, and the names differ."""
    web.add(CDX, wayback("cdx-one"))

    run("example.com", "--mime", "text/html", "--status", "200")

    filters = web.to(CDX)[0].url.params.get_list("filter")
    assert filters == ["mimetype:text/html", "statuscode:200"]


def test_the_options_of_the_list_go_to_the_cdx_query(web: FakeWeb) -> None:
    """The range, the match type, the collapse and the limit go out."""
    web.add(CDX, wayback("cdx-one"))

    run(
        "example.com/a/",
        "--from",
        "2005",
        "--to",
        "2006",
        "--match",
        "prefix",
        "--collapse",
        "urlkey",
        "--limit",
        "50",
    )

    params = web.to(CDX)[0].url.params
    assert params["from"] == "2005"
    assert params["to"] == "2006"
    assert params["matchType"] == "prefix"
    assert params["collapse"] == "urlkey"
    assert params["limit"] == "50"


def test_with_no_collapse_each_form_of_one_page_stays(web: FakeWeb) -> None:
    """One page has forms with and without www and :80, and `--collapse` joins them."""
    web.add(CDX, wayback("cdx-list"))

    _code, envelope = run("example.com", "--limit", "3")

    originals = [row["original"] for row in rows_of(envelope, "captures")]
    assert originals == [
        "http://example.com:80/",
        "http://www.example.com:80/",
        "http://www.example.com:80/",
    ]


def test_a_large_list_uses_a_resume_key_and_not_an_offset(web: FakeWeb) -> None:
    """Trap: a large prefix needs `showResumeKey`, and the key continues the list."""
    key = resume_key("cdx-list")
    web.add(CDX, wayback("cdx-list"), wayback("cdx-one"))

    _code, first = run("example.com", "--limit", "3")
    _code, second = run("example.com", "--limit", "3", "--resume", key)

    assert result_of(first)["resume_key"] == key
    assert "--resume" in str(first["summary"])
    sent = [request.url.params for request in web.to(CDX)]
    assert sent[0]["showResumeKey"] == "true"
    assert "offset" not in sent[0]
    assert sent[1]["resumeKey"] == key
    assert result_of(second)["resume_key"] is None


def test_the_list_has_a_default_limit(web: FakeWeb) -> None:
    """A domain can have millions of captures, so one call gives at most 1000."""
    web.add(CDX, wayback("cdx-one"))

    run("example.com", "--match", "domain")

    assert web.to(CDX)[0].url.params["limit"] == "1000"


def test_an_html_error_page_is_retried_and_then_the_list_arrives(
    web: FakeWeb,
) -> None:
    """Trap: 503 and 504 come with HTML bodies, and a retry often passes.

    The test makes the error pages by hand, because the service gives them rarely.
    """
    web.add(CDX, html_answer(503), html_answer(504), wayback("cdx-one"))

    code, envelope = run("example.com")

    assert code == 0
    assert result_of(envelope)["count"] == CAPTURES_OF_ONE_DAY
    assert web.waits == [2.0, 4.0]


def test_an_html_body_with_status_200_stops_with_exit_code_4(web: FakeWeb) -> None:
    """The command checks the type before it parses a body.

    The test makes the answer by hand: a proxy or a block page gives it.
    """
    web.add(CDX, html_answer(200))

    code, envelope = run("example.com")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "not_json"


def test_an_excluded_site_stops_with_the_code_site_excluded(web: FakeWeb) -> None:
    """Trap: 403 with 'Blocked Site Error' is a permanent exclusion, not a failure."""
    web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run(EXCLUDED)

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "site_excluded"
    assert "excludes" in str(error["message"])
    assert "try again" not in str(error["next"])
    assert f"lmt commoncrawl {EXCLUDED}" in str(error["next"])
    assert "such as the UK Web Archive, Archive-It, Arquivo.pt" in str(error["next"])
    assert "archive.today for single pages" in str(error["next"])
    assert len(web.to(CDX)) == 1


def test_each_request_is_paced_for_the_limit_of_24_a_minute(web: FakeWeb) -> None:
    """Trap: the hard limit is about 24 CDX requests a minute, so wait 2.5 s."""
    web.add(CDX, wayback("cdx-one"))

    run("example.com")

    assert web.paced == [("web.archive.org", 2.5)]


def test_a_prefix_query_can_take_60_seconds(web: FakeWeb) -> None:
    """Trap: a prefix query can take 26 to 60 s, so the read time limit is 70 s."""
    web.add(CDX, wayback("cdx-one"))

    run("example.com", "--match", "prefix")

    assert web.to(CDX)[0].extensions["timeout"]["read"] == PREFIX_SECONDS


def test_a_rate_limit_with_a_long_wait_stops_with_exit_code_5(web: FakeWeb) -> None:
    """Trap: the CDX server gives 429, and the command obeys Retry-After.

    The test makes the answer with 429 by hand, because a recording must not cause
    one.
    """
    limited = httpx.Response(429, headers={"Retry-After": "600"})
    web.add(CDX, limited)

    code, envelope = run("example.com")

    assert code == RateLimitedError.exit_code
    assert envelope["ok"] is False
    assert web.waits == []


def test_a_short_retry_after_is_obeyed(web: FakeWeb) -> None:
    """The command waits the time that the service asks for, then continues.

    The test makes the answer with 429 by hand, because a recording must not cause
    one.
    """
    web.add(CDX, httpx.Response(429, headers={"Retry-After": "30"}), wayback("cdx-one"))

    code, _envelope = run("example.com")

    assert code == 0
    assert web.waits == [30.0]


@pytest.mark.parametrize(
    "args",
    [
        ("--text",),
        ("--out", "page.html"),
        ("--get", "2005", "--mime", "text/html"),
        ("--get", "2005", "--limit", "5"),
        ("--get", "2005", "--resume", "K"),
        ("--get", "2005", "--match", "prefix"),
        ("--get", "May 2005"),
        ("--get", "20050231"),
        ("--from", "2006", "--to", "2005"),
    ],
)
def test_options_that_do_not_go_together_are_a_usage_error(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The command sends no request, and the exit code is 2."""
    code, envelope = run("example.com", *args)

    assert code == InvalidInputError.exit_code
    assert envelope["ok"] is False
    assert web.requests == []
