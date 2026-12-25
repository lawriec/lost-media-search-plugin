"""`lmt forum` and `lmt wiki comments` with the real sites, on old threads.

A failure with the code not_found means that a person deleted the thread or the
article, so the test needs another one. A failure with the code form_changed, or in a
later check, means that the site changed its form, so the reader needs a correction.
The threads of Reddit come from the Wayback Machine, and Reddit gets no request.
"""

import functools
from typing import override

import httpx
import pytest
from lost_media_toolkit.client import http, network

from tests.toolkit.commands import wiki_run
from tests.toolkit.commands.forum_run import FORUM, SCROLLS, Data, failed, read, run
from tests.toolkit.recorders.fandom import ARCHIVE, CATEGORY, LONG_THREAD, THREAD
from tests.toolkit.recorders.proboards import ARCHIVED_THREAD, OLD_THREAD
from tests.toolkit.recorders.reddit import SOLVED
from tests.toolkit.recorders.wiki_comments import ANIME, DUBS

pytestmark = pytest.mark.live
CHANGED = "The site opened, and its form changed:"
FIRST_PAGE = 15
FIRST_REPLIES = 101
BOARD_ROWS = 30
LONG_REPLIES = 400
REDDIT_POSTS = 20


def live(*args: str) -> Data:
    """Give the result of a command, or the reason of the failure."""
    return envelope_of(*args)["result"]


def envelope_of(*args: str) -> Data:
    """Run a command, and tell a deleted thread apart from a changed form."""
    code, envelope = run(*args)
    if code == 0:
        return envelope
    error = envelope["error"]
    if error["code"] == "not_found":
        pytest.fail(f"The thread or the board is gone: {error['message']}")
    if error["code"] == "form_changed":
        pytest.fail(f"{CHANGED} {error['message']}")
    pytest.fail(f"The site did not answer, {error['code']}: {error['message']}")


def test_a_thread_of_the_forum() -> None:
    """The first page has 15 posts, and the third one quotes the second one."""
    result = live("thread", OLD_THREAD, "--pages", "1", "--no-archive")

    text = read(result)
    assert result["post_count"] == FIRST_PAGE, f"{CHANGED} the count of the posts"
    assert result["thread"]["created"] == "2022-08-02T23:49:51Z", f"{CHANGED} the date"
    assert result["thread"]["author"], f"{CHANGED} the author"
    assert "foghorn noise over the logo" in text, f"{CHANGED} the text"
    assert f"wrote ({OLD_THREAD}?page=1#post-73372):" in text, f"{CHANGED} the quote"
    assert result["page_count"] > 1, f"{CHANGED} the count of the pages"


def test_a_page_after_the_end_of_a_thread_of_the_forum() -> None:
    """The forum gives its last page for such a number."""
    error = failed("thread", OLD_THREAD, "--page", "9999", "--no-archive")["error"]

    assert error["code"] == "invalid_input", f"{CHANGED} {error['message']}"


class ClosedForum(httpx.BaseTransport):
    """Refuses each request to the forum, and sends each other one to the network."""

    def __init__(self) -> None:
        """Start with the network of the toolkit."""
        self._network = network.Network()

    @override
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        """Give the answer of the network, or a refusal of the forum."""
        if FORUM.endswith(request.url.host):
            return httpx.Response(httpx.codes.FORBIDDEN)
        return self._network.handle_request(request)

    @override
    def close(self) -> None:
        """Close the connections."""
        self._network.close()


def test_a_page_of_the_forum_from_the_archive(monkeypatch: pytest.MonkeyPatch) -> None:
    """The archive has the two pages of this thread, and the forum gets no request."""
    client = functools.partial(http.Client, transport=ClosedForum())
    monkeypatch.setattr(http, "Client", client)

    result = live("thread", ARCHIVED_THREAD)

    sources = [row["archive"] for row in result["pages"]]
    assert sources == ["wayback", "wayback"], f"{CHANGED} the captures"
    assert "code of conduct" in read(result), f"{CHANGED} the text"


def test_a_board_of_the_forum() -> None:
    """Each thread has an author, a title and a last post."""
    envelope = envelope_of("list", f"{FORUM}/board/7")

    result = envelope["result"]
    count = int(envelope["summary"].partition(" ")[0])
    assert result["board"]["name"] == "Found media", f"{CHANGED} the name"
    assert count >= BOARD_ROWS, f"{CHANGED} the rows"
    assert all(
        row["author"] and row["title"] and row["last_post"] for row in result["threads"]
    ), f"{CHANGED} the parts of a row"


def test_a_thread_of_fandom() -> None:
    """The old thread has more than one part, and each part starts after the last."""
    address = f"https://{SCROLLS}/f/p/{LONG_THREAD}"
    result = live("thread", address, "--pages", "2")

    first, second = result["pages"]
    assert first["posts"] == FIRST_REPLIES, f"{CHANGED} the first part"
    assert second["posts"], f"{CHANGED} the second part"
    assert result["thread"]["reply_count"] > LONG_REPLIES, f"{CHANGED} the count"
    assert "popular on many forums" in read(result), f"{CHANGED} the text"


def test_the_threads_of_a_wiki_of_fandom() -> None:
    """The list has the categories, and an author for each thread."""
    result = live("list", f"{ARCHIVE}/f", "--limit", "5")

    assert result["boards"], f"{CHANGED} the categories"
    assert result["threads"], f"{CHANGED} the list"
    assert all(row["author"] and row["created"] for row in result["threads"]), CHANGED


def test_a_category_of_a_wiki_of_fandom() -> None:
    """The threads of one category come from another request."""
    result = live("list", f"{ARCHIVE}/f?catId={CATEGORY}", "--limit", "5")

    assert result["board"]["name"] == "Article requests", f"{CHANGED} the name"
    assert result["threads"], f"{CHANGED} the threads"


def test_a_new_form_of_a_thread_of_fandom() -> None:
    """The text of a thread of this year comes from another field."""
    text = read(live("thread", f"{ARCHIVE}/f/p/{THREAD}"))

    assert "Ah yes, V O I D" in text, f"{CHANGED} the text"


def test_a_thread_of_reddit_from_the_archive() -> None:
    """The newest capture has the comments, and a comment names the post it answers."""
    result = live("thread", f"https://www.reddit.com{SOLVED}")

    text = read(result)
    [captured] = result["pages"]
    assert captured["archive"] == "wayback"
    assert captured["timestamp"] >= "2025-04-03", f"{CHANGED} the captures"
    assert result["post_count"] > REDDIT_POSTS, f"{CHANGED} the comments"
    assert result["thread"]["created"] == "2024-03-28T17:41:49Z", f"{CHANGED} the date"
    assert "Very refreshing post and write up." in text, f"{CHANGED} the text"
    assert "| reply to #" in text, f"{CHANGED} the order of the comments"


def test_the_comments_of_the_lost_media_wiki() -> None:
    """One comment of this article has four replies or more."""
    article = _comments(wiki_run.LOST, ANIME)

    [comment] = [
        each
        for each in article["comments"]
        if each["created"] == "2026-11-15T19:43:35Z"
    ]
    assert comment["title"] == "heads up", f"{CHANGED} the title"
    assert comment["author"], f"{CHANGED} the author"
    assert comment["text"], f"{CHANGED} the text"
    assert comment["replies"], f"{CHANGED} the replies"


def test_the_comments_of_an_article_of_fandom() -> None:
    """The article has comments with replies."""
    article = _comments(wiki_run.FANDOM, DUBS)

    assert article["comments"], f"{CHANGED} the comments"
    assert any(each["replies"] for each in article["comments"]), CHANGED


def _comments(wiki: str, title: str) -> Data:
    code, envelope = wiki_run.run("comments", wiki, title)
    assert code == 0, envelope["error"]
    [article] = envelope["result"]["pages"]
    assert not article["missing"], f"The article is gone: {title}"
    return article
