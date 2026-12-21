"""The command `lmt captions`: downloaded captions as clean text with times."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.models.errors import NotBuiltError
from lost_media_toolkit.models.results import Result


class CaptionsOptions(TypedDict):
    """The options of `lmt captions`."""

    file: Path
    out: Path | None


@output.command("captions")
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Write the text to this file.",
)
def captions(**_options: Unpack[CaptionsOptions]) -> Result:
    """Change a captions file (json3, vtt or srt) to clean text with times."""
    raise NotBuiltError(command="captions")
