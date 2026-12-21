"""Small media files that a test makes with the real ffmpeg of the toolkit."""

from pathlib import Path

import imageio_ffmpeg
from lost_media_toolkit.client import process

TONE = ("-f", "lavfi", "-i", "sine=frequency=440:sample_rate=16000")
PICTURE = ("-f", "lavfi", "-i", "testsrc=size=64x48:rate=10")


def make(
    path: Path, *inputs: str, seconds: float = 3, codecs: tuple[str, ...] = ()
) -> Path:
    """Write a file of `seconds` from the inputs, and give its path."""
    args = ["-v", "error", "-y", *inputs, *codecs, "-t", str(seconds), str(path)]
    process.run([imageio_ffmpeg.get_ffmpeg_exe(), *args], timeout=30)
    return path
