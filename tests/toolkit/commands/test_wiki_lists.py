"""`lmt wiki search`, `history`, `log` and `category`: the lists of a wiki."""

import json
from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.wiki_run import (
    APIS,
    FANDOM,
    LOST,
    SPANISH,
    WIKIPEDIA,
    add,
    failed,
    params,
    passed,
    read,
    run,
    text_of,
    wiki,
)
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorders.wiki import (
    DELETED,
    FILM,
    OLD_STATUSES,
    OLD_TITLE,
    OLD_TITLES,
)

TITLE = "The Day the Clown Cried (partially found unreleased Jerry Lewis drama film; "
TITLE += "1972)"
ADDRESS = "https://lostmediawiki.com/"
STATUS = "Existence unconfirmed"
FIRST = 20954246
PART = 2
WAITING = httpx.Response(429, headers={"Retry-After": "900"})


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def test_a_search_reads_the_text_of_the_articles(web: FakeWeb) -> None:
    """Trap: with no `srwhat`, the Lost Media Wiki searches only the titles."""
    add(web, LOST, "search-text")

    result = passed("search", LOST, "clown cried", "--limit", "3")

    assert params(web)["srwhat"] == "text"
    assert params(web)["srlimit"] == "3"
    assert (result["wiki"], result["searched"]) == (LOST, "text")
    assert result["total"] > len(result["pages"])
    assert result["path"] is None
    first = result["pages"][0]
    assert first["title"] == TITLE
    assert first["url"].startswith(f"{ADDRESS}The_Day_the_Clown_Cried_(partially")
    assert first["found_as"] is None
    assert "<span" not in first["snippet"]
    assert first["size"] > 0
    assert first["timestamp"].endswith("Z")
    assert len(web.requests) == 1 + 1


def test_a_search_of_the_text_gives_no_old_status(web: FakeWeb) -> None:
    """Trap: this wiki also finds the page of an old title, which is a redirect."""
    add(web, LOST, "search-old-status", "current-status")

    result = passed("search", LOST, OLD_STATUSES, "--limit", "3")

    old = result["pages"][2]
    assert "(found internet animation; 2013)" in old["title"]
    assert "(lost internet animation; 2013)" in old["found_as"]
    assert params(web)["pageids"].count("|") == 0


def test_a_search_of_the_titles_gives_the_current_and_the_old_title(
    web: FakeWeb,
) -> None:
    """The wiki renames an article when its status changes."""
    add(web, LOST, "search-titles", "current-titles")

    result = passed("search", LOST, OLD_TITLES, "--titles", "--limit", "5")

    assert params(web, 1)["srwhat"] == "title"
    assert "content" not in params(web)["rvprop"]
    titles = {row["found_as"]: row["title"] for row in result["pages"]}
    old = 'Subway "Perfection" advertisement (lost locally produced commercial from '
    old += "sandwich franchise; existence unconfirmed; mid-1990s)"
    assert "(found locally produced commercial" in titles[old]
    [renamed] = [row for row in result["pages"] if row["found_as"] == old]
    assert renamed["snippet"] is None
    assert renamed["size"] > len(f"#REDIRECT [[{renamed['title']}]]")
    direct = [row for row in result["pages"] if row["found_as"] is None]
    assert direct


def test_the_plain_text_gives_one_line_for_each_page(web: FakeWeb) -> None:
    """A person sees the count, the next part, and the old title of a page."""
    add(web, LOST, "search-titles", "current-titles")

    lines, _errors = text_of("search", LOST, OLD_TITLES, "--titles", "--limit", "5")

    assert lines[0] == f"5 of 15 pages for '{OLD_TITLES}' in the titles of {LOST}:"
    assert "--resume" in lines[1]
    assert any("| found as Subway" in line for line in lines)


def test_fandom_gives_no_snippets_and_no_total(web: FakeWeb) -> None:
    """Its search is a different engine."""
    add(web, FANDOM, "search-fandom")

    result = passed("search", FANDOM, "clown", "--limit", "3")

    assert result["total"] is None
    assert {row["snippet"] for row in result["pages"]} == {None}


def test_a_wiki_that_refuses_a_search_of_the_titles_names_the_prefix(
    web: FakeWeb,
) -> None:
    """Fandom and Wikipedia give the error with the status 200."""
    add(web, FANDOM, "search-no-titles")
    add(web, WIKIPEDIA, "search-no-titles")

    code, envelope = run("search", FANDOM, "clown", "--titles")
    _, other = run("search", WIKIPEDIA, "clown", "--titles")

    assert (code, envelope["error"]["code"]) == (2, "title_search_off")
    assert "--prefix" in envelope["error"]["next"]
    assert "intitle:" not in envelope["error"]["next"]
    assert "intitle:" in other["error"]["next"]


def test_a_prefix_gives_each_title_that_starts_with_the_words(web: FakeWeb) -> None:
    """With --text, one file has the text of each page below its title."""
    texts = {
        "query": {
            "pages": [
                {
                    "title": "Chuckles The Clown",
                    "revisions": [
                        {
                            "size": 9,
                            "timestamp": "2024-04-03T03:03:30Z",
                            "slots": {"main": {"content": "The text."}},
                        }
                    ],
                },
                {"title": "Chuckles The Clown (Found 80's Premium Rate Telephone"},
            ]
        }
    }
    add(web, FANDOM, "search-prefix", json_answer(texts))

    result = passed("search", FANDOM, "Chuckles", "--prefix", "--text")

    assert params(web, 1)["apprefix"] == "Chuckles"
    assert params(web)["pageids"] == "122331|21347"
    assert [row["size"] for row in result["pages"]] == [9, None]
    address = "https://lostmediaarchive.fandom.com/wiki/Chuckles_The_Clown"
    expected = f"===== Chuckles The Clown | {address} =====\nThe text."
    assert read(result["path"]) == expected


def test_a_prefix_of_a_category_finds_also_one_with_no_page(web: FakeWeb) -> None:
    """The list of the pages has fewer categories than the wiki."""
    add(web, FANDOM, "search-categories")

    result = passed("search", FANDOM, "Lost Mandarin", "--prefix", "--namespace", "14")

    assert params(web)["list"] == "allcategories"
    assert [row["title"] for row in result["pages"]] == [
        "Category:Lost Mandarin Chinese dubs",
        "Category:Lost Mandarin dubs",
    ]
    assert result["path"] is None


def test_a_list_of_categories_has_no_texts(web: FakeWeb) -> None:
    """A category can have no page, so the option does not go with it."""
    code, envelope = run(
        "search", FANDOM, "Lost", "--prefix", "--namespace", "14", "--text"
    )

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "--text" in envelope["error"]["message"]
    assert web.requests == []


def test_a_search_with_no_result_is_empty_and_not_an_error(web: FakeWeb) -> None:
    """The text of the summary ends as a sentence, because no list follows."""
    empty = {"query": {"searchinfo": {"totalhits": 0}, "search": []}}
    add(web, LOST, json_answer(empty))

    lines, _errors = text_of("search", LOST, "no such words", "--titles")

    assert lines == [
        f"0 pages for 'no such words' in the titles of {LOST}.",
    ]


def test_a_list_continues_with_its_key(web: FakeWeb) -> None:
    """The key is short, and the next part starts where the first one stopped."""
    add(web, LOST, "category", "category-next")

    first = passed("category", LOST, STATUS, "--limit", "2")
    second = passed(
        "category", LOST, STATUS, "--limit", "2", "--resume", first["resume_key"]
    )

    place = json.loads(wiki("category").content)["continue"]
    assert params(web)["cmcontinue"] == place["cmcontinue"]
    assert params(web)["cmtitle"] == f"Category:{STATUS}"
    titles = [row["title"] for part in (first, second) for row in part["pages"]]
    assert len(set(titles)) == len(titles) == PART + PART
    assert first["pages"][0]["namespace"] == 0


@pytest.mark.parametrize("key", ["../../a", "0123abcd", None])
def test_a_key_that_is_not_from_this_list_stops_the_command(
    web: FakeWeb, key: str | None
) -> None:
    """A key of another category would give wrong rows with no error."""
    add(web, LOST, "category")
    other = passed("category", LOST, STATUS, "--limit", "2")["resume_key"]

    code, envelope = run("category", LOST, "Found media", "--resume", key or other)

    assert (code, envelope["error"]["code"]) == (2, "resume_not_found")
    assert len(web.requests) == 1 + 1


@pytest.mark.parametrize(
    ("stopped", "code", "wait"),
    [
        (failed("maxlag"), 4, "some minutes later."),
        (httpx.Response(403), 4, "again later."),
    ],
    ids=["temporary", "other"],
)
def test_only_a_temporary_error_after_the_first_part_names_the_key(
    web: FakeWeb, stopped: httpx.Response, code: int, wait: str
) -> None:
    """The same command would read the first part again.

    The test makes the errors by hand, because a recording must not cause one.
    """
    add(web, LOST, "category", *[stopped] * 9)

    found, envelope = run("category", LOST, STATUS, "--limit", "700")

    key = envelope["result"]["resume_key"]
    assert found == code
    assert "run the same command again" not in envelope["error"]["next"]
    assert envelope["error"]["next"].endswith(wait)
    assert (f"--resume {key}" in envelope["error"]["next"]) == (wait[0] == "s")


def test_a_page_that_somebody_deletes_does_not_stop_the_search(
    web: FakeWeb,
) -> None:
    """The wiki then gives only its number. The test makes the answers by hand."""
    rows = [{"ns": 0, "pageid": number, "title": f"P{number}"} for number in (1, 2)]
    details = [{"ns": 0, **rows[0]}, {"pageid": 2, "missing": True}]
    add(
        web,
        LOST,
        json_answer({"query": {"search": rows}}),
        json_answer({"query": {"pages": details}}),
    )

    result = passed("search", LOST, "P", "--titles")

    assert [row["title"] for row in result["pages"]] == ["P1", "P2"]


def test_one_call_follows_the_list_up_to_the_limit(web: FakeWeb) -> None:
    """One request gives at most 500 rows, and the next one gets the rest."""
    page = {"pageid": 1, "ns": 0, "title": "A"}
    full = {
        "continue": {"cmcontinue": "next", "continue": "-||"},
        "query": {"categorymembers": [page] * 500},
    }
    add(
        web,
        LOST,
        json_answer(full),
        json_answer({**full, "query": {"categorymembers": [page] * 100}}),
    )

    code, envelope = run("category", LOST, "Category:Found media", "--limit", "600")

    assert code == 0
    assert [params(web, at)["cmlimit"] for at in (1, 2)] == ["500", "100"]
    assert params(web)["cmtitle"] == "Category:Found media"
    [path] = envelope["files"]
    assert len(json.loads(read(path))["pages"]) == 500 + 100


def test_a_rate_limit_keeps_the_rows_and_the_key(web: FakeWeb) -> None:
    """The exit code is 5, and the next call continues after the last row."""
    add(web, LOST, "category", "category-texts", WAITING, "category-next")

    code, envelope = run("category", LOST, STATUS, "--text", "--limit", "60")

    assert (code, envelope["error"]["code"]) == (5, "rate_limited")
    result = envelope["result"]
    assert len(result["pages"]) == PART
    assert "0-sen Hayato" in read(result["path"])
    assert envelope["files"] == [result["path"]]
    assert params(web, 1)["cmtype"] == "page"
    run("category", LOST, STATUS, "--text", "--resume", result["resume_key"])
    assert "cmcontinue" in params(web, 4)


@pytest.mark.parametrize(
    ("typed", "asked"),
    [
        ("Material encontrado", "Category:Material encontrado"),
        ("Categoría:Material encontrado", "Categoría:Material encontrado"),
        ("Serie: 2", "Category:Serie: 2"),
    ],
)
def test_a_category_can_have_the_word_of_its_wiki(
    web: FakeWeb, typed: str, asked: str
) -> None:
    """A name from a page of the wiki has the word in the language of the wiki."""
    add(web, SPANISH, "category")

    passed("category", SPANISH, typed, "--limit", "2")

    assert params(web)["cmtitle"] == asked


EMPTY = {"query": {"searchinfo": {"totalhits": 0}, "search": []}}


@pytest.mark.parametrize("host", [LOST, FANDOM])
@pytest.mark.parametrize("operator", ["intitle:", "insource:"])
def test_an_empty_list_for_an_operator_tells_the_cause(
    web: FakeWeb, host: str, operator: str
) -> None:
    """Trap: these wikis give an empty list and no error."""
    words = f"cartoon {operator}clown"
    add(web, host, json_answer(EMPTY), json_answer(EMPTY))
    cause = f"{host} probably does not know `{operator}`, and such a wiki gives an "
    cause += "empty list. Search with no operator"

    _code, envelope = run("search", host, words)
    lines, _errors = text_of("search", host, words)

    assert envelope["summary"] == (
        f"0 pages for '{words}' in the text of {host}. {cause}"
    )
    assert lines == [f"{envelope['summary']}."]


@pytest.mark.parametrize(
    ("host", "words", "answer"),
    [
        (WIKIPEDIA, "intitle:clown", json_answer(EMPTY)),
        (LOST, "clown", json_answer(EMPTY)),
        (LOST, "the word intitle", json_answer(EMPTY)),
        (LOST, "intitle:clown", "search-text"),
    ],
)
def test_another_search_does_not_name_the_operator(
    web: FakeWeb, host: str, words: str, answer: str | httpx.Response
) -> None:
    """The wiki knows the operator, the words have none, or the list has rows."""
    add(web, host, answer)

    _code, envelope = run("search", host, words, "--limit", "3")

    assert envelope["summary"].endswith(f" in the text of {host}")


def test_a_search_that_the_wiki_stops_does_not_name_the_operator(web: FakeWeb) -> None:
    """The list is empty because of the limit, and not because of the words."""
    add(web, LOST, WAITING)

    code, envelope = run("search", LOST, "intitle:clown")

    assert code != 0
    assert "operator" not in json.dumps(envelope)


def test_an_empty_category_tells_how_to_find_its_name(web: FakeWeb) -> None:
    """A wiki gives the same answer for a category that does not exist."""
    add(web, LOST, json_answer({"query": {"categorymembers": []}}))

    lines, errors = text_of("category", LOST, "No such thing")

    assert lines == [f"0 pages in the category No such thing of {LOST}."]
    assert "--prefix --namespace 14" in errors


def test_the_history_starts_with_the_first_revision(web: FakeWeb) -> None:
    """The change is the difference in bytes to the revision before."""
    add(web, WIKIPEDIA, "history")

    result = passed("history", WIKIPEDIA, FILM, "--limit", "3")

    assert params(web)["rvdir"] == "newer"
    assert result["is_redirect"] is False
    assert [row["change"] for row in result["revisions"]] == [2946, 0, 1]
    assert result["revisions"][0]["revision"] == FIRST
    assert result["resume_key"]


def test_the_history_of_an_old_title_does_not_follow_the_redirect(
    web: FakeWeb,
) -> None:
    """The old text of a merged article is in the history of the old title."""
    add(web, LOST, "history-redirect")

    lines, _errors = text_of("history", LOST, OLD_TITLE, "--newest")

    assert params(web)["rvdir"] == "older"
    assert "redirects" not in params(web)
    assert "which is a redirect now" in lines[0]
    assert lines[1].startswith("146330 2021-05-24T04:26:17Z 95 (+95) ***: ")


def test_the_next_part_of_a_history_has_the_facts_of_the_page(web: FakeWeb) -> None:
    """The wiki sends them again only when the place does not name them as complete."""
    add(web, WIKIPEDIA, "history", "history")
    args = ("history", WIKIPEDIA, FILM, "--limit", "3")

    key = passed(*args)["resume_key"]
    passed(*args, "--resume", key)

    assert params(web)["continue"] == "||"


def test_the_history_of_a_title_of_another_wiki_is_empty(web: FakeWeb) -> None:
    """The answer then has no page."""
    add(web, WIKIPEDIA, "pages-of-another-wiki")

    lines, _errors = text_of("history", WIKIPEDIA, "fr:Paris")

    assert lines == [f"0 revisions of fr:Paris, on {WIKIPEDIA}."]


def test_a_hidden_user_and_an_unknown_revision_before_are_null(web: FakeWeb) -> None:
    """An administrator can hide a user. The test makes the answer by hand."""
    revision = {"revid": 7, "parentid": 6, "size": 5, "timestamp": "2020-01-01T00:00Z"}
    revisions = [{**revision, "userhidden": True}]
    pages = [{"pageid": 1, "title": "A", "revisions": revisions}]
    add(web, LOST, json_answer({"query": {"pages": pages}}))

    lines, errors = text_of("history", LOST, "A")

    assert lines[1] == "7 2020-01-01T00:00Z 5 a hidden user"
    assert errors == ""


def test_the_history_of_a_deleted_article_names_the_log(web: FakeWeb) -> None:
    """The exit code is 0, because the wiki answered."""
    add(web, WIKIPEDIA, "history-missing")

    lines, errors = text_of("history", WIKIPEDIA, DELETED)

    assert lines == [f"0 revisions of {DELETED}, on {WIKIPEDIA}."]
    assert "lmt wiki log" in errors


def test_the_log_gives_the_reason_of_a_deletion(web: FakeWeb) -> None:
    """The comment names the discussion of the deletion."""
    add(web, WIKIPEDIA, "log")

    result = passed("log", WIKIPEDIA, DELETED, "--type", "delete")

    assert params(web)["letype"] == "delete"
    entry = result["entries"][0]
    assert (entry["type"], entry["action"]) == ("delete", "delete")
    assert "Articles for deletion/Heat Melts Cube" in entry["comment"]


def test_the_log_shows_one_line_for_each_entry(web: FakeWeb) -> None:
    """An entry with no comment has only its time, its kind and its user."""
    add(web, WIKIPEDIA, "log")

    lines, _errors = text_of("log", WIKIPEDIA, DELETED)

    assert "letype" not in params(web)
    assert lines[0] == f"4 entries in the logs for {DELETED}, on {WIKIPEDIA}:"
    assert "2024-11-01T00:40:44Z patrol/patrol ***" in lines


def test_the_log_gives_the_new_title_of_a_page_that_moved(web: FakeWeb) -> None:
    """The comment of a move can be empty."""
    add(web, LOST, "log-move", "log-move")
    args = ("log", LOST, OLD_TITLE, "--limit", "1")

    result = passed(*args)
    lines, _errors = text_of(*args)

    assert result["entries"][0]["moved_to"] == TITLE
    assert f"move/move to {TITLE}" in lines[-1]


@pytest.mark.parametrize(
    "code", ["FailedToCallUnifiedSearch", "cirrussearch-too-busy-error", "maxlag"]
)
def test_a_temporary_error_inside_a_good_answer_is_sent_again(
    web: FakeWeb, code: str
) -> None:
    """Trap: the status is 200, and only the field `error` tells the failure."""
    add(web, LOST, failed(code), "search-text")

    assert passed("search", LOST, "clown cried", "--limit", "3")["pages"]
    assert web.waits == [2]


def test_a_temporary_error_after_the_retries_gives_its_code(web: FakeWeb) -> None:
    """The message has the code and the text of the wiki."""
    add(web, LOST, *[failed("maxlag") for _ in range(5)])

    code, envelope = run("search", LOST, "clown cried")

    assert (code, envelope["error"]["code"]) == (4, "wiki_error")
    assert "maxlag: The text of maxlag." in envelope["error"]["message"]
    assert "some minutes later" in envelope["error"]["next"]
    assert not web.routes[APIS[LOST][0]]


def test_another_error_of_the_api_gets_no_retry(web: FakeWeb) -> None:
    """The words of an article can hold a code, and only the field counts."""
    add(web, LOST, failed("readapidenied"))

    code, envelope = run("search", LOST, "maxlag")

    assert (code, envelope["error"]["code"]) == (4, "wiki_error")
    assert web.waits == []
