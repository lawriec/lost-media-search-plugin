"""The text and the pictures of a sheet, with the real decoders of PyAV."""

from pathlib import Path

import numpy as np
import pytest
from lost_media_toolkit.client import contact_sheet
from lost_media_toolkit.client.contact_sheet import Cell

from tests.toolkit.sheet_run import LETTER, ROW_OF_TEXT, jpeg, pixels_of, text_at

# The digit 1 in the font of the decoder, on lines of 8 points.
ONE = """
........
........
...##...
..###...
.####...
...##...
...##...
...##...
...##...
...##...
...##...
.######.
........
........
........
........
"""
COLUMNS = 10
IN_A_LINE = contact_sheet.LEAST_WIDTH // LETTER


@pytest.fixture
def cells() -> list[Cell]:
    """Give one picture for a sheet."""
    return [Cell(contact_sheet.picture(jpeg(), COLUMNS), ("00:00:01",))]


def title(path: Path, text: str, cells: list[Cell]) -> np.ndarray:
    """Give the pixels of a sheet with this title, and with one picture."""
    path.write_bytes(contact_sheet.draw(text, cells, COLUMNS))
    return pixels_of(str(path))


def test_the_text_has_the_font_of_the_decoder(
    tmp_path: Path, cells: list[Cell]
) -> None:
    """The font does not come from the system, so it is the same on each one."""
    pixels = title(tmp_path / "a.png", "1", cells)

    marks = pixels[:ROW_OF_TEXT:2, :LETTER:2, 0] > 0
    drawn = ["".join("#" if mark else "." for mark in row) for row in marks]
    assert drawn == ONE.split()


@pytest.mark.parametrize("more", [0, 1, IN_A_LINE])
def test_a_long_text_goes_on_in_the_next_line(
    tmp_path: Path, cells: list[Cell], more: int
) -> None:
    """A text that fills its last line stays complete."""
    text = ("abcdefghij" * 20)[: IN_A_LINE + more]

    pixels = title(tmp_path / "a.png", text, cells)

    lines = 1 if more == 0 else 2
    read = [text_at(pixels, n * ROW_OF_TEXT, 0, IN_A_LINE) for n in range(lines)]
    assert "".join(read) == text
    # The first picture starts below the last line.
    assert pixels[lines * ROW_OF_TEXT, 0, 0] > contact_sheet.GREY


@pytest.mark.parametrize(
    "text",
    ["a\x1b[2Jb", "a\nb", "a\x00\x08b", "a\x1ab", "a\u009b31mb", "a昭和b"],
)
def test_a_character_that_the_font_does_not_have_is_a_question_mark(
    tmp_path: Path, cells: list[Cell], text: str
) -> None:
    """A control character is a command for the decoder, and it can delete the text."""
    pixels = title(tmp_path / "a.png", text, cells)

    shown = text_at(pixels, 0, 0, IN_A_LINE)
    assert shown.startswith("a?")
    assert shown.endswith("b")
    assert len(shown) == len(text)


def test_an_accent_is_one_character_in_its_two_forms(
    tmp_path: Path, cells: list[Cell]
) -> None:
    """A Mac writes a name with the accent as a character of its own."""
    one = title(tmp_path / "a.png", "\u00e9", cells)
    two = title(tmp_path / "b.png", "e\u0301", cells)

    assert (one == two).all()
    assert text_at(one, 0, 0, 1) != "?"


@pytest.mark.parametrize("data", [b"", b"no picture", jpeg()[:200]])
def test_a_damaged_file_gives_no_picture(data: bytes) -> None:
    """The caller tells the user about it."""
    assert contact_sheet.picture(data, COLUMNS) is None


def test_a_picture_that_would_fill_the_memory_is_not_decoded() -> None:
    """A small file can hold a very large picture."""
    assert contact_sheet.picture(jpeg(width=8000, height=8000), COLUMNS) is None
