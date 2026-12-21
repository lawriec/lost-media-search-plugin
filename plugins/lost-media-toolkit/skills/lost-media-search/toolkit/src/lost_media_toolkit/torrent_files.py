"""The file list of a torrent: the flags, the sizes, the text lines and the HTTP URLs.

This module does not need libtorrent.
"""

from dataclasses import dataclass, field
from pathlib import PurePath
from typing import TypedDict
from urllib.parse import quote, urlsplit

EXECUTABLE = frozenset(
    {".exe", ".scr", ".bat", ".lnk", ".js", ".cmd", ".com", ".msi", ".ps1", ".vbs"}
)
ARCHIVES = frozenset(
    {".zip", ".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".zst", ".cab"}
)
ARCHIVE_ORG = "archive.org"
SIZE_UNITS = (("GB", 10**9), ("MB", 10**6), ("kB", 10**3))


class FileRow(TypedDict):
    """One file of a torrent. The index starts at 0, as in libtorrent."""

    index: int
    path: str
    size: int
    flag: str | None


@dataclass
class Facts:
    """The file list and the health of a torrent, for `lmt torrent info`."""

    name: str
    infohash: str
    metadata: bool = False
    private: bool | None = None
    total_size: int | None = None
    files: list[FileRow] = field(default_factory=list)
    trackers: list[str] = field(default_factory=list)
    web_seeds: list[str] = field(default_factory=list)
    scrape: list[dict[str, object]] = field(default_factory=list)
    archive_item: str | None = None
    downloaded: int = 0


def size_text(count: int) -> str:
    """Give a size in bytes as text with a decimal unit, for example 1.5 MB."""
    for unit, scale in SIZE_UNITS:
        if count >= scale:
            return f"{count / scale:.1f} {unit}"
    return f"{count} B"


def count_text(count: int, noun: str) -> str:
    """Give a count with its noun, for example "1 file" or "3 files"."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def flag(path: str, *, pad: bool) -> str | None:
    """Give the mark of a file that needs care before a download, or None.

    A version number such as `Setup 1.2.exe` is not a double extension.
    """
    if pad:
        return "pad"
    pure = PurePath(path)
    if pure.is_absolute() or ".." in pure.parts:
        return "unsafe path"
    suffixes = [suffix.lower() for suffix in pure.suffixes]
    last = suffixes[-1] if suffixes else ""
    if last in EXECUTABLE:
        before = suffixes[-2][1:] if len(suffixes) > 1 else ""
        return "double extension" if before and not before.isdigit() else "executable"
    return "archive" if last in ARCHIVES else None


def file_line(row: FileRow) -> str:
    """Give one line of the file list: the index, the size, the path and the flag."""
    line = f"{row['index']:>5}  {size_text(row['size']):>9}  {row['path']}"
    return f"{line}  [{row['flag']}]" if row["flag"] else line


def scrape_line(answer: dict[str, object]) -> str:
    """Give one line for the scrape answer of one tracker."""
    if "error" in answer:
        return f"Scrape of {answer['tracker']}: {answer['error']}."
    return (
        f"Scrape of {answer['tracker']}: {answer['seeds']} seeds, "
        f"{answer['leechers']} leechers."
    )


def archive_item(name: str, urls: list[str]) -> str | None:
    """Give the Internet Archive item when a tracker or a web seed is there."""
    for url in urls:
        host = urlsplit(url).hostname or ""
        if host == ARCHIVE_ORG or host.endswith(f".{ARCHIVE_ORG}"):
            return f"https://archive.org/details/{quote(name)}"
    return None


def archive_url(row: FileRow) -> str:
    """Give the HTTP URL of one file of an Internet Archive item."""
    return f"https://archive.org/download/{quote(PurePath(row['path']).as_posix())}"


def info_text(facts: Facts) -> str:
    """Give the plain text above the file list."""
    lines = [
        (
            f"{facts.name}: {count_text(len(facts.files), 'file')}, "
            f"{size_text(facts.total_size or 0)}, infohash {facts.infohash}."
        ),
        (
            f"Private: {'yes' if facts.private else 'no'}. "
            f"Content downloaded: {size_text(facts.downloaded)}."
        ),
        *(f"Tracker: {url}" for url in facts.trackers),
        *(f"Web seed: {url}" for url in facts.web_seeds),
        *(scrape_line(answer) for answer in facts.scrape),
    ]
    if facts.scrape:
        lines.append(
            "A scrape is advice only: only metadata proves that a torrent lives."
        )
    if facts.archive_item:
        lines.append(
            f"This torrent comes from the Internet Archive item {facts.archive_item}. "
            "A scrape of such a torrent says that it is dead, and its direct web "
            "seeds are stale: get the files over HTTP."
        )
    lines.append("index       size  path  [flag]")
    return "\n".join(lines)
