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
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result, count_text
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
    """Give one line for a file: the parts with no match in another file."""
    times = [
        f"{part.start['time']}-{part.end['time']} ({' and '.join(part.by)})"
        for part in parts
        if part.file == file
    ]
    shown = ", ".join(times[:SHOWN_TIMES]) or "nothing"
    more = len(times) - SHOWN_TIMES
    rest = f" and {more} more, which --json gives in only_in" if more > 0 else ""
    return f"Only in {file}: {shown}{rest}"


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


def check_no_input(out: Path, files: tuple[Path, ...]) -> None:
    """Stop when the result has the place of a recording, which it would replace."""
    for file in files:
        is_same = out.exists() and file.exists() and out.samefile(file)
        if is_same or out.resolve() == file.resolve():
            message = f"--out is the recording {file.name}."
            raise InvalidInputError(
                message,
                not_done="the command compared no recordings and wrote no file.",
                next_step="give another path for --out.",
                code="invalid_input",
            )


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
    help="Write the full result to this file as JSON, with each shared part.",
)
def compare(**options: Unpack[CompareOptions]) -> Result:
    """Find the parts that two or more recordings share, with no model.

    FILE is an audio or video file on this computer, of 10 seconds or more. The
    command compares each file with each other file, by the sound and by the picture.

    It finds a part of about 10 seconds or more. The copy can have another size or
    quality. It can also be a recording with a camera in front of a television, but
    only simulated ones were in the tests. Its speed can be from 10% slower to 10%
    faster.

    files gives the duration of each file. sound and picture tell what the command
    could read in it.

    shared_parts gives each shared part, with the longest one first. a and b have the
    file, the start and the end. duration is the length in a. A speed of 1.04 means
    that b plays 4% faster than a. by tells what agrees: sound, picture or both. The
    two are one row when they agree for almost the same times.

    score is 1 for equal recordings and near 0 for chance. The verdict match means
    that chance does not give this score for a part of this length. For weak, watch or
    listen to the two files.

    A match is strong evidence that the two files have this part from one recording.
    A part that also agrees at other times, such as a beep or a loop, is weak, unless
    its score is 0.90 or more. A match
    does not prove which file is the older one. It also does not prove that the full
    files are the same: two episodes of a show can share their opening or their music.

    only_in gives the parts of 5 seconds or more of each file that have no match in
    another file. by tells what has no match: a new sound or a changed scene has
    only one of the two. A part has shorter rows when by changes in it. A weak part
    is also there. Look at such a part before you say that no other copy has it,
    because it can be black, silent or damaged.

    The picture does not find a copy that is mirrored or turned, or a picture that is
    still. The sound can find such a copy.

    skipped gives each file that the command cannot use, with the reason. The command
    stops when fewer than two files are usable. The code is
    not_media when ffmpeg cannot read a file, no_sound when the others have no sound
    and no moving picture, and invalid_input for another reason or for more than one.
    """
    out = options["out"]
    if out is not None:
        check_no_input(out, options["files"])
        result_files.check_out(out)
    found = service.compare(options["files"])
    data = asdict(found)
    written = []
    if out is not None:
        full = file_text(json.dumps(data, ensure_ascii=False, indent=2))
        written = [
            result_files.write_result("compare", out.stem, "json", full, out=out)
        ]
    parts, left_out = longest(found.shared_parts, options["limit"])
    if left_out:
        terminal.warn(
            f"the result leaves out {count_text(left_out, 'shared part')}. "
            f"Give a number above {options['limit']} for --limit."
        )
    matches = sum(part.verdict == "match" for part in found.shared_parts)
    summary = (
        f"{len(found.files)} files share "
        f"{count_text(len(found.shared_parts), 'part')}, "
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
