"""The requests of Common Crawl, as the commands `lmt archive` send them.

The old crawls do not change. The crawl of 2008 holds the French home page of
www.gnu.org three times, in ARC records, and the crawl CC-MAIN-2016-07 holds it in
WARC records. The search of that page in the index of 2008 is one full lookup, with
reads of 4 KB: the parts of `cluster.idx` in the order of the search, and then the
block with the captures. Only the list of crawls in `collinfo.json` grows, so a test
reads its newest crawl from the recording.
"""

from tests.toolkit.recorded import Recorder, Request

DATA = "https://data.commoncrawl.org/"
OLD = "CC-MAIN-2008-2009"
GNU = "www.gnu.org/home.fr.html"
GNU_TIME = "20081120193848"
GNU_RECORD = ("crawl-001/2008/11/29/14/1227989462337_14.arc.gz", 96917272, 8580)
WARC_CRAWL = "CC-MAIN-2016-07"
WARC_TIME = "20160206071942"
WARC_FILE = (
    "crawl-data/CC-MAIN-2016-07/segments/1454701146196.88/warc/"
    "CC-MAIN-20160205193906-00095-ip-10-236-182-209.ec2.internal.warc.gz"
)
WARC_RECORD = (WARC_FILE, 419471272, 9622)
INDEXES = f"cc-index/collections/{OLD}/indexes/"
READ = 4096
# A search that starts at this part of the file needs these reads.
GUESS = 0.473
LOOKUP = (56760000, 60320649, 59796361, 57699209, 57229518, 57464236)
GNU_BLOCK = (f"{INDEXES}cdx-00266.gz", 226263469, 180786)


def ranged(name: str, part: tuple[str, int, int]) -> Request:
    """Give the Range request for one part of a file: its path, start and length."""
    filename, offset, length = part
    return Request(
        name,
        f"{DATA}{filename}",
        headers={"Range": f"bytes={offset}-{offset + length - 1}"},
    )


def lookup_names() -> list[str]:
    """Give the names of the parts of the lookup, in their order."""
    parts = [f"index-gnu-{number}" for number in range(1, len(LOOKUP) + 1)]
    return [*parts, "block-gnu"]


RECORDER = Recorder(
    service="Common Crawl",
    folder="common-crawl",
    requests=(
        Request("collinfo", "https://index.commoncrawl.org/collinfo.json"),
        *(
            ranged(name, (f"{INDEXES}cluster.idx", at, READ))
            for name, at in zip(lookup_names(), LOOKUP, strict=False)
        ),
        ranged("block-gnu", GNU_BLOCK),
        ranged("record-gnu", GNU_RECORD),
        ranged("record-gnu-2016", WARC_RECORD),
    ),
)
