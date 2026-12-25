"""`lmt wiki comments` with recorded answers of the two kinds of comments."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

from tests.toolkit.commands.wiki_run import (
    APIS,
    FANDOM,
    LOST,
    WIKIPEDIA,
    failed,
    passed,
    read,
    run,
    text_of,
    wiki,
)
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.log_run import case, lines_of
from tests.toolkit.recorded import answer
from tests.toolkit.recorders.wiki_comments import ANIME, DUBS, EDITED, NO_ARTICLE

SCRIPT = f"{FANDOM}/wikia.php"
API = f"{LOST}/w/api.php"

# The counts of the recorded answers.
ANIME_COMMENTS = 3
DUBS_COMMENTS = 5
MOST_PAGES = 50
SHOWN = 25

type Data = dict[str, Any]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def got(name: str) -> httpx.Response:
    """Give a recorded answer."""
    return answer(f"wiki-comments/{name}")


def changed(name: str, change: Callable[[Data], None]) -> httpx.Response:
    """Give a recorded answer after a change of its data."""
    data = got(name).json()
    change(data)
    return json_answer(data)


def lost(web: FakeWeb, *answers: str | httpx.Response) -> None:
    """Give the Lost Media Wiki the facts of its site, and these answers."""
    made = [got(each) if isinstance(each, str) else each for each in answers]
    web.add(API, wiki(APIS[LOST][1]), *made)


def fandom(web: FakeWeb, *answers: str | httpx.Response) -> None:
    """Give a wiki of Fandom the titles of an article, and these comments."""
    web.add(f"{FANDOM}/api.php", wiki(APIS[FANDOM][1]), got("fandom-titles"))
    made = [got(each) if isinstance(each, str) else each for each in answers]
    web.add(SCRIPT, *made)


def test_the_search_log_has_the_number_of_the_comments(
    web: FakeWeb, tmp_path: Path
) -> None:
    """An article with no comment is a search that found nothing."""
    folder = case(tmp_path)
    lost(web, "titles", "pages", "texts")

    passed("comments", LOST, ANIME, "--investigation", str(folder))

    assert lines_of(folder)[0]["results"] == ANIME_COMMENTS


def test_the_comments_of_an_article_have_their_replies(web: FakeWeb) -> None:
    """The oldest comment is first, and a comment has a title."""
    lost(web, "titles", "pages", "texts")

    result = passed("comments", LOST, ANIME)

    [article] = result["pages"]
    assert (article["title"], article["total"]) == (ANIME, 3)
    *_, last = article["comments"]
    assert last["title"] == "heads up"
    assert last["created"] == "2026-11-15T19:43:35Z"
    assert last["text"].startswith("Btw, this wiki was outdated")
    assert "DISPLAYTITLE" not in last["text"]
    assert last["edited"] is last["links"] is last["images"] is None
    assert [each["created"] for each in last["replies"]] == [
        "2026-11-15T19:53:51Z",
        "2026-11-15T19:56:31Z",
        "2026-11-15T19:58:57Z",
        "2026-11-15T20:04:08Z",
    ]
    text = read(result["path"])
    assert "3 comments, 6 replies =====" in text
    assert "--- member-3 | 2026-11-15T19:43:35Z | heads up" in text
    assert "\n    You completely broke it." in text


def test_an_edited_comment_keeps_its_first_author(web: FakeWeb) -> None:
    """The newest revision has the last editor, so one more request gives the author.

    The recorded texts have the first two comments, so the test leaves out the others.
    """

    def shorten(data: Data) -> None:
        texts = {each["title"] for each in got("edited-texts").json()["query"]["pages"]}
        data["query"]["results"] = [
            row for row in data["query"]["results"] if set(row) <= texts
        ]

    pages = changed("edited-pages", shorten)
    lost(web, "edited-title", pages, "edited-texts", "edited-author")

    result = passed("comments", LOST, EDITED)

    [comment] = result["pages"][0]["comments"]
    assert comment["edited"] == "2018-02-01T09:01:16Z"
    assert comment["created"] < comment["edited"]
    assert "| edited 2018-02-01T09:01:16Z | I found some" in read(result["path"])


def test_a_long_list_of_comments_has_more_parts(web: FakeWeb) -> None:
    """The offset of the wiki starts the next part, also for the texts."""
    empty = json_answer({"query": {"results": []}})
    part = changed("pages", lambda data: data.update({"query-continue-offset": 9}))
    begin = changed(
        "texts",
        lambda data: data.update({"continue": {"rvcontinue": "1", "continue": "||"}}),
    )
    lost(web, "titles", part, empty, begin, "texts")

    result = passed("comments", LOST, ANIME)

    assert result["pages"][0]["total"] == ANIME_COMMENTS
    asked = [each.url.params.get("query", "") for each in web.requests]
    assert [each.rpartition("|")[2] for each in asked if each] == [
        "offset=0",
        "offset=9",
    ]
    assert web.requests[-1].url.params["rvcontinue"] == "1"


def test_an_article_with_no_comments_is_not_a_missing_article(web: FakeWeb) -> None:
    """The first one has an empty list, and a warning names the second one."""
    lost(web, "titles", json_answer({"query": {"results": []}}))

    result = passed("comments", LOST, ANIME, NO_ARTICLE)

    article, missing = result["pages"]
    assert (article["missing"], article["comments"]) == (False, [])
    assert (missing["title"], missing["missing"]) == (NO_ARTICLE, True)
    assert result["path"] is None


def test_the_text_names_a_missing_title(web: FakeWeb) -> None:
    """The output has one line for each title."""
    lost(web, "titles", "pages", "texts")

    lines, stderr = text_of("comments", LOST, ANIME, NO_ARTICLE)

    assert lines[0] == "3 comments on 1 page of lostmediawiki.com."
    assert lines[1].startswith("The text: ")
    assert lines[-1] == f"missing: {NO_ARTICLE}"
    assert f"lostmediawiki.com does not have {NO_ARTICLE}." in stderr


def _as_redirect(data: Data) -> None:
    data["query"]["redirects"] = [{"from": "Prism Nana", "to": ANIME}]


def _as_talk_page(data: Data) -> None:
    for page in data["query"]["pages"]:
        page["ns"] = 1


def test_a_redirect_gives_the_comments_of_its_target(web: FakeWeb) -> None:
    """The row has the old title."""
    lost(web, changed("titles", _as_redirect), "pages", "texts")

    result = passed("comments", LOST, "Prism Nana")

    assert result["pages"][0]["title"] == ANIME
    assert result["pages"][0]["redirected_from"] == "Prism Nana"
    assert "| redirected from Prism Nana =====" in read(result["path"])


def test_a_page_that_is_no_article_is_not_read(web: FakeWeb) -> None:
    """Only an article has comments, and a warning tells it."""
    lost(web, changed("titles", _as_talk_page))

    lines, stderr = text_of("comments", LOST, ANIME)

    assert f"Not read: {ANIME}" in lines
    assert "is not an article" in stderr


def test_a_page_that_is_no_article_has_no_error_code(web: FakeWeb) -> None:
    """The code is null, because no request failed."""
    lost(web, changed("titles", _as_talk_page))

    code, envelope = run("comments", LOST, ANIME)

    assert code == 0
    assert envelope["result"]["not_read"] == [{"title": ANIME, "code": None}]


def test_an_error_keeps_the_articles_before_it(web: FakeWeb) -> None:
    """The error has a partial result, and not_read has the other titles."""

    def two(data: Data) -> None:
        [found] = [each for each in data["query"]["pages"] if "pageid" in each]
        data["query"]["pages"].append({**found, "title": EDITED})

    lost(web, changed("titles", two), "pages", "texts")
    web.add(API, *[failed("maxlag") for _ in range(5)])

    code, envelope = run("comments", LOST, ANIME, EDITED, NO_ARTICLE)

    assert code != 0
    assert envelope["result"]["not_read"] == [
        {"title": EDITED, "code": "wiki_error"},
        {"title": NO_ARTICLE, "code": "wiki_error"},
    ]
    assert [row["title"] for row in envelope["result"]["pages"]] == [ANIME]
    assert "not_read" in envelope["error"]["next"]


def test_the_comments_of_a_fandom_article(web: FakeWeb) -> None:
    """The newest comment is first, and each comment has its links and pictures."""
    fandom(web, "fandom")

    result = passed("comments", FANDOM, DUBS)

    [article] = result["pages"]
    assert article["total"] == DUBS_COMMENTS
    first, *_ = article["comments"]
    assert first["text"].startswith("Hi, I have the complete French dub")
    assert first["created"] == "2026-12-23T19:48:36Z"
    assert first["title"] is first["edited"] is None
    assert (first["links"], first["images"]) == ([], [])
    replies = [each["author"] for each in first["replies"]]
    assert replies == ["member-15", "member-14"]
    asked = web.to(SCRIPT)[0].url.params
    assert (asked["title"], asked["page"]) == (DUBS, "0")


def test_an_article_with_many_comments_has_more_pages(web: FakeWeb) -> None:
    """An old comment has only its HTML, and the link to the next page stops there."""
    fandom(web, "fandom-first", "fandom-last")

    result = passed("comments", FANDOM, DUBS)

    texts = [each["text"] for each in result["pages"][0]["comments"]]
    assert "I think SpongeBob always happy." in texts
    assert result["pages"][0]["comments"][1]["images"][0].startswith("https://static.")
    assert [each.url.params["page"] for each in web.to(SCRIPT)] == ["0", "1"]


def test_an_old_comment_can_have_a_link_and_a_picture(web: FakeWeb) -> None:
    """The two come from the HTML."""
    html = '<p><a href="/wiki/Tape">A tape</a><br>and<img src="https://a.org/x.png">'

    def change(data: Data) -> None:
        data["threads"][0]["firstPost"]["renderedContent"] = html

    fandom(web, changed("fandom-last", change))

    comment = passed("comments", FANDOM, DUBS)["pages"][0]["comments"][0]

    assert comment["text"] == "A tape\nand"
    assert comment["links"] == [f"https://{FANDOM}/wiki/Tape"]
    assert comment["images"] == ["https://a.org/x.png"]


def pages_of_comments(count: int) -> list[httpx.Response]:
    """Give pages with other comments on each one, and a link to a next page."""

    def page(number: int) -> httpx.Response:
        def change(data: Data) -> None:
            for each in data["threads"]:
                each["id"] += str(number)

        return changed("fandom-first", change)

    return [page(number) for number in range(count)]


def test_a_comment_that_moved_to_the_next_page_comes_one_time(web: FakeWeb) -> None:
    """A new comment during the read moves the other ones."""
    again = changed("fandom-first", lambda data: data.update({"links": []}))
    fandom(web, "fandom-first", again)

    article = passed("comments", FANDOM, DUBS)["pages"][0]

    texts = [str(each) for each in article["comments"]]
    assert sorted(set(texts)) == sorted(texts)
    assert article["more"] is False


def test_the_command_reads_at_most_fifty_pages_of_an_article(web: FakeWeb) -> None:
    """A warning tells how many comments the command read."""
    fandom(web, *pages_of_comments(MOST_PAGES))

    lines, stderr = text_of("comments", FANDOM, DUBS)

    assert len(web.to(SCRIPT)) == MOST_PAGES
    assert "and the command read the newest 100." in stderr
    assert "comments on 1 page of" in lines[0]


def test_the_result_on_stdout_has_the_first_comments(web: FakeWeb) -> None:
    """The file of the full result has all of them."""
    fandom(web, *pages_of_comments(20), "fandom-last")

    result = passed("comments", FANDOM, DUBS)

    assert len(result["pages"][0]["comments"]) == SHOWN
    assert read(result["path"]).count("\n--- ") > SHOWN


def test_a_fandom_article_with_no_comments(web: FakeWeb) -> None:
    """The count of the wiki is zero, so an empty list is no error."""
    fandom(web, "fandom-none")

    assert passed("comments", FANDOM, DUBS)["pages"][0]["total"] == 0


@pytest.mark.parametrize(
    "bad",
    [
        json_answer({"links": [], "threads": [], "totalCount": 4}),
        json_answer({"links": [], "threads": [{}], "totalCount": 1}),
        json_answer({"links": []}),
        json_answer({}, status=404),
    ],
)
def test_a_changed_answer_is_an_error_and_not_an_empty_list(
    web: FakeWeb, bad: httpx.Response
) -> None:
    """The error tells that the form of the site changed."""
    fandom(web, bad)

    code, envelope = run("comments", FANDOM, DUBS)

    assert code != 0
    assert envelope["error"]["code"] == "form_changed"


def test_another_wiki_has_its_talk_pages(web: FakeWeb) -> None:
    """The next step gives the command for them."""
    web.add(APIS[WIKIPEDIA][0], wiki(APIS[WIKIPEDIA][1]))

    code, envelope = run("comments", WIKIPEDIA, "Lost film")

    assert code != 0
    assert envelope["error"]["code"] == "no_comments_interface"
    assert "Talk:<title>" in envelope["error"]["next"]


def test_a_failed_first_article_is_the_error(web: FakeWeb) -> None:
    """No article of the result is there to keep."""
    lost(web, *[html_answer(500) for _ in range(5)])

    code, envelope = run("comments", LOST, ANIME)

    assert code != 0
    assert envelope["result"] is None


def test_a_reply_whose_comment_is_gone_is_left_out(web: FakeWeb) -> None:
    """The semantic data can name a comment that has no page."""

    def remove(data: Data) -> None:
        for each in data["query"]["pages"]:
            if "heads up" in str(each):
                del each["revisions"]
                each["missing"] = True

    lost(web, "titles", "pages", changed("texts", remove))

    code, envelope = run("comments", LOST, ANIME)

    assert code == 0
    article = envelope["result"]["pages"][0]
    assert article["total"] == ANIME_COMMENTS - 1
    assert "completely broke" not in str(article)
    assert "the wiki names 5 comments or replies" in " ".join(envelope["warnings"])


def test_a_comment_with_a_page_and_no_text_is_an_error(web: FakeWeb) -> None:
    """The article must not look like one with fewer comments."""

    def remove(data: Data) -> None:
        del data["query"]["pages"][0]["revisions"]

    lost(web, "titles", "pages", changed("texts", remove))

    code, envelope = run("comments", LOST, ANIME)

    assert code != 0
    assert envelope["error"]["code"] == "form_changed"


def test_an_article_whose_comments_are_deleted_has_an_empty_list(
    web: FakeWeb,
) -> None:
    """The semantic data still names them, and a warning tells it."""

    def remove(data: Data) -> None:
        for each in data["query"]["pages"]:
            del each["revisions"]
            each["missing"] = True

    lost(web, "titles", "pages", changed("texts", remove))

    lines, stderr = text_of("comments", LOST, ANIME)

    assert lines[1] == "no comments"
    assert "the wiki names 9 comments or replies" in stderr


def test_an_error_keeps_the_comments_before_it(web: FakeWeb) -> None:
    """The article has more comments, so its title is also in not_read."""
    fandom(web, "fandom-first", *[html_answer(500) for _ in range(5)])

    code, envelope = run("comments", FANDOM, DUBS)

    assert code != 0
    [article] = envelope["result"]["pages"]
    assert article["more"] is True
    assert article["comments"]
    assert envelope["result"]["not_read"] == [{"title": DUBS, "code": "http_status"}]


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("Hello {{DISPLAYTITLE:a}}\n", "Hello"),
        ("Hello {{DISPLAYTITLE:{{x}} a}}", "Hello"),
        ("Hello {{DISPLAYTITLE:a}} again", "Hello {{DISPLAYTITLE:a}} again"),
        ("{{DISPLAYTITLE:" * 100_000, "{{DISPLAYTITLE:" * 100_000),
    ],
    ids=["last", "with-a-template", "inside", "many"],
)
def test_only_the_title_at_the_end_of_a_comment_is_no_text(
    web: FakeWeb, text: str, shown: str
) -> None:
    """The wiki adds this template, and a comment with many of them needs no hours."""

    def write(data: Data) -> None:
        for page in data["query"]["pages"]:
            page["revisions"][0]["slots"]["main"]["content"] = text

    lost(web, "titles", "pages", changed("texts", write))

    [article] = passed("comments", LOST, ANIME)["pages"]

    assert article["comments"][0]["text"] == shown
