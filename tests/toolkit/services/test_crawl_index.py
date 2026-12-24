"""The search in the index files of one crawl.

`fake_crawls.py` makes the small indexes, because a real one cannot give each edge of
the search. One test uses the recorded lookup of a real page.
"""

import gzip
import json
import os
from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.services import crawl_index
from lost_media_toolkit.services.crawl_index import CrawlIndex, TooLargeError
from lost_media_toolkit.services.url_keys import KeyRange, key_range

from tests.toolkit.fake_crawls import FakeCrawls, index_files, line
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer
from tests.toolkit.recorders.common_crawl import (
    GNU,
    GNU_BLOCK,
    GNU_TIME,
    GUESS,
    LOOKUP,
    OLD,
    READ,
    lookup_names,
)

SMALL = 300
CRAWL = "CC-MAIN-2020-05"
PAGES = 240
IN_A_BLOCK = 3
SITE = [
    [
        line(f"com,example)/{number:04}", f"2020010100000{copy}", str(number))
        for copy in range(IN_A_BLOCK)
    ]
    for number in range(PAGES)
]


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host with an index of 240 blocks in two files."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    fake = FakeCrawls.install(web)
    fake.add(CRAWL, SITE[:100], SITE[100:])
    return fake


@pytest.fixture
def client(crawls: FakeCrawls) -> Iterator[http.Client]:
    """Give a client of the fake web."""
    assert crawls.crawls
    with http.Client() as opened:
        yield opened


def found(index: CrawlIndex, keys: KeyRange) -> list[tuple[str, str]]:
    """Give the key and the timestamp of each capture of a range."""
    lines = index.lines(index.blocks(keys), keys)
    return [(one.key, one.timestamp) for one in lines]


def test_the_search_finds_each_page_from_each_start(client: http.Client) -> None:
    """The first and the last block, the end of a file, and a page with no capture.

    Each search starts at another part of the file, and with no kept keys.
    """
    for number in range(PAGES):
        index = CrawlIndex(client, CRAWL, guess=(number * 7 % PAGES) / PAGES)
        index.window = SMALL
        page = f"com,example)/{number:04}"

        rows = found(index, KeyRange(f"{page} ", f"{page}!"))

        assert rows == [(page, f"2020010100000{copy}") for copy in range(IN_A_BLOCK)]
        assert found(index, KeyRange(f"{page}x ", f"{page}x!")) == []


def test_captures_that_start_in_the_block_before_are_found(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """Trap: the first key of a block is not the first capture of that page."""
    first, second = (line("com,b)/", f"2020010{day}000000") for day in (1, 2))
    crawls.add(CRAWL, [[line("com,a)/", "20200101000000"), first], [second]])
    index = CrawlIndex(client, CRAWL)

    rows = found(index, key_range("b.com", "exact"))

    assert rows == [("com,b)/", "20200101000000"), ("com,b)/", "20200102000000")]


@pytest.mark.parametrize("site", ["a.com", "z.org"])
def test_a_page_outside_the_keys_of_the_index_has_no_captures(
    client: http.Client, site: str
) -> None:
    """The key is before the first block, or after the last one."""
    index = CrawlIndex(client, CRAWL, window=SMALL)

    assert found(index, key_range(site, "host")) == []


def test_blocks_that_are_together_come_with_one_request(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """The range goes over the border of two cdx files, so it needs two requests."""
    index = CrawlIndex(client, CRAWL)

    rows = found(index, KeyRange("com,example)/0090", "com,example)/0110"))

    assert len(rows) == 20 * 3
    data = [part for part in crawls.parts if "cdx-" in part[0]]
    assert [Path(name).name for name, _first, _last in data] == [
        "cdx-00000.gz",
        "cdx-00001.gz",
    ]


def test_a_request_for_blocks_has_a_largest_size(
    crawls: FakeCrawls, client: http.Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Many blocks come with more than one request."""
    monkeypatch.setattr(crawl_index, "MAX_REQUEST", 400)
    index = CrawlIndex(client, CRAWL)

    rows = found(index, KeyRange("com,example)/0010", "com,example)/0020"))

    assert len(rows) == 10 * 3
    sizes = [last - first + 1 for name, first, last in crawls.parts if "cdx-" in name]
    assert len(sizes) > 1
    assert max(sizes) <= crawl_index.MAX_REQUEST


def test_a_range_above_the_limit_reads_no_block(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """The error gives the number of blocks, their size and a key of the range."""
    index = CrawlIndex(client, CRAWL, window=SMALL)

    with pytest.raises(TooLargeError) as caught:
        index.blocks(KeyRange("com,example)/0010 ", "com,example)/0200!"))

    # The read starts with the block before the range.
    assert caught.value.blocks == 1 + (200 - 10 + 1)
    assert caught.value.megabytes >= 0
    assert caught.value.key.startswith("com,example)/00")
    assert not any("cdx-" in name for name, _first, _last in crawls.parts)


def test_the_size_of_a_large_range_in_one_file_is_exact(client: http.Client) -> None:
    """The offsets of the first and the last block give the size."""
    index = CrawlIndex(client, CRAWL, window=SMALL)
    files = index_files(SITE[:100], SITE[100:])

    with pytest.raises(TooLargeError, match="needs 100 blocks") as caught:
        index.blocks(KeyRange("com,example)/0000 ", "com,example)/0099 9"))

    size = len(files["cdx-00000.gz"]) / crawl_index.MEGABYTE
    assert caught.value.megabytes == round(size, 1)


def test_a_second_search_near_the_first_one_needs_few_requests(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """The state folder keeps the keys of the searches before."""
    found(
        CrawlIndex(client, CRAWL, window=SMALL), key_range("example.com/0123", "exact")
    )
    first = len(crawls.parts)
    crawls.parts.clear()

    index = CrawlIndex(client, CRAWL, window=SMALL)
    rows = found(index, key_range("example.com/0124", "exact"))

    assert len(rows) == IN_A_BLOCK
    assert len(crawls.parts) < first


@pytest.mark.parametrize("blocks", [240, 200])
def test_a_new_version_of_the_file_starts_the_search_again(
    crawls: FakeCrawls, client: http.Client, blocks: int
) -> None:
    """The kept keys have the offsets of the old file. The new one can be shorter."""
    found(
        CrawlIndex(client, CRAWL, window=SMALL), key_range("example.com/0239", "exact")
    )
    crawls.version = '"two"'
    crawls.add(CRAWL, SITE[:blocks])

    index = CrawlIndex(client, CRAWL, window=SMALL)

    assert len(found(index, key_range("example.com/0150", "exact"))) == IN_A_BLOCK


def test_a_file_that_changes_two_times_in_one_search_stops_the_crawl(
    crawls: FakeCrawls, client: http.Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command does not search for ever."""
    found(
        CrawlIndex(client, CRAWL, window=SMALL), key_range("example.com/0239", "exact")
    )
    real = crawls.handle

    def changing(request: httpx.Request) -> httpx.Response:
        crawls.version = f'"{len(crawls.parts)}"'
        return real(request)

    monkeypatch.setitem(crawls.web.servers, "data.commoncrawl.org", changing)

    with pytest.raises(ServiceFailedError, match="changed two times"):
        CrawlIndex(client, CRAWL, window=SMALL).blocks(key_range("example.com", "host"))


def test_a_line_that_is_longer_than_one_read_comes_with_a_larger_read(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """A key can have more than a thousand characters."""
    long = "com,example)/" + "b" * 1000
    keys = ["com,example)/a", long, "com,example)/c", "com,example)/d"]
    crawls.add(CRAWL, [[line(key, "20200101000000")] for key in keys])
    index = CrawlIndex(client, CRAWL, window=100)

    assert found(index, KeyRange(f"{long} ", f"{long}!")) == [(long, "20200101000000")]


def test_the_folder_of_the_keys_has_a_largest_size(
    client: http.Client, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The oldest file goes first."""
    folder = tmp_path / "state" / crawl_index.FOLDER
    folder.mkdir(parents=True)
    for age, name in enumerate(["new", "old"], start=1):
        (folder / f"{name}.json").write_text("x" * 600, encoding="utf-8")
        os.utime(folder / f"{name}.json", (1_000_000 / age, 1_000_000 / age))
    monkeypatch.setattr(crawl_index, "MAX_KEPT", 12_000)

    CrawlIndex(client, CRAWL).blocks(key_range("example.com/0001", "exact"))
    assert {path.stem for path in folder.iterdir()} == {CRAWL, "new", "old"}
    kept = (folder / f"{CRAWL}.json").stat().st_size
    monkeypatch.setattr(crawl_index, "MAX_KEPT", kept + 700)
    CrawlIndex(client, CRAWL).blocks(key_range("example.com/0001", "exact"))

    assert {path.stem for path in folder.iterdir()} == {CRAWL, "new"}


def test_a_full_file_in_place_of_a_part_stops_the_search(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """Trap: `cluster.idx` has up to 188 MB, so a status 200 is not read."""
    crawls.ignores_ranges = True

    with pytest.raises(ServiceFailedError) as caught:
        CrawlIndex(client, CRAWL).blocks(key_range("example.com", "exact"))

    assert caught.value.code == "no_range"


def test_a_crawl_with_no_index_file_has_its_own_code(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """The host gives 404 for a file that does not exist."""
    crawls.crawls[CRAWL] = {}

    with pytest.raises(ServiceFailedError) as caught:
        CrawlIndex(client, CRAWL).blocks(key_range("example.com", "exact"))

    assert caught.value.code == "crawl_file_missing"


@pytest.mark.parametrize(
    "damaged",
    [
        {"cluster.idx": b"no tabs here\n"},
        {"cdx-00000.gz": b"not gzip"},
        {"cdx-00000.gz": b"\x1f\x8b" + b"\0" * 5000},
    ],
)
def test_a_damaged_file_stops_the_crawl(
    crawls: FakeCrawls, client: http.Client, damaged: dict[str, bytes]
) -> None:
    """A short block, a block that is not gzip, and a line in another form."""
    crawls.crawls[CRAWL].update(damaged)
    index = CrawlIndex(client, CRAWL)

    with pytest.raises(ServiceFailedError) as caught:
        found(index, key_range("example.com/0001", "exact"))

    assert caught.value.code == "bad_answer"


@pytest.mark.parametrize(
    "answered",
    [
        httpx.Response(206, content=b"x"),
        httpx.Response(206, content=b"x", headers={"Content-Range": "bytes 7-7/9"}),
    ],
)
def test_an_answer_that_does_not_name_its_range_is_not_used(
    crawls: FakeCrawls, client: http.Client, answered: httpx.Response
) -> None:
    """The bytes can be from another place of the file."""
    crawls.web.serve("data.commoncrawl.org", lambda _request: answered)

    with pytest.raises(ServiceFailedError, match="does not name its range"):
        CrawlIndex(client, CRAWL, guess=0.0).check()


@pytest.mark.parametrize(
    "damage", ["{}", "[]", '{"etag": "x", "size": 1, "keys": {"a": 1}}']
)
def test_a_damaged_kept_file_is_the_same_as_no_file(
    client: http.Client, tmp_path: Path, damage: str
) -> None:
    """The search starts again, and the command writes the file again."""
    folder = tmp_path / "state" / crawl_index.FOLDER
    folder.mkdir(parents=True)
    (folder / f"{CRAWL}.json").write_text(damage, encoding="utf-8")

    index = CrawlIndex(client, CRAWL)

    assert index.blocks(key_range("example.com/0001", "exact"))


def test_a_new_version_of_the_file_is_an_answer_for_the_check(
    crawls: FakeCrawls, client: http.Client
) -> None:
    """The check reads one part, also when the state folder has keys of the old file."""
    CrawlIndex(client, CRAWL).blocks(key_range("example.com/0001", "exact"))
    crawls.version = '"two"'
    crawls.parts.clear()

    CrawlIndex(client, CRAWL).check()

    assert len(crawls.parts) == 1


def test_a_kept_place_with_no_line_stops_the_crawl(
    crawls: FakeCrawls, client: http.Client, tmp_path: Path
) -> None:
    """A damaged file of the state folder gives an error and not a wrong answer."""
    size = len(crawls.crawls[CRAWL]["cluster.idx"])
    folder = tmp_path / "state" / crawl_index.FOLDER
    folder.mkdir(parents=True)
    data = {"etag": crawls.version, "size": size, "keys": {str(size): "com,example)/"}}
    (folder / f"{CRAWL}.json").write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(ServiceFailedError, match="no line at a place"):
        CrawlIndex(client, CRAWL).blocks(key_range("example.com/0001", "exact"))


@pytest.mark.parametrize(
    "text",
    [
        "com,b)/ 2020 {}",
        "com,b)/ 20200101000000 []",
        "com,b)/ 20200101000000 {",
    ],
)
def test_a_line_that_is_not_a_capture_stops_the_crawl(
    crawls: FakeCrawls, client: http.Client, text: str
) -> None:
    """A capture has a full timestamp and an object with its fields."""
    files = index_files([[line("com,b)/", "20200101000000")]])
    made = index_files_of(text)
    crawls.crawls[CRAWL] = {**files, **made}

    with pytest.raises(ServiceFailedError, match="a line is not"):
        found(CrawlIndex(client, CRAWL), key_range("b.com", "exact"))


def index_files_of(text: str) -> dict[str, bytes]:
    """Give the files of an index with one block, which has this text."""
    data = gzip.compress(f"{text}\n".encode(), mtime=0)
    cluster = f"com,b)/ 20200101000000\tcdx-00000.gz\t0\t{len(data)}\t1\n"
    return {"cdx-00000.gz": data, "cluster.idx": cluster.encode()}


def test_the_recorded_lookup_finds_the_captures_of_a_real_page(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The real files of 2008 have the form that the made files have."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    places = [*((at, READ) for at in LOOKUP), GNU_BLOCK[1:]]
    recorded = {
        f"bytes={at}-{at + size - 1}": name
        for (at, size), name in zip(places, lookup_names(), strict=True)
    }
    web.serve(
        "data.commoncrawl.org",
        lambda request: answer(
            f"common-crawl/{recorded.pop(request.headers['Range'])}"
        ),
    )

    with http.Client() as client:
        index = CrawlIndex(client, OLD, guess=GUESS, window=READ)
        keys = key_range(GNU, "exact")
        rows = list(index.lines(index.blocks(keys), keys))

    assert recorded == {}
    assert [row.timestamp for row in rows][-1] == GNU_TIME
    assert {row.fields["status"] for row in rows} == {"200"}
