"""The times of the toolkit as text."""

from datetime import UTC, date, datetime, timedelta

import pytest
from lost_media_toolkit.models.timestamps import (
    clock,
    distance,
    exact_clock,
    first_day,
    first_second,
    iso,
    iso_time,
    last_day,
    last_second,
    media_time,
    seconds_of,
)


@pytest.mark.parametrize(
    ("seconds", "text"),
    [(0, "00:00:00"), (59.9, "00:00:59"), (3723, "01:02:03"), (360000, "100:00:00")],
)
def test_clock_gives_hours_minutes_and_seconds(seconds: float, text: str) -> None:
    """The hours always show, so that the times sort as text."""
    assert clock(seconds) == text


@pytest.mark.parametrize(
    ("seconds", "text"),
    [
        (80, "00:01:20"),
        (80.5, "00:01:20.5"),
        (0.125, "00:00:00.125"),
        (9.9996, "00:00:10"),
    ],
)
def test_the_exact_clock_keeps_the_part_of_a_second(seconds: float, text: str) -> None:
    """A range of less than a second would otherwise be empty."""
    assert exact_clock(seconds) == text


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


@pytest.mark.parametrize(
    ("timestamp", "text"),
    [
        ("2005", "2005"),
        ("200506", "2005-06"),
        ("20050601", "2005-06-01"),
        ("2005060123", "2005-06-01T23Z"),
        ("200506012333", "2005-06-01T23:33Z"),
        ("20050601233318", "2005-06-01T23:33:18Z"),
        ("20010230000000", "2001-02-28T00:00:00Z"),
    ],
)
def test_a_timestamp_has_the_form_of_iso_8601(timestamp: str, text: str) -> None:
    """A period keeps its precision, and a day that does not exist gets the nearest."""
    assert iso(timestamp) == text


def test_a_time_has_the_form_of_iso_8601_with_no_fraction() -> None:
    """Each time of a result is in UTC and ends with Z."""
    time = datetime(2026, 12, 24, 19, 53, 39, 5, tzinfo=UTC)

    assert iso_time(time) == "2026-12-24T19:53:39Z"


def test_a_time_in_media_has_its_seconds_and_its_clock() -> None:
    """A program reads the number, and a person reads the clock."""
    assert media_time(3723.5) == {"at": 3723.5, "time": "01:02:03"}


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("00:36", 36.0),
        ("2:38:27", 9507.0),
        ("1:30.5", 90.5),
        (".5", 0.5),
        ("soon", None),
        ("1e3", None),
        ("1_0", None),
        ("+5", None),
        ("1.5:30", None),
        ("9" * 11, None),
        ("9" * 308, None),
        ("9" * 308 + ":00", None),
    ],
)
def test_the_seconds_of_a_text(text: str, seconds: float | None) -> None:
    """A service can also give a length that is no time, or that no media has."""
    assert seconds_of(text) == seconds
