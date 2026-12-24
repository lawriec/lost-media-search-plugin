"""The click parameters that several commands share.

They are the parameter types, the options of a period, the option of the investigation
folder, and the check of options that do not go together.
"""

import math
import re
from collections.abc import Callable, Iterable
from pathlib import Path

import click
from click.core import ParameterSource

from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.models.timestamps import LATEST, after, valid_timestamp

SECONDS_IN_A_MINUTE = 60
MAX_PARTS = 3
WITH_HYPHENS = re.compile(r"[0-9]{4}(-[0-9]{2}){1,2}")


def _digits(value: str) -> str:
    """Give a year, a month or a day with hyphens as digits only."""
    return value.replace("-", "") if WITH_HYPHENS.fullmatch(value) else value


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


class TimestampType(click.ParamType):
    """A timestamp of a web archive: 4 to 14 digits, from YYYY to YYYYMMDDhhmmss.

    A month and a day can also have hyphens, such as 2003-06-01.
    """

    pattern = re.compile(r"[0-9]{4,14}")

    def __init__(self, *, latest: bool = False) -> None:
        """Permit the word `latest` for the newest capture, or only digits."""
        self.latest = latest
        self.name = "TS|latest" if latest else "TS"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the timestamp, or stop with a usage error."""
        if self.latest and value == LATEST:
            return value
        digits = _digits(value)
        if not self.pattern.fullmatch(digits) or not valid_timestamp(digits):
            also = ", or 'latest'" if self.latest else ""
            message = (
                f"'{value}' is not a real date and time: use 4 to 14 digits, "
                f"from YYYY to YYYYMMDDhhmmss, or a month or a day with hyphens, "
                f"such as 2003-06-01{also}."
            )
            self.fail(message, param, ctx)
        return digits


class DayType(click.ParamType):
    """A year, a month or a day, with or without hyphens, as 4, 6 or 8 digits."""

    name = "DATE"
    pattern = re.compile(r"[0-9]{4}([0-9]{2}){0,2}")

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the digits, or stop with a usage error."""
        digits = _digits(value)
        if not self.pattern.fullmatch(digits) or not valid_timestamp(digits):
            message = (
                f"'{value}' is not a real date: use a year, a month or a day, such "
                "as 2005, 2005-06 or 2005-06-01."
            )
            self.fail(message, param, ctx)
        return digits


TIME = TimeType()
TIMES = ListType(TIME, "T[,T...]")
INDEXES = ListType(IndexType(), "N[,N...]")
NAMES = ListType(NameType(), "NAME[,NAME...]")
TIMESTAMP = TimestampType()
DAY = DayType()
CAPTURE_TIME = TimestampType(latest=True)


def period_options[F: Callable[..., Result]](func: F) -> F:
    """Add the options --from and --to, whose values are `since` and `until`."""
    last = click.option(
        "--to",
        "until",
        type=TIMESTAMP,
        help="The last time, such as 1999, 2003-06 or 200306.",
    )
    first = click.option(
        "--from",
        "since",
        type=TIMESTAMP,
        help="The first time, such as 1999, 2003-06 or 200306.",
    )
    return first(last(func))


def check_period(since: str | None, until: str | None) -> None:
    """Stop when a period starts after its end."""
    if since is not None and until is not None and after(since, until):
        message = f"the first time {since} is after the last time {until}."
        raise InvalidInputError(
            message,
            not_done="the command sent no request.",
            next_step="give a --from that is before the --to.",
        )


def folder_option[F: Callable[..., Result]](use: str) -> Callable[[F], F]:
    """Give the option that names the investigation folder, with its use as the help."""
    return click.option(
        "--investigation",
        type=click.Path(exists=True, file_okay=False, path_type=Path),
        metavar="DIR",
        help=f"The investigation folder, which holds INVESTIGATION.md{use}. The "
        "default is the nearest one from the current folder upward.",
    )


def investigation_option[F: Callable[..., Result]](func: F) -> F:
    """Add the option that names the investigation folder of a paid command."""
    use = " and gets the ledger of the paid calls and the result files"
    return folder_option(use)(func)


def refuse(names: Iterable[str], reason: str) -> None:
    """Stop with a usage error when the command line gives one of these options."""
    context = click.get_current_context()
    given = [
        _option_name(context, name)
        for name in names
        if context.get_parameter_source(name) is ParameterSource.COMMANDLINE
    ]
    if given:
        message = f"{', '.join(given)} {reason}."
        raise InvalidInputError(
            message,
            not_done="the command sent no request.",
            next_step="run the command again with options that go together.",
        )


def _option_name(context: click.Context, name: str) -> str:
    return next(param.opts[0] for param in context.command.params if param.name == name)
