"""The frames of a video at exact times, as image files."""

import contextlib
import math
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from lost_media_toolkit.client import files, terminal, video
from lost_media_toolkit.models.clean_text import clean
from lost_media_toolkit.models.errors import InvalidInputError, Partial, ToolkitError
from lost_media_toolkit.models.results import count_text
from lost_media_toolkit.models.timestamps import clock, media_time

FEW = 5


@dataclass(frozen=True)
class Job:
    """The source, the times and the files that the user asked for.

    `at` holds single times. With `every`, there is a frame for each interval
    from `start` to `end`.
    """

    source: str
    at: tuple[float, ...]
    every: float | None
    start: float | None
    end: float | None
    maximum: int
    image_format: str
    folder: Path | None


@dataclass(frozen=True)
class Frame:
    """One frame in a file, with the time asked for and the time of its picture."""

    at: float
    picture_at: float
    path: Path
    width: int
    height: int


@dataclass(frozen=True)
class Written:
    """The length of a video in seconds, and the frames that are in files."""

    source: str
    duration: float
    frames: list[Frame]

    def heading(self) -> str:
        """Give the number of frames, the source and its length."""
        count = count_text(len(self.frames), "frame")
        return f"{count} of {self.source} ({self.duration} s long)"

    def lines(self) -> list[str]:
        """Give one line of plain text for each frame."""
        return [
            f"{frame.at} s (picture of {frame.picture_at} s, "
            f"{frame.width}x{frame.height}): {frame.path}"
            for frame in self.frames
        ]

    def text(self) -> str:
        """Give the plain text of all frames."""
        return "\n".join([f"{self.heading()}:", *self.lines()])

    def paths(self) -> list[Path]:
        """Give the image files."""
        return [frame.path for frame in self.frames]

    def data(self) -> dict[str, object]:
        """Give the fields of the JSON result."""
        rows = [
            {
                **media_time(frame.at),
                "picture": media_time(frame.picture_at),
                "path": str(frame.path),
                "width": frame.width,
                "height": frame.height,
            }
            for frame in self.frames
        ]
        return {"source": self.source, "duration": self.duration, "frames": rows}


def name_of(source: str) -> str:
    """Give the name of the file with no extension, also for a URL."""
    return Path(unquote(urlsplit(source).path) if video.is_url(source) else source).stem


def _after_end(time: float, duration: float) -> InvalidInputError:
    message = f"{time} s is after the end of the video at {duration} s."
    return InvalidInputError(
        message,
        not_done="the command wrote no frame.",
        next_step="give times that are not after the end.",
        code="bad_range",
    )


def _asked(job: Job, duration: float) -> tuple[int, list[float]]:
    """Give the number of times that the job asks for, and the first ones in order.

    The list has one more time than the job permits when there are more.
    An interval always has a last frame at its end.
    """
    start = round(job.start or 0.0, 3)
    end = duration if job.end is None else round(job.end, 3)
    single = sorted({round(time, 3) for time in job.at})
    for time in (*single, start, end):
        if time > duration:
            raise _after_end(time, duration)
    if job.every is None:
        return len(single), single[: job.maximum + 1]
    if start > end:
        message = f"the --start is after the --end: {start} s and {end} s."
        raise InvalidInputError(
            message,
            not_done="the command wrote no frame.",
            next_step="give a --start that is before the --end.",
            code="bad_range",
        )
    steps = math.ceil(round((end - start) / job.every, 6))
    shown = min(steps, job.maximum + 1)
    times = [round(start + step * job.every, 3) for step in range(shown)]
    return steps + 1, [*times, end][: job.maximum + 1]


def _permitted(job: Job, duration: float) -> list[float]:
    """Give the times that get a frame, and tell which ones do not."""
    count, times = _asked(job, duration)
    left = count - job.maximum
    if left > 0:
        frames = f"{count_text(left, 'frame')} {'is' if left == 1 else 'are'}"
        terminal.warn(
            f"{frames} left out, because --limit is {job.maximum}. "
            f"The first one is at {times[-1]} s."
        )
    return times[: job.maximum]


def _write_frame(job: Job, time: float, opened: video.Video) -> Frame:
    shot = opened.shot(time)
    image = video.image_file(shot, job.image_format)
    subject = f"{clock(time)}.{round(time * 1000) % 1000:03} {name_of(job.source)}"
    name = f"{files.slugify(clean(subject))}.{job.image_format}"
    out = None if job.folder is None else job.folder / name
    path = files.write_result("frame", subject, job.image_format, image.data, out=out)
    return Frame(time, shot.now.time, path, image.width, image.height)


def _tell_end(last: Frame, *, later: int) -> None:
    left = {0: "", 1: " 1 later time has no frame."}
    terminal.warn(
        f"the picture ends at {last.picture_at} s, before the end of the file: "
        f"the frame of {last.at} s shows this last picture."
        + left.get(later, f" {later} later times have no frame.")
    )


def write(job: Job) -> Written:
    """Write the picture of each time to a file.

    An error holds the frames that are complete.
    """
    if not video.is_url(job.source):
        files.require_file(
            Path(job.source),
            not_done="the command wrote no frame.",
            next_step="give the path of a video file, or an http or https URL.",
        )
    files.check_out(job.folder, folder=True)
    source = video.Video(job.source)
    with contextlib.closing(source) as opened:
        written = Written(job.source, opened.duration, [])
        times = _permitted(job, opened.duration)
        if video.is_url(job.source) and len(times) > FEW:
            terminal.warn(
                f"{len(times)} frames from a URL can take many minutes: download the "
                "file first, and run the command on the file."
            )
        try:
            for place, time in enumerate(times, start=1):
                written.frames.append(_write_frame(job, time, opened))
                if opened.ended(time):
                    _tell_end(written.frames[-1], later=len(times) - place)
                    break
        except ToolkitError as error:
            error.partial = Partial(written.data(), written.paths(), written.text())
            raise
    return written
