"""The command `lmt frame`: full-size frames from a video, with no model."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import TIME, TIMES
from lost_media_toolkit.models.errors import NotBuiltError
from lost_media_toolkit.models.results import Result


class FrameOptions(TypedDict):
    """The options of `lmt frame`."""

    source: str
    at: tuple[float, ...] | None
    every: float | None
    start: float | None
    end: float | None
    max: int
    image_format: str
    out: Path | None


@output.command("frame")
@click.argument("source")
@click.option("--at", type=TIMES, help="Write a frame at each of these times.")
@click.option(
    "--every",
    type=click.FloatRange(min=0, min_open=True),
    metavar="SECONDS",
    help="Write a frame at this interval.",
)
@click.option("--start", type=TIME, help="With --every, start at this time.")
@click.option("--end", type=TIME, help="With --every, stop at this time.")
@click.option(
    "--max",
    type=click.IntRange(min=1),
    default=200,
    show_default=True,
    metavar="N",
    help="The most frames to write.",
)
@click.option(
    "--format",
    "image_format",
    type=click.Choice(("png", "jpg")),
    default="png",
    show_default=True,
    help="The image format.",
)
@click.option(
    "--out",
    type=click.Path(file_okay=False, path_type=Path),
    metavar="DIR",
    help="Write the frames to this folder.",
)
def frame(**_options: Unpack[FrameOptions]) -> Result:
    """Write full-size frames from a video file or URL, with no model.

    Give --at or --every.
    """
    raise NotBuiltError(command="frame")
