"""A film whose grey level counts its frames, and the runs of `lmt frame` on it.

Each frame is one flat grey, and the next frame is 2 steps of luma brighter.
Thus a test can tell from a picture which frame of the film it is.
"""

import json
from pathlib import Path
from typing import Any

import av
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ToolkitError

from tests.toolkit.make_media import make

RATE = 25
STEP = 2
BLACK, LUMA_RANGE, FULL_RANGE = 16, 219, 255
GREY = f"geq=lum='{BLACK}+N*{STEP}':cb=128:cr=128,format=yuv420p"
COUNT = ("-f", "lavfi", "-i", f"color=black:size=64x48:rate={RATE},{GREY}")
# With a constant bit rate each frame has its own time in an MPEG-PS file.
CONSTANT = ("-b:v", "1M", "-minrate", "1M", "-maxrate", "1M", "-bufsize", "400k")
MPEG2 = ("-c:v", "mpeg2video", *CONSTANT, "-g", "15", "-bf", "2")
H264 = ("-c:v", "libx264", "-qp", "4", "-g", "15", "-bf", "2")


def count_film(path: Path, *codecs: str, seconds: float = 4) -> Path:
    """Write a count film with these codecs, or with H.264, and give its path."""
    return make(path, *COUNT, codecs=codecs or H264, seconds=seconds)


def picture(path: Path) -> av.VideoFrame:
    """Read an image file."""
    with av.open(str(path)) as image:
        return next(image.decode(video=0))


def grey_rows(path: Path) -> list[bytes]:
    """Give the grey levels of an image file, one item for each row."""
    frame = picture(path).reformat(format="gray")
    plane = frame.planes[0]
    data, step = bytes(plane), plane.line_size
    return [data[y * step : y * step + frame.width] for y in range(frame.height)]


def number(path: Path) -> int:
    """Tell which frame of the count film an image file shows."""
    rows = grey_rows(path)
    middle = rows[len(rows) // 2]
    grey = middle[len(middle) // 2]
    return round(grey * LUMA_RANGE / FULL_RANGE / STEP)


def run(source: Path | str, *args: str) -> Result:
    """Run `lmt frame` on a source with --json."""
    return CliRunner().invoke(main, ["frame", str(source), *args, "--json"])


def envelope_of(result: Result) -> dict[str, Any]:
    """Check that the command passed, and give its JSON envelope."""
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    return envelope


def error_of(result: Result, error: type[ToolkitError]) -> dict[str, Any]:
    """Check that the command stopped with the exit code of an error, and give it."""
    assert result.exit_code == error.exit_code, result.stdout
    return json.loads(result.stdout)["error"]


def frames_of(result: Result) -> list[dict[str, Any]]:
    """Check that the command passed, and give the frames of its result."""
    return envelope_of(result)["result"]["frames"]


def shown(result: Result) -> list[tuple[float, int]]:
    """Give the requested time and the number of the picture for each frame."""
    return [
        (frame["requested"], number(Path(frame["path"]))) for frame in frames_of(result)
    ]
