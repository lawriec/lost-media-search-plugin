"""The run of `lmt sheet` in the tests, with made frames, and a reader of a sheet."""

import io
import json
import zipfile
from collections.abc import Mapping
from fractions import Fraction
from typing import Any, cast

import av
import httpx
import numpy as np
from av.packet import Packet
from click.testing import CliRunner
from lost_media_toolkit.client import contact_sheet, video
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb, json_answer

ROW_OF_TEXT = contact_sheet.FONT_HEIGHT * contact_sheet.SCALE
LETTER = contact_sheet.FONT_WIDTH * contact_sheet.SCALE
CHARACTERS = "0123456789:#abcdefghijklmnopqrstuvwxyz-?"
RED, GREEN, BLUE = (200, 0, 0), (0, 200, 0), (0, 0, 200)
NEAR = 12

type Colour = tuple[int, int, int]


def jpeg(colour: Colour = RED, width: int = 160, height: int = 120) -> bytes:
    """Give a JPEG file with one colour."""
    pixels = np.full((height, width, 3), colour, np.uint8)
    image = av.VideoFrame.from_ndarray(pixels, format="rgb24")
    image.time_base = Fraction(1)
    return video.encoded(image.reformat(format="yuvj444p"), "jpg")


def zip_file(members: Mapping[str, bytes]) -> bytes:
    """Give a zip file with no compression, as the Internet Archive makes it."""
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    return data.getvalue()


def item(
    web: FakeWeb, name: str, frames: Mapping[str, bytes], data: bytes | None = None
) -> None:
    """Add an item whose frames are files such as `tape_000030.jpg`.

    The list of the files is made by hand, in the form of the recorded ones, so that a
    test selects the names, the times and the pictures. `data` is the zip file, or None
    for a correct one.
    """
    paths = {f"{name}.thumbs/{each}": data for each, data in frames.items()}
    rows = [
        {
            "name": path,
            "format": "Thumbnail",
            "original": path.partition("/")[2].rpartition("_")[0],
            "size": str(len(data)),
        }
        for path, data in paths.items()
    ]
    web.add(f"archive.org/metadata/{name}", json_answer({"files": rows}))
    zip_answer(web, name, zip_file(paths) if data is None else data)


def zip_answer(web: FakeWeb, name: str, data: bytes) -> None:
    """Add the answer with the zip file of the frames of an item."""
    answer = httpx.Response(200, content=data)
    web.add(f"archive.org/compress/{name}/formats=THUMBNAIL", answer)


def run(*args: str) -> tuple[int, dict[str, Any]]:
    """Run `lmt sheet`, and give its exit code and its envelope."""
    result = CliRunner().invoke(main, ["sheet", *args, "--json"])
    return result.exit_code, json.loads(result.stdout)


def pixels_of(path: str) -> np.ndarray:
    """Give the pixels of a sheet."""
    with av.open(path) as file:
        return next(file.decode(video=0)).to_ndarray(format="rgb24")


def sheet_of(*args: str) -> tuple[dict[str, Any], np.ndarray]:
    """Give the row and the pixels of the one sheet of a command that did its work."""
    code, envelope = run(*args)
    assert code == 0, envelope["error"]
    [row] = envelope["result"]["sheets"]
    return row, pixels_of(row["path"])


def _letter(char: str) -> bytes:
    """Give the marks of one character, from the decoder with its font."""
    decoder = cast("av.VideoCodecContext", av.CodecContext.create("ansi", "r"))
    decoder.width, decoder.height = LETTER, ROW_OF_TEXT
    [image] = [*decoder.decode(Packet(char.encode())), *decoder.decode(None)]
    marks = image.to_ndarray(format="gray") > 0
    return marks[: contact_sheet.FONT_HEIGHT, : contact_sheet.FONT_WIDTH].tobytes()


def text_at(pixels: np.ndarray, top: int, left: int, length: int) -> str:
    """Read the text at a place of a sheet, with a space for an empty letter."""
    step = contact_sheet.SCALE
    letters = {_letter(char): char for char in CHARACTERS}
    marks = pixels[top : top + ROW_OF_TEXT : step, :, 0][:, ::step] > 0
    wide = contact_sheet.FONT_WIDTH
    first = left // step
    places = range(first, first + length * wide, wide)
    return "".join(
        letters.get(marks[:, place : place + wide].tobytes(), " ") for place in places
    ).rstrip()


def is_colour(pixels: np.ndarray, top: int, left: int, colour: Colour) -> bool:
    """Tell if a point of a sheet has a colour, with the loss of a JPEG file."""
    return bool((abs(pixels[top, left].astype(int) - colour) < NEAR).all())
