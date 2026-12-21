"""The commands `lmt torrent info` and `lmt torrent get`."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import INDEXES
from lost_media_toolkit.models.errors import Partial, ServiceFailedError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.models.torrent_files import (
    count_text,
    file_line,
    info_text,
    size_text,
)
from lost_media_toolkit.services import torrent

if TYPE_CHECKING:
    from lost_media_toolkit.services.torrent import Download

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
def info(**options: Unpack[InfoOptions]) -> Result:
    """Give the file list and the health of a torrent, with no download of content."""
    facts = torrent.examine(options["source"], options["timeout"])
    return Result(
        summary=f"{facts.name}: {count_text(len(facts.files), 'file')}, "
        f"{size_text(facts.total_size or 0)}",
        text=info_text(facts),
        data=asdict(facts),
        items=[file_line(row) for row in facts.files],
        items_field="files",
        subject=facts.name,
    )


def get_data(done: Download) -> dict[str, object]:
    """Give the result of `lmt torrent get`."""
    attempt, chosen = done.attempt, done.chosen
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
    got = sum(attempt.progress[index] for index in chosen if attempt.files)
    return {
        "dest": str(done.dest),
        "files": rows,
        "progress": got / wanted if wanted else float(attempt.reason == "complete"),
        "complete": attempt.reason == "complete",
        "attempts": done.attempts,
        "stopped_reason": attempt.reason,
    }


def get_text(done: Download, data: dict[str, object]) -> str:
    """Give one line for each selected file, and the folder."""
    attempt = done.attempt
    lines = [
        f"{'done' if attempt.progress[index] == row['size'] else 'part'}  "
        f"{row['path']} ({size_text(attempt.progress[index])} "
        f"of {size_text(row['size'])})"
        for index in done.chosen
        if attempt.files
        for row in (attempt.files[index],)
    ]
    lines.append(f"Folder: {data['dest']}. Attempts: {data['attempts']}.")
    return "\n".join(lines)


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
def get(**options: Unpack[GetOptions]) -> Result:
    """Download the selected files of a torrent, and stop with no seeding."""
    done = torrent.download(
        options["source"],
        options["dest"],
        options["files"],
        idle_timeout=options["idle_timeout"],
        max_size=options["max_size"],
    )
    data = get_data(done)
    text = get_text(done, data)
    reason, dest = done.attempt.reason, done.dest
    if reason != "complete":
        raise ServiceFailedError(
            STOP_MESSAGES[reason].format(limit=options["idle_timeout"]),
            not_done=f"the download is not complete: {data['progress']:.0%}. "
            f"The folder {dest} keeps what arrived.",
            next_step="no peers now, try again later with the same --dest. "
            "Call the torrent dead only after attempts over 7 days.",
            code=reason.replace(" ", "_"),
            partial=Partial(result=data, text=text),
        )
    return Result(
        summary=f"{count_text(len(done.chosen), 'file')} complete in {dest}",
        text=text,
        data=data,
        files=[dest / done.attempt.files[index]["path"] for index in done.chosen],
    )


group.add_command(info)
group.add_command(get)
