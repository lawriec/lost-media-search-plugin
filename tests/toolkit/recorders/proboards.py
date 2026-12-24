"""The requests of the reader of the forum of the Lost Media Wiki.

Thread 9440 is from 2022 and has 15 pages, and its posts have quotes and edits. Thread
19317 has posts of a deleted account, with an uploaded picture and a video. Thread 7678
has the rules of the forum, and the Wayback Machine has captures of its two pages.
No thread has the number 99999999.
"""

from tests.toolkit.recorded import Recorder, Request
from tests.toolkit.trimmed import Members, captures, forum_page

FORUM = "https://forums.lostmediawiki.com"
OLD_THREAD = f"{FORUM}/thread/9440"
FIRST_POST = "60359"
QUOTING_POST = "73373"
NESTED_POST = "73379"
OTHER_THREAD = f"{FORUM}/thread/19317"
VIDEO_POST = "143714"
UPLOAD_POST = "144252"
ARCHIVED_THREAD = f"{FORUM}/thread/7678"
SLUG = "rules-regarding-nsfl-searches-conduct"
CAPTURES = (
    ("20261104094853", ("tr.post.first", "tr.post.last")),
    ("20261104094854", ("tr.post.first",)),
)
NO_THREAD = f"{FORUM}/thread/99999999"
BOARD = f"{FORUM}/board/2"
FIELDS = "urlkey,timestamp,original,mimetype,statuscode,digest,length"
MEMBERS = Members()


def _page(name: str, url: str, number: int, *rows: str) -> Request:
    return Request(
        name, url, {"page": str(number)}, trim=forum_page(MEMBERS, *rows, "tr.none")
    )


def _post(number: str) -> str:
    return f"#post-{number}"


RECORDER = Recorder(
    service="The forum of the Lost Media Wiki",
    folder="forum",
    requests=(
        _page(
            "thread-first",
            OLD_THREAD,
            1,
            _post(FIRST_POST),
            _post(QUOTING_POST),
            _post(NESTED_POST),
        ),
        _page("thread-after-the-end", OLD_THREAD, 99, "tr.post.first", "tr.post.last"),
        _page(
            "thread-deleted-account",
            OTHER_THREAD,
            1,
            _post(VIDEO_POST),
            _post(UPLOAD_POST),
        ),
        _page("thread-missing", NO_THREAD, 1),
        _page(
            "board",
            BOARD,
            1,
            "tr.thread.sticky",
            "tr.thread:not(.sticky)",
        ),
        _page("board-last", BOARD, 999, "tr.thread"),
        Request(
            "captures",
            "https://web.archive.org/cdx/search/cdx",
            {
                "url": f"{ARCHIVED_THREAD}/",
                "output": "json",
                "fl": FIELDS,
                "limit": "5000",
                "showResumeKey": "true",
                "matchType": "prefix",
                "filter": "statuscode:200",
            },
            trim=captures("20260921"),
        ),
        *(
            Request(
                f"capture-{number}",
                f"https://web.archive.org/web/{time}id_/{ARCHIVED_THREAD}/{SLUG}",
                {"page": str(number)},
                trim=forum_page(MEMBERS, *rows),
            )
            for number, (time, rows) in enumerate(CAPTURES, start=1)
        ),
    ),
)
