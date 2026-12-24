"""The search in the index files of one crawl, with range requests.

`cluster.idx` has one line for each block of 3,000 captures, in the order of the
URL keys. A binary search finds the blocks of a range of keys, and then each block
is one gzip member of a `cdx-NNNNN.gz` file. The state folder keeps the keys that
a search saw, so the next search of the same crawl needs fewer requests.
"""

import bisect
import contextlib
import json
import re
import zlib
from collections.abc import Iterator
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Any

import httpx

from lost_media_toolkit.client import http, state
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.services.url_keys import KeyRange

BASE = "https://data.commoncrawl.org/cc-index/collections/"
FOLDER = "commoncrawl"
WINDOW = 1 << 16
FIRST_STEP = 1 << 19
STEP_GROWTH = 4
TYPICAL_SIZE = 120_000_000
MAX_BLOCKS = 64
MAX_REQUEST = 8 << 20
MAX_KEPT = 50_000_000
GZIP = 31
MEGABYTE = 1_000_000
TIMESTAMP = re.compile(r"[0-9]{14}")
LINE = re.compile(r"([^\t]+)\t(cdx-[0-9]+\.gz)\t([0-9]+)\t([0-9]+)\t([0-9]+)")
CONTENT_RANGE = re.compile(r"bytes (?:([0-9]+)-[0-9]+|\*)/([0-9]+)")


@dataclass(frozen=True)
class Block:
    """One line of `cluster.idx`: the first key of a block, and its place.

    `at` and `end` are the place of the line itself.
    """

    key: str
    file: str
    offset: int
    length: int
    number: int
    at: int
    end: int


@dataclass(frozen=True)
class IndexLine:
    """One capture in a block, with the number of its line in the block."""

    block: Block
    number: int
    key: str
    timestamp: str
    fields: dict[str, object]


class TooLargeError(InvalidInputError):
    """A question that needs too many blocks of one crawl. It read no block."""

    def __init__(self, blocks: int, megabytes: float, key: str) -> None:
        """Keep the size, and a key in the range for an example of a narrower path."""
        super().__init__(
            f"the address needs {blocks} blocks of the index, about "
            f"{megabytes:.0f} MB, and the limit for one crawl is {MAX_BLOCKS} blocks.",
            not_done="the command read no block of this crawl.",
            next_step="give a narrower path.",
            code="too_large",
        )
        self.blocks = blocks
        self.megabytes = round(megabytes, 1)
        self.key = key


class _ReplacedError(Exception):
    """The file has a new version, so the kept keys are of no use."""


def bad_file(name: str, detail: str) -> ServiceFailedError:
    """Give the error for an index file that the command cannot read."""
    return ServiceFailedError(
        f"the index file {name} is damaged: {detail}.",
        not_done="the command did not read the rest of this crawl.",
        next_step="try again later, or read another crawl.",
        code="bad_answer",
    )


def _part(client: http.Client, url: str, first: int, last: int) -> httpx.Response:
    response = client.get_part(url, first, last)
    if response.status_code == httpx.codes.NOT_FOUND:
        message = f"the file {url} does not exist."
        raise ServiceFailedError(
            message,
            not_done="the command did not read this crawl.",
            next_step="read another crawl.",
            code="crawl_file_missing",
        )
    return response


@dataclass
class _Kept:
    """The version and the size of `cluster.idx`, and the keys by their offsets."""

    etag: str = ""
    size: int = 0
    keys: dict[int, str] = field(default_factory=dict)


def _parsed_kept(data: dict[str, Any]) -> _Kept:
    """Read a kept file. A missing or damaged one is the same as no kept key."""
    try:
        keys = {int(at): str(key) for at, key in data["keys"].items()}
        return _Kept(str(data["etag"]), int(data["size"]), keys)
    except (AttributeError, KeyError, TypeError, ValueError):
        return _Kept()


@dataclass
class CrawlIndex:
    """The index of one crawl. `guess` is the relative place where a search starts.

    `window` is the size of one read of `cluster.idx`.
    """

    client: http.Client
    crawl: str
    guess: float = 0.5
    window: int = WINDOW
    _kept: _Kept = field(default_factory=_Kept)
    _lines: dict[int, Block] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Read the keys that an earlier search kept."""
        data = state.read_json(state.state_dir() / FOLDER / f"{self.crawl}.json")
        self._kept = _parsed_kept(data if isinstance(data, dict) else {})

    def blocks(self, keys: KeyRange) -> list[Block]:
        """Give the blocks that can hold a key of the range, in their order.

        Raise `TooLargeError` when there are too many.
        """
        try:
            return self._blocks(keys)
        except _ReplacedError:
            self._lines = {}
        try:
            return self._blocks(keys)
        except _ReplacedError as error:
            detail = "it changed two times during the search"
            raise bad_file(self._url("cluster.idx"), detail) from error

    def check(self) -> None:
        """Read the first part of `cluster.idx`, or stop when there is no answer.

        A new version of the file is also an answer.
        """
        with contextlib.suppress(_ReplacedError):
            self._read(0)

    def _url(self, name: str) -> str:
        return f"{BASE}{self.crawl}/indexes/{name}"

    def _blocks(self, keys: KeyRange) -> list[Block]:
        try:
            # The captures of a key can start in the block before, so the read
            # starts with the last block whose key is smaller.
            first = self._last_before(keys.start)
            found = [first] if first.key < keys.end else []
            following = self._next(first)
            while following is not None and following.key < keys.end:
                found.append(following)
                if len(found) > MAX_BLOCKS:
                    raise self._too_large(found, self._last_before(keys.end))
                following = self._next(following)
        finally:
            self._keep()
        self.guess = first.at / self._kept.size
        return found

    @staticmethod
    def _too_large(found: list[Block], last: Block) -> TooLargeError:
        first = found[0]
        blocks = last.number - first.number + 1
        size = (
            last.offset + last.length - first.offset
            if last.file == first.file
            else blocks * sum(block.length for block in found) / len(found)
        )
        return TooLargeError(blocks, size / MEGABYTE, found[len(found) // 2].key)

    def _last_before(self, target: str) -> Block:
        """Give the last block whose key is smaller, or else the first block."""
        block = self._line(self._search(target))
        while (following := self._next(block)) and following.key < target:
            block = following
        return block

    def _search(self, target: str) -> int:
        """Give the offset of a line that is at most one read before the target."""
        if not self._kept.size:
            self._read(int(self.guess * TYPICAL_SIZE))
        low, high = self._bounds(target)
        aim = int(self.guess * self._kept.size)
        step = FIRST_STEP
        went_up = went_down = False
        while high - low > self.window:
            if not low < aim <= high - self.window or (went_up and went_down):
                aim = max(low + 1, (low + high - self.window) // 2)
            lines = self._read(aim)
            below = [line for line in lines if line.key < target]
            if below:
                low, went_up = below[-1].at, True
                if len(below) < len(lines):
                    break
                aim = low + step
            else:
                high, went_down = aim, True
                aim = high - step
            step *= STEP_GROWTH
        return low

    def _bounds(self, target: str) -> tuple[int, int]:
        offsets = sorted(self._kept.keys)
        place = bisect.bisect_left(offsets, target, key=self._kept.keys.__getitem__)
        return (
            offsets[place - 1] if place else 0,
            offsets[place] if place < len(offsets) else self._kept.size,
        )

    def _next(self, block: Block) -> Block | None:
        return None if block.end >= self._kept.size else self._line(block.end)

    def _line(self, at: int) -> Block:
        if at not in self._lines:
            self._read(at, at_line=True)
        if at not in self._lines:
            detail = "it has no line at a place where a line starts"
            raise bad_file(self._url("cluster.idx"), detail)
        return self._lines[at]

    def _read(self, at: int, *, at_line: bool = False) -> list[Block]:
        """Read one part of the file, and give the full lines that start in it."""
        size = self.window
        while True:
            data = self._bytes(at, size)
            start = 0 if at_line or at == 0 else data.find(b"\n") + 1
            is_end = at + len(data) >= self._kept.size
            text = data[start:] if start or at_line or at == 0 else b""
            full = text if is_end else text[: text.rfind(b"\n") + 1]
            if full or is_end:
                break
            size *= 2
        lines = []
        place = at + start
        for raw in full.splitlines(keepends=True):
            lines.append(self._parsed(raw.decode("latin-1"), place))
            place += len(raw)
        self._lines.update((line.at, line) for line in lines)
        ends = (*lines[:1], *lines[-1:])
        self._kept.keys.update((line.at, line.key) for line in ends)
        return lines

    def _parsed(self, text: str, at: int) -> Block:
        match = LINE.fullmatch(text.rstrip("\n"))
        if match is None:
            detail = "a line has another form"
            raise bad_file(self._url("cluster.idx"), detail)
        key, file, *numbers = match.groups()
        return Block(key, file, *map(int, numbers), at=at, end=at + len(text))

    def _bytes(self, at: int, size: int) -> bytes:
        response = _part(self.client, self._url("cluster.idx"), at, at + size - 1)
        past_end = response.status_code == httpx.codes.REQUESTED_RANGE_NOT_SATISFIABLE
        if not past_end:
            http.check_ok(response)
        found = CONTENT_RANGE.fullmatch(response.headers.get("Content-Range", ""))
        if found is None or (not past_end and found[1] != str(at)):
            detail = "the answer does not name its range"
            raise bad_file(self._url("cluster.idx"), detail)
        etag = self._kept.etag if past_end else response.headers.get("ETag", "")
        if (etag, int(found[2])) != (self._kept.etag, self._kept.size):
            replaced = len(self._kept.keys) > 0
            self._kept = _Kept(etag, int(found[2]))
            if replaced:
                raise _ReplacedError
        return b"" if past_end else response.content

    def _keep(self) -> None:
        if not self._kept.keys:
            return
        folder = state.ensure(FOLDER)
        keys = {str(at): key for at, key in sorted(self._kept.keys.items())}
        data = {"etag": self._kept.etag, "size": self._kept.size, "keys": keys}
        state.write_json(folder / f"{self.crawl}.json", data)
        state.drop_oldest(folder, MAX_KEPT)

    def lines(self, blocks: list[Block], keys: KeyRange) -> Iterator[IndexLine]:
        """Give each capture of the range, from the blocks that `blocks` gave."""
        for group in _groups(blocks):
            first, last = group[0], group[-1]
            url = self._url(first.file)
            end = last.offset + last.length
            response = _part(self.client, url, first.offset, end - 1)
            data = http.check_ok(response).content
            if len(data) != end - first.offset:
                detail = "a part of a block is missing"
                raise bad_file(url, detail)
            for block in group:
                start = block.offset - first.offset
                yield from _captures(
                    block, data[start : start + block.length], keys, url
                )


def _groups(blocks: list[Block]) -> Iterator[list[Block]]:
    """Join the blocks that are together in one file, up to the size of a request."""
    group: list[Block] = blocks[:1]
    for before, block in pairwise(blocks):
        together = (
            block.file == before.file and block.offset == before.offset + before.length
        )
        if together and block.offset + block.length - group[0].offset <= MAX_REQUEST:
            group.append(block)
        else:
            yield group
            group = [block]
    if group:
        yield group


def _captures(
    block: Block, member: bytes, keys: KeyRange, url: str
) -> Iterator[IndexLine]:
    try:
        text = zlib.decompress(member, wbits=GZIP).decode("latin-1")
    except zlib.error as error:
        raise bad_file(url, str(error)) from error
    for number, line in enumerate(text.split("\n")):
        if line < keys.start:
            continue
        if line >= keys.end:
            return
        key, _, rest = line.partition(" ")
        timestamp, _, data = rest.partition(" ")
        try:
            fields = json.loads(data.encode("latin-1"))
        except ValueError as error:
            detail = "a line is not JSON"
            raise bad_file(url, detail) from error
        if not isinstance(fields, dict) or not TIMESTAMP.fullmatch(timestamp):
            detail = "a line is not a capture"
            raise bad_file(url, detail)
        yield IndexLine(block, number, key, timestamp, fields)
