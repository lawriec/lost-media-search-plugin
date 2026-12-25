"""`lmt forum thread` with recorded captures of Reddit."""

from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.forum_run import (
    CDX,
    PLAYBACK,
    call,
    failed,
    passed,
    read,
    run,
)
from tests.toolkit.fake_web import Answer, FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import answer

THREAD = "https://www.reddit.com/r/lostmedia/comments/1bq1m72/"
SLUG = "partially_lost_kids_in_the_hall_sketch_that_was/"
THREAD_OF_2020 = "https://www.reddit.com/r/lostmedia/comments/k04hqo/"
THREAD_OF_2015 = "https://www.reddit.com/r/tipofmytongue/comments/3aprtu/"
NO_COMMENTS = "https://www.reddit.com/r/lostmedia/comments/1clnxrk/"
HEADER = [
    "urlkey",
    "timestamp",
    "original",
    "mimetype",
    "statuscode",
    "digest",
    "length",
]
# The newest capture of the thread, which is one of old.reddit.com.
NEWEST = "20250403010931"
# The number of comments that Reddit counts in thread k04hqo.
COUNTED = 11
CAPTURES = 2


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def page(name: str, *changes: tuple[str, str]) -> httpx.Response:
    """Give a recorded capture with parts of its text replaced."""
    recorded = answer(f"reddit/{name}")
    text = recorded.text
    for old, new in changes:
        assert old in text
        text = text.replace(old, new)
    return html_answer(recorded.status_code, text)


def listed(*rows: tuple[str, str]) -> httpx.Response:
    """Give a list of captures from their times and addresses."""
    facts = ["text/html", "200", "A", "1"]
    return json_answer([HEADER, *(["key", time, url, *facts] for time, url in rows)])


def captured(web: FakeWeb, *captures: Answer, address: str = THREAD) -> None:
    """Let the archive list one capture for each answer, the newest one first."""
    count = len(captures)
    rows = [(f"{2025 - number}0101000000", address) for number in range(count)]
    web.add(CDX, listed(*rows), json_answer([]))
    web.add(PLAYBACK, *captures)


def head_of(text: str, number: int) -> str:
    """Give the line of a post with its facts."""
    [line] = [each for each in text.splitlines() if each.startswith(f"--- #{number} ")]
    return line


def test_a_thread_comes_from_its_newest_capture_and_reddit_gets_no_request(
    web: FakeWeb,
) -> None:
    """The two sites of Reddit have their own captures, and the newest one wins."""
    web.add(CDX, answer("reddit/captures-www"), answer("reddit/captures-old"))
    web.add(PLAYBACK, page("old"))

    result = passed("thread", f"{THREAD}{SLUG}?utm_source=share")

    asked = [each.url.params["url"] for each in web.to(CDX)]
    prefix = THREAD.rstrip("/")
    assert asked == [prefix, prefix.replace("www.", "old.")]
    [capture] = web.to(PLAYBACK)
    assert f"/web/{NEWEST}id_/https://old.reddit.com/" in str(capture.url)
    assert {each.url.host for each in web.requests} == {"web.archive.org"}
    assert result["pages"] == [
        {
            "number": 1,
            "archive": "wayback",
            "timestamp": "2025-04-03T01:09:31Z",
            "posts": 5,
        }
    ]
    assert (result["page_count"], result["more"]) == (1, False)
    thread = result["thread"]
    assert (thread["site"], thread["id"], thread["url"]) == (
        "reddit",
        "1bq1m72",
        THREAD,
    )
    assert thread["title"].startswith("[Partially lost] Kids in the Hall sketch")
    assert (thread["author"], thread["board"]) == ("member-1", "r/lostmedia")
    assert (thread["created"], thread["reply_count"]) == ("2024-03-28T17:41:49Z", 24)


@pytest.mark.parametrize("name", ["old", "present"])
def test_a_comment_has_its_time_its_edit_and_the_post_that_it_answers(
    web: FakeWeb, name: str
) -> None:
    """The two forms of today give the same facts of the comments."""
    captured(web, page(name))

    text = read(passed("thread", THREAD))

    assert head_of(text, 2) == "--- #2 | member-2 | 2024-03-28T17:59:42Z"
    assert "Very refreshing post and write up." in text
    assert head_of(text, 4).endswith("| 2024-03-29T22:46:47Z | reply to #3")
    assert "no name" in head_of(text, 4)
    edited = head_of(text, 5)
    assert "| 2024-03-29T02:23:43Z | edited 2024-03-29T02:41:42Z" in edited
    assert f"{THREAD}comment/kx1y1w4/" in text
    assert "- https://youtu.be/e4dsyKNEb-c?t=241" in text


def test_a_page_of_2018_to_2023_has_its_facts_in_a_script(web: FakeWeb) -> None:
    """The text and the links are in the elements."""
    captured(web, page("middle"), address=THREAD_OF_2020)

    result = passed("thread", THREAD_OF_2020)

    text = read(result)
    assert result["thread"]["title"] == "Missing 'Planes' short."
    assert result["thread"]["created"] == "2020-11-24T12:56:59Z"
    assert result["thread"]["reply_count"] == COUNTED
    assert head_of(text, 3).endswith("| 2020-11-24T13:55:52Z | reply to #2")
    assert head_of(text, 4).endswith("| edited 2020-11-26T21:44:53Z")
    assert "- https://foodfunfamily.com/planes-fire-rescue-blu-ray/" in text
    assert "Nice to know that I'm not the only one!" in text


def test_a_removed_comment_of_an_old_capture_can_have_no_id(web: FakeWeb) -> None:
    """Its reply still names it, and its address is the one of the thread."""
    captured(web, page("old-2015"), address=THREAD_OF_2015)

    text = read(passed("thread", THREAD_OF_2015))

    assert head_of(text, 1).endswith(
        "2015-06-22T14:46:46Z | edited 2015-06-23T08:16:56Z"
    )
    removed = text.split("--- #4 ")[1].split("--- #5 ")[0]
    assert "| no name | 2015-06-23T04:18:56Z" in removed
    assert f"{THREAD_OF_2015}\n" in removed
    assert head_of(text, 5).endswith("| reply to #4")


def test_a_capture_with_no_comments_gives_way_to_an_older_one(web: FakeWeb) -> None:
    """Reddit loads the comments later, so a new capture can hold only the post."""
    empty = page("no-comments", ("t3_1clnxrk", "t3_1bq1m72"))
    captured(web, empty, page("present"))

    result = passed("thread", THREAD)

    assert result["pages"][0]["timestamp"] == "2024-01-01T00:00:00Z"
    assert len(web.to(PLAYBACK)) == CAPTURES


def test_a_thread_with_no_captured_comment_gives_its_first_post(web: FakeWeb) -> None:
    """A warning tells that the comments are not there."""
    captured(web, page("no-comments"), page("no-comments"), address=NO_COMMENTS)

    code, envelope = run("thread", NO_COMMENTS)

    assert code == 0
    result = envelope["result"]
    assert result["pages"][0]["timestamp"] == "2025-01-01T00:00:00Z"
    assert result["pages"][0]["posts"] == 1
    assert result["thread"]["last_post"] is None
    warnings = " ".join(envelope["warnings"])
    assert "counts 94 comments, and the capture holds none of them" in warnings
    assert f"`lmt archive list {NO_COMMENTS.rstrip('/')} --match prefix`" in warnings


def test_a_complete_thread_has_the_time_of_its_last_post(web: FakeWeb) -> None:
    """The capture holds each comment that Reddit counts, so no warning is needed."""
    captured(web, page("present", ('comment-count="24"', 'comment-count="4"')))

    code, envelope = run("thread", THREAD)

    assert code == 0
    assert envelope["result"]["thread"]["last_post"] == "2024-03-29T22:46:47Z"
    assert "Reddit counts" not in " ".join(envelope["warnings"])


def test_a_thread_that_got_no_comment_is_complete(web: FakeWeb) -> None:
    """The newest capture is good, and no other one is read."""
    captured(
        web,
        page("no-comments", ('comment-count="94"', 'comment-count="0"')),
        address=NO_COMMENTS,
    )

    result = passed("thread", NO_COMMENTS)

    assert result["thread"]["last_post"] == result["thread"]["created"]


def test_an_old_page_can_have_a_count_with_no_number(web: FakeWeb) -> None:
    """The link to the comments then has only the word."""
    captured(web, page("old", (">24 comments<", ">comment<")))

    assert passed("thread", THREAD)["thread"]["reply_count"] == 0


def test_a_post_can_be_a_link_or_a_picture(web: FakeWeb) -> None:
    """The address of the title is a link, and a picture of Reddit is a picture."""
    own = f'content-href="{THREAD}{SLUG}"'
    target = 'content-href="https://i.redd.it/a1b2.jpg"'
    media = (
        '<a href="https://a.org/clip">x</a><img src="https://preview.redd.it/c.png"/>'
    )
    icon = '<img src="https://www.redditstatic.com/i.png"/><a href="/r/x">x</a>'
    end = "</shreddit-post>"
    captured(web, page("present", (own, target), (end, f"{media}{icon}{end}")))

    first = read(passed("thread", THREAD)).split("--- #2 ")[0]

    assert "- https://a.org/clip" in first
    pictures = first.split("Pictures:\n")[1]
    assert pictures.startswith(
        "- https://i.redd.it/a1b2.jpg\n- https://preview.redd.it/c"
    )
    assert "redditstatic" not in first


def test_a_post_that_names_another_thread_gives_its_address(web: FakeWeb) -> None:
    """A crosspost has the address of the first thread in its title."""
    other = "https://www.reddit.com/r/kidsinthehall/comments/abc123/a_title/"
    captured(web, page("present", (f'href="{THREAD}{SLUG}"', f'href="{other}"')))

    first = read(passed("thread", THREAD)).split("--- #2 ")[0]

    assert f"- {other}" in first


@pytest.mark.parametrize("name", ["old", "present"])
@pytest.mark.parametrize("words", ["[removed]", "[ Removed by Reddit ]"])
def test_a_text_that_a_moderator_removed_is_a_removed_post(
    web: FakeWeb, name: str, words: str
) -> None:
    """Reddit writes a word in the place of the text."""
    whole = (
        "Very refreshing post and write up. It\N{RIGHT SINGLE QUOTATION MARK}s such a "
        "shame that threads like this have mostly disappeared from this sub."
    )
    captured(web, page(name, (whole, words)))

    text = read(passed("thread", THREAD))

    assert words not in text
    assert "removed" in text.split("--- #2 ")[1].split("--- #3 ")[0]


def test_a_removed_comment_of_the_middle_form_has_no_text(web: FakeWeb) -> None:
    """The script tells that it is removed."""
    marks = (
        '"isDeleted": false, "parentId": "t1_gdfx7du"',
        '"isDeleted": true, "p": ""',
    )
    change = ('"p": ""', '"parentId": "t1_gdfx7du"')
    captured(web, page("middle", marks, change), address=THREAD_OF_2020)

    text = read(passed("thread", THREAD_OF_2020))

    assert "not the only one" not in text
    assert head_of(text, 3).endswith("| reply to #2")


@pytest.mark.parametrize(
    ("name", "address", "change"),
    [
        ("present", THREAD, ('slot="comment"', 'slot="reply"')),
        ("present", THREAD, ("post-title=", "title=")),
        ("middle", THREAD_OF_2020, ('data-test-id="comment"', 'data-test-id="reply"')),
        ("middle", THREAD_OF_2020, ("numComments", "count")),
        ("old", THREAD, ("tagline", "line")),
    ],
)
def test_a_changed_page_is_an_error_and_not_an_empty_thread(
    web: FakeWeb, name: str, address: str, change: tuple[str, str]
) -> None:
    """The reader does not leave out what it cannot read."""
    captured(web, page(name, change), address=address)

    assert failed("thread", address)["error"]["code"] == "form_changed"


def test_a_page_with_no_thread_gives_way_to_an_older_capture(web: FakeWeb) -> None:
    """The archive also has pages that ask for a sign-in."""
    captured(web, html_answer(200, "<html>Log in</html>"), page("present"))

    result = passed("thread", THREAD)

    assert result["pages"][0]["timestamp"] == "2024-01-01T00:00:00Z"


def test_a_thread_with_no_good_capture_has_its_own_code(web: FakeWeb) -> None:
    """The next step is the user, because no other route is there."""
    captured(web, html_answer(200, "<html>Log in</html>"))

    error = failed("thread", THREAD)["error"]

    assert (error["exit"], error["code"]) == (4, "no_capture")
    assert "tried 1 of 1 captures" in error["message"]
    assert "none of them holds the thread" in error["message"]


def test_only_the_address_of_a_full_thread_is_a_capture_of_it(web: FakeWeb) -> None:
    """The archive also has single comments, other forms and damaged addresses."""
    base = THREAD.rstrip("/")
    web.add(
        CDX,
        listed(
            ("20250101000000", f"{base}/{SLUG}kwzlae8/"),
            ("20250101000000", f"{base}/comment/kwzlae8/"),
            ("20250101000000", f"{base}/a_title.json"),
            ("20250101000000", f"{base}.json"),
            ("20250101000000", f"{base}5/another_thread/"),
            ("20250101000000", "https://a:b/"),
        ),
        json_answer([]),
    )

    error = failed("thread", THREAD)["error"]

    assert error["code"] == "no_capture"
    assert "no capture of the full thread" in error["message"]
    assert f"`lmt archive list {base} --match prefix`" in error["next"]
    assert not web.to(PLAYBACK)


def test_one_list_that_fails_does_not_hide_the_other(web: FakeWeb) -> None:
    """A warning tells that the archive gave only one of the lists."""
    bad = httpx.Response(400, text="Bad Request")
    web.add(CDX, bad, listed(("20250101000000", THREAD.replace("www.", "old."))))
    web.add(PLAYBACK, page("old"))

    code, envelope = run("thread", THREAD)

    assert code == 0
    assert "the archive gave no list of captures" in " ".join(envelope["warnings"])


def test_an_archive_that_refuses_is_the_error_of_the_command(web: FakeWeb) -> None:
    """It gets no other request, and the error is not one of a missing thread."""
    web.add(CDX, httpx.Response(403, text="no"))

    assert failed("thread", THREAD)["error"]["code"] == "http_status"
    assert len(web.requests) == 1


@pytest.mark.parametrize(
    "address",
    [
        "https://redd.it/1bq1m72",
        "https://www.reddit.com/comments/1bq1m72",
        "https://www.reddit.com/r/lostmedia/s/YNyOMl2QIK",
        "https://www.reddit.com/r/lostmedia/",
    ],
)
def test_an_address_with_no_subreddit_or_no_id_sends_no_request(
    web: FakeWeb, address: str
) -> None:
    """The archive has no capture of a short address."""
    error = failed("thread", address)["error"]

    assert error["code"] == "invalid_input"
    assert "lmt forum search" in error["next"]
    assert not web.requests


@pytest.mark.parametrize("args", [("--no-archive",), ("--page", "2")])
def test_an_option_that_leaves_nothing_to_read_sends_no_request(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """A thread of Reddit is one page, and only the archive has it."""
    assert failed("thread", THREAD, *args)["error"]["code"] == "invalid_input"
    assert not web.requests


def test_the_text_output_names_the_source(web: FakeWeb) -> None:
    """A person sees at once that the thread is an old copy."""
    captured(web, page("present"))

    result = call("thread", THREAD)

    assert result.exit_code == 0
    assert "1 page came from the Wayback Machine" in result.stderr


def test_a_comment_about_a_removed_comment_keeps_its_text(web: FakeWeb) -> None:
    """Only the line in the place of a text tells that a comment is removed."""
    words = "Comment removed by moderators, said the uploader"
    captured(web, page("present", ("Very refreshing post and write up", words)))

    assert words in read(passed("thread", THREAD))


def test_a_button_above_the_text_of_a_moderator_is_no_text(web: FakeWeb) -> None:
    """The present form has the text of a moderator below such a button."""
    words = "Very refreshing post and write up."
    button = (
        '<faceplate-tracker>Announcement <a href="#">Read More</a></faceplate-tracker>'
    )
    note = f"<shreddit-mod-comment>{button}<p>{words}</p></shreddit-mod-comment>"
    captured(web, page("present", (words, note)))

    text = read(passed("thread", THREAD))

    assert words in text
    assert "Read More" not in text


def test_a_post_that_reddit_removed_has_no_text(web: FakeWeb) -> None:
    """The script of the middle form tells it, and the page has no text."""
    removed = ('"source": null', '"source": null, "removedByCategory": "reddit"')
    body = ("RichTextJSON-root", "other")
    kept = ('data-test-id="comment"', 'data-test-id="comment" id="c"')
    captured(web, page("middle", removed, body, kept), address=THREAD_OF_2020)

    first = read(passed("thread", THREAD_OF_2020)).split("--- #2 ")[0]

    assert "removed" in first.split("--- #1 ")[1]


def test_one_picture_in_two_sizes_is_one_picture(web: FakeWeb) -> None:
    """A gallery has a link to the large one, and shows a small one."""
    large = "https://preview.redd.it/c.png?width=4032"
    small = "https://preview.redd.it/c.png?width=960"
    media = f'<a href="{large}">x</a><img src="{small}"/></shreddit-post>'
    captured(web, page("present", ("</shreddit-post>", media)))

    first = read(passed("thread", THREAD)).split("--- #2 ")[0]

    assert large in first
    assert small not in first


def test_a_rate_limit_after_the_first_post_is_not_silent(web: FakeWeb) -> None:
    """An older capture can have the comments, so the read is not complete."""
    limit = httpx.Response(429, headers={"Retry-After": "500"})
    captured(web, page("no-comments"), limit, address=NO_COMMENTS)

    envelope = failed("thread", NO_COMMENTS)

    assert envelope["error"]["code"] == "rate_limited"
    assert "--page" not in envelope["error"]["next"]
    assert envelope["result"]["pages"][0]["posts"] == 1


def test_each_capture_of_a_short_list_is_tried(web: FakeWeb) -> None:
    """The steps to older captures are only for a long list."""
    nothing = [html_answer(200, "<html>Log in</html>") for _ in range(4)]
    captured(web, *nothing, page("present"))

    _code, envelope = run("thread", THREAD)

    assert envelope["result"]["pages"][0]["timestamp"].startswith("2021")
    assert "tried" not in " ".join(envelope["warnings"])


@pytest.mark.parametrize(
    ("count", "years"),
    [(6, [0, 1, 2, 3, 4]), (8, [0, 1, 2, 3, 7]), (20, [0, 1, 3, 7, 15])],
)
def test_a_long_list_tells_how_many_captures_were_not_tried(
    web: FakeWeb, count: int, years: list[int]
) -> None:
    """The reader always tries five of them. Another one can have the comments."""
    many = [page("no-comments") for _ in range(count)]
    captured(web, *many, address=NO_COMMENTS)

    _code, envelope = run("thread", NO_COMMENTS)

    tried = [each.url.path.split("/")[2][:4] for each in web.to(PLAYBACK)]
    assert tried == [str(2025 - year) for year in years]
    assert f"tried 5 of {count} captures" in " ".join(envelope["warnings"])


def test_a_cut_list_of_captures_gives_a_warning(web: FakeWeb) -> None:
    """The archive gives the oldest rows first, so the newest ones are not there."""
    facts = ["key", "20250101000000", THREAD, "text/html", "200", "A", "1"]
    cut = json_answer([HEADER, facts, [], ["com,reddit)/r/lostmedia 2025"]])
    web.add(CDX, cut, json_answer([]))
    web.add(PLAYBACK, page("present"))

    _code, envelope = run("thread", THREAD)

    assert "a newer one can exist" in " ".join(envelope["warnings"])


def test_a_capture_with_a_changed_form_names_the_capture(web: FakeWeb) -> None:
    """Reddit gave no page, and it gives `lmt browser` a captcha."""
    captured(web, page("present", ("post-title=", "other=")))

    error = failed("thread", THREAD)["error"]

    assert error["code"] == "form_changed"
    assert error["message"].startswith("https://web.archive.org/web/20250101000000id_/")
    assert "browser" not in error["next"]


def test_a_thread_can_point_to_another_thread(web: FakeWeb) -> None:
    """The old form gives the address with no host."""
    old = 'href="/r/lostmedia/comments/1bq1m72/'
    text = answer("reddit/old").text
    start = text.index('class="title')
    place = text.index(old, start) if old in text[start:] else -1
    assert place > 0
    end = text.index('"', place + len('href="'))
    other = "/r/kidsinthehall/comments/abc123/a_title/"
    changed = f'{text[:place]}href="{other}{text[end:]}'
    captured(web, html_answer(200, changed))

    first = read(passed("thread", THREAD)).split("--- #2 ")[0]

    assert f"https://www.reddit.com{other}" in first


def test_a_profile_has_one_form_of_its_address(web: FakeWeb) -> None:
    """Reddit has the same post at two addresses, and the archive has the long one."""
    address = "https://www.reddit.com/user/somebody/comments/1bq1m72/"
    captured(web, page("present"), address=address)

    result = passed("thread", address.replace("/user/", "/u/"))

    assert result["thread"]["url"] == address
