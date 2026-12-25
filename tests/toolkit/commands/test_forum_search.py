"""`lmt forum search` with recorded answers of the Kagi Search API."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.commands.forum_run import call, failed, passed, run
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.kagi_web import KEY, SEARCH, failure, groups, saved, sent, sent_all
from tests.toolkit.log_run import case, lines_of
from tests.toolkit.recorded import answer

FORUM = "forums.lostmediawiki.com"
FANDOM = "lostmediaarchive.fandom.com/f"
REDDIT = "reddit.com/r/lostmedia"
SITES = [FORUM, FANDOM, REDDIT]
WORDS = "Cracks animation"
PRICE = 0.012
USAGE, SETUP, SERVICE, LIMIT = 2, 3, 4, 5
SHOWN = 10
TRIES = 5


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web, a key, and an investigation in the current folder."""
    fake = FakeWeb.install(monkeypatch, tmp_path / "state")
    monkeypatch.setenv("KAGI_API_KEY", KEY)
    monkeypatch.chdir(case(tmp_path))
    return fake


def row(url: str, title: str = "A page") -> dict[str, Any]:
    """Give one result in the form of the recorded answers."""
    return {"url": url, "title": title, "snippet": "Some words."}


def found(*urls: str) -> httpx.Response:
    """Give an answer with these pages."""
    return groups(search=[row(url) for url in urls])


def test_each_site_gets_one_search_and_one_group(web: FakeWeb) -> None:
    """The result has a group for each site, and the ledger has each cost."""
    thread = f"https://{FORUM}/thread/9440/lost-spongebob-closing-logo?page=2"
    talk = "https://lostmediaarchive.fandom.com/f/p/4400000000000090693/r/44000"
    post = "https://www.reddit.com/r/lostmedia/comments/1bq1m72/a_title/"
    board = f"https://{FORUM}/board/2/lost-media"
    category = "https://lostmediaarchive.fandom.com/f?catId=646325"
    web.add(SEARCH, found(thread, board), found(talk, category), found(post))

    result = passed("search", WORDS)

    assert [body["lens"]["sites_included"] for body in sent_all(web)] == [
        [each] for each in SITES
    ]
    assert {body["query"] for body in sent_all(web)} == {WORDS}
    assert [group["site"] for group in result["groups"]] == SITES
    addresses = [
        [each["thread_url"] for each in group["results"]] for group in result["groups"]
    ]
    assert addresses == [
        [f"https://{FORUM}/thread/9440", None],
        ["https://lostmediaarchive.fandom.com/f/p/4400000000000090693", None],
        ["https://www.reddit.com/r/lostmedia/comments/1bq1m72/"],
    ]
    assert result["groups"][0]["results"][0]["title"] == "A page"
    assert result["not_read"] == []
    ledger = [
        json.loads(line)
        for line in Path("ledger.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert [line["usd"] for line in ledger] == [PRICE] * 3
    assert {line["command"] for line in ledger} == {"forum search"}


def test_the_search_log_gets_one_line_with_all_results(web: FakeWeb) -> None:
    """One call of the command is one search of the investigation."""
    web.add(SEARCH, found("https://a.org/1"), found(), found("https://a.org/2"))

    passed("search", WORDS)

    [written] = lines_of(Path())
    assert (written["command"], written["results"]) == ("forum search", 2)
    assert WORDS in written["input"]


@pytest.mark.parametrize(
    ("site", "place"),
    [
        ("forum", FORUM),
        ("fandom", FANDOM),
        ("Reddit", REDDIT),
        ("reddit,https://www.reddit.com/r/LostMedia/", "reddit.com/r/LostMedia"),
        ("reddit,reddit.com", "reddit.com"),
        ("reddit.com/r/tipofmytongue", "reddit.com/r/tipofmytongue"),
        ("spongebob.fandom.com/f", "spongebob.fandom.com/f"),
    ],
)
def test_one_site_is_one_search(web: FakeWeb, site: str, place: str) -> None:
    """The option takes the short name, or a part of one of the sites."""
    web.add(SEARCH, found())

    result = passed("search", WORDS, "--site", site)

    assert sent(web)["lens"]["sites_included"] == [place]
    assert [group["site"] for group in result["groups"]] == [place]


def test_the_period_goes_to_each_search(web: FakeWeb) -> None:
    """The dates have the effect that they have in lmt search."""
    web.add(SEARCH, found(), found())

    args = ("--site", "forum,reddit,forum", "--from", "2005", "--to", "2005-06")
    code, envelope = run("search", WORDS, *args)

    assert code == 0
    for body in sent_all(web):
        # The service does not include the two days that it gets.
        assert body["filters"]["after"] == "2004-12-31"
        assert body["filters"]["before"] == "2005-07-01"
    assert envelope["result"]["since"] == "2005"
    assert "a date filter can remove pages" in " ".join(envelope["warnings"])


def test_the_text_output_gives_the_first_results_of_each_site(web: FakeWeb) -> None:
    """The file has all of them, and the summary names the command that it is."""
    many = [f"https://{FORUM}/thread/{number}" for number in range(SHOWN + 2)]
    web.add(SEARCH, found(*many), found(), answer("kagi/site-part"))

    result = call("search", WORDS)

    assert result.exit_code == 0, result.output
    assert "`lmt search` with the three community sites" in result.stdout
    assert f"{FORUM}, {SHOWN + 2} results:" in result.stdout
    assert f"/thread/{SHOWN - 1} " in result.stdout
    assert f"/thread/{SHOWN} " not in result.stdout
    assert "does not prove that no page exists" in result.stdout


def test_the_json_file_has_each_result(web: FakeWeb) -> None:
    """The result on stdout has the first ones."""
    many = [f"https://{FORUM}/thread/{number}" for number in range(SHOWN + 2)]
    web.add(SEARCH, found(*many))

    _code, envelope = run("search", WORDS, "--site", "forum")

    assert len(envelope["result"]["groups"][0]["results"]) == SHOWN
    assert len(saved(envelope)["groups"][0]["results"]) == SHOWN + 2


def test_a_site_that_no_reader_reads_costs_nothing(web: FakeWeb) -> None:
    """The next step names the command for another site."""
    error = failed("search", WORDS, "--site", "forum,example.org")["error"]

    assert error["code"] == "unknown_site"
    assert "lmt search --site" in error["next"]
    assert not web.requests


def test_with_no_key_the_next_step_is_the_other_way(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The harness has its own web search, and the boards need no key."""
    monkeypatch.delenv("KAGI_API_KEY")

    error = failed("search", WORDS)["error"]

    assert (error["exit"], error["code"]) == (SETUP, "no_key")
    assert f"'{WORDS} site:{FORUM}'" in error["next"]
    assert "lmt forum list <board> --words '<words>'" in error["next"]
    assert "For the forum and for Fandom" in error["next"]
    assert not web.requests


def test_a_bad_key_keeps_its_own_next_step(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The user can correct such a key."""
    monkeypatch.setenv("KAGI_API_KEY", "a\u2013b")

    error = failed("search", WORDS)["error"]

    assert error["code"] != "no_key"
    assert not web.requests


def test_with_no_investigation_nothing_goes_out(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The ledger is in the investigation folder."""
    monkeypatch.chdir(tmp_path)

    assert failed("search", WORDS)["error"]["code"] == "no_investigation"
    assert not web.requests


def test_the_cost_limit_counts_each_search_before_the_first(web: FakeWeb) -> None:
    """The limit has room for two searches, and the command needs three."""
    limit = str(round(2.5 * PRICE, 6))
    CliRunner().invoke(main, ["cost", "limit", limit], catch_exceptions=False)

    error = failed("search", WORDS)["error"]

    assert (error["exit"], error["code"]) == (LIMIT, "cost_limit")
    assert not web.requests


def test_a_search_that_fails_keeps_the_other_groups(web: FakeWeb) -> None:
    """The service can answer the next search, and the user paid for each answer."""
    web.add(SEARCH, found("https://a.org/1"), *[failure(500, "Oops")] * TRIES, found())

    envelope = failed("search", WORDS)

    assert envelope["error"]["exit"] == SERVICE
    result = envelope["result"]
    assert [group["site"] for group in result["groups"]] == [FORUM, REDDIT]
    assert result["not_read"] == [FANDOM]


def test_a_search_that_the_service_cannot_use_stops_the_others(web: FakeWeb) -> None:
    """The words are the same in each search."""
    web.add(SEARCH, failure(400, "bad query"))

    assert failed("search", WORDS)["error"]["exit"] == USAGE
    assert len(web.requests) == 1


def test_a_refusal_stops_the_other_searches(web: FakeWeb) -> None:
    """The service refuses the key, so it gets no other request."""
    web.add(SEARCH, found("https://a.org/1"), failure(403, "bad key"))

    envelope = failed("search", WORDS)

    assert envelope["result"]["not_read"] == [FANDOM, REDDIT]
    assert len(web.requests) == len((FORUM, FANDOM))


def test_two_failures_of_the_service_keep_the_third_search(web: FakeWeb) -> None:
    """The first failure is the error of the command."""
    first, second = [failure(500, "One")] * TRIES, [failure(502, "Two")] * TRIES
    web.add(SEARCH, *first, *second, found("https://a.org/1"))

    envelope = failed("search", WORDS)

    assert "500" in envelope["error"]["message"]
    assert envelope["result"]["not_read"] == [FORUM, FANDOM]
    assert "a.org/1" in json.dumps(envelope["result"])


def test_a_first_refusal_gives_no_partial_result(web: FakeWeb) -> None:
    """There is no group to keep."""
    web.add(SEARCH, failure(403, "bad key"))

    assert failed("search", WORDS)["result"] is None


@pytest.mark.parametrize("words", ["", "   "])
def test_empty_words_send_nothing(web: FakeWeb, words: str) -> None:
    """The check is the one of lmt search."""
    code, envelope = run("search", words)

    assert code != 0
    assert envelope["error"]["code"]
    assert not web.requests


def test_a_ledger_that_fails_keeps_the_paid_answer(web: FakeWeb) -> None:
    """An earlier failure of the service does not hide this error."""
    asked = []

    def server(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        if len(asked) <= TRIES:
            return failure(500, "Oops")
        Path("ledger.jsonl").unlink()
        Path("ledger.jsonl").mkdir()
        return found(f"https://{FORUM}/thread/1")

    web.serve("kagi.com", server)

    envelope = failed("search", WORDS)

    assert "ledger" in envelope["error"]["message"]
    assert "results" not in envelope["result"]
    assert envelope["result"]["not_read"] == [FORUM, REDDIT]
    [group] = envelope["result"]["groups"]
    assert group["site"] == FANDOM
    assert [row["thread_url"] for row in group["results"]] == [
        f"https://{FORUM}/thread/1"
    ]


def test_a_spending_cap_after_a_failure_is_the_error(web: FakeWeb) -> None:
    """The user must know that the service stops the key."""
    limit = [failure(429, "Too many requests.")] * TRIES
    web.add(SEARCH, *[failure(500, "Oops")] * TRIES, *limit)

    error = failed("search", WORDS)["error"]

    assert (error["exit"], error["code"]) == (LIMIT, "kagi_limit")


def test_a_damaged_address_does_not_lose_the_paid_results(web: FakeWeb) -> None:
    """The row stays, and it has no address of a thread."""
    web.add(SEARCH, found("https://xn--/x", f"https://{FORUM}/thread/1"))

    [group] = passed("search", WORDS, "--site", "forum")["groups"]

    assert [row["thread_url"] for row in group["results"]] == [
        None,
        f"https://{FORUM}/thread/1",
    ]


def test_one_page_in_two_groups_of_the_service_is_one_result(web: FakeWeb) -> None:
    """The service can give a page also as a video."""
    pages = [row(f"https://{FORUM}/thread/{number}") for number in (1, 2, 3)]
    web.add(SEARCH, groups(search=pages, video=pages[:1]))

    [group] = passed("search", WORDS, "--site", "forum")["groups"]

    assert [each["url"] for each in group["results"]] == [each["url"] for each in pages]


@pytest.mark.parametrize(
    ("sites", "asked"),
    [
        ("reddit.com,old.reddit.com", ["reddit.com"]),
        ("reddit.com/r/lostmedia,reddit.com", ["reddit.com"]),
        (
            "reddit.com/r/lost,reddit.com/r/lostmedia",
            ["reddit.com/r/lost", "reddit.com/r/lostmedia"],
        ),
    ],
)
def test_a_part_of_another_site_gets_no_second_paid_search(
    web: FakeWeb, sites: str, asked: list[str]
) -> None:
    """A search of a host also finds its subdomains."""
    web.add(SEARCH, found(), found())

    passed("search", WORDS, "--site", sites)

    given = [body["lens"]["sites_included"] for body in sent_all(web)]
    assert given == [[place] for place in asked]


@pytest.mark.parametrize("name", ["forums", "wikis", "x"])
def test_a_wrong_name_gives_the_names_of_the_sites(web: FakeWeb, name: str) -> None:
    """The sets of lmt search are not for this command."""
    result = call("search", WORDS, "--site", name)

    assert result.exit_code == USAGE
    assert "forum, fandom, reddit" in result.output
    assert not web.requests
