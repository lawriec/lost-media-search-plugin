"""The requests of the Wayback Machine, as the commands send them.

The page example.com has captures since 2002, and one of them is an archived
404 page. The path `lmt-never-archived-page` has no capture. The image is the
example image of Wikimedia Commons, which is in the public domain. A playback
URL with no scheme redirects to the URL of the capture, and the URL with a loose
time redirects to the nearest capture, so each target is also a request.
The Wayback Machine excludes dramafever.com. On 2009-01-08, the capture of
www.geocities.com is a redirect to geocities.yahoo.com, and the availability API
gives a capture of 2007.
The folder www.gnu.org/graphics/ has the pictures for the queries with a file
extension and with a word. Its page meditate.html changed between its first capture
of 2001 and its capture of 2004-09-19.
"""

from tests.toolkit.recorded import Recorder, Request

CDX = "https://web.archive.org/cdx/search/cdx"
AVAILABLE = "https://archive.org/wayback/available"
PLAYBACK = "https://web.archive.org/web/"
FIELDS = "urlkey,timestamp,original,mimetype,statuscode,digest,length"
NO_PAGE = "example.com/lmt-never-archived-page"
DAY = "20050601"
TIME = "20050601233318"
NEAREST = "20060101064348"
NEAREST_URL = "http://www.example.com/"
IMAGE = "upload.wikimedia.org/wikipedia/commons/a/a9/Example.jpg"
IMAGE_TIME = "20051212093449"
EXCLUDED = "dramafever.com"
GEOCITIES = "geocities.com"
REDIRECT_TIME = "20090108185234"
WWW = "http://www.geocities.com/"
API_TIME = "20071202031442"
OLD_TIME = "20071202031427"
YAHOO = "http://geocities.yahoo.com/"
YAHOO_TIME = "20090108185420"
GONE = "https://example.com/"
GONE_TIME = "20130730214625"
FOLDER = "www.gnu.org/graphics/"
EXTENSIONS = r"urlkey:.*\.(jpg|gif)([?&].*)?"
WORD = r"urlkey:[^)]*\).*(meditate).*"
CHANGED = "www.gnu.org/graphics/meditate.html"
CHANGED_URL = "http://www.gnu.org:80/graphics/meditate.html"
FIRST_VERSION, LAST_VERSION = "20010413124029", "20040919084409"


def _list(url: str, **params: str) -> dict[str, str]:
    return {
        "url": url,
        "output": "json",
        "fl": FIELDS,
        "limit": "1000",
        "showResumeKey": "true",
        **params,
    }


def _first(url: str, **params: str) -> dict[str, str]:
    return {"url": url, "output": "json", "fl": "timestamp", **params}


RECORDER = Recorder(
    service="Wayback Machine",
    folder="wayback-machine",
    requests=(
        Request("cdx-list", CDX, _list("example.com", limit="3")),
        Request("cdx-one", CDX, _list("example.com", **{"from": DAY, "to": DAY})),
        Request(
            "cdx-extension",
            CDX,
            _list(FOLDER, matchType="prefix", filter=EXTENSIONS, limit="3"),
        ),
        Request(
            "cdx-word", CDX, _list(FOLDER, matchType="prefix", filter=WORD, limit="3")
        ),
        Request(
            "cdx-changes",
            CDX,
            _list(CHANGED, to="2004", filter="statuscode:200", limit="50000"),
        ),
        *(
            Request(f"playback-changes-{time}", f"{PLAYBACK}{time}id_/{CHANGED_URL}")
            for time in (FIRST_VERSION, LAST_VERSION)
        ),
        Request("cdx-empty", CDX, _list(NO_PAGE)),
        Request(
            "cdx-closest",
            CDX,
            _first("example.com", sort="closest", closest=DAY, limit="1"),
        ),
        Request("cdx-latest", CDX, _first("example.com", limit="-1")),
        Request("available", AVAILABLE, {"url": "example.com", "timestamp": DAY}),
        Request("available-none", AVAILABLE, {"url": NO_PAGE}),
        Request("playback", f"{PLAYBACK}{TIME}id_/example.com"),
        Request("playback-page", f"{PLAYBACK}{TIME}id_/http://example.com/"),
        Request("playback-redirect", f"{PLAYBACK}2005id_/example.com"),
        Request("playback-redirected", f"{PLAYBACK}{NEAREST}id_/{NEAREST_URL}"),
        Request("playback-archived-404", f"{PLAYBACK}{GONE_TIME}id_/{GONE}"),
        Request("playback-no-capture", f"{PLAYBACK}2005id_/{NO_PAGE}"),
        Request("playback-image", f"{PLAYBACK}{IMAGE_TIME}id_/{IMAGE}"),
        Request("available-image", AVAILABLE, {"url": IMAGE, "timestamp": IMAGE_TIME}),
        Request("available-gone", AVAILABLE, {"url": GONE, "timestamp": GONE_TIME}),
        Request(
            "cdx-closest-gone",
            CDX,
            _first(GONE, sort="closest", closest=GONE_TIME, limit="1"),
        ),
        Request("cdx-excluded", CDX, _list(EXCLUDED)),
        Request(
            "available-excluded", AVAILABLE, {"url": EXCLUDED, "timestamp": "2015"}
        ),
        Request("available-latest", AVAILABLE, {"url": "example.com"}),
        Request(
            "available-geocities",
            AVAILABLE,
            {"url": GEOCITIES, "timestamp": REDIRECT_TIME},
        ),
        Request(
            "cdx-closest-geocities",
            CDX,
            _first(GEOCITIES, sort="closest", closest=REDIRECT_TIME, limit="1"),
        ),
        Request("playback-geocities", f"{PLAYBACK}{REDIRECT_TIME}id_/{GEOCITIES}"),
        Request("playback-geocities-www", f"{PLAYBACK}{REDIRECT_TIME}id_/{WWW}"),
        Request("playback-yahoo", f"{PLAYBACK}{REDIRECT_TIME}id_/{YAHOO}"),
        Request("playback-yahoo-page", f"{PLAYBACK}{YAHOO_TIME}id_/{YAHOO}"),
        Request("playback-geocities-2007", f"{PLAYBACK}{API_TIME}id_/{GEOCITIES}"),
        Request("playback-geocities-2007-www", f"{PLAYBACK}{API_TIME}id_/{WWW}"),
        Request("playback-geocities-2007-page", f"{PLAYBACK}{OLD_TIME}id_/{WWW}"),
    ),
)
