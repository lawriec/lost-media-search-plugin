"""The click parameter types that several commands share."""

import math
import re
from datetime import UTC, datetime

import click

from lost_media_toolkit.config import REGIONS

SECONDS_IN_A_MINUTE = 60
MAX_PARTS = 3
TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
TIMESTAMP_PADDING = "00000101000000"


class TimeType(click.ParamType):
    """A time in seconds, MM:SS or HH:MM:SS, as a number of seconds."""

    name = "T"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> float:
        """Give the time in seconds, or stop with a usage error."""
        parts = value.split(":")
        try:
            numbers = [float(part) for part in parts]
        except ValueError:
            numbers = []
        valid = (
            0 < len(numbers) <= MAX_PARTS
            and all(math.isfinite(number) and number >= 0 for number in numbers)
            and all(number < SECONDS_IN_A_MINUTE for number in numbers[1:])
        )
        if not valid:
            self.fail(f"'{value}' is not a time: use T, MM:SS or HH:MM:SS.", param, ctx)
        seconds = 0.0
        for number in numbers:
            seconds = seconds * SECONDS_IN_A_MINUTE + number
        return seconds


class ListType(click.ParamType):
    """A list with commas, where each item has the type `item`."""

    def __init__(self, item: click.ParamType, name: str) -> None:
        """Keep the type of each item, and the form that the help shows."""
        self.item = item
        self.name = name

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> tuple[object, ...]:
        """Give a tuple with one converted item for each comma."""
        return tuple(
            self.item.convert(item.strip(), param, ctx) for item in value.split(",")
        )


class IndexType(click.ParamType):
    """A whole number from 0."""

    name = "N"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> int:
        """Give the number, or stop with a usage error."""
        if not value.isdigit():
            self.fail(f"'{value}' is not a whole number from 0.", param, ctx)
        return int(value)


class NameType(click.ParamType):
    """A name that has text."""

    name = "NAME"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the name, or stop with a usage error when it is empty."""
        if not value:
            self.fail("a name in the list is empty.", param, ctx)
        return value


class WaybackTimestampType(click.ParamType):
    """A Wayback Machine timestamp: 4 to 14 digits, from YYYY to YYYYMMDDhhmmss."""

    name = "TS"
    pattern = re.compile(r"[0-9]{4,14}")

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the timestamp, or stop with a usage error."""
        if not self.pattern.fullmatch(value):
            self.fail(f"'{value}' is not a timestamp: use 4 to 14 digits.", param, ctx)
        return value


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


TIME = TimeType()
TIMES = ListType(TIME, "T[,T...]")
INDEXES = ListType(IndexType(), "N[,N...]")
NAMES = ListType(NameType(), "NAME[,NAME...]")
WAYBACK_TIMESTAMP = WaybackTimestampType()
REGION = click.Choice(sorted(REGIONS))
