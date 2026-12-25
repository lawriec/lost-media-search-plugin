"""`lmt forum thread` with recorded answers of the Discussions of Fandom."""

import json
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.forum_run import (
    ARCHIVE_WIKI,
    SCRIPT,
    SCROLLS,
    Data,
    call,
    changed_talk,
    failed,
    passed,
    read,
    talk,
)
from tests.toolkit.fake_web import Answer, FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.fandom import LONG_THREAD, THREAD

ADDRESS = f"https://{ARCHIVE_WIKI}/f/p/{THREAD}"
EDITED_POST = 6
LONG = f"https://{SCROLLS}/f/p/{LONG_THREAD}"
WIKI = f"{ARCHIVE_WIKI}{SCRIPT}"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def small(data: Data) -> None:
    """Make the count of the replies agree with the recorded ones."""
    data["postCount"] = len(data["_embedded"]["doc:posts"])


def long_thread(web: FakeWeb, *more: Answer) -> None:
    """Let the wiki give the first part of the long thread, and these answers."""
    web.add(f"{SCROLLS}{SCRIPT}", talk("thread-long"), *more)


def test_a_thread_has_its_posts_in_their_order(web: FakeWeb) -> None:
    """The first post is number 1, and each reply has its own address."""
    web.add(WIKI, changed_talk("thread", small))

    result = passed("thread", f"{ADDRESS}/r/4400000000000583429")

    text = read(result)
    order = [text.index(f"--- #{number} | ") for number in (1, 3, 6, 11)]
    assert order == sorted(order)
    assert "- https://static.wikia.nocookie.net/" in text
    assert f"{ADDRESS}/r/4400000000000583429\n\nAh yes, V O I D" in text
    assert " | 2026-12-15T11:25:46Z | edited 2026-12-15T11:25:59Z" in text
    assert result["thread"]["title"] == "Status goes WAY TOO FAR"
    assert result["thread"]["last_post"] == "2026-12-23T15:00:31Z"
    assert (result["page_count"], result["more"]) == (1, False)
    assert web.paced == [(ARCHIVE_WIKI, 5)]


def test_a_long_thread_goes_on_from_its_newest_post(web: FakeWeb) -> None:
    """The first answer has no link to the next part."""
    long_thread(web, talk("thread-long-second"), talk("thread-long-end"))

    result = passed("thread", LONG)

    assert [row["number"] for row in result["pages"]] == [1, 2]
    text = read(result)
    assert [f"--- #{number} | " in text for number in (2, 108, 109, 220)] == [True] * 4
    first, second, _end = web.requests
    assert "pivot" not in first.url.params
    newest = max(
        talk("thread-long").json()["_embedded"]["doc:posts"],
        key=lambda each: each["position"],
    )
    assert second.url.params["pivot"] == newest["id"]
    assert (result["page_count"], result["more"]) == (2, False)


def test_a_later_page_of_a_thread(web: FakeWeb) -> None:
    """The reader reads the pages before it, and does not give them."""
    long_thread(web, talk("thread-long-second"))

    result = passed("thread", LONG, "--page", "2", "--pages", "1")

    assert [row["number"] for row in result["pages"]] == [2]
    assert (result["page_count"], result["more"]) == (6, True)
    assert result["thread"]["last_post"] is None


def test_a_page_after_the_end(web: FakeWeb) -> None:
    """The error tells the last page."""
    web.add(WIKI, changed_talk("thread", small))

    error = failed("thread", ADDRESS, "--page", "2")["error"]

    assert error["code"] == "invalid_input"
    assert "1" in error["message"]


def test_a_failed_page_is_missing(web: FakeWeb) -> None:
    """The archive has no pages of the Discussions, so the later pages are missing."""
    long_thread(web, *[html_answer(500) for _ in range(5)])

    result = passed("thread", LONG)

    assert [row["number"] for row in result["pages"]] == [1]
    assert [row["number"] for row in result["missing_pages"]] == [2, 3, 4, 5, 6]


def test_a_failure_before_the_wanted_page_is_the_error(web: FakeWeb) -> None:
    """No page of the result is there to keep."""
    long_thread(web, *[html_answer(500) for _ in range(5)])

    assert failed("thread", LONG, "--page", "2")["result"] is None


def test_a_changed_second_page_keeps_the_first_one(web: FakeWeb) -> None:
    """The error has the pages so far as its partial result."""
    long_thread(web, json_answer({"postCount": 524}))

    envelope = failed("thread", LONG)

    assert envelope["error"]["code"] == "form_changed"
    assert [row["posts"] for row in envelope["result"]["pages"]] == [3]


def test_a_post_that_is_much_too_deep_is_a_changed_form(web: FakeWeb) -> None:
    """The reader follows the parts of a post inside each other."""

    def deepen(data: Data) -> None:
        small(data)
        part: Data = {"type": "text", "text": "deep"}
        for _ in range(3000):
            part = {"type": "paragraph", "content": [part]}
        data["_embedded"]["firstPost"][0]["jsonModel"] = nested(part)

    web.add(WIKI, changed_talk("thread", deepen))

    assert failed("thread", ADDRESS)["error"]["code"] == "form_changed"


def nested(part: Data) -> str:
    """Give the JSON of parts that are too deep for the encoder of Python."""
    heads = []
    while "content" in part:
        heads.append(f'{{"type": "{part["type"]}", "content": [')
        [part] = part["content"]
    return f"{''.join(heads)}{json.dumps(part)}{']}' * len(heads)}"


@pytest.mark.parametrize("sign", ["isDeleted", "isContentSuppressed"])
def test_a_removed_post_keeps_its_place_and_no_text(web: FakeWeb, sign: str) -> None:
    """The file tells that the site removed it."""

    def remove(data: Data) -> None:
        small(data)
        [post] = [
            each
            for each in data["_embedded"]["doc:posts"]
            if each["position"] == EDITED_POST
        ]
        post[sign] = True

    web.add(WIKI, changed_talk("thread", remove))

    text = read(passed("thread", ADDRESS))

    assert "[The site removed this post.]" in text.split("--- #6 ")[1]
    assert "V O I D" not in text


def test_a_poll_a_list_and_a_link_are_in_the_text(web: FakeWeb) -> None:
    """The test makes these forms by hand, because a real post names a person."""
    lines = [
        {"type": "paragraph", "content": [{"type": "text", "text": "The first"}]},
        {"type": "paragraph", "content": [{"type": "text", "text": "The second"}]},
    ]
    items = [{"type": "listItem", "content": [line]} for line in lines]
    link = {"type": "link", "attrs": {"href": "https://a.org/tape"}}
    bold = {"type": "strong"}
    words = {"type": "text", "text": "a tape", "marks": [link, bold]}
    model = {
        "type": "doc",
        "content": [
            {"type": "bulletList", "content": items},
            {"type": "paragraph", "content": [words, {"type": "hardBreak"}]},
        ],
    }
    answers = [{"text": "Yes", "votes": 3}, {"text": "No", "votes": 8}]

    def change(data: Data) -> None:
        small(data)
        post = data["_embedded"]["firstPost"][0]
        post["jsonModel"] = json.dumps(model)
        [attachments] = post["_embedded"]["attachments"]
        attachments["polls"] = [{"question": "Did you see it?", "answers": answers}]

    web.add(WIKI, changed_talk("thread", change))

    text = read(passed("thread", ADDRESS))

    assert "- The first\n" in text
    assert "- The second\n" in text
    assert "a tape\nPoll: Did you see it?\n- Yes (3)\n- No (8)\n" in text
    assert "Links:\n- https://a.org/tape\n" in text


def _no_first_post(data: Data) -> None:
    data["_embedded"]["firstPost"] = []
    data["_embedded"]["doc:posts"] = []


def _no_text(data: Data) -> None:
    post = data["_embedded"]["firstPost"][0]
    for name in ("jsonModel", "rawContent", "renderedContent"):
        del post[name]


@pytest.mark.parametrize("change", [_no_first_post, _no_text])
def test_a_changed_answer_is_an_error_and_not_an_empty_thread(
    web: FakeWeb, change: Callable[[Data], None]
) -> None:
    """The error tells that the form of the site changed."""
    web.add(WIKI, changed_talk("thread", change))

    assert failed("thread", ADDRESS)["error"]["code"] == "form_changed"


def test_an_answer_that_is_no_object_is_an_error(web: FakeWeb) -> None:
    """A list is another form."""
    web.add(WIKI, json_answer([]))

    error = failed("thread", ADDRESS)["error"]

    assert error["code"] == "form_changed"
    assert "lmt archive" not in error["next"]


def test_a_thread_that_does_not_exist(web: FakeWeb) -> None:
    """The wiki gives the status 404."""
    web.add(WIKI, talk("thread-missing"))

    error = failed("thread", ADDRESS)["error"]

    assert error["code"] == "not_found"
    assert "lmt archive" not in error["next"]


def test_an_article_is_not_a_thread(web: FakeWeb) -> None:
    """The error gives an example, and no request goes out."""
    error = failed("thread", f"https://{ARCHIVE_WIKI}/wiki/Home")["error"]

    assert error["code"] == "invalid_input"
    assert "/f/p/<number>" in error["next"]
    assert not web.requests


def test_the_wiki_of_another_language(web: FakeWeb) -> None:
    """The language is a part of the path of each request."""
    web.add("lostmedia.fandom.com/es/wikia.php", changed_talk("thread", small))

    result = passed("thread", f"https://lostmedia.fandom.com/es/f/p/{THREAD}")

    address = result["thread"]["url"]
    assert address == f"https://lostmedia.fandom.com/es/f/p/{THREAD}"


def test_a_thread_whose_replies_are_removed_keeps_its_first_post(web: FakeWeb) -> None:
    """A warning tells the two possible causes."""

    def remove(data: Data) -> None:
        data["postCount"] = 1
        del data["_embedded"]["doc:posts"]

    web.add(WIKI, changed_talk("thread", remove), talk("thread-long-end"))

    result = call("thread", ADDRESS)

    assert result.stdout.startswith("1 post of ")
    assert "the wiki counts 1 replies and gave 0" in result.stderr


def test_a_rate_limit_is_the_error_of_the_command(web: FakeWeb) -> None:
    """The pages so far are the partial result, and the next step has the next page."""
    long_thread(web, *[httpx.Response(429, text="Too many") for _ in range(5)])

    envelope = failed("thread", LONG)

    assert envelope["error"]["code"] == "rate_limited"
    assert "--page 2" in envelope["error"]["next"]
    assert [row["number"] for row in envelope["result"]["pages"]] == [1]


def test_a_category_with_an_empty_name_is_no_board(web: FakeWeb) -> None:
    """The file has no line for the board."""

    def change(data: Data) -> None:
        small(data)
        data["forumName"] = ""

    web.add(WIKI, changed_talk("thread", change))

    result = passed("thread", ADDRESS)

    assert result["thread"]["board"] is None
    assert "Board:" not in read(result)


def test_an_account_with_no_name_and_half_a_character(web: FakeWeb) -> None:
    """The file tells that the name is not there, and it has the rest of the text."""

    def change(data: Data) -> None:
        small(data)
        post = data["_embedded"]["firstPost"][0]
        post["createdBy"]["name"] = None
        post["jsonModel"], post["rawContent"] = None, "Half \ud83d of it"

    web.add(WIKI, changed_talk("thread", change))

    text = read(passed("thread", ADDRESS))

    assert "--- #1 | no name | " in text
    assert "Half \N{REPLACEMENT CHARACTER} of it" in text


def test_a_full_part_with_no_count_of_more_can_have_a_next_page(web: FakeWeb) -> None:
    """The count of the wiki can be too small when a person writes a new reply."""

    def fill(data: Data) -> None:
        [first, *_] = data["_embedded"]["doc:posts"]
        posts = [{**first, "position": number} for number in range(2, 102)]
        data["_embedded"]["doc:posts"] = posts
        data["postCount"] = 101

    web.add(WIKI, changed_talk("thread", fill))

    result = passed("thread", ADDRESS, "--pages", "1")

    assert (result["page_count"], result["more"]) == (2, True)


def test_a_long_thread_with_no_reply_is_an_error(web: FakeWeb) -> None:
    """A thread with 524 replies does not lose all of them, so the form changed."""

    def rename(data: Data) -> None:
        data["_embedded"]["posts"] = data["_embedded"].pop("doc:posts")

    long_thread(web, talk("thread-long-end"))
    web.routes[f"{SCROLLS}{SCRIPT}"][0] = changed_talk("thread-long", rename)

    assert failed("thread", LONG)["error"]["code"] == "form_changed"
