"""The requests of the reader of Reddit, which all go to the Wayback Machine.

Reddit has three forms of a page. Thread 1bq1m72 has captures of the present form and of
old.reddit.com, with a removed comment and edits. Thread k04hqo is from the form of
about 2018 to 2023. Thread 3aprtu is from 2015, and its removed comment has no ID. The
capture of thread 1clnxrk has only the first post.
"""

from tests.toolkit.recorded import Recorder, Request
from tests.toolkit.trimmed import Members, captures
from tests.toolkit.trimmed_reddit import reddit_page

SOLVED = "/r/lostmedia/comments/1bq1m72/"
SLUG = "partially_lost_kids_in_the_hall_sketch_that_was/"
FIELDS = "urlkey,timestamp,original,mimetype,statuscode,digest,length"
MEMBERS = Members()


def _captures(name: str, host: str) -> Request:
    return Request(
        name,
        "https://web.archive.org/cdx/search/cdx",
        {
            "url": f"https://{host}{SOLVED}".rstrip("/"),
            "output": "json",
            "fl": FIELDS,
            "limit": "5000",
            "showResumeKey": "true",
            "matchType": "prefix",
            "filter": "statuscode:200",
        },
        trim=captures("2024"),
    )


def _page(name: str, time: str, address: str, *comments: str) -> Request:
    return Request(
        name,
        f"https://web.archive.org/web/{time}id_/{address}",
        trim=reddit_page(MEMBERS, *comments),
    )


RECORDER = Recorder(
    service="The captures of Reddit in the Wayback Machine",
    folder="reddit",
    requests=(
        _captures("captures-www", "www.reddit.com"),
        _captures("captures-old", "old.reddit.com"),
        _page(
            "present",
            "20250215082407",
            f"https://www.reddit.com{SOLVED}{SLUG}",
            "kwzlae8",
            "kx1wjbb",
            "kx6bmvo",
            "kx1y1w4",
        ),
        _page(
            "old",
            "20250403010931",
            f"https://old.reddit.com{SOLVED}{SLUG}",
            "kwzlae8",
            "kx1wjbb",
            "kx6bmvo",
            "kx1y1w4",
        ),
        _page(
            "middle",
            "20201129094802",
            "https://www.reddit.com/r/lostmedia/comments/k04hqo/missing_planes_short/",
            "gdfx7du",
            "gdfxdan",
            "gdgr84e",
        ),
        _page(
            "old-2015",
            "20150717191401",
            "http://www.reddit.com:80/r/tipofmytongue/comments/3aprtu/"
            "tomt_movie_there_is_a_white_long_corridor_girl_at",
            "cseua1p",
            "cseudku",
            "",
            "csfpf0t",
        ),
        _page(
            "no-comments",
            "20250915005311",
            "https://www.reddit.com/r/lostmedia/comments/1clnxrk/"
            "talk_any_lostmedia_cold_cases_comes_to_mind/",
        ),
    ),
)
