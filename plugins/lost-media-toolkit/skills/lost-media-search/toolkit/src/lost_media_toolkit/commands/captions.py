"""The command `lmt captions`: downloaded captions as clean text with times."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import captions as service


class CaptionsOptions(TypedDict):
    """The options of `lmt captions`."""

    file: Path
    out: Path | None


@output.command(
    "captions", short_help="Change a captions file to clean text with times."
)
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Write the text to this file.",
)
def captions(**options: Unpack[CaptionsOptions]) -> Result:
    """Change a captions file (json3, vtt or srt) to clean text with times.

    Each line of the text has the form "[HH:MM:SS] text".
    The text file is in files/.
    """
    source = options["file"]
    made = service.convert(source, out=options["out"])
    noun = "line" if len(made.lines) == 1 else "lines"
    summary = f"{len(made.lines)} {noun} of captions from {source.name}"
    return Result(
        f"{summary} are in {made.path}",
        text="\n".join([f"{summary} are in:", str(made.path)]),
        data={
            "source": str(source),
            "format": made.format,
            "lines": len(made.lines),
            "path": str(made.path),
        },
        files=[made.path],
    )
