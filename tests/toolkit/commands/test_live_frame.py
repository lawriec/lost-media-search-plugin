"""The command `lmt frame` on the public-domain film Duck and Cover (1951)."""

from pathlib import Path

import pytest
from lost_media_toolkit.client import http

from tests.toolkit.count_film import frames_of, picture, run

pytestmark = pytest.mark.live

FILM = "https://archive.org/download/DuckandC1951/DuckandC1951.mp4"
SIZE = (368, 480)
NEAR = 0.05
SAME = 0.2
# The title card at 0:48 in 16 x 20 points, with 16 levels of grey.
TITLE_CARD = [
    "6666777777777888",
    "6777777777788888",
    "7777777777888888",
    "78a9777778888888",
    "778987777898a989",
    "77879888899a9889",
    "77879988988a8889",
    "778798678789a899",
    "7888866786789989",
    "7788546456688988",
    "7776454666568899",
    "779a554665589998",
    "7775554455696998",
    "6855576667878778",
    "6754588888779777",
    "5754478888666877",
    "5576777686876776",
    "5456555565555555",
    "4444444444444555",
    "4334444444444445",
]


def difference(path: Path) -> float:
    """Give the mean difference to the title card, in levels of grey."""
    width, height = len(TITLE_CARD[0]), len(TITLE_CARD)
    small = picture(path).reformat(width, height, "gray", interpolation="AREA")
    plane = small.planes[0]
    data, step = bytes(plane), plane.line_size
    points = [data[y * step + x] >> 4 for y in range(height) for x in range(width)]
    card = [int(level, 16) for row in TITLE_CARD for level in row]
    pairs = zip(points, card, strict=True)
    return sum(abs(here - there) for here, there in pairs) / len(card)


def test_the_frame_at_0_48_of_the_film_is_the_title_card(tmp_path: Path) -> None:
    """The frame of the downloaded file has the card, and the frame at 1:10 has not."""
    film = tmp_path / "duck.mp4"
    with http.Client() as client:
        client.download(FILM, film)

    card, other = frames_of(run(film, "--at", "0:48,1:10"))

    assert (card["width"], card["height"]) == SIZE
    assert card["picture"]["at"] == pytest.approx(48, abs=NEAR)
    assert difference(Path(card["path"])) < SAME
    assert difference(Path(other["path"])) > 1


def test_the_same_frame_comes_from_the_url(tmp_path: Path) -> None:
    """Https works with the CA bundle, and the film is not in a file."""
    [card] = frames_of(run(FILM, "--at", "0:48"))

    assert card["picture"]["at"] == pytest.approx(48, abs=NEAR)
    assert difference(Path(card["path"])) < SAME
    assert not list(tmp_path.rglob("*.mp4"))
