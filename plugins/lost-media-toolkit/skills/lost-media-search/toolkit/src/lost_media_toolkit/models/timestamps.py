"""The timestamps of the web archives: 4 to 14 digits, from YYYY to YYYYMMDDhhmmss."""

from datetime import UTC, datetime

TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
TIMESTAMP_PADDING = "00000101000000"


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


def clock(seconds: float) -> str:
    """Give a time in seconds as HH:MM:SS, with the part of a second left out."""
    whole = int(seconds)
    return f"{whole // 3600:02}:{whole // 60 % 60:02}:{whole % 60:02}"
