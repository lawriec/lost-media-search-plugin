"""The loop over the index of each crawl for one question to Common Crawl."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from itertools import dropwhile
from typing import Any

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import (
    COMMON_CRAWL,
    Answer,
    Capture,
    Collector,
    Question,
    State,
    host_and_path,
)
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.services.crawl_index import (
    WINDOW,
    Block,
    CrawlIndex,
    IndexLine,
    TooLargeError,
    bad_file,
)
from lost_media_toolkit.services.crawls import Crawl
from lost_media_toolkit.services.url_keys import (
    KeyRange,
    key_range,
    key_ranges,
    path_range,
    same_parameters,
)

BLOCKS_IN_A_CALL = 256
# After these errors, the next crawl can still answer.
DAMAGED = frozenset({"no_file", "bad_answer"})


def _capture(crawl: Crawl, line: IndexLine) -> Capture:
    fields = line.fields

    def text(name: str) -> str | None:
        value = fields.get(name)
        return value if isinstance(value, str) else None

    def number(name: str) -> int | None:
        value = text(name)
        return int(value) if value is not None and value.isdigit() else None

    url, offset, length, filename = (
        text("url"),
        number("offset"),
        number("length"),
        text("filename"),
    )
    if url is None or offset is None or length is None or filename is None:
        detail = "a capture has no address or no place"
        raise bad_file(line.block.file, detail)
    languages = text("languages")
    return Capture(
        archive=COMMON_CRAWL,
        key=line.key,
        timestamp=line.timestamp,
        url=url,
        mime=text("mime"),
        status=number("status"),
        digest=text("digest"),
        record_size=length,
        extra={
            "crawl": crawl.id,
            "filename": filename,
            "offset": offset,
            "mime_detected": text("mime-detected"),
            "languages": None if languages is None else languages.split(","),
            "charset": text("charset"),
            "redirect": text("redirect"),
            "truncated": text("truncated"),
            "record_id": text("recordid"),
        },
    )


@dataclass
class _Place:
    """The next line to read in a crawl, and the key of the last row that it gave.

    With `any_order`, the read is in the range of the path with each query.
    """

    file: str = ""
    offset: int = 0
    line: int = 0
    any_order: bool = False
    last_key: str = ""

    def after(self, line: IndexLine) -> None:
        self.file, self.offset = line.block.file, line.block.offset
        self.line = line.number + 1

    def rest_of(self, blocks: list[Block]) -> list[Block]:
        """Leave out the blocks before the place. A file that changed starts again."""
        rest = list(
            dropwhile(
                lambda block: (block.file, block.offset) != (self.file, self.offset),
                blocks,
            )
        )
        return rest or blocks

    def is_read(self, line: IndexLine) -> bool:
        """Tell if the part before gave this line."""
        same = (line.block.file, line.block.offset) == (self.file, self.offset)
        return same and line.number < self.line


class _FullCallError(Exception):
    """The next crawl needs more blocks than one call reads."""


@dataclass
class Reader:
    """Reads the crawls of one part of a question, one request at a time."""

    client: http.Client
    question: Question
    collector: Collector
    window: int = WINDOW
    read_crawls: list[dict[str, Any]] = field(default_factory=list)
    not_read: list[dict[str, Any]] = field(default_factory=list)
    error: ToolkitError | None = None
    _too_large: TooLargeError | None = None
    _place: _Place = field(default_factory=_Place)
    _blocks: int = 0
    _guess: float = 0.5
    _keys_warned: bool = False

    def read(
        self,
        crawls: list[Crawl],
        place: dict[str, Any] | None = None,
        *,
        stop: Callable[[], bool] = lambda: False,
    ) -> list[Crawl]:
        """Read the crawls in their order, and give the ones that are left.

        The first one starts at `place`. The read stops at a limit, after a refusal,
        and when `stop` tells so before a crawl.
        """
        for number, crawl in enumerate(crawls):
            self._place = _Place(**(place or {})) if number == 0 else _Place()
            if self.collector.full or stop():
                return crawls[number:]
            terminal.progress(f"crawl {number + 1} of {len(crawls)}: {crawl.id}")
            try:
                if not self._read_crawl(crawl):
                    return crawls[number:]
            except TooLargeError as error:
                self._leave_large(crawl, error)
            except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
                if error.code not in DAMAGED:
                    self.error = error
                    return crawls[number:]
                self.leave([crawl], "failed")
                terminal.warn(f"the crawl {crawl.id} failed: {error.message}")
        return []

    def leave(self, crawls: list[Crawl], reason: str, **facts: object) -> None:
        """Name crawls that this part did not read, or did not read to the end."""
        self.not_read += [
            {"id": crawl.id, "reason": reason, **facts} for crawl in crawls
        ]

    def _leave_large(self, crawl: Crawl, error: TooLargeError) -> None:
        size = {"blocks": error.blocks, "megabytes": error.megabytes}
        self.leave([crawl], "too_large", **size)
        error.next_step = _narrower(self.question, error.key)
        self._too_large = error
        terminal.warn(f"in the crawl {crawl.id}, {error.message} {error.next_step}")

    def _read_crawl(self, crawl: Crawl) -> bool:
        """Read one crawl, and tell if no limit stopped the read."""
        index = CrawlIndex(self.client, crawl.id, self._guess, self.window)
        facts: dict[str, Any] = {"id": crawl.id, "captures": 0, "addresses": 0}
        finished = False
        try:
            finished = self._offer(crawl, index, facts)
        finally:
            self._guess = index.guess
            if finished or facts["captures"]:
                self.read_crawls.append(facts)
        return finished

    def _offer(self, crawl: Crawl, index: CrawlIndex, facts: dict[str, Any]) -> bool:
        """Offer each line to the collector, and tell if the crawl is finished."""
        try:
            for line in self._lines(index):
                if self.collector.full:
                    return False
                row = _capture(crawl, line)
                self._place.after(line)
                if self.collector.offer(row):
                    facts["captures"] += 1
                    facts["addresses"] += row.key != self._place.last_key
                    self._place.last_key = row.key
        except _FullCallError:
            return False
        return True

    def _lines(self, index: CrawlIndex) -> Iterator[IndexLine]:
        url, place = self.question.url, self._place
        continues = place.any_order
        for keys in key_ranges(url, self.question.match):
            if not continues:
                for line in self._range(index, keys):
                    continues = True
                    yield line
        wide = path_range(url) if self.question.match == "exact" else None
        if wide is None or (continues and not place.any_order):
            return
        # The key of an address with a query can be wrong, and that looks like no
        # capture. So the read compares the parameters of each address of the path.
        place.any_order = True
        is_same = same_parameters(url)
        try:
            for line in self._range(index, wide):
                if is_same(str(line.fields.get("url"))):
                    yield line
        except TooLargeError as error:
            if not self._keys_warned:
                terminal.warn(
                    f"no line of Common Crawl has the exact form of {url}, and the "
                    f"path has too many other addresses to compare ({error.blocks} "
                    "blocks). So Common Crawl can have a capture with the parameters "
                    "in another form."
                )
            self._keys_warned = True

    def _range(self, index: CrawlIndex, keys: KeyRange) -> Iterator[IndexLine]:
        blocks = self._place.rest_of(index.blocks(keys))
        if self._blocks and self._blocks + len(blocks) > BLOCKS_IN_A_CALL:
            raise _FullCallError
        self._blocks += len(blocks)
        first = _Place(**vars(self._place))
        for line in index.lines(blocks, keys):
            if not first.is_read(line):
                yield line

    def conclude(
        self, left: list[Crawl], later: list[Crawl], *, continues: bool = False
    ) -> Answer:
        """Give the answer of the part, with the crawls that it did not read.

        A part with only large or damaged crawls is an error, but not when other
        crawls are left, or when it continues a part before.
        """
        self.leave(left, "refused" if self.error else "later")
        self.leave(later, "later")
        gave = bool(self.read_crawls)
        can_be_empty = gave or continues or bool(left or later)
        failed = any(crawl["reason"] == "failed" for crawl in self.not_read)
        is_more = left or later or failed or self._too_large
        state: State = "more" if is_more else "complete"
        if self.error is not None:
            state = "stopped" if gave else "failed"
        elif not can_be_empty and self._too_large is not None:
            self.error = self._too_large
        elif not can_be_empty and failed:
            state, self.error = "failed", _each_failed()
        rest = [crawl.id for crawl in (*left, *later)]
        at = self._place if left else _Place()
        return Answer(
            state=state,
            count=self.collector.count,
            error=self.error,
            nothing=self.error is not None and not gave,
            place={"crawls": rest, "at": vars(at)} if rest else None,
            crawls_read=self.read_crawls,
            crawls_not_read=self.not_read,
        )


def _each_failed() -> ServiceFailedError:
    return ServiceFailedError(
        "each crawl of Common Crawl has a missing or damaged index file.",
        not_done="the command got no captures from Common Crawl.",
        next_step="try again later, or read other crawls with --crawl or --from.",
        code="each_crawl_failed",
    )


def _narrower(question: Question, key: str) -> str:
    """Give the advice for a question with too many blocks, with an example."""
    if question.match == "exact":
        return "use --in wayback for this address."
    host, path = host_and_path(key.partition(" ")[0])
    base = "/"
    if question.match == "prefix":
        base = host_and_path(key_range(question.url, "prefix").start)[1]
    below = path.removeprefix(base).partition("/")[0]
    return f'give a narrower path, for example "{host}{base}{below}" --match prefix.'
