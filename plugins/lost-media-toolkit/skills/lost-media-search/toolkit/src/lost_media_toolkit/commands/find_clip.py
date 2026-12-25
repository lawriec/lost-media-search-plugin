"""The command `lmt find-clip`: the places of a short sound in long recordings."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack, override

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import clip_match

VERDICTS = {"match": "a match", "weak": "only a weak match", "none": "no match"}


class SpeedsType(click.ParamType[tuple[float, float]]):
    """The slowest and the fastest speed of the clip, such as 0.90-1.10."""

    name = "FROM-TO"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> tuple[float, float]:
        """Give the two speeds, or stop with a usage error."""
        try:
            first, last = (round(float(part), 2) for part in value.split("-"))
        except ValueError:
            first, last = 0.0, 0.0
        if not clip_match.SLOWEST <= first <= last <= clip_match.FASTEST:
            message = (
                f"'{value}' is not a range of speeds: use two numbers from "
                f"{clip_match.SLOWEST} to {clip_match.FASTEST}, such as 0.90-1.10."
            )
            self.fail(message, param, ctx)
        return first, last


class FindClipOptions(TypedDict):
    """The options of `lmt find-clip`."""

    clip: Path
    recordings: tuple[Path, ...]
    speeds: tuple[float, float]
    limit: int


def match_line(match: clip_match.Match) -> str:
    """Give one line for a place."""
    return (
        f"{match.verdict:<5}  score {match.score:.2f}  at {match.time} "
        f"({match.at:.1f} s)  speed {match.speed:.2f}  {match.recording}"
    )


@output.command("find-clip", short_help="Find a short sound in long recordings.")
@click.argument("clip", type=PATH)
@click.argument(
    "recordings",
    metavar="RECORDING...",
    nargs=-1,
    required=True,
    type=PATH,
)
@click.option(
    "--speeds",
    type=SpeedsType(),
    default="0.90-1.10",
    show_default=True,
    help="The speeds of the clip against the recording to try, in steps of 0.01.",
)
@click.option(
    "--limit",
    type=click.IntRange(min=1),
    default=3,
    show_default=True,
    metavar="N",
    help="The most places to give for each recording.",
)
def find_clip(**options: Unpack[FindClipOptions]) -> Result:
    """Find a short sound in one or more long recordings, with no model.

    CLIP and RECORDING are audio or video files. Give a clip of 10 to 30 seconds,
    and recordings that hold all of it.

    duration is the length of the clip in seconds.
    matches gives the recording, at (in seconds), time, score, speed and verdict of
    each place, with the highest score first. The verdict is match for a score of
    0.25 or more, weak from 0.12, and none below 0.12.
    A speed of 1.04 means that the clip plays 4% faster than the recording.

    skipped gives each recording that the command cannot use, with the reason. The
    command stops when it can use none of them.
    The code no_sound means that the clip or each recording has no sound. The code
    not_media means that ffmpeg cannot read such a file. The code invalid_input means
    another reason, such as a short clip, or more than one reason.
    """
    compared = clip_match.compare(
        options["clip"],
        options["recordings"],
        speeds=options["speeds"],
        limit=options["limit"],
    )
    best = compared.matches[0]
    searched = {match.recording for match in compared.matches}
    alike = {
        match.recording for match in compared.matches if match.verdict == best.verdict
    }
    count = count_text(len(searched), "recording")
    where = count if best.verdict == "none" else f"{len(alike)} of {count}"
    summary = (
        f"{options['clip'].name} ({compared.duration:.1f} s) has "
        f"{VERDICTS[best.verdict]} in {where}: "
        f"the best score is {best.score:.2f}, at {best.time} of {best.recording}"
    )
    skipped = [f"Skipped {each.recording}: {each.reason}" for each in compared.skipped]
    return Result(
        summary,
        text="\n".join([f"{summary}.", *skipped]),
        data=asdict(compared),
        items=[match_line(match) for match in compared.matches],
        items_field="matches",
        subject=options["clip"].name,
    )
