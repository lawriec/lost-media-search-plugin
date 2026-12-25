"""The requests of the reader of the Discussions of Fandom.

The Lost Media Archive has the threads and the categories. Its thread on the status of
an article has an edited post and a first post with only a picture. The thread "Count to
Infinity!" of the wiki on The Elder Scrolls is from 2013 and has 524 replies.
"""

import json
from collections.abc import Mapping

import httpx
from lost_media_toolkit.services.wiki_api import POLICY

from tests.toolkit.recorded import Recorder, Request
from tests.toolkit.trimmed import Members, Trim, fandom, positions, rows

ARCHIVE = "https://lostmediaarchive.fandom.com"
SCROLLS = "https://elderscrolls.fandom.com"
THREAD = "4400000000000090693"
LONG_THREAD = "2088482692399105275"
NO_THREAD = "4400000000000000001"
CATEGORY = "4400000000000004580"
MEMBERS = Members()
WHOLE = {"responseGroup": "full", "limit": "100", "sortDirection": "ascending"}


def _ask(
    name: str,
    wiki: str,
    what: tuple[str, str],
    params: dict[str, str],
    trim: Trim | None = None,
) -> Request:
    controller, method = what
    asked = {"controller": controller, "method": method, **params}
    return Request(name, f"{wiki}/wikia.php", asked, trim=trim)


def _thread(name: str, wiki: str, number: str, *wanted: int, **more: str) -> Request:
    return _ask(
        name,
        wiki,
        ("DiscussionThread", "getThread"),
        params={"threadId": number, **WHOLE, **more},
        trim=fandom(MEMBERS, positions(*wanted)),
    )


def _second(answers: Mapping[str, httpx.Response]) -> Request:
    posts = json.loads(answers["thread-long"].text)["_embedded"]["doc:posts"]
    newest = max(posts, key=lambda each: each["position"])["id"]
    return _thread("thread-long-second", SCROLLS, LONG_THREAD, 109, pivot=newest)


def _end(answers: Mapping[str, httpx.Response]) -> Request:
    newest = json.loads(answers["thread-long"].text)["lastPostId"]
    return _thread("thread-long-end", SCROLLS, LONG_THREAD, pivot=newest)


LIST = {"limit": "100", "page": "0", "sortKey": "creation_date"}
RECORDER = Recorder(
    service="The Discussions of Fandom",
    folder="fandom-discussions",
    policy=POLICY,
    requests=(
        _thread("thread", ARCHIVE, THREAD, 3, 6),
        _thread("thread-long", SCROLLS, LONG_THREAD, 2),
        _second,
        _end,
        _ask(
            "thread-missing",
            ARCHIVE,
            ("DiscussionThread", "getThread"),
            params={"threadId": NO_THREAD, **WHOLE},
        ),
        _ask(
            "threads",
            ARCHIVE,
            ("DiscussionThread", "getThreads"),
            params=LIST,
            trim=fandom(MEMBERS, rows("threads")),
        ),
        _ask(
            "category",
            ARCHIVE,
            ("DiscussionForum", "getForum"),
            params={**LIST, "forumId": CATEGORY},
            trim=fandom(MEMBERS, rows("doc:threads", 1)),
        ),
        _ask(
            "category-last",
            ARCHIVE,
            ("DiscussionForum", "getForum"),
            params={**LIST, "page": "1", "forumId": CATEGORY},
            trim=fandom(MEMBERS, rows("doc:threads")),
        ),
    ),
)
