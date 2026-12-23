"""A small Common Crawl that a test makes: index files that answer Range requests.

The files have the form of the real ones: `cluster.idx` has one line for each block,
and each block is one gzip member of a `cdx-NNNNN.gz` file. A test writes the keys
itself, so the search and the key function do not test each other.
"""

import gzip
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass, field

import httpx

from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer

DATA = "data.commoncrawl.org"
COLLINFO = "index.commoncrawl.org/collinfo.json"
PREFIX = "/cc-index/collections/"
RANGE = re.compile(r"bytes=([0-9]+)-([0-9]+)")

type Line = tuple[str, str, dict[str, object]]
type Block = Sequence[Line]


def line(key: str, timestamp: str, url: str | None = None, **fields: object) -> Line:
    """Give one line of an index, with the fields of a page with status 200."""
    usual = {
        "url": url or f"http://{key.partition(')')[0]}/",
        "mime": "text/html",
        "status": "200",
        "digest": f"D{key}{timestamp}",
        "length": "900",
        "offset": "100",
        "filename": "crawl-data/file.warc.gz",
    }
    given = {**usual, **{name.replace("_", "-"): text for name, text in fields.items()}}
    return key, timestamp, {name: text for name, text in given.items() if text}


def index_files(*files: Sequence[Block]) -> dict[str, bytes]:
    """Give `cluster.idx` and one cdx file for each list of blocks."""
    made: dict[str, bytes] = {}
    cluster = b""
    number = 0
    for file_number, blocks in enumerate(files):
        name = f"cdx-{file_number:05}.gz"
        data = b""
        for block in blocks:
            text = "".join(
                f"{key} {timestamp} {json.dumps(fields)}\n"
                for key, timestamp, fields in block
            )
            member = gzip.compress(text.encode("latin-1"), mtime=0)
            number += 1
            key, timestamp, _fields = block[0]
            place = f"{name}\t{len(data)}\t{len(member)}\t{number}"
            cluster += f"{key} {timestamp}\t{place}\n".encode("latin-1")
            data += member
        made[name] = data
    return {**made, "cluster.idx": cluster}


@dataclass
class FakeCrawls:
    """The data host. A crawl with no files of the test has one page of another site."""

    web: FakeWeb
    crawls: dict[str, dict[str, bytes]] = field(default_factory=dict)
    records: dict[str, bytes] = field(default_factory=dict)
    version: str = '"one"'
    ignores_ranges: bool = False
    parts: list[tuple[str, int, int]] = field(default_factory=list)

    @classmethod
    def install(cls, web: FakeWeb) -> "FakeCrawls":
        """Serve the data host of a fake web, and the recorded list of crawls."""
        fake = cls(web)
        web.serve(DATA, fake.handle)
        web.add(COLLINFO, *[answer("common-crawl/collinfo") for _ in range(9)])
        return fake

    def add(self, crawl: str, *files: Sequence[Block]) -> None:
        """Set the index of one crawl, with one list of blocks for each cdx file."""
        self.crawls[crawl] = index_files(*files)

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Answer a Range request as the real host does."""
        path = request.url.path
        found = RANGE.fullmatch(request.headers["Range"])
        assert found is not None, "each request to the data host is a Range request"
        first, last = int(found[1]), int(found[2])
        self.parts.append((path, first, last))
        data = self._file(path)
        if data is None:
            return httpx.Response(404, text="<Error>NoSuchKey</Error>")
        if self.ignores_ranges:
            return httpx.Response(200, content=data)
        if first >= len(data):
            headers = {"Content-Range": f"bytes */{len(data)}"}
            return httpx.Response(416, headers=headers)
        part = data[first : last + 1]
        headers = {
            "Content-Range": f"bytes {first}-{first + len(part) - 1}/{len(data)}",
            "ETag": self.version,
        }
        return httpx.Response(206, headers=headers, content=part)

    def _file(self, path: str) -> bytes | None:
        if not path.startswith(PREFIX):
            return self.records.get(path.lstrip("/"))
        crawl, _, name = path.removeprefix(PREFIX).partition("/indexes/")
        files = self.crawls.get(crawl)
        if files is None:
            files = index_files([[line("org,other)/", "20200101000000")]])
        return files.get(name)

    def read(self) -> list[str]:
        """Give each crawl that got a request, in the order of the first one."""
        crawls = [
            path.removeprefix(PREFIX).partition("/")[0]
            for path, _first, _last in self.parts
            if path.startswith(PREFIX)
        ]
        return list(dict.fromkeys(crawls))
