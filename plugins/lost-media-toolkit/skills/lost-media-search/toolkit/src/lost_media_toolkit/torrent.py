"""The commands `lmt torrent info` and `lmt torrent get`.

They need the extra `torrent`.
"""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit import output
from lost_media_toolkit.errors import NotBuiltError
from lost_media_toolkit.params import INDEXES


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
def info(**_options: Unpack[InfoOptions]) -> output.Result:
    """Give the file list and the health of a torrent, with no download of content."""
    raise NotBuiltError(command="torrent info")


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
def get(**_options: Unpack[GetOptions]) -> output.Result:
    """Download the selected files of a torrent, and stop with no seeding."""
    raise NotBuiltError(command="torrent get")


group.add_command(info)
group.add_command(get)
