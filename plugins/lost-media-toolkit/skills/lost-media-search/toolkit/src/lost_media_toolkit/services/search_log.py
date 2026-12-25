"""The search log of an investigation: one line for each search and each page.

`commands/output.py` adds the line of a command of the toolkit, and `lmt log add` adds
the line of a step that the toolkit does not see.
"""

import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from lost_media_toolkit.client import files, state
from lost_media_toolkit.models.clean_text import clean
from lost_media_toolkit.models.config import redact
from lost_media_toolkit.models.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.models.results import count_text
from lost_media_toolkit.models.timestamps import iso_time

FILE = "search-log.jsonl"
TOOLKIT, AGENT = "lmt", "agent"
# A command has its result at this time, so it does not wait long for the lock.
LOCK_SECONDS = 10


@dataclass(frozen=True)
class Entry:
    """One line of the log.

    `results` is None when the command has no number of results. With `results` and
    `error`, one service answered and another one failed. `files` holds paths
    from the investigation folder. `note` is the result that the agent wrote.
    """

    time: str
    command: str
    input: str
    results: int | None = None
    error: str | None = None
    files: tuple[str, ...] = ()
    note: str | None = None
    by: str = TOOLKIT

    @property
    def is_empty(self) -> bool:
        """Tell if the command worked and found nothing."""
        return self.results == 0 and self.error is None

    @property
    def moment(self) -> datetime:
        """Give the time of the entry."""
        return datetime.fromisoformat(self.time)

    def text(self) -> str:
        """Give the entry as one line of a Markdown list."""
        parts = (
            self.time,
            self.command,
            self.input,
            self._result(),
            ", ".join(self.files) or "no file",
        )
        return f"- {' | '.join(' '.join(part.split()) for part in parts)}"

    def _result(self) -> str:
        if self.error is not None:
            count = "" if self.results is None else f"{_count(self.results)}, "
            return f"{count}error: {self.error}"
        if self.note is not None:
            return self.note
        if self.results is None:
            return "done"
        return _count(self.results)


def _count(results: int) -> str:
    return count_text(results, "result") if results else "no results"


@dataclass(frozen=True)
class Log:
    """The entries in the order of their time, and what the reader could not read.

    `damaged` holds the numbers of the damaged lines. `problem` tells why the system
    does not give the file.
    """

    entries: list[Entry] = field(default_factory=list)
    damaged: list[int] = field(default_factory=list)
    problem: str | None = None

    def problems(self) -> list[str]:
        """Give one sentence for each part of the log that nobody could read."""
        found = [] if self.problem is None else [self.problem]
        if self.damaged:
            numbers = ", ".join(map(str, self.damaged))
            found.append(f"These lines of {FILE} are damaged: {numbers}.")
        return found


def add(folder: Path, entry: Entry) -> None:
    """Add one line to the log of the investigation in `folder`.

    No text of the line holds a key, or the user name and the password of an address.
    """
    path = folder / FILE
    line = {
        **asdict(entry),
        "command": clean(entry.command),
        "input": clean(entry.input),
        "files": [redact(name) for name in entry.files],
        "note": None if entry.note is None else clean(entry.note),
    }
    # An argument can have a byte that is not UTF-8, which Python keeps as a character
    # that UTF-8 cannot write. Its escape sequence is also correct in JSON.
    data = json.dumps(line, ensure_ascii=False).encode(errors="backslashreplace")
    try:
        with state.held(files.lock_name("search-log", path), timeout=LOCK_SECONDS):
            _append(path, data)
    except ToolkitError as error:
        error.not_done = "the search log did not get this line."
        raise


def _append(path: Path, data: bytes) -> None:
    try:
        files.append_line(path, data)
    except OSError as error:
        message = f"the search log {path} cannot be written: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="the line is not saved.",
            next_step="make this file a file that you can read and write.",
            code="not_writable",
        ) from error


def now() -> str:
    """Give the present time in the form of the log."""
    return iso_time(datetime.now(UTC))


def paths_from(folder: Path, paths: Iterable[Path]) -> tuple[str, ...]:
    """Give each path one time, from the investigation folder when that is possible."""
    return tuple(dict.fromkeys(_path_from(folder, path.resolve()) for path in paths))


def _path_from(folder: Path, path: Path) -> str:
    try:
        return path.relative_to(folder, walk_up=True).as_posix()
    except ValueError:
        # On Windows, no relative path goes to another drive.
        return str(path)


def read(folder: Path) -> Log:
    """Read the log of an investigation. A log that does not exist has no entries."""
    try:
        data = (folder / FILE).read_bytes()
    except FileNotFoundError:
        return Log()
    except OSError as error:
        return Log(problem=f"{FILE} cannot be read: {error.strerror}.")
    entries, damaged = [], []
    for number, line in enumerate(data.split(b"\n"), 1):
        if not line.strip():
            continue
        entry = _parsed(line)
        if entry is None:
            damaged.append(number)
        else:
            entries.append(entry)
    return Log(sorted(entries, key=lambda entry: entry.moment), damaged)


def _parsed(line: bytes) -> Entry | None:
    """Give the entry of a line, or None for a damaged line."""
    try:
        row = json.loads(line)
        entry = Entry(
            row["time"],
            row["command"],
            row["input"],
            results=row["results"],
            error=row["error"],
            files=tuple(row["files"]),
            note=row["note"],
            by=row["by"],
        )
        is_read = entry.moment.tzinfo is not None
    except (ValueError, TypeError, KeyError, RecursionError):
        return None
    texts = (entry.command, entry.input, entry.by, *entry.files)
    options = (entry.error, entry.note)
    is_read = (
        is_read
        and isinstance(row["files"], list)
        and all(isinstance(text, str) for text in texts)
        and all(text is None or isinstance(text, str) for text in options)
        and (entry.results is None or type(entry.results) is int)
    )
    return entry if is_read else None
