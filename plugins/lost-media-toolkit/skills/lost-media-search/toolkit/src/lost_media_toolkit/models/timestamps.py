"""The timestamps of the web archives: 4 to 14 digits, from YYYY to YYYYMMDDhhmmss."""

import calendar
from datetime import UTC, date, datetime, timedelta

TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
TIMESTAMP_PADDING = "00000101000000"
DIGITS = 14
CLOCK = ((8, 23), (10, 59), (12, 59))
LATEST = "latest"


def moment(timestamp: str) -> datetime:
    """Give the UTC time of a timestamp of 4 to 14 digits, at the start of its period.

    Raise ValueError when the digits are not a real date and time.
    """
    padded = timestamp + TIMESTAMP_PADDING[len(timestamp) :]
    return datetime.strptime(padded, TIMESTAMP_FORMAT).replace(tzinfo=UTC)


def valid_timestamp(timestamp: str) -> bool:
    """Tell if a timestamp of 4 to 14 digits is a real date and time."""
    try:
        moment(timestamp)
    except ValueError:
        return False
    return True


def after(first: str, second: str) -> bool:
    """Tell if the period of a timestamp starts after the period of another ends."""
    return _edge(first, "0") > _edge(second, "9")


def first_second(timestamp: str) -> datetime:
    """Give the UTC time at the start of a timestamp.

    An archive can have a row whose digits are not a real date, such as 20010230. It
    gets the nearest real one.
    """
    return _edge(timestamp, "0")


def last_second(timestamp: str) -> datetime:
    """Give the UTC time at the end of a timestamp, such as the end of a year."""
    return _edge(timestamp, "9")


def first_day(period: str) -> date:
    """Give the first day of a period, such as a year or a month."""
    return _edge(period, "0").date()


def last_day(period: str) -> date:
    """Give the last day of a period, such as a year or a month."""
    return _edge(period, "9").date()


def in_period(timestamp: str, period: str) -> bool:
    """Tell if a full timestamp is in a period, such as a year, or in `latest`."""
    return period == LATEST or timestamp.startswith(period)


def _edge(period: str, fill: str) -> datetime:
    """Give the first second (fill "0") or the last second (fill "9") of a period."""
    digits = period.ljust(DIGITS, fill)
    year = max(int(digits[:4]), 1)
    month = min(max(int(digits[4:6]), 1), 12)
    day = min(max(int(digits[6:8]), 1), calendar.monthrange(year, month)[1])
    hour, minute, second = (min(int(digits[at : at + 2]), top) for at, top in CLOCK)
    return datetime(year, month, day, hour, minute, second, tzinfo=UTC)


def distance(timestamp: str, period: str) -> timedelta:
    """Give the time from a timestamp to the nearer edge of a period, or 0 in it."""
    if in_period(timestamp, period):
        return timedelta()
    first, last, time = _edge(period, "0"), _edge(period, "9"), first_second(timestamp)
    return first - time if time < first else time - last


def clock(seconds: float) -> str:
    """Give a time in seconds as HH:MM:SS, with the part of a second left out."""
    whole = int(seconds)
    return f"{whole // 3600:02}:{whole // 60 % 60:02}:{whole % 60:02}"
