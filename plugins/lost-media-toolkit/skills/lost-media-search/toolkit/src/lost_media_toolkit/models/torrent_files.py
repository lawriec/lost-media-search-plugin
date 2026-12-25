"""The file list of a torrent: the flags, the sizes and the HTTP URLs.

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
SIZE_UNITS = (("TB", 10**12), ("GB", 10**9), ("MB", 10**6), ("kB", 10**3))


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


def flag(path: str, *, pad: bool) -> str | None:
    """Give the mark of a file that needs care before a download, or None.

    A version number such as `Setup 1.2.exe` is not a double extension.
    """
    if pad:
        return "pad"
    pure = PurePath(path)
    if pure.anchor or ".." in pure.parts:
        return "unsafe path"
    suffixes = [suffix.lower() for suffix in pure.suffixes]
    last = suffixes[-1] if suffixes else ""
    if last in EXECUTABLE:
        before = suffixes[-2][1:] if len(suffixes) > 1 else ""
        return "double extension" if before and not before.isdigit() else "executable"
    return "archive" if last in ARCHIVES else None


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
