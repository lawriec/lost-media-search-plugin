"""`lmt forum list` with recorded answers, and the addresses that no reader reads."""

from pathlib import Path

import pytest

from tests.toolkit.commands.forum_run import (
    ARCHIVE_WIKI,
    FORUM,
    SCRIPT,
    Data,
    call,
    changed_page,
    changed_talk,
    failed,
    page,
    passed,
    talk,
)
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorders.fandom import CATEGORY

BOARD = f"https://{FORUM}/board/2"
LAST = "309"
VALUES = {"--from": "2020"}
TALK = f"https://{ARCHIVE_WIKI}/f"
WIKI = f"{ARCHIVE_WIKI}{SCRIPT}"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def titles(result: Data) -> list[str]:
    """Give the title of each thread."""
    return [row["title"] for row in result["threads"]]


def test_with_no_address_the_command_gives_the_boards(web: FakeWeb) -> None:
    """The boards need no request."""
    result = passed("list")

    assert [row["id"] for row in result["boards"]] == ["2", "7", "10", "6"]
    assert result["board"] is None
    assert result["pages_read"] == []
    assert not web.requests
    assert f"Lost media | {BOARD}/lost-media" in call("list").stdout


@pytest.mark.parametrize("option", ["--match", "--from", "--limit", "--pages"])
def test_a_filter_needs_a_board(web: FakeWeb, option: str) -> None:
    """The list of the boards has no threads to filter."""
    error = failed("list", option, VALUES.get(option, "2"))["error"]

    assert error["code"] == "invalid_input"
    assert option in error["message"]
    assert not web.requests


def test_a_match_reads_each_form_of_an_accent(web: FakeWeb) -> None:
    """The accent can be a part of the letter, or a character after it."""
    title = ("The Lost Media and", "The Lost Pok\u00e9mon and")
    web.add(f"{FORUM}/board/2", changed_page("board", title))

    result = passed("list", BOARD, "--match", "Poke\u0301mon", "--pages", "1")

    assert len(result["threads"]) == 1


def test_a_board_of_the_forum(web: FakeWeb) -> None:
    """A fixed thread is first, and the forum gives no date of the start."""
    web.add(f"{FORUM}/board/2", page("board"))

    result = passed("list", f"{BOARD}/lost-media")

    first, second = result["threads"]
    assert first["title"] == "The Lost Media and Research Handbook"
    assert first["url"] == f"https://{FORUM}/thread/11497"
    assert first["author"] == "member-6"
    assert first["last_post"] == "2026-07-27T13:06:48Z"
    assert (first["reply_count"], first["sticky"], first["created"]) == (92, True, None)
    assert first["first_words"].startswith("Hello everyone!")
    assert second["sticky"] is False
    assert result["board"]["name"] == "Lost media"
    assert (result["pages_read"], result["more"]) == ([1], True)


def test_the_last_page_of_a_board(web: FakeWeb) -> None:
    """The output has one line for each thread."""
    web.add(f"{FORUM}/board/2", page("board-last"))

    result = call("list", BOARD, "--page", LAST)

    lines = result.stdout.splitlines()
    assert lines[0] == "1 thread from 1 page of Lost media:"
    assert lines[1].startswith("Gordon Bleugh behind the scenes footage | ")
    assert "There is more" not in result.stdout


def test_a_page_after_the_end_of_a_board(web: FakeWeb) -> None:
    """The forum gives its last page for such a number."""
    web.add(f"{FORUM}/board/2", page("board-last"))

    error = failed("list", BOARD, "--page", "999")["error"]

    assert error["code"] == "invalid_input"
    assert LAST in error["message"]


def test_a_board_with_no_thread_is_an_error(web: FakeWeb) -> None:
    """A changed page must not look like an empty board."""
    change = ("item thread", "item topic")
    web.add(f"{FORUM}/board/2", changed_page("board", change))

    assert failed("list", BOARD)["error"]["code"] == "form_changed"


def test_the_words_of_a_match_are_in_the_title_or_the_first_words(web: FakeWeb) -> None:
    """The match reads the first pages of the board, and case has no effect."""
    pages = [
        changed_page("board", ('"state-selected"><a>1<', f'"state-selected"><a>{n}<'))
        for n in range(1, 6)
    ]
    web.add(f"{FORUM}/board/2", *pages)

    result = passed("list", BOARD, "--match", "HANDBOOK everyone")

    assert titles(result) == ["The Lost Media and Research Handbook"]
    assert result["pages_read"] == [1, 2, 3, 4, 5]


def test_a_match_with_no_thread_is_an_empty_list(web: FakeWeb) -> None:
    """The output names the pages that the command read, and the next one."""
    web.add(f"{FORUM}/board/2", page("board"))

    result = call("list", BOARD, "--match", "no such words", "--pages", "1")

    first, last = result.stdout.splitlines()
    assert first == "0 threads for 'no such words' from 1 page of Lost media."
    assert last == "There is more. Give --page 2."


def test_a_period_uses_the_last_post_of_the_forum(web: FakeWeb) -> None:
    """The reader stops at a page that is older than the period."""
    web.add(f"{FORUM}/board/2", page("board"))

    day = passed("list", BOARD, "--from", "2026-12-24", "--to", "2026-12-24")
    web.add(f"{FORUM}/board/2", page("board"))
    later = passed("list", BOARD, "--from", "2026-12-25", "--pages", "3")

    assert [row["last_post"][:10] for row in day["threads"]] == ["2026-12-24"]
    assert day["since"] == day["until"] == "2026-12-24"
    assert later["threads"] == []
    assert (later["pages_read"], later["more"]) == ([1], False)


def test_a_limit_stops_the_reader(web: FakeWeb) -> None:
    """The last line tells that the read page has more threads."""
    web.add(f"{FORUM}/board/2", page("board"))

    result = call("list", BOARD, "--limit", "1", "--pages", "3")

    assert result.stdout.startswith("1 thread from 1 page of Lost media:")
    assert result.stdout.endswith("Give a larger --limit.\n")
    assert len(web.requests) == 1


def test_an_error_after_the_first_page_keeps_the_threads(web: FakeWeb) -> None:
    """The error has the threads so far as its partial result."""
    web.add(f"{FORUM}/board/2", page("board"), *[html_answer(500) for _ in range(3)])

    envelope = failed("list", BOARD, "--pages", "2")

    assert titles(envelope["result"])[0] == "The Lost Media and Research Handbook"
    assert envelope["result"]["pages_read"] == [1]
    assert envelope["result"]["more"] is True


def test_the_discussions_of_a_wiki_have_threads_and_categories(web: FakeWeb) -> None:
    """One request gives the two."""
    web.add(WIKI, talk("threads"))

    result = passed("list", f"{ARCHIVE_WIKI}/f")

    first = result["threads"][0]
    assert first["created"].startswith("2026-12-24")
    assert first["first_words"].startswith("https://santatracker.google.com/")
    assert first["last_post"] is first["sticky"] is None
    assert first["url"].startswith(f"{TALK}/p/")
    categories = {row["name"]: row["url"] for row in result["boards"]}
    assert categories["Article requests"] == f"{TALK}?catId={CATEGORY}"
    assert result["board"]["name"] == "all categories"
    assert "The categories:\n" in _text(web)


def _text(web: FakeWeb) -> str:
    web.add(WIKI, talk("threads"))
    return call("list", TALK).stdout


def test_a_category_of_a_wiki(web: FakeWeb) -> None:
    """The second page is the last one, so the board has no more threads."""
    web.add(WIKI, talk("category"), talk("category-last"))

    result = passed("list", f"{TALK}?catId={CATEGORY}", "--pages", "5")

    assert result["board"]["name"] == "Article requests"
    assert "Lost Scratch Projects before 104" in titles(result)[1:]
    assert (result["pages_read"], result["more"]) == ([1, 2], False)
    assert [each.url.params["page"] for each in web.requests] == ["0", "1"]


def test_a_thread_that_moved_to_the_next_page_comes_one_time(web: FakeWeb) -> None:
    """A new thread during the read moves the other ones."""
    web.add(WIKI, talk("category"), talk("category"))

    result = passed("list", f"{TALK}?catId={CATEGORY}", "--pages", "2")

    assert len(result["threads"]) == 1


@pytest.mark.parametrize("address", [TALK, f"{TALK}?catId=1"])
def test_a_wiki_with_no_such_board(web: FakeWeb, address: str) -> None:
    """Some wikis have no Discussions."""
    web.add(WIKI, talk("thread-missing"))

    assert failed("list", address)["error"]["code"] == "not_found"


@pytest.mark.parametrize("name", ["threads", None])
def test_a_page_after_the_end_of_a_wiki(web: FakeWeb, name: str | None) -> None:
    """An answer after the last page has an empty list, or none."""

    def empty(data: Data) -> None:
        del data["_embedded"]["threads"]
        if name is not None:
            data["_embedded"][name] = []

    web.add(WIKI, changed_talk("threads", empty))

    error = failed("list", TALK, "--page", "99")["error"]

    assert error["code"] == "invalid_input"
    assert "has no page 99" in error["message"]


def test_a_page_with_only_hidden_threads_does_not_stop_the_list(web: FakeWeb) -> None:
    """The wiki counts a hidden thread, and it does not give the thread."""

    def hidden(data: Data) -> None:
        data["_embedded"]["threads"] = []
        data["_links"].pop("next", None)

    web.add(WIKI, talk("threads"), changed_talk("threads", hidden))

    result = passed("list", TALK, "--pages", "3")

    assert (result["pages_read"], result["more"]) == ([1, 2], False)


def test_a_list_that_ends_before_its_next_page_is_complete(web: FakeWeb) -> None:
    """A person can delete a thread during the read."""

    def after_the_end(data: Data) -> None:
        data["_embedded"]["threads"] = []
        data["threadCount"] = 1

    web.add(WIKI, talk("threads"), changed_talk("threads", after_the_end))

    result = passed("list", TALK, "--pages", "3")

    assert (result["pages_read"], result["more"]) == ([1], False)


def test_a_list_with_a_count_and_no_thread_is_an_error(web: FakeWeb) -> None:
    """A changed answer must not look like an empty board."""

    def empty(data: Data) -> None:
        data["_embedded"]["threads"] = []

    web.add(WIKI, changed_talk("threads", empty))

    assert failed("list", TALK)["error"]["code"] == "form_changed"


def test_an_empty_board_with_a_period_is_no_error(web: FakeWeb) -> None:
    """The wiki counts no thread."""

    def empty(data: Data) -> None:
        data["_embedded"]["threads"] = []
        data["threadCount"] = 0
        data["_links"] = {}

    web.add(WIKI, changed_talk("threads", empty))

    assert passed("list", TALK, "--from", "2020")["threads"] == []


@pytest.mark.parametrize(
    "address",
    [
        "https://example.org/f",
        "lost",
        "ftp://forums.lostmediawiki.com/",
        "https://a:b/",
    ],
)
def test_an_address_with_no_reader(web: FakeWeb, address: str) -> None:
    """The next step names the sites that the command reads."""
    error = failed("list", address)["error"]

    assert error["code"] == "unknown_site"
    assert ARCHIVE_WIKI in error["next"]
    assert not web.requests


@pytest.mark.parametrize("host", ["www.reddit.com", "old.reddit.com", "redd.it"])
def test_reddit_has_no_list(web: FakeWeb, host: str) -> None:
    """The next step gives the command that finds its threads."""
    error = failed("list", f"https://{host}/r/lostmedia/")["error"]

    assert error["code"] == "not_for_this_site"
    assert "lmt forum search" in error["next"]
    assert not web.requests


def test_a_thread_is_not_a_board(web: FakeWeb) -> None:
    """The error gives an example, and no request goes out."""
    error = failed("list", f"https://{FORUM}/thread/9440")["error"]

    assert error["code"] == "invalid_input"
    assert "/board/2" in error["next"]
    assert not web.requests
