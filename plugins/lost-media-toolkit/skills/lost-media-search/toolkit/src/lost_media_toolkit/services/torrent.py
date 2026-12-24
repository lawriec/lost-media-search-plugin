"""The torrent jobs: the file list of a torrent, and a download with no seeding.

They need the extra `torrent`, which installs libtorrent.
The file list comes with no download of content.
A download gets the selected files, then leaves the swarm, so that it does not seed.
"""

from __future__ import annotations

import stat
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from filelock import Timeout

from lost_media_toolkit.client import bittorrent, files, process, state
from lost_media_toolkit.client.bittorrent import RESUME_FILE, Attempt
from lost_media_toolkit.models.errors import InvalidInputError, SetupMissingError
from lost_media_toolkit.models.results import Check, DoctorCheck, sentence
from lost_media_toolkit.models.timestamps import iso_time
from lost_media_toolkit.models.torrent_files import (
    Facts,
    FileRow,
    archive_url,
    size_text,
)

if TYPE_CHECKING:
    import libtorrent as lt

TORRENT_REMEDY = "Start `lmt torrent info` and `get` with toolkit[torrent]."
START_LINE = (
    'uvx --python 3.13 --from "<skill folder>/toolkit[torrent]" lmt torrent <info|get>'
)
STATE_FILE = ".lmt-torrent.json"
EXECUTE_BITS = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
REFUSED_FLAGS = frozenset({"pad", "unsafe path"})


@dataclass(frozen=True)
class Download:
    """The end of one attempt to download the selected files into `dest`."""

    dest: Path
    chosen: tuple[int, ...]
    attempt: Attempt
    attempts: list[str]


def _load_remedy() -> str:
    # The wheel for Windows does not hold MSVCP140.dll, and a new Windows does not
    # have it.
    if sys.platform == "win32":
        return (
            "install the Microsoft Visual C++ Redistributable from "
            "https://aka.ms/vc14/vc_redist.x64.exe, then run the command again. "
            "If the message stays, tell the maintainer the platform and this message."
        )
    return "tell the maintainer the platform and this message."


def require() -> None:
    """Stop with exit code 3 when libtorrent is not installed or does not load."""
    error = bittorrent.LOAD_ERROR
    if error is None:
        return
    if isinstance(error, ModuleNotFoundError):
        message = "the extra torrent is not installed: libtorrent is missing."
        next_step = f"start the command with the extra: {START_LINE}"
        code = "extra_missing"
    else:
        message = f"libtorrent does not load on this platform: {error}"
        next_step = _load_remedy()
        code = "libtorrent_not_loaded"
    raise SetupMissingError(
        message,
        not_done="nothing was read from the swarm.",
        next_step=next_step,
        code=code,
    )


def _check_source(source: str) -> None:
    """Stop when the source is a path with no file."""
    if "://" not in source and not source.startswith("magnet:"):
        files.require_file(
            Path(source),
            not_done="nothing was read from the swarm.",
            next_step="give the path of a .torrent file, or a magnet link.",
        )


def examine(source: str, timeout: float) -> Facts:
    """Give the file list and the health of a torrent, with no download of content."""
    require()
    _check_source(source)
    with process.temporary_folder() as scratch:
        return bittorrent.examine(source, Path(scratch), timeout)


def _not_writable(dest: Path, reason: str) -> InvalidInputError:
    return InvalidInputError(
        f"the folder {dest} cannot be written: {reason}.",
        not_done="nothing was downloaded.",
        next_step="give an --out that you can write.",
        code="not_writable",
    )


def earlier_attempts(dest: Path, infohash: str) -> list[str]:
    """Give the dates of the earlier attempts in `dest`.

    Stop when it holds other files, so that a download never mixes two torrents.
    """
    record = state.read_json(dest / STATE_FILE)
    if isinstance(record, dict) and record.get("infohash") == infohash:
        return [str(date) for date in record.get("attempts", [])]
    try:
        has_files = any(dest.iterdir())
    except FileNotFoundError:
        has_files = False
    except OSError as error:
        raise _not_writable(dest, str(error.strerror)) from error
    if has_files:
        message = f"the folder {dest} holds other files."
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="give a new folder, "
            "or the folder of an earlier attempt for this torrent.",
            code="folder_exists",
        )
    return []


def check_choice(
    files: list[FileRow],
    archive_item: str | None,
    chosen: tuple[int, ...],
    limit: int,
) -> None:
    """Stop before the download when the selection is not safe or not possible."""
    wrong = [
        index
        for index in chosen
        if index >= len(files) or files[index]["flag"] in REFUSED_FLAGS
    ]
    if wrong:
        numbers = ", ".join(str(index) for index in wrong)
        message = f"the torrent has no file for a download at the index {numbers}."
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="run 'lmt torrent info' and give the indexes of files "
            "that do not have the flag pad or unsafe path.",
            code="invalid_index",
        )
    if archive_item is not None:
        urls = " ".join(archive_url(files[index]) for index in chosen)
        message = (
            f"this torrent comes from the Internet Archive item {archive_item}, "
            "and its web seeds stop a download of selected files before the end."
        )
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step=f"download the files over HTTP: {urls}",
            code="use_http",
        )
    total = sum(files[index]["size"] for index in chosen)
    if total > limit:
        message = (
            f"the selected files have {size_text(total)}, "
            f"more than the limit of {size_text(limit)}."
        )
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="select fewer files, or give a larger --max-size "
            "after the user approves the size.",
            code="too_large",
        )


def finish(dest: Path, files: list[FileRow], chosen: tuple[int, ...]) -> None:
    """Leave each downloaded file as data, and remove what only a resume needs.

    A torrent can mark a file as executable, and libtorrent then sets the bit.
    Windows has no such bit, and Python there can refuse the long path of a file.
    """
    for index in () if sys.platform == "win32" else chosen:
        path = dest / files[index]["path"]
        path.chmod(path.stat().st_mode & ~EXECUTE_BITS)
    for part in dest.glob(".*.parts"):
        part.unlink()
    (dest / RESUME_FILE).unlink(missing_ok=True)


def record_attempt(
    dest: Path, infohash: str, chosen: tuple[int, ...], attempts: list[str]
) -> None:
    """Add the date of this attempt to the state file in `dest`.

    The agent calls a torrent dead only after attempts over 7 days.
    """
    attempts.append(iso_time(datetime.now(UTC)))
    record = {"infohash": infohash, "files": list(chosen), "attempts": attempts}
    try:
        state.write_json(dest / STATE_FILE, record)
    except OSError as error:
        raise _not_writable(dest, str(error.strerror)) from error


def _download(
    params: lt.add_torrent_params,
    infohash: str,
    dest: Path,
    chosen: tuple[int, ...],
    limits: tuple[float, int],
) -> Download:
    idle_timeout, max_size = limits
    attempts = earlier_attempts(dest, infohash)
    known = bittorrent.known_files(params)
    if known is not None:
        check_choice(*known, chosen, max_size)

    def ready(files: list[FileRow], item: str | None) -> None:
        check_choice(files, item, chosen, max_size)
        record_attempt(dest, infohash, chosen, attempts)

    attempt = bittorrent.download(params, dest, chosen, idle_timeout, ready)
    if attempt.reason == "no_metadata":
        record_attempt(dest, infohash, chosen, attempts)
    if attempt.reason == "complete":
        finish(dest, attempt.files, chosen)
    return Download(dest, chosen, attempt, attempts)


def download(
    source: str,
    dest: Path,
    selected: tuple[int, ...],
    *,
    idle_timeout: float,
    max_size: int,
) -> Download:
    """Download the selected files of a torrent into `dest`, and stop with no seeding.

    Only one process at a time downloads one torrent.
    """
    require()
    _check_source(source)
    params = bittorrent.load(source)
    infohash = bittorrent.infohash(params)
    chosen = tuple(dict.fromkeys(selected))
    lock = state.lock(f"torrent-{infohash}")
    try:
        lock.acquire(timeout=0)
    except Timeout as error:
        message = "another lmt process downloads this torrent now."
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="wait for the other process to stop, then run the command again.",
            code="torrent_busy",
        ) from error
    try:
        return _download(
            params, infohash, dest.resolve(), chosen, (idle_timeout, max_size)
        )
    finally:
        lock.release()


def check_torrent() -> Check:
    """Load libtorrent, which only the extra torrent installs."""
    error = bittorrent.LOAD_ERROR
    if isinstance(error, ModuleNotFoundError):
        detail = "the extra torrent is not installed: libtorrent is missing."
        return Check("torrent", "skip", detail, TORRENT_REMEDY)
    if error is not None:
        detail = f"libtorrent does not load: {error}"
        return Check("torrent", "fail", detail, sentence(_load_remedy()))
    return Check("torrent", "ok", f"libtorrent {bittorrent.version()}")


def doctor_checks() -> list[DoctorCheck]:
    """Give the checks of the torrent commands for `lmt doctor`."""
    return [DoctorCheck(("torrent",), check_torrent, local=True)]
