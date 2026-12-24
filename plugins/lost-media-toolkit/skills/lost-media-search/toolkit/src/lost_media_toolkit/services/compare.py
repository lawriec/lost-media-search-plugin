"""The comparison of recordings: the parts that they share, with no model."""

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from itertools import combinations
from pathlib import Path

from lost_media_toolkit.client import ffmpeg, files, process, terminal
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.models.timestamps import media_time
from lost_media_toolkit.services import recording_rows
from lost_media_toolkit.services.shared_parts import (
    PICTURE,
    SOUND,
    WINDOW,
    Part,
    shared_parts,
    uncovered,
)

NOTHING_COMPARED = "the command compared no recordings."
LEAST_FILES = 2
SHORTEST_FILE = WINDOW / recording_rows.ROWS_A_SECOND
# The sound and the picture of one part are on one line when their times agree to this
# number of seconds, and when one holds most of the other.
SAME_LINE = 1.0
MOST = 0.8
# A shorter piece can come from the error of the ends of a part.
SHORTEST_PIECE = 5

type Time = dict[str, object]


@dataclass(frozen=True)
class Side:
    """The place of a shared part in one of its two files."""

    file: str
    start: Time
    end: Time


@dataclass(frozen=True)
class SharedPart:
    """A part that two files share. `by` tells what agrees: the sound or the picture."""

    a: Side
    b: Side
    duration: float
    speed: float
    score: float
    verdict: str
    by: list[str]


@dataclass(frozen=True)
class OwnPart:
    """A part of a file that no other file has."""

    file: str
    start: Time
    end: Time
    duration: float


@dataclass(frozen=True)
class Compared:
    """A file that the command compared, and what the command could read in it."""

    file: str
    duration: float
    sound: bool
    picture: bool


@dataclass(frozen=True)
class Skipped:
    """A file that the command did not use, and the reason."""

    file: str
    reason: str


@dataclass
class Comparison:
    """The result for all files. The longest shared part is the first one."""

    files: list[Compared] = field(default_factory=list)
    shared_parts: list[SharedPart] = field(default_factory=list)
    only_in: list[OwnPart] = field(default_factory=list)
    skipped: list[Skipped] = field(default_factory=list)


def _read(
    path: Path, folder: Path, *, is_first: bool
) -> recording_rows.Recording | str:
    """Read a file, or give the reason why it is not usable."""
    try:
        media = ffmpeg.probe(path)
        # The search changes only the speed of the second file of a pair.
        recording = recording_rows.read(
            path,
            media,
            folder,
            sound_speeds=(1.0,) if is_first else SOUND.speeds,
            picture_speeds=(1.0,) if is_first else PICTURE.speeds,
        )
    except (InvalidInputError, ServiceFailedError) as error:
        return error.message
    if not recording.sound and not recording.picture:
        return "it has no sound and no moving picture."
    if recording.seconds < SHORTEST_FILE:
        return (
            f"it is shorter than {SHORTEST_FILE:g} s. "
            "`lmt find-clip` finds a short sound in a long recording."
        )
    return recording


def _at(part: Part, time: float) -> float:
    """Give the time in the second file for a time in the first one."""
    return part.b[0] + (time - part.a[0]) / part.speed


def _overlap(one: Part, two: Part) -> float:
    """Give the seconds that two parts have together, or 0 on different lines."""
    start, end = max(one.a[0], two.a[0]), min(one.a[1], two.a[1])
    middle = (start + end) / 2
    if end <= start or abs(_at(one, middle) - _at(two, middle)) > SAME_LINE:
        return 0
    return end - start


def _join(sounds: list[Part], pictures: list[Part]) -> list[Part]:
    """Make one part of the sound and the picture that agree at the same place."""
    joined, alone = [], [*sounds, *pictures]
    for sound in sounds:
        for picture in pictures:
            longest = max(sound.seconds, picture.seconds)
            if _overlap(sound, picture) < MOST * longest:
                continue
            joined.append(
                replace(
                    sound,
                    a=(min(sound.a[0], picture.a[0]), max(sound.a[1], picture.a[1])),
                    b=(min(sound.b[0], picture.b[0]), max(sound.b[1], picture.b[1])),
                    score=max(sound.score, picture.score),
                    verdict="match"
                    if "match" in {sound.verdict, picture.verdict}
                    else "weak",
                    kinds=(*sound.kinds, *picture.kinds),
                )
            )
    left = [
        part
        for part in alone
        if not any(_overlap(part, each) >= MOST * part.seconds for each in joined)
    ]
    return [*joined, *left]


def _time(seconds: float) -> Time:
    return media_time(round(seconds, 1))


def _side(path: Path, part: tuple[float, float]) -> Side:
    start, end = part
    return Side(str(path), _time(start), _time(end))


def _shared(paths: tuple[Path, Path], part: Part) -> SharedPart:
    return SharedPart(
        a=_side(paths[0], part.a),
        b=_side(paths[1], part.b),
        duration=round(part.seconds, 1),
        speed=round(part.speed, 3),
        score=round(part.score, 2),
        verdict=part.verdict,
        by=list(part.kinds),
    )


def _pair(one: recording_rows.Recording, two: recording_rows.Recording) -> list[Part]:
    """Give the parts that two recordings share, by their sound and by their picture."""
    found = [
        shared_parts(first[1.0], second, kind)
        if first and second and len(first[1.0]) >= WINDOW
        else []
        for first, second, kind in (
            (one.sound, two.sound, SOUND),
            (one.picture, two.picture, PICTURE),
        )
    ]
    return _join(*found)


def compare(paths: Sequence[Path]) -> Comparison:
    """Compare each file with each other file."""
    paths = list(dict.fromkeys(paths))
    for path in paths:
        files.require_file(path, not_done=NOTHING_COMPARED)
    result = Comparison()
    recordings: dict[Path, recording_rows.Recording] = {}
    for number, path in enumerate(paths, start=1):
        terminal.progress(f"file {number} of {len(paths)}: {path.name}")
        with process.temporary_folder() as folder:
            used = _read(path, Path(folder), is_first=not recordings)
        if isinstance(used, str):
            result.skipped.append(Skipped(str(path), used))
            continue
        recordings[path] = used
        result.files.append(
            Compared(
                str(path),
                round(used.seconds, 1),
                sound=bool(used.sound),
                picture=bool(used.picture),
            )
        )
    if len(recordings) < LEAST_FILES:
        raise _too_few(result.skipped)
    matched: dict[Path, list[tuple[float, float]]] = {path: [] for path in recordings}
    for one, two in combinations(recordings, 2):
        terminal.progress(f"{one.name} and {two.name}")
        first, second = recordings[one], recordings[two]
        if not ((first.sound and second.sound) or (first.picture and second.picture)):
            terminal.warn(
                f"{one.name} and {two.name} were not compared, "
                "because one has only a sound and the other one only a picture."
            )
        for part in _pair(first, second):
            result.shared_parts.append(_shared((one, two), part))
            if part.verdict == "match":
                matched[one].append(part.a)
                matched[two].append(part.b)
    result.shared_parts.sort(key=lambda part: -part.duration)
    result.only_in = [
        OwnPart(str(path), _time(start), _time(end), round(end - start, 1))
        for path, recording in recordings.items()
        for start, end in uncovered((0, recording.seconds), matched[path])
        if end - start >= SHORTEST_PIECE
    ]
    return result


def _too_few(skipped: list[Skipped]) -> InvalidInputError:
    reasons = " ".join(f"{Path(each.file).name}: {each.reason}" for each in skipped)
    message = f"fewer than two files are usable. {reasons}"
    return InvalidInputError(
        message.strip(),
        not_done=NOTHING_COMPARED,
        next_step="give two different audio or video files or more.",
        code="not_media",
    )
