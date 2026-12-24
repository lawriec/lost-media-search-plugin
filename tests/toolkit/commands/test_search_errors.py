"""The errors of `lmt search`, and the odd answers of the service.

The answers for 402, 403, 429 and 500, and each odd answer, are made by hand.
"""

import json
from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.kagi_web import (
    KEY,
    LIMIT,
    QUERY,
    SEARCH,
    SERVICE,
    SETUP,
    USAGE,
    failure,
    run,
    sent,
)
from tests.toolkit.model_web import error_of, investigation, lines_of, result_of
from tests.toolkit.recorded import answer

TRIES = 5


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web and a key."""
    monkeypatch.setenv("KAGI_API_KEY", KEY)
    return FakeWeb.install(monkeypatch, tmp_path / "state")


@pytest.fixture
def ledger(tmp_path: Path) -> Path:
    """Make the current folder an investigation folder, and give its ledger."""
    return investigation(tmp_path)


def test_with_no_key_the_command_names_the_search_of_the_harness(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check of the key comes before the check of the folder."""
    monkeypatch.delenv("KAGI_API_KEY")

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("no_key", SETUP)
    assert "web search of the harness" in error["next"]
    assert "`lmt doctor`" in error["next"]
    assert web.requests == []


def test_outside_an_investigation_the_command_sends_nothing(web: FakeWeb) -> None:
    """The call would count against no limit."""
    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("no_investigation", USAGE)
    assert web.requests == []


def test_at_the_cost_limit_the_command_sends_nothing(
    web: FakeWeb, ledger: Path
) -> None:
    """Only this message gives the total, the limit and the cost of the call."""
    CliRunner().invoke(main, ["cost", "limit", "0.01"])

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("cost_limit", LIMIT)
    assert "this call costs about 0.012 USD" in error["message"]
    assert web.requests == []
    assert len(lines_of(ledger)) == 1


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("  ",), "no_query"),
        (("site:a.org cat", "--sites", "wikis"), "two_site_filters"),
        (("(SITE:a.org OR cat)", "--site", "b.org"), "two_site_filters"),
        (("cat after:2001-01-01", "--to", "2005"), "two_date_filters"),
        (("cat before:2001-01-01", "--from", "1999"), "two_date_filters"),
        (("cat filetype:pdf", "--filetype", "doc"), "two_type_filters"),
        (("site:cz cat", "--filetype", "pdf"), "two_site_filters"),
        (("site:a.org cat", "--not-site", "b.org"), "two_site_filters"),
        (("cat", "--site", "wikis", "--not-site", "tcrf.net"), "invalid_input"),
        (("cat", "--from", "2011", "--to", "2010-12"), "invalid_input"),
    ],
)
def test_a_query_that_cannot_work_is_a_usage_error(
    web: FakeWeb, args: tuple[str, ...], code: str
) -> None:
    """The options come first, so this needs no key and no folder."""
    error = error_of(run(*args))

    assert (error["code"], error["exit"]) == (code, USAGE)
    assert web.requests == []


@pytest.mark.usefixtures("ledger")
def test_a_set_goes_with_a_site_that_the_query_removes(web: FakeWeb) -> None:
    """The service obeys the two together."""
    web.add(SEARCH, answer("kagi/sites"))

    result_of(run("cat -site:tvtropes.org", "--sites", "wikis"))

    assert sent(web)["query"] == "cat -site:tvtropes.org"


@pytest.mark.parametrize(
    ("args", "words"),
    [
        (("--region", "uk"), "the code of the United Kingdom is gb"),
        (("--region", "jpn"), "'jpn' is not a country code of two letters"),
        (("--region", "j1"), "'j1' is not a country code"),
        (("--region", "éa"), "'éa' is not a country code"),
        (("--page", "11"), "11"),
        (("--sites", "blogs"), "blogs"),
        (("--site", "blogs"), "'blogs' is not a site, such as reddit.com"),
        (("--site", "blogs"), "one of the sets wikis, forums, old-hosts"),
        (("--not-site", "a b.org"), "'a b.org' is not a site"),
        (("--site", "a.org/b c"), "'a.org/b c' is not a site"),
        (("--site", "a.com,b.com"), "Give the option again for each site."),
        (("--site", "site:a.org"), "'site:a.org' is not a site"),
        (("--site", "*.a.org"), "'*.a.org' is not a site"),
        (("--not-site", "-a.org"), "'-a.org' is not a site"),
        (("--site", "a..org"), "'a..org' is not a site"),
        (("--site", "a@b.org"), "'a@b.org' is not a site"),
        (("--filetype", "p/df"), "'p/df' is not a type of file, such as pdf"),
        (("--from", "2005-13"), "'2005-13' is not a real date"),
        (("--to", "20051"), "use a year, a month or a day"),
    ],
)
def test_a_bad_option_names_the_correct_form(
    web: FakeWeb, args: tuple[str, ...], words: str
) -> None:
    """The command sends nothing."""
    result = CliRunner().invoke(main, ["search", "x", *args])

    assert result.exit_code == USAGE
    assert words in " ".join(result.stderr.split())
    assert web.requests == []


REGION = "'ZZ' is not supported"
BAD_KEY = "Failed to verify"


@pytest.mark.parametrize(
    ("given", "code", "words"),
    [
        (answer("kagi/bad-region"), "bad_query", (REGION, "change the query")),
        (answer("kagi/bad-key"), "bad_key", (BAD_KEY, "search of the harness")),
        (
            failure(403, "No access from this IP."),
            "address_refused",
            ("No access from this IP.", "https://kagi.com/api/keys"),
        ),
        (failure(400, "One", "Two."), "bad_query", ("One Two.", "change")),
        (failure(400, "Old", name="error"), "bad_query", ("Old.", "change")),
        (failure(400, f"No {KEY}"), "bad_query", ("No ***.", "change")),
        (failure(402, "Pay"), "http_status", ("an error: Pay.", "harness")),
        (failure(400), "bad_query", ("400 Bad Request.", "change")),
        (html_answer(401), "bad_key", ("401 Unauthorized.", "harness")),
        (json_answer([], 400), "bad_query", ("400 Bad Request.", "change")),
    ],
)
def test_each_refusal_has_its_error_and_writes_no_line(
    web: FakeWeb, ledger: Path, given: httpx.Response, code: str, words: tuple[str, str]
) -> None:
    """The document of the service calls the list `error`, and its answers `errors`."""
    web.add(SEARCH, given)

    error = error_of(run(QUERY))

    exits = {
        "bad_query": USAGE,
        "bad_key": SETUP,
        "address_refused": SERVICE,
        "http_status": SERVICE,
    }
    assert (error["code"], error["exit"]) == (code, exits[code])
    assert words[0] in error["message"]
    assert words[1] in error["next"]
    assert KEY not in json.dumps(error)
    assert lines_of(ledger) == []


def test_a_challenge_is_not_an_address_that_the_key_refuses(
    web: FakeWeb, ledger: Path
) -> None:
    """A challenge for a browser is made by hand, and no retry follows it."""
    web.add(SEARCH, httpx.Response(403, headers={"cf-mitigated": "challenge"}))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("http_status", SERVICE)
    assert "web search of the harness" in error["next"]
    assert lines_of(ledger) == []


def test_the_limit_of_the_service_gives_its_words_and_the_two_causes(
    web: FakeWeb, ledger: Path
) -> None:
    """The status is the same for the rate limit and for the spending cap."""
    web.add(SEARCH, *(failure(429, "Too many requests") for _ in range(TRIES)))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("kagi_limit", LIMIT)
    assert "The service says: Too many requests." in error["message"]
    assert "rate limit or the spending cap" in error["message"]
    assert "https://kagi.com/api/billing" in error["next"]
    assert len(web.requests) == TRIES
    assert lines_of(ledger) == []


@pytest.mark.parametrize(
    ("given", "code"),
    [(failure(500, "Oops"), "http_status"), (httpx.ReadTimeout("slow"), "no_answer")],
)
def test_a_service_that_is_down_sends_the_agent_to_the_harness(
    web: FakeWeb, ledger: Path, given: httpx.Response | Exception, code: str
) -> None:
    """The command tries again first."""
    web.add(SEARCH, *[given] * TRIES)

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == (code, SERVICE)
    assert "web search of the harness" in error["next"]
    assert "try again later" in error["next"]
    assert len(web.requests) == TRIES
    assert lines_of(ledger) == []


def test_a_long_wait_with_another_status_is_not_the_limit_of_the_service(
    web: FakeWeb, ledger: Path
) -> None:
    """Only 429 tells about the rate limit or the spending cap."""
    web.add(SEARCH, httpx.Response(503, headers={"Retry-After": "600"}))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("rate_limited", LIMIT)
    assert "spending cap" not in error["message"]
    assert "web search of the harness" in error["next"]
    assert lines_of(ledger) == []


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize("key", ["s-one\ns-two", "s-\u00e9", "s-one s-two"])
def test_a_key_that_no_header_can_hold_does_not_show(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    """The check comes before the request."""
    monkeypatch.setenv("KAGI_API_KEY", key)

    result = run(QUERY)

    error = error_of(result)
    assert (error["code"], error["exit"]) == ("bad_key", SETUP)
    assert "s-" not in result.output
    assert web.requests == []


@pytest.mark.parametrize(
    ("body", "words"),
    [
        ({"data": None, "errors": [{"message": "No index"}]}, "No index."),
        ({"data": {}, "errors": [{"message": "No index"}]}, "No index."),
        ({"data": [1]}, "200 OK."),
        ([], "200 OK."),
    ],
)
def test_an_answer_with_no_list_of_results_is_not_an_empty_list(
    web: FakeWeb, ledger: Path, body: object, words: str
) -> None:
    """The agent would record a false dead end. The service answered, so it counts."""
    web.add(SEARCH, json_answer(body))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("bad_answer", SERVICE)
    assert words in error["message"]
    assert "web search of the harness" in error["next"]
    assert len(lines_of(ledger)) == 1


@pytest.mark.usefixtures("ledger")
def test_an_odd_row_does_not_lose_the_rest_of_a_paid_answer(web: FakeWeb) -> None:
    """A row with no address goes, and a field with a wrong type is null."""
    odd = {"url": "https://a.org/", "title": 5, "snippet": [], "time": 7}
    rows = [None, "x", {"title": "No address"}, {"url": None}]
    body = {"search": [*rows, {**odd, "props": [], "image": "x"}], "video": {"a": 1}}
    web.add(SEARCH, json_answer({"data": body}))

    result = result_of(run(QUERY))

    empty = {"snippet": None, "date": None, "language": None}
    url = "https://a.org/"
    assert result["results"] == [{"title": url, "url": url, **empty}]
    assert result["videos"] == []


@pytest.mark.usefixtures("ledger")
def test_half_of_a_character_does_not_stop_the_output(web: FakeWeb) -> None:
    """A service can cut a text inside an emoji, and UTF-8 cannot hold the half."""
    text = '{"data": {"search": [{"url": "https://a.org/", "title": "Cat \\ud83d"}]}}'
    headers = {"Content-Type": "application/json"}
    web.add(SEARCH, httpx.Response(200, headers=headers, text=text))

    result = CliRunner().invoke(main, ["search", QUERY])

    assert result.exit_code == 0
    assert "Cat ? | https://a.org/" in result.stdout


@pytest.mark.parametrize(
    ("body", "text"),
    [
        ('{"data": {"search": [{"url": "https://a.org/", "title": "Cat"}]}}', "Cat"),
        ("[]", ""),
    ],
)
def test_a_ledger_that_fails_after_the_answer_gives_the_paid_rows(
    web: FakeWeb, ledger: Path, body: str, text: str
) -> None:
    """The user paid for them. An answer with no list has no rows to give."""

    def answer_and_damage() -> Iterator[bytes]:
        ledger.unlink()
        ledger.mkdir()
        yield body.encode()

    headers = {"Content-Type": "application/json"}
    web.add(SEARCH, httpx.Response(200, headers=headers, content=answer_and_damage()))

    result = CliRunner().invoke(main, ["search", QUERY])

    assert result.exit_code == SETUP
    assert "the ledger does not have the line of this paid call" in result.stderr
    assert result.stdout.strip() == (f"{text} | https://a.org/" if text else "")
