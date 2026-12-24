"""A sheet of small pictures with text, made with the decoders and encoders of PyAV.

The decoder `ansi` of ffmpeg draws the text. It has a font of its own, so the text is
the same on each system, and no font of the system is necessary.
"""

import math
import unicodedata
from dataclasses import dataclass
from fractions import Fraction
from typing import cast

import av
import av.error
import numpy as np
from av.packet import Packet

from lost_media_toolkit.client import video

# Ten pictures of 160 pixels, the usual width of a preview frame, fit in a row.
SHEET_WIDTH = 1640
# The title of a sheet with one or two pictures has this width at least.
LEAST_WIDTH = 640
GAP = 4
FONT_WIDTH, FONT_HEIGHT = 8, 16
# A program that reads a picture makes a large one smaller first. The text has two times
# the size of the font, so that it stays readable then.
SCALE = 2
TIME_WIDTH = len("00:00:00") * FONT_WIDTH * SCALE
MOST_COLUMNS = SHEET_WIDTH // (TIME_WIDTH + GAP)
WHITE, GREY = 255, 64
# A small file can hold a very large picture, which fills the memory.
MOST_PIXELS = 50_000_000


@dataclass(frozen=True)
class Cell:
    """A picture and the lines of text below it.

    A picture that cannot be read is None.
    """

    picture: np.ndarray | None
    lines: tuple[str, ...]


def picture(data: bytes, columns: int) -> np.ndarray | None:
    """Give the pixels of a JPEG file in the size for a sheet, or None when damaged.

    A large picture becomes smaller, and a small one keeps its size.
    """
    decoder = av.CodecContext.create("mjpeg", "r")
    decoder.options = {"max_pixels": str(MOST_PIXELS)}
    try:
        # Damaged data can also give no picture and no error of ffmpeg.
        [image] = [*decoder.decode(Packet(data)), *decoder.decode(None)]
    except (av.error.FFmpegError, ValueError):
        return None
    space = SHEET_WIDTH // columns - GAP
    ratio = min(1, space / image.width, space / image.height)
    return image.reformat(
        width=max(1, round(image.width * ratio)),
        height=max(1, round(image.height * ratio)),
        format="rgb24",
        interpolation="AREA",
    ).to_ndarray()


def _written(text: str) -> bytes:
    """Give the text in the characters of the font, with `?` for each other one.

    A control character is a command for the decoder, so none of them stays.
    """
    composed = unicodedata.normalize("NFC", text)
    shown = "".join(char if char.isprintable() else "?" for char in composed)
    return shown.encode("cp437", errors="replace")


def _text(text: str, width: int) -> np.ndarray:
    """Draw a text in white on black, on as many lines as it needs."""
    data = _written(text)
    in_a_line = width // (FONT_WIDTH * SCALE)
    height = math.ceil(len(data) / in_a_line) * FONT_HEIGHT
    # The types of PyAV do not name this decoder as one for video.
    decoder = cast("av.VideoCodecContext", av.CodecContext.create("ansi", "r"))
    decoder.width = in_a_line * FONT_WIDTH
    # After a full last line, the decoder moves each line up. One more line stops this.
    decoder.height = height + FONT_HEIGHT
    [image] = [*decoder.decode(Packet(data)), *decoder.decode(None)]
    marks = image.to_ndarray(format="gray")[:height] > 0
    drawn = np.zeros((height * SCALE, width, 3), np.uint8)
    large = marks.repeat(SCALE, axis=0).repeat(SCALE, axis=1)
    drawn[:, : large.shape[1]][large] = WHITE
    return drawn


def _row(cells: list[Cell], cell_width: int, width: int) -> np.ndarray:
    """Draw one row of pictures, each with its text below it."""
    missing = np.full((cell_width * 3 // 4, cell_width, 3), GREY, np.uint8)
    pictures = [missing if cell.picture is None else cell.picture for cell in cells]
    top = max(len(pixels) for pixels in pictures)
    texts = [
        np.concatenate([_text(line, cell_width) for line in cell.lines])
        for cell in cells
    ]
    height = top + max(len(text) for text in texts) + GAP
    row = np.zeros((height, width, 3), np.uint8)
    for place, (pixels, text) in enumerate(zip(pictures, texts, strict=True)):
        left = place * (cell_width + GAP)
        high, wide, _ = pixels.shape
        row[:high, left : left + wide] = pixels
        row[top : top + len(text), left : left + cell_width] = text
    return row


def draw(title: str, cells: list[Cell], columns: int) -> bytes:
    """Give a PNG file with the title, and with the pictures in rows below it."""
    widths = [cell.picture.shape[1] for cell in cells if cell.picture is not None]
    cell_width = max(TIME_WIDTH, *widths)
    width = max(LEAST_WIDTH, min(columns, len(cells)) * (cell_width + GAP))
    rows = [
        _row(cells[first : first + columns], cell_width, width)
        for first in range(0, len(cells), columns)
    ]
    pixels = np.concatenate([_text(title, width), *rows])
    image = av.VideoFrame.from_ndarray(pixels, format="rgb24")
    image.time_base = Fraction(1)
    return video.encoded(image, "png")
