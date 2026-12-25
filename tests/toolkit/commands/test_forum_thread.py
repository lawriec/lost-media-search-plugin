"""`lmt forum thread` with recorded pages of the forum of the Lost Media Wiki."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.services.site_captures import MOST_CAPTURES

from tests.toolkit.commands.forum_run import (
    CDX,
    FORUM,
    OLD,
    PLAYBACK,
    RULES,
    call,
    changed_page,
    failed,
    page,
    passed,
    read,
    run,
)
from tests.toolkit.fake_web import Answer, FakeWeb, html_answer, json_answer
from tests.toolkit.log_run import case, lines_of

ADDRESS = f"https://{FORUM}{OLD}"
RULES_ADDRESS = f"https://{FORUM}{RULES}"
SERVER_ERROR = 500
# The recorded second page has its first post.
LAST_POST = 16
RULES_PAGES = 2
ONE_PAGE = ("--pages", "1")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def broken() -> list[Answer]:
    """Give the answers of a page that does not open, one for each try."""
    return [html_answer(SERVER_ERROR) for _ in range(3)]


def archived(web: FakeWeb, *captures: Answer) -> None:
    """Let the Wayback Machine give the list of the captures, and these captures."""
    web.add(CDX, page("captures"))
    web.add(PLAYBACK, *captures)


def test_a_page_gives_each_post_with_its_author_and_its_edit(web: FakeWeb) -> None:
    """The file has the post, and the result has the facts of the thread."""
    web.add(f"{FORUM}{OLD}", page("thread-first"))

    result = passed("thread", ADDRESS, *ONE_PAGE)

    text = read(result)
    assert "--- #1 | member-1 | 2022-08-02T23:49:51Z | edited 2023-06-01T" in text
    assert "Regarding the United Plankton Pictures Logo." in text
    assert "- https://avid.miraheze.org/wiki/United_Plankton_Pictures" in text
    assert "===== page 1, live =====" in text
    thread = result["thread"]
    assert thread["title"] == "Lost SpongeBob Closing Logo"
    assert thread["author"] == "member-1"
    assert thread["created"] == "2022-08-02T23:49:51Z"
    assert thread["board"] == "Lost media"
    assert thread["last_post"] is thread["reply_count"] is None
    assert result["pages"] == [
        {"number": 1, "archive": None, "timestamp": None, "posts": 3}
    ]
    assert (result["page_count"], result["more"]) == (15, True)


def test_the_search_log_has_the_number_of_the_posts(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A thread is one result file, and the posts are what the search found."""
    folder = case(tmp_path)
    web.add(f"{FORUM}{OLD}", page("thread-first"))

    result = passed("thread", ADDRESS, *ONE_PAGE, "--investigation", str(folder))

    [written] = lines_of(folder)
    assert (written["command"], written["results"]) == ("forum thread", 3)
    assert folder / written["files"][0] == Path(result["path"])


def test_a_quote_is_apart_from_the_text_and_names_its_post(web: FakeWeb) -> None:
    """A quote of a post in the read pages has the address of that post."""
    web.add(f"{FORUM}{OLD}", page("thread-first"))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    [reply] = [part for part in text.split("\n--- ") if part.startswith("#2 ")]
    head, _, own = reply.partition("\n\n> member-2 wrote (")
    assert head.startswith("#2 | member-1")
    assert own.startswith(f"https://{FORUM}/post/73372/thread):\n> I think I remember")
    assert "Volume 1\n\nMight be worth checking" in own


def test_a_quote_in_a_quote_comes_after_the_outer_one(web: FakeWeb) -> None:
    """Each of the two has its own author, and the outer one does not repeat it."""
    web.add(f"{FORUM}{OLD}", page("thread-first"))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    third = text.split("--- #3 ")[1]
    outer, inner = third.split("> member-")[1:]
    assert outer.startswith(f"1 wrote ({ADDRESS}?page=1#post-73373):")
    assert "Might be worth checking" in outer
    assert "Checked it out, unfortunately" in inner
    assert "I think I remember" not in outer
    assert inner.startswith(f"2 wrote (https://{FORUM}/post/73372/thread):")


def test_a_deleted_account_an_uploaded_file_and_a_video(web: FakeWeb) -> None:
    """The account has the name Deleted, and the file and the video are links."""
    web.add(f"{FORUM}{OLD}", page("thread-deleted-account"))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    assert "--- #1 | Deleted | " in text
    assert "- https://www.youtube-nocookie.com/embed/" in text
    assert f"- https://{FORUM}/attachment/download/5654\nPictures:\n- https://" in text
    assert "Attachments:" not in text


def test_a_smiley_of_the_forum_is_no_picture(web: FakeWeb) -> None:
    """The other pictures stay, and a quote can have no author."""
    smiley = '<img src="//storage.proboards.com/forum/images/smiley/smile.png"/>'
    picture = '<img src="https://a.org/x.png"/><div class="quote">Old.</div>'
    change = ("Regarding the United", f"{smiley}{picture}Regarding the United")
    web.add(f"{FORUM}{OLD}", changed_page("thread-first", change))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    first = text.split("--- #2 ")[0]
    assert "Pictures:\n- https://a.org/x.png\n\n" in first
    assert "> somebody wrote:\n> Old.\n" in first


def test_the_reader_reads_each_page_with_the_pace_of_the_forum(web: FakeWeb) -> None:
    """The page in the typed address has no effect."""
    web.add(f"{FORUM}{RULES}", page("capture-1"), page("capture-2"))

    result = passed("thread", f"{RULES_ADDRESS}/a-title?page=2")

    assert [row["number"] for row in result["pages"]] == [1, 2]
    assert [each.url.params["page"] for each in web.requests] == ["1", "2"]
    assert set(web.paced) == {(FORUM, 10)}
    assert result["more"] is False
    assert result["thread"]["last_post"] == "2022-09-08T01:14:34Z"
    assert result["thread"]["reply_count"] == LAST_POST - 1
    assert f"--- #{LAST_POST} | " in read(result)


def test_a_page_number_after_the_end_stops(web: FakeWeb) -> None:
    """The forum gives its last page for such a number, so the command tells it."""
    web.add(f"{FORUM}{OLD}", page("thread-after-the-end"))

    error = failed("thread", ADDRESS, "--page", "99")["error"]

    assert error["code"] == "invalid_input"
    assert "15" in error["message"]


def test_a_thread_that_got_shorter_ends_at_its_last_page(web: FakeWeb) -> None:
    """The forum gives its last page again, and the command does not repeat it."""
    again = page("capture-1")
    web.add(f"{FORUM}{RULES}", page("capture-1"), again)

    result = passed("thread", RULES_ADDRESS)

    assert [row["number"] for row in result["pages"]] == [1]
    assert (result["page_count"], result["more"]) == (1, False)


def test_a_page_that_does_not_open_comes_from_its_newest_capture(web: FakeWeb) -> None:
    """The result and the file name the source, and a warning tells its limit."""
    web.add(f"{FORUM}{RULES}", page("capture-1"), *broken())
    archived(web, page("capture-2"))

    result = call("thread", RULES_ADDRESS)

    assert result.exit_code == 0
    assert "1 page came from the Wayback Machine" in result.stderr
    [asked] = web.to(CDX)
    assert asked.url.params["url"] == f"{RULES_ADDRESS}/"
    assert asked.url.params["matchType"] == "prefix"
    [capture] = web.to(PLAYBACK)
    assert "/20261104094854id_/" in str(capture.url)
    path = Path(result.stdout.split("The text: ")[1].splitlines()[0])
    head = "===== page 2, a capture of the Wayback Machine from 2026-11-04T09:48:54Z"
    assert head in path.read_text(encoding="utf-8")


def test_a_deleted_thread_comes_from_its_captures(web: FakeWeb) -> None:
    """The forum gets one request, because each other page is also not there."""
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    archived(web, page("capture-1"), page("capture-2"))

    result = passed("thread", RULES_ADDRESS)

    assert [row["archive"] for row in result["pages"]] == ["wayback", "wayback"]
    assert result["pages"][0]["timestamp"] == "2026-11-04T09:48:53Z"
    assert len(web.to(FORUM)) == 1


def test_a_bad_capture_gives_way_to_an_older_one(web: FakeWeb) -> None:
    """An error page of the forum has a good status, so a capture can hold it."""
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    archived(web, page("thread-missing"), page("capture-2"), page("capture-1"))

    result = passed("thread", RULES_ADDRESS, *ONE_PAGE)

    addresses = [str(each.url) for each in web.to(PLAYBACK)]
    assert addresses == list(dict.fromkeys(addresses))
    assert addresses[-1].startswith("https://web.archive.org/web/20261002040749id_/")
    assert result["pages"][0]["archive"] == "wayback"


def test_another_address_below_the_thread_is_no_capture_of_a_page(
    web: FakeWeb,
) -> None:
    """The archive also has the files that a page of the forum asks for."""
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    rows = page("captures").json()
    rows[1][2] += "js/gtm.js"
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, page("capture-1"), page("capture-2"))

    assert passed("thread", RULES_ADDRESS)["page_count"] == len(web.to(PLAYBACK))


@pytest.mark.parametrize("change", [("nav-tree", "path"), (">Lost media<", "><")])
def test_a_page_with_no_name_of_a_board_has_no_board(
    web: FakeWeb, change: tuple[str, str]
) -> None:
    """The path above the thread is not needed to read the posts."""
    web.add(f"{FORUM}{OLD}", changed_page("thread-first", change))

    result = passed("thread", ADDRESS, *ONE_PAGE)

    assert result["thread"]["board"] is None
    assert "Board:" not in read(result)


def test_a_page_with_no_source_is_missing(web: FakeWeb) -> None:
    """The result keeps the number and the reason, and the other pages stay."""
    web.add(f"{FORUM}{RULES}", page("capture-1"), *broken())
    web.add(CDX, json_answer([]))

    result = call("thread", RULES_ADDRESS)

    assert result.exit_code == 0
    assert "Page 2 is missing: " in result.stdout
    assert "500" in result.stderr
    assert "The archive has no capture of it." in result.stderr
    path = Path(result.stdout.split("The text: ")[1].splitlines()[0])
    assert "===== page 2 is missing =====" in path.read_text(encoding="utf-8")


def test_an_archive_that_fails_does_not_stop_the_command(web: FakeWeb) -> None:
    """A warning tells the reason."""
    web.add(f"{FORUM}{RULES}", page("capture-1"), *broken())
    web.add(CDX, httpx.Response(400, text="Bad Request"))

    result = call("thread", RULES_ADDRESS)

    assert result.exit_code == 0
    assert "the archive gave no list of captures" in result.stderr
    assert "The archive gave no list of its captures: " in result.stderr
    assert "has no capture" not in result.stderr


def test_the_reader_stops_at_the_forum_after_two_failures(web: FakeWeb) -> None:
    """With no archive, each page after them is missing, and no more requests go out."""
    web.add(f"{FORUM}{OLD}", page("thread-first"), *broken(), *broken())

    result = passed("thread", ADDRESS, "--no-archive", "--pages", "5")

    assert [row["number"] for row in result["missing_pages"]] == [2, 3, 4, 5]
    assert "archive" not in result["missing_pages"][0]["reason"]
    assert [each.url.params["page"] for each in web.requests] == [*"1", *"222", *"333"]


def test_a_good_page_starts_the_count_of_the_failures_again(web: FakeWeb) -> None:
    """Only two failures one after the other stop the live site."""
    first, last = '"state-selected"><a>1<', '"state-selected"><a>{}<'
    good = [
        changed_page("thread-first", (first, last.format(number))) for number in (3, 5)
    ]
    answers = [page("thread-first"), *broken(), good[0], *broken(), good[1]]
    web.add(f"{FORUM}{OLD}", *answers)

    result = passed("thread", ADDRESS, "--no-archive", "--pages", "5")

    assert [row["number"] for row in result["pages"]] == [1, 3, 5]
    assert [row["number"] for row in result["missing_pages"]] == [2, 4]


def test_a_refused_request_is_not_sent_again(web: FakeWeb) -> None:
    """A refusal of the first page with no capture is the error of the command."""
    web.add(f"{FORUM}{OLD}", httpx.Response(403, text="Forbidden"))
    web.add(CDX, json_answer([]))

    envelope = failed("thread", ADDRESS)

    assert envelope["error"]["code"] == "http_status"
    assert len(web.to(FORUM)) == 1


def test_a_thread_with_no_page_and_no_capture_is_not_found(web: FakeWeb) -> None:
    """The error gives the message of the forum."""
    web.add(f"{FORUM}{OLD}", page("thread-missing"))

    error = failed("thread", ADDRESS, "--no-archive")["error"]

    assert error["code"] == "not_found"
    assert "could not be found" in error["message"]


def test_another_message_of_the_forum_is_a_refusal(web: FakeWeb) -> None:
    """A board for members only gives such a page."""
    change = ("could not be found", "is only for members")
    web.add(f"{FORUM}{OLD}", changed_page("thread-missing", change))

    error = failed("thread", ADDRESS, "--no-archive")["error"]

    assert error["code"] == "bad_answer"
    assert "is only for members" in error["message"]


@pytest.mark.parametrize(
    "change",
    [
        ('tr class="item post', 'tr class="item entry'),
        ("mini-profile", "profile"),
        ("state-selected", "chosen"),
        ('class="user-link" href="/user/1" title="@member-1">member-1', ">"),
    ],
)
def test_a_changed_page_is_an_error_and_not_an_empty_thread(
    web: FakeWeb, change: tuple[str, str]
) -> None:
    """The archive does not hide the change, because the reader needs a correction."""
    web.add(f"{FORUM}{OLD}", changed_page("thread-first", change))

    error = failed("thread", ADDRESS)["error"]

    assert error["code"] == "form_changed"
    assert "lmt browser" not in error["next"]
    assert not web.to("web.archive.org")


def test_a_changed_second_page_keeps_the_first_one(web: FakeWeb) -> None:
    """The error has the pages so far as its partial result."""
    changed = changed_page("capture-2", ("mini-profile", "profile"))
    web.add(f"{FORUM}{RULES}", page("capture-1"), changed)

    envelope = failed("thread", RULES_ADDRESS)

    assert envelope["error"]["code"] == "form_changed"
    assert [row["posts"] for row in envelope["result"]["pages"]] == [2]
    assert [row["number"] for row in envelope["result"]["missing_pages"]] == [2]
    assert "Rules Regarding NSFL" in read(envelope["result"])


def test_a_part_of_a_thread_names_the_next_page(web: FakeWeb) -> None:
    """The output has the option for the next call."""
    web.add(f"{FORUM}{OLD}", page("thread-first"))

    result = call("thread", ADDRESS, *ONE_PAGE, "--out", "thread.txt")

    assert "There is more. Give --page 2." in result.stdout
    assert Path("thread.txt").exists()


def test_a_board_is_not_a_thread(web: FakeWeb) -> None:
    """The error gives an example, and no request goes out."""
    error = failed("thread", f"https://{FORUM}/board/2")["error"]

    assert error["code"] == "invalid_input"
    assert "/thread/<number>" in error["next"]
    assert not web.requests


def test_a_count_from_an_old_capture_does_not_end_a_live_thread(web: FakeWeb) -> None:
    """The first page failed, and its capture is from a time with one page."""
    old = changed_page("capture-1", ("?page=2", "?page=1"))
    web.add(f"{FORUM}{RULES}", *broken(), page("capture-2"))
    rows = [row for row in page("captures").json() if "page=2" not in row[2]]
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, old)

    result = passed("thread", RULES_ADDRESS)

    assert [row["archive"] for row in result["pages"]] == ["wayback", None]
    assert result["page_count"] == RULES_PAGES


def test_a_capture_gives_no_count_of_a_thread_that_has_more_pages(
    web: FakeWeb,
) -> None:
    """The capture is the last page of its time, and the live page is not the last."""
    old = changed_page("capture-1", ("?page=2", "?page=1"))
    next_page = '<li><a href="/thread/7678?page=3">3</a></li><li class="next'
    second = changed_page("capture-2", ('<li class="next', next_page))
    web.add(f"{FORUM}{RULES}", *broken(), second)
    rows = [row for row in page("captures").json() if "page=2" not in row[2]]
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, old)

    result = passed("thread", RULES_ADDRESS, "--pages", "2")

    assert (result["page_count"], result["more"]) == (3, True)
    assert result["thread"]["reply_count"] is None
    assert result["thread"]["last_post"] is None


def test_the_archive_gives_only_the_good_captures(web: FakeWeb) -> None:
    """A list of all captures can be longer than the limit."""
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    archived(web, page("capture-1"), page("capture-2"))

    passed("thread", RULES_ADDRESS)

    [asked] = [dict(each.url.params.multi_items()) for each in web.to(CDX)]
    assert asked["filter"] == "statuscode:200"
    assert int(asked["limit"]) == MOST_CAPTURES


def test_a_thread_ends_when_no_source_has_a_later_page(web: FakeWeb) -> None:
    """The forum fails also for the page after the captured one."""
    old = changed_page("capture-1", ("?page=2", "?page=1"))
    web.add(f"{FORUM}{RULES}", *broken(), *broken())
    rows = [row for row in page("captures").json() if "page=2" not in row[2]]
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, old)

    code, envelope = run("thread", RULES_ADDRESS)

    result = envelope["result"]
    assert code == 0
    assert (result["page_count"], result["missing_pages"]) == (1, [])
    assert "so the thread can have more pages" in " ".join(envelope["warnings"])


def test_a_rate_limit_for_the_next_page_is_not_silent(web: FakeWeb) -> None:
    """The captured page can be older than the thread, so the read is not complete."""
    old = changed_page("capture-1", ("?page=2", "?page=1"))
    limit = [httpx.Response(429, text="Too many") for _ in range(3)]
    web.add(f"{FORUM}{RULES}", *broken(), *limit)
    rows = [row for row in page("captures").json() if "page=2" not in row[2]]
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, old)

    envelope = failed("thread", RULES_ADDRESS)

    assert envelope["error"]["code"] == "rate_limited"
    assert "--page 2" in envelope["error"]["next"]
    assert len(envelope["result"]["pages"]) == 1


def test_a_capture_does_not_change_the_count_of_the_forum(web: FakeWeb) -> None:
    """The thread had more pages at the time of the capture."""
    web.add(f"{FORUM}{RULES}", page("capture-1"), httpx.Response(403, text="no"))
    rows = page("captures").json()
    rows[1][2] += "a-title?page=5"
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, page("capture-2"))

    result = passed("thread", RULES_ADDRESS)

    assert (result["page_count"], result["missing_pages"]) == (2, [])


@pytest.mark.parametrize("number", [RULES_PAGES + 11, 999])
def test_a_capture_with_a_large_page_number_adds_no_pages(
    web: FakeWeb, number: int
) -> None:
    """The forum gives its last page for such a number, and a capture can hold it."""
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    rows = page("captures").json()
    rows[1][2] += f"a-title?page={number}"
    rows.append([*rows[2][:2], "https://[/", *rows[2][3:]])
    rows.append([*rows[2][:2], "https://a:b/", *rows[2][3:]])
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, page("capture-1"), page("capture-2"))

    code, envelope = run("thread", RULES_ADDRESS)

    assert code == 0
    assert envelope["result"]["page_count"] == RULES_PAGES
    assert f"captures of page {number}" in " ".join(envelope["warnings"])


@pytest.mark.parametrize(("status", "exit_code"), [(403, 0), (429, 5)])
def test_a_refusal_of_the_archive_ends_its_requests(
    web: FakeWeb, status: int, exit_code: int
) -> None:
    """The archive gets no request for another capture or another page."""
    web.add(f"{FORUM}{OLD}", page("thread-first"), *broken(), *broken())
    rows = page("captures").json()
    for row in rows[1:]:
        row[2] = row[2].replace("7678", "9440").replace("page=1", "page=3")
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, *[httpx.Response(status, text="no") for _ in range(5)])

    code, envelope = run("thread", ADDRESS, "--pages", "4")

    assert code == exit_code
    assert len({str(each.url) for each in web.to(PLAYBACK)}) == 1
    missing = envelope["result"]["missing_pages"]
    assert [row["number"] for row in missing] == [2, 3, 4]


def test_a_bad_capture_of_one_page_is_no_reason_for_another_one(web: FakeWeb) -> None:
    """The archive gave its list, and it has no capture of page 3."""
    web.add(f"{FORUM}{OLD}", page("thread-first"), *broken(), *broken())
    rows = page("captures").json()
    for row in rows[1:]:
        row[2] = row[2].replace("7678", "9440").replace("page=1", "page=2")
    web.add(CDX, json_answer(rows))
    web.add(PLAYBACK, *[html_answer(200, "<p>x</p>") for _ in range(5)])

    result = passed("thread", ADDRESS, "--pages", "3")

    second, third = result["missing_pages"]
    assert "no good capture" in second["reason"]
    assert third["reason"].endswith("The archive has no capture of it.")
    assert (second["code"], third["code"]) == ("http_status", "http_status")


def test_a_rate_limit_of_the_forum_is_the_error_of_the_command(web: FakeWeb) -> None:
    """The pages so far are the partial result, and the next step has the next page."""
    limit = [httpx.Response(429, text="Too many") for _ in range(3)]
    web.add(f"{FORUM}{OLD}", page("thread-first"), *limit)

    envelope = failed("thread", ADDRESS, "--no-archive", "--pages", "3")

    assert envelope["error"]["code"] == "rate_limited"
    assert "--page 2" in envelope["error"]["next"]
    missing = envelope["result"]["missing_pages"]
    assert [row["number"] for row in missing] == [2, 3]


def test_a_damaged_link_does_not_stop_the_reader(web: FakeWeb) -> None:
    """The link stays as the person wrote it."""
    link = '<a href="http://[url]x">a link</a>Regarding the United'
    web.add(f"{FORUM}{OLD}", changed_page("thread-first", ("Regarding the Uni", link)))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    assert "- http://[url]x\n" in text


def test_a_link_in_a_quote_stays_with_the_quote(web: FakeWeb) -> None:
    """The person who quotes did not give the link."""
    link = '<a href="https://a.org/tape">a tape</a>I think I remember'
    web.add(f"{FORUM}{OLD}", changed_page("thread-first", ("I think I remember", link)))

    text = read(passed("thread", ADDRESS, *ONE_PAGE))

    assert "\n> Links:\n> - https://a.org/tape\n" in text


def test_a_capture_of_a_later_page_adds_to_the_count(web: FakeWeb) -> None:
    """The capture of the first page is from a time with one page."""
    old = changed_page("capture-1", ("?page=2", "?page=1"))
    web.add(f"{FORUM}{RULES}", page("thread-missing"))
    archived(web, old, page("capture-2"))

    result = passed("thread", RULES_ADDRESS)

    assert [row["number"] for row in result["pages"]] == [1, 2]
