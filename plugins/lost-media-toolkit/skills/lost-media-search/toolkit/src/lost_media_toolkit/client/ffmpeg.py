"""Each call of ffmpeg: the facts of a file, its sound, and one part of it.

The program comes with the package `imageio-ffmpeg`, which has no ffprobe, so
`probe` reads the text that ffmpeg shows for its input.
"""

import re
from pathlib import Path

import imageio_ffmpeg

from lost_media_toolkit.client import process
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.media import Media

PROBE_WAIT = 60.0
# With no output file, ffmpeg always ends with an error, and the code depends on it.
# A code on Windows has 32 bits.
EACH_CODE = range(1, 2**32)
WORK_WAIT = 3600.0
# The model service hears one channel with 16,000 samples a second.
ONE_CHANNEL = ("-ac", "1", "-ar", "16000")
DURATION = re.compile(r"^  Duration: (\d+):(\d+):([\d.]+)", re.MULTILINE)
STREAM = re.compile(r"^\s+Stream #\S+.*?: (Video|Audio): (.*)$", re.MULTILINE)
# A sound that starts later than this is late, and not only an effect of its frames.
LEAST_SILENCE = 0.1
COVER = "(attached pic)"
FIRST_SOUND = re.compile(r"pts_time:(-?[\d.]+)")


def program() -> str:
    """Give the path of ffmpeg, or stop when there is none for this computer."""
    try:
        return imageio_ffmpeg.get_ffmpeg_exe()
    except RuntimeError as error:
        message = f"ffmpeg does not run: {error}"
        raise SetupMissingError(
            message,
            not_done="the media file was not read.",
            next_step="run 'lmt doctor', which gives the remedy for ffmpeg.",
            code="no_ffmpeg",
        ) from error


def probe(path: Path) -> Media:
    """Give the length of a media file, and tell if it has a picture and a sound."""
    done = process.run(
        [program(), "-hide_banner", *_input(path)],
        timeout=PROBE_WAIT,
        allow=EACH_CODE,
    )
    streams = STREAM.findall(done.stderr)
    if not streams:
        message = f"{path.name} is not an audio or video file that ffmpeg can read."
        raise InvalidInputError(
            message,
            not_done="the command did not use the file.",
            next_step="check that the download is complete and that it is not a page.",
            code="not_media",
        )
    length = DURATION.search(done.stderr)
    return Media(
        duration=_seconds(*length.groups()) if length else None,
        has_video=any(kind == "Video" and COVER not in text for kind, text in streams),
        has_audio=any(kind == "Audio" for kind, _ in streams),
    )


def _input(path: Path) -> tuple[str, str]:
    """Give the option of an input file.

    ffmpeg reads the start of a name such as `concat:a.mp4` as a protocol, and a full
    path has no such start.
    """
    return "-i", str(path.absolute())


def _seconds(hours: str, minutes: str, seconds: str) -> float:
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def extract_audio(source: Path, target: Path) -> None:
    """Write the first sound of a file as one channel, with no loss.

    The sound of a film can start after its picture. It then starts with silence, so
    each time in the sound is a time in the film.
    """
    _write(target, *_input(source), "-map", "0:a:0", "-vn", *ONE_CHANNEL)
    late = sound_start(source) if probe(source).has_video else 0
    if late >= LEAST_SILENCE:
        # The filter starts again when the channels change, so it needs a second run.
        silence = f"adelay={round(late * 1000)}:all=1"
        alone = target.replace(target.with_name(f"alone-{target.name}"))
        try:
            _write(target, *_input(alone), "-af", silence)
        finally:
            alone.unlink()


def extract_samples(source: Path, target: Path, *, rate: int) -> None:
    """Write the first sound of a file as raw samples of 16 bits, in one channel."""
    form = ("-ac", "1", "-ar", str(rate), "-f", "s16le")
    _write(target, *_input(source), "-map", "0:a:0", *form)


def extract_for_comparison(
    source: Path, media: Media, folder: Path, *, rate: int, small: tuple[int, int]
) -> tuple[Path, Path]:
    """Write the first sound as raw samples, and small grey pictures as raw bytes.

    `small` is the number of pictures for each second, and the pixels of a side. One run
    gives the two files, because the decode is most of the work. The pictures start at
    the start of the media, and the sound starts at `sound_start`.
    """
    samples, pictures = folder / "samples", folder / "pictures"
    outputs: list[str] = []
    if media.has_audio:
        # ffmpeg makes the filter again when the channels change, so the filter must not
        # put the silence before a late sound: it does this again at each change.
        gaps = ("-af", "aresample=async=1")
        form = ("-ac", "1", "-ar", str(rate), "-f", "s16le")
        outputs += ["-map", "0:a:0", *gaps, *form, str(samples)]
    if media.has_video:
        each_second, side = small
        shrink = (
            f"fps={each_second}:start_time=0,scale={side}:{side}:flags=area,format=gray"
        )
        outputs += ["-map", "0:V:0", "-vf", shrink, "-f", "rawvideo", str(pictures)]
    process.run(
        [program(), "-v", "error", "-y", *_input(source), *outputs],
        timeout=WORK_WAIT,
    )
    return samples, pictures


def sound_start(source: Path) -> float:
    """Give the seconds from the start of a video to the start of its first sound."""
    # ffmpeg counts the time from the first stream that it reads, so it needs the two.
    picture = ("-map", "0:V:0", "-c:v", "copy", "-frames:v", "1", "-f", "null", "-")
    sound = ("-map", "0:a:0", "-frames:a", "1", "-af", "ashowinfo", "-f", "null", "-")
    done = process.run(
        [program(), "-hide_banner", *_input(source), *picture, *sound],
        timeout=PROBE_WAIT,
        allow=EACH_CODE,
    )
    found = FIRST_SOUND.search(done.stderr)
    return max(0.0, float(found[1])) if found else 0.0


def cut(source: Path, target: Path, *, start: float, end: float | None) -> None:
    """Copy one part of a file, or the rest of it, with no new encoding.

    A copy starts at a key picture, so the part can start some seconds early.
    """
    length = () if end is None else ("-t", str(end - start))
    _write(target, "-ss", str(start), *_input(source), *length, "-c", "copy")


def _write(target: Path, *args: str) -> None:
    try:
        process.run(
            [program(), "-v", "error", "-y", *args, str(target)], timeout=WORK_WAIT
        )
    except ToolkitError:
        target.unlink(missing_ok=True)
        raise
