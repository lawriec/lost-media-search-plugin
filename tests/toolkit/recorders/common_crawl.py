"""The requests of Common Crawl, as the command `lmt commoncrawl` sends them.

The old crawls do not change. The crawl of 2008 holds the French home page of
www.gnu.org three times, in ARC records, and the crawls of 2009 and 2012 also
hold it. The crawl CC-MAIN-2016-07 holds it in WARC records. The pages under
geocities.com/Area51/ with status 301 are on two pages of the index of 2008,
and the command asks the second page for the rest of the limit. The text files
under geocities.com/Area51/Vault/ are only on the second of its two pages, so
the first page is a 404. The page backfuture.html under
geocities.com/Area51/Vault/4144/ is also only on the second of its two pages.
The domain lost-media-toolkit.invalid has no capture. Only the list of crawls
in `collinfo.json` grows, so a test reads its newest crawl from the recording,
and the doctor check asks the newest crawl of the same recording about
example.com.
"""

from collections.abc import Mapping

import httpx

from tests.toolkit.recorded import Recorder, Request

INDEX = "https://index.commoncrawl.org/"
DATA = "https://data.commoncrawl.org/"
OLD, MIDDLE, LATER = "CC-MAIN-2008-2009", "CC-MAIN-2009-2010", "CC-MAIN-2012"
WARC_CRAWL = "CC-MAIN-2016-07"
GNU = "www.gnu.org/home.fr.html"
GNU_TIME = "20081120193848"
GNU_RECORD = ("crawl-001/2008/11/29/14/1227989462337_14.arc.gz", 96917272, 8580)
WARC_TIME = "20160206071942"
WARC_FILE = (
    "crawl-data/CC-MAIN-2016-07/segments/1454701146196.88/warc/"
    "CC-MAIN-20160205193906-00095-ip-10-236-182-209.ec2.internal.warc.gz"
)
WARC_RECORD = (WARC_FILE, 419471272, 9622)
PREFIX = "geocities.com/Area51/"
PREFIX_FILTERS = ["mime:text/html", "status:301"]
LATER_PREFIX = "geocities.com/Area51/Vault/"
LATER_MIME = "text/plain"
BORDER = "www.geocities.com/Area51/Vault/4144/backfuture.html"
LIMIT = 1000
FIRST_PAGE_CAPTURES = 14
NO_DOMAIN = "lost-media-toolkit.invalid"
NO_PAGE = f"{NO_DOMAIN}/never-captured"


def index(crawl: str) -> str:
    """Give the URL of the index of one crawl."""
    return f"{INDEX}{crawl}-index"


def exact(url: str) -> dict[str, str]:
    """Give the parameters of an exact query with the default limit."""
    return {"url": url, "output": "json", "limit": str(LIMIT), "page": "0"}


def pages(url: str) -> dict[str, str]:
    """Give the parameters that ask for the number of pages of an exact query."""
    return {"url": url, "output": "json", "showNumPages": "true"}


def prefix(**params: str) -> dict[str, str | list[str]]:
    """Give the parameters of the prefix query with the two filters."""
    return {
        "url": PREFIX,
        "output": "json",
        "matchType": "prefix",
        "filter": PREFIX_FILTERS,
        **params,
    }


def later(**params: str) -> dict[str, str]:
    """Give the parameters of the prefix query that matches only on the second page."""
    return {
        "url": LATER_PREFIX,
        "output": "json",
        "matchType": "prefix",
        "filter": f"mime:{LATER_MIME}",
        **params,
    }


def ranged(name: str, record: tuple[str, int, int]) -> Request:
    """Give the Range request for one record of a crawl file."""
    filename, offset, length = record
    return Request(
        name,
        f"{DATA}{filename}",
        headers={"Range": f"bytes={offset}-{offset + length - 1}"},
    )


def check(got: Mapping[str, httpx.Response]) -> Request:
    """Give the request of the doctor check: example.com in the newest crawl."""
    crawls = got["collinfo"].json()
    newest = max(crawls, key=lambda crawl: crawl["from"])
    params = {"url": "example.com", "output": "json", "limit": "1", "page": "0"}
    return Request("index-check", newest["cdx-api"], params)


def check_pages(got: Mapping[str, httpx.Response]) -> Request:
    """Give the request for the number of pages before the request of the check."""
    return Request("index-check-pages", check(got).url, pages("example.com"))


RECORDER = Recorder(
    service="Common Crawl",
    folder="common-crawl",
    requests=(
        Request("collinfo", f"{INDEX}collinfo.json"),
        check_pages,
        check,
        Request("index-gnu-2008", index(OLD), exact(GNU)),
        Request("index-gnu-2009", index(MIDDLE), exact(GNU)),
        Request("index-gnu-2012", index(LATER), exact(GNU)),
        Request("index-gnu-pages", index(OLD), pages(GNU)),
        Request("index-none", index(OLD), exact(NO_PAGE)),
        Request("index-none-pages", index(OLD), pages(NO_PAGE)),
        Request("index-border-pages", index(OLD), pages(BORDER)),
        Request("index-border-page-0", index(OLD), exact(BORDER)),
        Request("index-border-page-1", index(OLD), {**exact(BORDER), "page": "1"}),
        Request("index-pages", index(OLD), prefix(showNumPages="true")),
        Request("index-page-0", index(OLD), prefix(limit=str(LIMIT), page="0")),
        Request(
            "index-page-1",
            index(OLD),
            prefix(limit=str(LIMIT - FIRST_PAGE_CAPTURES), page="1"),
        ),
        Request("index-later-pages", index(OLD), later(showNumPages="true")),
        Request("index-later-page-0", index(OLD), later(limit=str(LIMIT), page="0")),
        Request("index-later-page-1", index(OLD), later(limit=str(LIMIT), page="1")),
        Request(
            "index-pages-none",
            index(OLD),
            {
                "url": NO_DOMAIN,
                "output": "json",
                "matchType": "domain",
                "showNumPages": "true",
            },
        ),
        Request("index-gnu-2016", index(WARC_CRAWL), exact(GNU)),
        ranged("record-gnu", GNU_RECORD),
        ranged("record-gnu-2016", WARC_RECORD),
    ),
)
