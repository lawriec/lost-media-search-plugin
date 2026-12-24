"""The times of the toolkit as text."""

from datetime import UTC, date, datetime, timedelta

import pytest
from lost_media_toolkit.models.timestamps import (
    clock,
    distance,
    first_day,
    first_second,
    last_day,
    last_second,
)


@pytest.mark.parametrize(
    ("seconds", "text"),
    [(0, "00:00:00"), (59.9, "00:00:59"), (3723, "01:02:03"), (360000, "100:00:00")],
)
def test_clock_gives_hours_minutes_and_seconds(seconds: float, text: str) -> None:
    """The hours always show, so that the times sort as text."""
    assert clock(seconds) == text


@pytest.mark.parametrize(
    ("timestamp", "date"),
    [
        ("2005", (2005, 1, 1)),
        ("20010230000000", (2001, 2, 28)),
        ("20011300000000", (2001, 12, 1)),
        ("00000000000000", (1, 1, 1)),
    ],
)
def test_a_timestamp_that_is_no_real_date_gets_the_nearest_one(
    timestamp: str, date: tuple[int, int, int]
) -> None:
    """One strange row of an archive does not stop a command."""
    assert first_second(timestamp) == datetime(*date, tzinfo=UTC)


@pytest.mark.parametrize(
    ("period", "first", "last"),
    [
        ("2005", (2005, 1, 1), (2005, 12, 31)),
        ("200402", (2004, 2, 1), (2004, 2, 29)),
        ("20050601", (2005, 6, 1), (2005, 6, 1)),
    ],
)
def test_a_period_has_a_first_and_a_last_day(
    period: str, first: tuple[int, int, int], last: tuple[int, int, int]
) -> None:
    """A year and a month are complete, to the last day of the calendar."""
    assert (first_day(period), last_day(period)) == (date(*first), date(*last))


def test_the_last_second_of_a_period() -> None:
    """A month ends on its real last day, and a full timestamp is its own end."""
    assert last_second("200402") == datetime(2004, 2, 29, 23, 59, 59, tzinfo=UTC)
    assert last_second("20050601120000") == datetime(2005, 6, 1, 12, tzinfo=UTC)


def test_the_distance_of_a_strange_timestamp() -> None:
    """The capture of 2001-02-30 counts as one of 2001-02-28."""
    assert distance("20010230000000", "20010301000000") == timedelta(days=1)
