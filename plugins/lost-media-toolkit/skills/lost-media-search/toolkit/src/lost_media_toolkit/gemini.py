"""The commands `lmt ask` and `lmt transcribe`, which use the model service."""

from collections.abc import Callable
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit import output
from lost_media_toolkit.errors import NotBuiltError
from lost_media_toolkit.output import Check
from lost_media_toolkit.params import TIME


class AskOptions(TypedDict):
    """The options of `lmt ask`."""

    source: str
    question: str
    start: float | None
    end: float | None
    high_detail: bool
    model: str | None
    dry_run: bool


class TranscribeOptions(TypedDict):
    """The options of `lmt transcribe`."""

    source: str
    start: float | None
    end: float | None
    part_minutes: int
    model: str | None
    dry_run: bool
    out: Path | None


@output.command("ask")
@click.argument("source")
@click.argument("question")
@click.option("--start", type=TIME, help="Use the media from this time.")
@click.option("--end", type=TIME, help="Use the media to this time.")
@click.option("--high-detail", is_flag=True, help="Send video frames at high detail.")
@click.option("--model", metavar="M", help="The model to use, in place of the default.")
@click.option(
    "--dry-run", is_flag=True, help="Send nothing, and give the estimated input tokens."
)
def ask(**_options: Unpack[AskOptions]) -> output.Result:
    """Ask the model service a question about one audio or video file, or a YouTube URL.

    SOURCE is an audio or video file, or a YouTube URL.
    """
    raise NotBuiltError(command="ask")


@output.command("transcribe")
@click.argument("source")
@click.option("--start", type=TIME, help="Transcribe from this time.")
@click.option("--end", type=TIME, help="Transcribe to this time.")
@click.option(
    "--part-minutes",
    type=click.IntRange(min=1),
    default=10,
    show_default=True,
    metavar="N",
    help="The length of each part.",
)
@click.option("--model", metavar="M", help="The model to use, in place of the default.")
@click.option(
    "--dry-run", is_flag=True, help="Send nothing, and give the estimated input tokens."
)
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Write the transcript to this file.",
)
def transcribe(**_options: Unpack[TranscribeOptions]) -> output.Result:
    """Write a transcript with times from one audio or video file, in parts.

    SOURCE is an audio or video file, or a YouTube URL.
    """
    raise NotBuiltError(command="transcribe")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the model for `lmt doctor`."""
    return []
