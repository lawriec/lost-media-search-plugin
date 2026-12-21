"""The times of the toolkit as text."""

import pytest
from lost_media_toolkit.models.timestamps import clock


@pytest.mark.parametrize(
    ("seconds", "text"),
    [(0, "00:00:00"), (59.9, "00:00:59"), (3723, "01:02:03"), (360000, "100:00:00")],
)
def test_clock_gives_hours_minutes_and_seconds(seconds: float, text: str) -> None:
    """The hours always show, so that the times sort as text."""
    assert clock(seconds) == text
