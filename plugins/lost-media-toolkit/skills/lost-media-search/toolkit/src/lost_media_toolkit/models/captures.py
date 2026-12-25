"""A question to the web archives: its filters, its rows, its counts and its answer."""

import hashlib
import re
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field
from typing import Any, Literal
from urllib.parse import unquote

from lost_media_toolkit.models.errors import ToolkitError

WAYBACK = "wayback"
COMMON_CRAWL = "commoncrawl"
TITLES = {WAYBACK: "Wayback Machine", COMMON_CRAWL: "Common Crawl"}
BY_ADDRESS = "urlkey"
BEFORE_PATH = re.compile(r"^[a-z][a-z0-9+.-]*://[^/?]*|^[^/?]*", re.IGNORECASE)

COUNT_NAMES = ("path", "status", "mime", "year", "extension", "language")
EXTENSION = re.compile(r"\.([a-z0-9]{1,8})$")
NO_VALUE = "none"

type State = Literal["complete", "more", "stopped", "failed", "excluded", "not_asked"]


def host_and_path(key: str) -> tuple[str, str]:
    """Give the host name and the path of a URL key, with no query."""
    host, _, rest = key.partition(")")
    return ".".join(reversed(host.split(","))), rest.partition("?")[0] or "/"


@dataclass(frozen=True)
class Capture:
    """One capture of one archive. A field that the archive does not give is None.

    `key` is the URL key of the archive, which sorts the rows.
    """

    archive: str
    key: str
    timestamp: str
    url: str
    mime: str | None
    status: int | None
    digest: str | None
    record_size: int | None
    extra: dict[str, Any] = field(default_factory=dict)

    def as_data(self) -> dict[str, object]:
        """Give the shared fields, then the fields of the archive."""
        data = asdict(self)
        del data["key"]
        extra = data.pop("extra")
        return {**data, **extra}


@dataclass(frozen=True)
class Question:
    """What a command asks the archives: an address, a period and the filters.

    `crawls` and `language` are for Common Crawl only.
    """

    url: str
    match: str = "exact"
    since: str | None = None
    until: str | None = None
    extensions: tuple[str, ...] = ()
    word: str | None = None
    mime: str | None = None
    status: int | None = None
    collapse: str | None = None
    crawls: tuple[str, ...] = ()
    language: str | None = None

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> "Question":
        """Read a question that a file kept as JSON, which has no tuple."""
        lists = {name: tuple(data[name]) for name in ("extensions", "crawls")}
        fields: dict[str, Any] = {**data, **lists}
        return cls(**fields)

    def keeps(self, row: Capture) -> bool:
        """Tell if a row agrees with each filter, in the same way for each archive."""
        return (
            self._in_period(row.timestamp)
            and self._has_type(row)
            and self._has_address(row.url)
            and (
                self.language is None
                or self.language in (row.extra.get("languages") or [])
            )
        )

    def _in_period(self, timestamp: str) -> bool:
        since, until = self.since or "", self.until or ""
        return timestamp[: len(since)] >= since and timestamp[: len(until)] <= until

    def _has_type(self, row: Capture) -> bool:
        # Two crawls of 2015 have no status and no type, and their rows stay.
        if row.status is None and row.mime is None:
            return True
        types = {(row.mime or "").lower(), str(row.extra.get("mime_detected")).lower()}
        return (self.status is None or row.status == self.status) and (
            self.mime is None or self.mime.lower() in types
        )

    def _has_address(self, url: str) -> bool:
        address = url.lower()
        ends = tuple(f".{extension}" for extension in self.extensions)
        forms = (address, address.partition("?")[0])
        if ends and not any(form.endswith(ends) for form in forms):
            return False
        if self.word is None:
            return True
        rest = BEFORE_PATH.sub("", address, count=1)
        word = self.word.lower()
        return word in rest or word in unquote(rest).lower()


class Collector:
    """Takes the rows that agree with the question, until the limit is full.

    One archive has one collector, so `collapse` compares only the rows of that
    archive in one part.
    """

    def __init__(
        self, question: Question, take: Callable[[Capture], None], limit: int | None
    ) -> None:
        """Keep the filters, the function that gets each row, and the most rows."""
        self._question = question
        self._take = take
        self._limit = limit
        self._seen: set[tuple[str, str | None]] = set()
        self.count = 0

    @property
    def full(self) -> bool:
        """Tell if the limit is reached."""
        return self._limit is not None and self.count >= self._limit

    def offer(self, row: Capture) -> bool:
        """Take a row, or tell that a filter removed it."""
        if not self._question.keeps(row) or self._repeats(row):
            return False
        self.count += 1
        self._take(row)
        return True

    def _repeats(self, row: Capture) -> bool:
        collapse = self._question.collapse
        if collapse is None:
            return False
        by_address = collapse == BY_ADDRESS
        if not by_address and row.digest is None:
            return False
        mark = (row.key, None if by_address else row.digest)
        if mark in self._seen:
            return True
        self._seen.add(mark)
        return False


@dataclass
class Answer:
    """What one archive gave, and where the next part of the question starts.

    `place` is None when the archive has no more. `nothing` tells that the archive
    could not answer, so the result says nothing about the address.
    `crawls_read` and `crawls_not_read` are None for an archive with no crawls.
    """

    state: State = "complete"
    count: int = 0
    error: ToolkitError | None = None
    nothing: bool = False
    place: dict[str, Any] | None = None
    crawls_read: list[dict[str, Any]] | None = None
    crawls_not_read: list[dict[str, Any]] | None = None

    def as_data(self) -> dict[str, object]:
        """Give the fields for the result."""
        error = self.error
        data: dict[str, object] = {
            "state": self.state,
            "count": self.count,
            "error": None
            if error is None
            else {
                "code": error.code,
                "message": error.message,
                "next": error.next_step,
            },
        }
        if self.crawls_read is not None:
            data["crawls_read"] = self.crawls_read
            data["crawls_not_read"] = self.crawls_not_read
        return data


def problem_of(answers: Mapping[str, Answer]) -> str | None:
    """Give the code of the first archive that failed, or None."""
    errors = (answer.error for answer in answers.values())
    return next((error.code for error in errors if error is not None), None)


@dataclass
class Counts:
    """The counts of a summary for one archive, over each part of the question.

    A path is the first folder below `folder`, and with `hosts` its host is in
    front of it. `addresses` holds a short hash of each URL key, because a site can
    have hundreds of thousands of them.
    """

    folder: str
    hosts: bool
    captures: int = 0
    addresses: set[str] = field(default_factory=set)
    first: str | None = None
    last: str | None = None
    values: dict[str, Counter[str]] = field(
        default_factory=lambda: {name: Counter() for name in COUNT_NAMES}
    )

    @classmethod
    def of(cls, key: str, match: str) -> "Counts":
        """Start the counts for the URL key and the match type of a question."""
        path = "/" if match in {"host", "domain"} else host_and_path(key)[1]
        return cls(folder=path[: path.rindex("/") + 1], hosts=match == "domain")

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> "Counts":
        """Read the counts that a file kept as JSON."""
        values = {name: Counter(data["values"][name]) for name in COUNT_NAMES}
        fields: dict[str, Any] = {
            **data,
            "addresses": set(data["addresses"]),
            "values": values,
        }
        return cls(**fields)

    def kept(self) -> dict[str, Any]:
        """Give the counts for a file, so that the next part continues them."""
        return {**vars(self), "addresses": sorted(self.addresses)}

    def add(self, row: Capture) -> None:
        """Count one row."""
        self.captures += 1
        self.addresses.add(hashlib.blake2b(row.key.encode(), digest_size=8).hexdigest())
        self.first = min(self.first or row.timestamp, row.timestamp)
        self.last = max(self.last or row.timestamp, row.timestamp)
        host, path = host_and_path(row.key)
        extension = EXTENSION.search(path)
        counted = {
            "path": f"{host if self.hosts else ''}{self._folder_of(path)}",
            "status": NO_VALUE if row.status is None else str(row.status),
            "mime": row.mime or NO_VALUE,
            "year": row.timestamp[:4],
            "extension": extension[1] if extension else NO_VALUE,
        }
        for name, value in counted.items():
            self.values[name][value] += 1
        self.values["language"].update(row.extra.get("languages") or [])

    def _folder_of(self, path: str) -> str:
        below, slash, _ = path.removeprefix(self.folder).partition("/")
        return f"{self.folder}{below}/" if slash else self.folder

    def as_data(self, most: int | None = None) -> dict[str, object]:
        """Give the counts for the result, with the `most` largest values of each.

        The years are always complete, and they are in the order of time.
        """
        largest = {
            f"by_{name}": dict(counter.most_common(most))
            for name, counter in self.values.items()
        }
        return {
            "captures": self.captures,
            "addresses": len(self.addresses),
            "first": self.first,
            "last": self.last,
            **largest,
            "by_year": dict(sorted(self.values["year"].items())),
        }
