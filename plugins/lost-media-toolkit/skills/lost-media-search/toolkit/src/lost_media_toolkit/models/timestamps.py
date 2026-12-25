"""The timestamps of 4 to 14 digits, from YYYY to YYYYMMDDhhmmss, and times in media."""

import calendar
import re
from datetime import UTC, date, datetime, timedelta

TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
TIMESTAMP_PADDING = "00000101000000"
DIGITS = 14
CLOCK = ((8, 23), (10, 59), (12, 59))
LATEST = "latest"
ISO_LENGTHS = {4: 4, 6: 7, 8: 10, 10: 13, 12: 16}
FULL_LENGTH = 19
DAY_DIGITS = 8
SECONDS_IN_A_MINUTE = 60
# No media is longer than some days. A much larger number is an error, and the work for
# it does not end.
MOST_SECONDS = 10**7
MEDIA_TIME = re.compile(r"[0-9]+(?::[0-9]{1,2}){0,2}(?:\.[0-9]*)?|\.[0-9]+")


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


def iso_time(time: datetime) -> str:
    """Give a UTC time as ISO 8601, such as 2026-12-24T19:53:39Z."""
    return time.isoformat(timespec="seconds").replace("+00:00", "Z")


def iso(timestamp: str) -> str:
    """Give a timestamp as ISO 8601 in UTC, such as 2005-06 or 2026-12-24T19:53:39Z.

    A timestamp with fewer digits is a period, and its form is shorter.
    """
    length = ISO_LENGTHS.get(len(timestamp), FULL_LENGTH)
    text = first_second(timestamp).isoformat()[:length]
    return f"{text}Z" if len(timestamp) > DAY_DIGITS else text


def seconds_of(text: str) -> float | None:
    """Give a time in seconds, MM:SS or HH:MM:SS as seconds.

    A text of another form, or a time of more than about 115 days, gives None.
    """
    if not MEDIA_TIME.fullmatch(text):
        return None
    seconds, *others = map(float, text.split(":"))
    if any(number >= SECONDS_IN_A_MINUTE for number in others):
        return None
    for number in others:
        seconds = seconds * SECONDS_IN_A_MINUTE + number
    return seconds if seconds <= MOST_SECONDS else None


def media_time(seconds: float) -> dict[str, object]:
    """Give the two fields of a time in media: `at` in seconds, and `time`."""
    return {"at": seconds, "time": clock(seconds)}


def exact_clock(seconds: float) -> str:
    """Give a time in seconds as HH:MM:SS, with its part of a second when it has one."""
    seconds = round(seconds, 3)
    part = f"{seconds % 1:.3f}".rstrip("0").rstrip(".")[1:]
    return f"{clock(seconds)}{part}"


def clock(seconds: float) -> str:
    """Give a time in seconds as HH:MM:SS, with the part of a second left out."""
    whole = int(seconds)
    return f"{whole // 3600:02}:{whole // 60 % 60:02}:{whole % 60:02}"
