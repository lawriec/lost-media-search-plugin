"""The command `lmt compare`: the parts that recordings share."""

import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import files as result_files
from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import compare as service

SHOWN_TIMES = 5


class CompareOptions(TypedDict):
    """The options of `lmt compare`."""

    files: tuple[Path, ...]
    limit: int
    out: Path | None


def side_text(side: service.Side) -> str:
    """Give the start and the end of a part, and its file."""
    return f"{side.start['time']}-{side.end['time']} of {side.file}"


def part_line(part: service.SharedPart) -> str:
    """Give one line for a shared part."""
    return (
        f"{part.verdict:<5}  {side_text(part.a)} = {side_text(part.b)}  "
        f"({part.duration:.1f} s, {' and '.join(part.by)}, score {part.score:.2f}, "
        f"speed {part.speed:.3f})"
    )


def own_line(file: str, parts: list[service.OwnPart]) -> str:
    """Give one line for a file: the parts that no other file has."""
    times = [
        f"{part.start['time']}-{part.end['time']}"
        for part in parts
        if part.file == file
    ]
    shown = ", ".join(times[:SHOWN_TIMES]) or "nothing"
    more = len(times) - SHOWN_TIMES
    return f"Only in {file}: {shown}{f' and {more} more' if more > 0 else ''}"


def longest(
    parts: list[service.SharedPart], limit: int
) -> tuple[list[service.SharedPart], int]:
    """Give at most `limit` parts for each pair of files, and count the others."""
    counts: Counter[tuple[str, str]] = Counter()
    kept = []
    for part in parts:
        counts[part.a.file, part.b.file] += 1
        if counts[part.a.file, part.b.file] <= limit:
            kept.append(part)
    return kept, len(parts) - len(kept)


@output.command("compare", short_help="Find the parts that recordings share.")
@click.argument("files", metavar="FILE FILE...", nargs=-1, required=True, type=PATH)
@click.option(
    "--limit",
    type=click.IntRange(min=1),
    default=20,
    show_default=True,
    metavar="N",
    help="The most shared parts to give for each pair of files, longest first.",
)
@click.option(
    "--out",
    type=PATH,
    help="A new file for the full result as JSON, with each shared part.",
)
def compare(**options: Unpack[CompareOptions]) -> Result:
    """Find the parts that two or more recordings share, with no model.

    FILE is an audio or video file on this computer. The command compares each file
    with each other file, by the sound and by the picture. It finds a part of about
    10 seconds or more, also in a copy with another size or quality, in a recording
    of a TV screen with a camera, and at a speed from 10% slower to 10% faster.

    files gives the duration of each file, and if the command could read a sound and
    a picture in it.

    shared_parts gives each shared part, with the longest one first: a and b with
    the file, the start and the end, then the duration in a, and the speed. A speed
    of 1.04 means that b plays 4% faster than a. by tells what agrees: sound, picture
    or both. Only the picture agrees when a copy has another sound.

    score is 1 for equal recordings and near 0 for chance. The verdict is match when
    chance does not give the score for a part of this length, and weak when you must
    watch or listen to the two files. A match proves that the two files have this part
    from one recording. It does not prove which file is the older one or the better
    one, and two episodes of a show that share their opening are not the same episode.

    only_in gives the parts of 5 seconds or more of each file that are no match with
    another file. Such a part can be black or silent, or too short or too damaged for
    the comparison, so look at it before you say that no other copy has it.

    skipped gives each file that the command cannot use, with the reason. The code
    not_media means that fewer than two files are usable.
    """
    out = options["out"]
    if out is not None:
        result_files.check_out(out)
    found = service.compare(options["files"])
    data = asdict(found)
    written = []
    if out is not None:
        full = json.dumps(data, ensure_ascii=False, indent=2).encode()
        written = [
            result_files.write_result("compare", out.stem, "json", full, out=out)
        ]
    parts, left_out = longest(found.shared_parts, options["limit"])
    if left_out:
        terminal.warn(
            f"the result leaves out {output.count_text(left_out, 'shared part')}. "
            f"Give a number above {options['limit']} for --limit."
        )
    matches = sum(part.verdict == "match" for part in parts)
    summary = (
        f"{len(found.files)} files share {output.count_text(len(parts), 'part')}, "
        f"and {matches} of them {'is' if matches == 1 else 'are'} a match"
    )
    text = [f"{summary}."]
    text += [f"Skipped {each.file}: {each.reason}" for each in found.skipped]
    text += [own_line(each.file, found.only_in) for each in found.files]
    text += [f"The full result is in {path}" for path in written]
    return Result(
        summary,
        text="\n".join(text),
        data={**data, "shared_parts": [asdict(part) for part in parts]},
        files=written,
        items=[part_line(part) for part in parts],
        items_field="shared_parts",
        subject=options["files"][0].name,
    )
