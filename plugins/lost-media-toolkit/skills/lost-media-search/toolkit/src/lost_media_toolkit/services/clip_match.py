"""The search for a short sound in long recordings, with no model.

The score is the part of the marks of the sound that agrees: 1 for equal sound, and near
0 for chance.
"""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np

from lost_media_toolkit.client import ffmpeg, files, process, terminal
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    ToolkitError,
    no_usable_input,
)
from lost_media_toolkit.models.timestamps import clock
from lost_media_toolkit.services import sound_marks

RATE = 8000
SAMPLE_BYTES = 2
WINDOW = 2048
HOP = 256
BAND_EDGES = (np.geomspace(300, 3000, 34) * WINDOW / RATE).astype(int)
# A recording of some hours does not fit in the memory of each computer, so the search
# reads one hour at a time.
PART_ROWS = 3600 * RATE // HOP
# Two places are at least this number of rows apart, which is about 2 s.
APART = 60

SPEED_STEP = 0.01
SLOWEST, FASTEST = 0.5, 2.0
WIDER = 0.1

MATCH = 0.25
WEAK = 0.12
# The limits of the score are from tests with clips of this length.
SHORTEST, LONGEST = 10, 30
# A shorter clip gives too few marks at the slowest speed.
LEAST_SECONDS = 1
NOTHING_COMPARED = "the command compared no sound."
ALL_OF_IT = "give a recording that holds all of the clip."


@dataclass(frozen=True)
class Match:
    """One place in a recording, with the speed of the clip against the recording."""

    recording: str
    at: float
    time: str
    score: float
    speed: float
    verdict: str


@dataclass(frozen=True)
class Skipped:
    """A recording that the search did not use, and the reason."""

    recording: str
    reason: str


@dataclass
class Comparison:
    """The places in all recordings, with the highest score first."""

    clip: str
    duration: float
    matches: list[Match] = field(default_factory=list)
    skipped: list[Skipped] = field(default_factory=list)


def _marks(sound: np.ndarray) -> np.ndarray:
    """Give one row of marks for each step of time."""
    starts = np.arange(0, len(sound) - WINDOW + 1, HOP)
    return sound_marks.marks(sound, starts, window=WINDOW, edges=BAND_EDGES)


@dataclass
class Clip:
    """The sound of the clip, and its marks at each speed."""

    sound: np.ndarray
    speeds: tuple[float, float]

    @cached_property
    def forms(self) -> list[tuple[float, np.ndarray]]:
        """Give each speed of the range, with the marks of the clip at this speed."""
        first, last = self.speeds
        steps = np.arange(first, last + SPEED_STEP / 2, SPEED_STEP).round(2)
        places = np.arange(len(self.sound))
        return [
            (
                float(speed),
                _marks(
                    np.interp(
                        np.arange(0, len(self.sound), 1 / speed), places, self.sound
                    )
                ),
            )
            for speed in steps
        ]

    @cached_property
    def rows(self) -> int:
        """Give the number of rows of the longest form."""
        return max(len(marks) for _, marks in self.forms)


def _compare(rows: np.ndarray, clip: Clip) -> tuple[np.ndarray, np.ndarray]:
    """Give the best score at each row, and the speed that gave it."""
    score, speeds = np.zeros(len(rows)), np.ones(len(rows))
    # With this size, the end of the clip does not come back at the start of the rows.
    size = 2 ** (len(rows) + clip.rows).bit_length()
    spectrum = np.fft.rfft(rows, size, axis=0)
    for speed, marks in clip.forms:
        product = spectrum * np.fft.rfft(marks, size, axis=0).conj()
        found = np.fft.irfft(product.sum(axis=1))[: len(rows)] / marks.size
        better = found > score
        score[better], speeds[better] = found[better], speed
    return score, speeds


def _search(samples: Path, clip: Clip) -> tuple[np.ndarray, np.ndarray]:
    """Give the score and the speed at each row of a recording.

    Each part also has the sound of one more clip at its end, so a clip that goes over
    the edge of a part is complete in one of the two parts.
    """
    total = samples.stat().st_size // SAMPLE_BYTES
    step, more = PART_ROWS * HOP, clip.rows * HOP + WINDOW
    parts = []
    for start in range(0, max(total - more, 1), step):
        sound = np.fromfile(
            samples, "<i2", count=step + more, offset=start * SAMPLE_BYTES
        )
        score, speeds = _compare(_marks(sound.astype("f4")), clip)
        kept = len(score) if start + step + more >= total else PART_ROWS
        parts.append((score[:kept], speeds[:kept]))
    scores, best_speeds = zip(*parts, strict=True)
    return np.concatenate(scores), np.concatenate(best_speeds)


def _verdict(score: float) -> str:
    if score >= MATCH:
        return "match"
    return "weak" if score >= WEAK else "none"


def _places(
    recording: Path, score: np.ndarray, speeds: np.ndarray, count: int
) -> Iterator[Match]:
    """Give the best places. The first one is there also when nothing agrees.

    The sound of a film can start after its picture, and a time is one of the film.
    """
    late = ffmpeg.sound_start(recording) if ffmpeg.probe(recording).has_video else 0
    for number in range(count):
        best = int(score.argmax())
        if number and score[best] <= 0:
            return
        at = round(late + best * HOP / RATE, 1)
        shown = round(float(score[best]), 2)
        yield Match(
            recording=str(recording),
            at=at,
            time=clock(at),
            score=shown,
            speed=float(speeds[best]),
            verdict=_verdict(shown),
        )
        score[max(0, best - APART) : best + APART] = 0


def _warn_of_the_speed(best: Match, speeds: tuple[float, float]) -> None:
    first, last = speeds
    # When nothing agrees, the best speed is chance.
    if best.verdict == "none" or first == last or best.speed not in speeds:
        return
    slower = max(SLOWEST, first - WIDER) if best.speed == first else first
    faster = min(FASTEST, last + WIDER) if best.speed == last else last
    if (slower, faster) != speeds:
        terminal.warn(
            f"the best speed for {best.recording} is {best.speed:.2f}, at the end of "
            "the range, so the true speed can be outside it. "
            f"Run the command again with --speeds {slower:.2f}-{faster:.2f}."
        )


def _no_sound(message: str, next_step: str) -> InvalidInputError:
    return InvalidInputError(
        message,
        not_done=NOTHING_COMPARED,
        next_step=next_step,
        code="no_sound",
    )


def _write_samples(path: Path, samples: Path, what: str, next_step: str) -> None:
    """Write the sound of a file. A sound that ffmpeg cannot decode is no media."""
    try:
        ffmpeg.extract_samples(path, samples, rate=RATE)
    except ServiceFailedError as error:
        if error.code != "program_failed":
            raise
        message = f"{what} cannot be read: {error.message}"
        raise InvalidInputError(
            message, not_done=NOTHING_COMPARED, next_step=next_step, code="not_media"
        ) from error


def _read_clip(path: Path, folder: Path, speeds: tuple[float, float]) -> Clip:
    another = "give a clip in which you can hear the sound."
    if not ffmpeg.probe(path).has_audio:
        message = f"{path.name} has no sound."
        raise _no_sound(message, another)
    samples = folder / "clip"
    _write_samples(path, samples, f"the sound of {path.name}", another)
    sound = np.fromfile(samples, "<i2").astype("f4")
    if not sound.any():
        message = f"{path.name} holds only silence."
        raise _no_sound(message, another)
    seconds = len(sound) / RATE
    if seconds < LEAST_SECONDS:
        message = f"{path.name} is shorter than {LEAST_SECONDS} s."
        raise InvalidInputError(
            message,
            not_done=NOTHING_COMPARED,
            next_step=f"give a clip of {SHORTEST} to {LONGEST} s.",
            code="invalid_input",
        )
    if seconds < SHORTEST:
        terminal.warn(
            f"the clip has {seconds:.1f} s. A clip of less than {SHORTEST} s can give "
            "a score of 0.30 with no match, so listen to each place."
        )
    if seconds > LONGEST:
        terminal.warn(
            f"the clip has {seconds:.1f} s. A clip of more than {LONGEST} s can give "
            f"less than {WEAK} for a correct match, so cut {SHORTEST} to {LONGEST} s "
            "from it."
        )
    return Clip(sound, speeds)


def _use(recording: Path, clip: Clip, folder: Path, count: int) -> list[Match]:
    """Give the best places in a recording, or stop when it is not usable."""
    samples = folder / "recording"
    if not ffmpeg.probe(recording).has_audio:
        message = "it has no sound."
        raise _no_sound(message, ALL_OF_IT)
    _write_samples(recording, samples, "its sound", ALL_OF_IT)
    # A recording can be a slower or a faster copy of the clip alone.
    if samples.stat().st_size // SAMPLE_BYTES < len(clip.sound) * clip.speeds[0]:
        message = "it is shorter than the clip at each speed."
        raise InvalidInputError(
            message,
            not_done=NOTHING_COMPARED,
            next_step=ALL_OF_IT,
            code="invalid_input",
        )
    return list(_places(recording, *_search(samples, clip), count))


def compare(
    clip_path: Path,
    recordings: Sequence[Path],
    *,
    speeds: tuple[float, float],
    limit: int,
) -> Comparison:
    """Search each recording for the clip, and give at most `limit` places in each."""
    for path in (clip_path, *recordings):
        files.require_file(path, not_done=NOTHING_COMPARED)
    paths = list(dict.fromkeys(recordings))
    errors: list[ToolkitError] = []
    with process.temporary_folder() as name:
        folder = Path(name)
        clip = _read_clip(clip_path, folder, speeds)
        result = Comparison(str(clip_path), round(len(clip.sound) / RATE, 1))
        for number, path in enumerate(paths, start=1):
            terminal.progress(f"recording {number} of {len(paths)}: {path.name}")
            try:
                used = _use(path, clip, folder, limit)
            except (InvalidInputError, ServiceFailedError) as error:
                result.skipped.append(Skipped(str(path), error.message))
                errors.append(error)
                continue
            _warn_of_the_speed(used[0], speeds)
            result.matches += used
    if not result.matches:
        reasons = " ".join(
            f"{Path(each.recording).name}: {each.reason}" for each in result.skipped
        )
        message = f"no recording is usable. {reasons}"
        raise no_usable_input(message, errors, not_done=NOTHING_COMPARED)
    result.matches.sort(key=lambda match: match.score, reverse=True)
    return result
