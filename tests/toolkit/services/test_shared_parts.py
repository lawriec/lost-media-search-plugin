"""What the score of a shared part proves, as `docs/media.md` gives it."""

import pytest
from lost_media_toolkit.services.shared_parts import PICTURE, SOUND, Kind


@pytest.mark.parametrize(
    ("kind", "score", "seconds", "verdict"),
    [
        (SOUND, 0.31, 10, "match"),
        (SOUND, 0.29, 10, "weak"),
        (SOUND, 0.21, 10, "weak"),
        (SOUND, 0.19, 10, "none"),
        (SOUND, 0.26, 40, "match"),
        (SOUND, 0.24, 40, "weak"),
        (PICTURE, 0.76, 10, "match"),
        (PICTURE, 0.74, 10, "weak"),
        (PICTURE, 0.66, 10, "weak"),
        (PICTURE, 0.64, 10, "none"),
        (PICTURE, 0.41, 40, "match"),
        (PICTURE, 0.39, 40, "weak"),
    ],
)
def test_the_verdict_comes_from_the_score_and_the_length(
    kind: Kind, score: float, seconds: float, verdict: str
) -> None:
    """A long part needs a lower score, but never one below the second limit."""
    assert kind.verdict(score, seconds) == verdict
