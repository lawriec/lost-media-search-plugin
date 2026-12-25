"""The command `lmt sheet` on the public-domain film Duck and Cover (1951)."""

import pytest

from tests.toolkit.sheet_run import ROW_OF_TEXT, sheet_of, text_at

pytestmark = pytest.mark.live

ITEM = "DuckandC1951"
FRAMES = 19
DARK = 30


def test_the_sheet_of_the_film_has_each_frame_with_its_time() -> None:
    """The first frame is black, and the second one shows the drawing of the turtle."""
    row, pixels = sheet_of(f"https://archive.org/details/{ITEM}")

    assert (row["item"], row["frame_count"], row["of"]) == (ITEM, FRAMES, FRAMES)
    top = ROW_OF_TEXT + 110
    assert text_at(pixels, top, 0, 8) == "00:00:01"
    assert text_at(pixels, top, 164, 8) == "00:00:30"
    assert pixels[ROW_OF_TEXT:top, :160].mean() < DARK
    assert pixels[ROW_OF_TEXT:top, 164:324].mean() > DARK
