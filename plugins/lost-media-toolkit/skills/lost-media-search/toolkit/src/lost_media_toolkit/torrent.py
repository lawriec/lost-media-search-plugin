"""The commands `lmt torrent info` and `lmt torrent get`.

They need the extra `torrent`, which installs libtorrent.
`info` reads the file list with no download of content.
`get` downloads the selected files, then leaves the swarm, so that it does not seed.
"""

from __future__ import annotations

import stat
import tempfile
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, Unpack

import click
from filelock import Timeout

from lost_media_toolkit import bittorrent, output, state
from lost_media_toolkit.bittorrent import RESUME_FILE, Attempt
from lost_media_toolkit.errors import (
    InvalidInputError,
    Partial,
    ServiceFailedError,
    SetupMissingError,
)
from lost_media_toolkit.output import Check
from lost_media_toolkit.params import INDEXES
from lost_media_toolkit.torrent_files import (
    FileRow,
    archive_url,
    count_text,
    file_line,
    info_text,
    size_text,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    import libtorrent as lt

TORRENT_REMEDY = "Start the torrent commands with toolkit[torrent]."
START_LINE = (
    'uvx --python 3.13 --from "<skill folder>/toolkit[torrent]" lmt torrent <info|get>'
)
BYTES_IN_A_GB = 10**9
STATE_FILE = ".lmt-torrent.json"
EXECUTE_BITS = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
REFUSED_FLAGS = frozenset({"pad", "unsafe path"})
STOP_MESSAGES = {
    "no metadata": "no metadata arrived in {limit} s.",
    "no peers": "no data arrived in {limit} s.",
}


class InfoOptions(TypedDict):
    """The options of `lmt torrent info`."""

    source: str
    timeout: int


class GetOptions(TypedDict):
    """The options of `lmt torrent get`."""

    source: str
    files: tuple[int, ...]
    dest: Path
    idle_timeout: int
    max_size: float


@click.group("torrent")
def group() -> None:
    """Examine a torrent, or download selected files with no seeding.

    These commands need the extra torrent.
    """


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
        next_step = "tell the maintainer the platform and this message."
        code = "libtorrent_not_loaded"
    raise SetupMissingError(
        message,
        not_done="nothing was read from the swarm.",
        next_step=next_step,
        code=code,
    )


@output.command("torrent info")
@click.argument("source", metavar="FILE.torrent|MAGNET")
@click.option(
    "--timeout",
    type=click.IntRange(min=1),
    default=90,
    show_default=True,
    metavar="SECONDS",
    help="Stop when the metadata does not arrive in this time.",
)
def info(**options: Unpack[InfoOptions]) -> output.Result:
    """Give the file list and the health of a torrent, with no download of content."""
    require()
    with tempfile.TemporaryDirectory() as scratch:
        facts = bittorrent.examine(options["source"], Path(scratch), options["timeout"])
    return output.Result(
        summary=f"{facts.name}: {count_text(len(facts.files), 'file')}, "
        f"{size_text(facts.total_size or 0)}",
        text=info_text(facts),
        data=asdict(facts),
        items=[file_line(row) for row in facts.files],
        items_field="files",
        subject=facts.name,
    )


def earlier_attempts(dest: Path, infohash: str) -> list[str]:
    """Give the dates of the earlier attempts in DEST.

    Stop when DEST holds other files, so that a download never mixes two torrents.
    """
    record = state.read_json(dest / STATE_FILE)
    if isinstance(record, dict) and record.get("infohash") == infohash:
        return [str(date) for date in record.get("attempts", [])]
    if dest.is_dir() and any(dest.iterdir()):
        message = f"the folder {dest} holds other files."
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="give a new folder, "
            "or the folder of an earlier attempt for this torrent.",
            code="dest_in_use",
        )
    return []


def check_choice(
    files: list[FileRow],
    archive_item: str | None,
    chosen: tuple[int, ...],
    limit: float,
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
            "that are not pad files.",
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
    if total > limit * BYTES_IN_A_GB:
        message = (
            f"the selected files have {size_text(total)}, "
            f"more than the limit of {limit:g} GB."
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
    """
    for index in chosen:
        path = dest / files[index]["path"]
        path.chmod(path.stat().st_mode & ~EXECUTE_BITS)
    for part in dest.glob(".*.parts"):
        part.unlink()
    (dest / RESUME_FILE).unlink(missing_ok=True)


def get_data(
    dest: Path, chosen: tuple[int, ...], attempt: Attempt, attempts: list[str]
) -> dict[str, object]:
    """Give the result of `lmt torrent get`."""
    rows = [
        {
            "index": index,
            "path": attempt.files[index]["path"],
            "size": attempt.files[index]["size"],
            "done": attempt.progress[index],
        }
        for index in chosen
        if attempt.files
    ]
    wanted = sum(attempt.files[index]["size"] for index in chosen if attempt.files)
    done = sum(attempt.progress[index] for index in chosen if attempt.files)
    return {
        "dest": str(dest),
        "files": rows,
        "progress": done / wanted if wanted else float(attempt.reason == "complete"),
        "complete": attempt.reason == "complete",
        "attempts": attempts,
        "stopped_reason": attempt.reason,
    }


def get_text(attempt: Attempt, chosen: tuple[int, ...], data: dict[str, object]) -> str:
    """Give one line for each selected file, and the folder."""
    lines = [
        f"{'done' if attempt.progress[index] == row['size'] else 'part'}  "
        f"{row['path']} ({size_text(attempt.progress[index])} "
        f"of {size_text(row['size'])})"
        for index in chosen
        if attempt.files
        for row in (attempt.files[index],)
    ]
    lines.append(f"Folder: {data['dest']}. Attempts: {data['attempts']}.")
    return "\n".join(lines)


def record_attempt(
    dest: Path, infohash: str, chosen: tuple[int, ...], attempts: list[str]
) -> None:
    """Add the date of this attempt to the state file in DEST.

    The agent calls a torrent dead only after attempts over 7 days.
    """
    attempts.append(datetime.now(UTC).isoformat(timespec="seconds"))
    record = {"infohash": infohash, "files": list(chosen), "attempts": attempts}
    try:
        state.write_json(dest / STATE_FILE, record)
    except OSError as error:
        message = f"the folder {dest} cannot be written: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="nothing was downloaded.",
            next_step="give a --dest that you can write.",
            code="dest_not_writable",
        ) from error


def _download(
    options: GetOptions,
    params: lt.add_torrent_params,
    infohash: str,
    chosen: tuple[int, ...],
) -> output.Result:
    dest = options["dest"].resolve()
    limit = options["max_size"]
    attempts = earlier_attempts(dest, infohash)
    known = bittorrent.known_files(params)
    if known is not None:
        check_choice(*known, chosen, limit)

    def ready(files: list[FileRow], item: str | None) -> None:
        check_choice(files, item, chosen, limit)
        record_attempt(dest, infohash, chosen, attempts)

    attempt = bittorrent.download(params, dest, chosen, options["idle_timeout"], ready)
    if attempt.reason == "no metadata":
        record_attempt(dest, infohash, chosen, attempts)
    data = get_data(dest, chosen, attempt, attempts)
    text = get_text(attempt, chosen, data)
    if attempt.reason != "complete":
        raise ServiceFailedError(
            STOP_MESSAGES[attempt.reason].format(limit=options["idle_timeout"]),
            not_done=f"the download is not complete: {data['progress']:.0%}. "
            f"The folder {dest} keeps what arrived.",
            next_step="no peers now, try again later with the same --dest. "
            "Call the torrent dead only after attempts over 7 days.",
            code=attempt.reason.replace(" ", "_"),
            partial=Partial(result=data, text=text),
        )
    finish(dest, attempt.files, chosen)
    return output.Result(
        summary=f"{count_text(len(chosen), 'file')} complete in {dest}",
        text=text,
        data=data,
        files=[dest / attempt.files[index]["path"] for index in chosen],
    )


@output.command("torrent get")
@click.argument("source", metavar="FILE.torrent|MAGNET")
@click.option(
    "--files", type=INDEXES, required=True, help="The indexes of the files to get."
)
@click.option(
    "--dest",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    metavar="DIR",
    help="A new folder, or the folder of an earlier attempt.",
)
@click.option(
    "--idle-timeout",
    type=click.IntRange(min=1),
    default=600,
    show_default=True,
    metavar="SECONDS",
    help="Stop when no data arrives in this time.",
)
@click.option(
    "--max-size",
    type=click.FloatRange(min=0, min_open=True),
    default=10,
    show_default=True,
    metavar="GB",
    help="Stop before the download when the files are larger.",
)
def get(**options: Unpack[GetOptions]) -> output.Result:
    """Download the selected files of a torrent, and stop with no seeding."""
    require()
    params = bittorrent.load(options["source"])
    infohash = bittorrent.infohash(params)
    chosen = tuple(dict.fromkeys(options["files"]))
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
        return _download(options, params, infohash, chosen)
    finally:
        lock.release()


group.add_command(info)
group.add_command(get)


def check_torrent() -> Check:
    """Load libtorrent, which only the extra torrent installs."""
    error = bittorrent.LOAD_ERROR
    if isinstance(error, ModuleNotFoundError):
        detail = "the extra torrent is not installed: libtorrent is missing."
        return Check("torrent", "skip", detail, TORRENT_REMEDY)
    if error is not None:
        remedy = "Tell the maintainer the platform and this message."
        return Check("torrent", "fail", f"libtorrent does not load: {error}", remedy)
    return Check("torrent", "ok", f"libtorrent {bittorrent.version()}")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the torrent commands for `lmt doctor`."""
    return [check_torrent]
