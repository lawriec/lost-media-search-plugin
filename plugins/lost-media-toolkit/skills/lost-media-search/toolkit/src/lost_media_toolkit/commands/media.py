"""The command `lmt frame`: full-size frames from a video, with no model."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import TIME, TIMES, TimeType, join, refuse
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import frames


class FrameOptions(TypedDict):
    """The options of `lmt frame`."""

    source: str
    at: tuple[float, ...]
    every: float | None
    start: float | None
    end: float | None
    limit: int
    image_format: str
    out: Path | None


@output.command("frame", short_help="Write full-size frames of a video as images.")
@click.argument("source")
@click.option(
    "--at",
    type=TIMES,
    multiple=True,
    callback=join,
    help="Write a frame at each of these times.",
)
@click.option(
    "--every",
    type=TimeType(least=0.001),
    help="Write a frame at this interval.",
)
@click.option("--start", type=TIME, help="With --every, start at this time.")
@click.option("--end", type=TIME, help="With --every, stop at this time.")
@click.option(
    "--limit",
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
def frame(**options: Unpack[FrameOptions]) -> Result:
    """Write full-size frames from a video file or URL, with no model.

    Give --at or --every. T is a time in seconds, MM:SS or HH:MM:SS.

    The command stops at --limit frames, and a warning gives the first time that
    is left out. With --every, continue from there with --start. With --at, give
    the times that are left.

    frames gives at (in seconds) and time of each frame, which are the time that you
    asked for, and picture has the at and the time of the picture that the video shows.

    Download the file first when you need more than 5 frames of a URL.
    """
    if bool(options["at"]) == (options["every"] is not None):
        message = "give --at or --every, and not the two of them."
        raise InvalidInputError(
            message,
            not_done="the command wrote no frame.",
            next_step="use --at for single times, or --every for an interval.",
            code="invalid_input",
        )
    if options["every"] is None:
        refuse(("start", "end"), "can only go with --every")
    job = frames.Job(
        source=options["source"],
        at=options["at"],
        every=options["every"],
        start=options["start"],
        end=options["end"],
        maximum=options["limit"],
        image_format=options["image_format"],
        folder=options["out"],
    )
    written = frames.write(job)
    return Result(
        written.heading(),
        text=f"{written.heading()}:",
        data=written.data(),
        files=written.paths(),
        items=written.lines(),
        items_field="frames",
        subject=frames.name_of(job.source),
    )
