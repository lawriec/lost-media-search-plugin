"""The click parameters that several commands share.

They are the parameter types, the options of a period, the option of the investigation
folder, and the check of options that do not go together.
"""

import math
import re
from collections.abc import Callable, Iterable
from itertools import chain
from pathlib import Path
from typing import override

import click
from click.core import ParameterSource

from lost_media_toolkit.models.errors import NOTHING_SENT, InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.models.timestamps import (
    LATEST,
    after,
    iso,
    seconds_of,
    valid_timestamp,
)

DATE = r"[0-9]{4}(?:-[0-9]{2}){1,2}"
TIME_OF_DAY = r"T[0-9]{2}(?::[0-9]{2}){0,2}Z?"
WRITTEN = re.compile(rf"{DATE}|[0-9]{{4}}(?:-[0-9]{{2}}){{2}}{TIME_OF_DAY}")
NO_DIGITS = re.compile(r"[^0-9]")
WITH_UNIT = re.compile(
    r"([0-9]{1,15}(?:\.[0-9]{1,15})?) ?(KB|MB|GB|TB)?", re.IGNORECASE
)
# A longer number is no index, and Python stops at a very long one.
SHORT_NUMBER = re.compile("[0-9]{1,9}")
SIZE_UNITS = {"KB": 10**3, "MB": 10**6, "GB": 10**9, "TB": 10**12}


def _digits(value: str) -> str:
    """Give a date or a time in the form of ISO 8601 as digits only."""
    return NO_DIGITS.sub("", value) if WRITTEN.fullmatch(value) else value


class TimeType(click.ParamType[float]):
    """A time or a length of time in seconds, MM:SS or HH:MM:SS, as seconds."""

    name = "T"

    def __init__(self, *, least: float = 0, most: float = math.inf) -> None:
        """Keep the smallest and the largest number of seconds."""
        self.least = least
        self.most = most

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> float:
        """Give the time in seconds, or stop with a usage error."""
        seconds = seconds_of(value)
        if seconds is None:
            self.fail(f"'{value}' is not a time: use T, MM:SS or HH:MM:SS.", param, ctx)
        if seconds < self.least:
            message = f"'{value}' is {seconds:g} s, and the least is {self.least:g} s."
            self.fail(message, param, ctx)
        if seconds > self.most:
            message = f"'{value}' is {seconds:g} s, and the most is {self.most:g} s."
            self.fail(message, param, ctx)
        return seconds


class SizeType(click.ParamType[int]):
    """A size such as 500MB or 2GB, as bytes. A number with no unit is in GB."""

    name = "SIZE"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> int:
        """Give the size in bytes, or stop with a usage error."""
        parts = WITH_UNIT.fullmatch(value.strip())
        size = 0
        if parts is not None:
            number, unit = parts.groups()
            size = round(float(number) * SIZE_UNITS[(unit or "GB").upper()])
        if not size:
            message = (
                f"'{value}' is not a size: use a number with KB, MB, GB or TB, such as "
                "500MB or 2GB."
            )
            self.fail(message, param, ctx)
        return size


class ListType[Item](click.ParamType[tuple[Item, ...]]):
    """A list with commas, where each item has the type `item`.

    An option with several values also has `multiple` and the callback `join`, so the
    user can also repeat it.
    """

    def __init__(self, item: click.ParamType[Item]) -> None:
        """Keep the type of each item."""
        self.item = item
        self.name = f"{item.name}[,{item.name}...]"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> tuple[Item, ...]:
        """Give a tuple with one converted item for each comma."""
        return tuple(
            self.item.convert(item.strip(), param, ctx) for item in value.split(",")
        )


def join(
    _context: click.Context, _param: click.Parameter, lists: tuple[tuple[str, ...], ...]
) -> tuple[str, ...]:
    """Give the values of all lists of an option as one list, for its callback."""
    return tuple(chain(*lists))


class IndexType(click.ParamType[int]):
    """A whole number from 0."""

    name = "N"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> int:
        """Give the number, or stop with a usage error."""
        if not SHORT_NUMBER.fullmatch(value):
            self.fail(f"'{value}' is not a whole number from 0.", param, ctx)
        return int(value)


class NameType(click.ParamType[str]):
    """A name that has text."""

    name = "NAME"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the name, or stop with a usage error when it is empty."""
        if not value:
            self.fail("a name in the list is empty.", param, ctx)
        return value


class TimestampType(click.ParamType[str]):
    """A year, a month, a day or a time in UTC, as 4 to 14 digits.

    The forms are ISO 8601, such as 2003-06-01T12:30:00Z, and digits only.
    """

    pattern = re.compile(r"[0-9]{4}([0-9]{2}){0,5}")

    def __init__(self, *, latest: bool = False) -> None:
        """Permit the word `latest` for the newest capture, or only digits."""
        self.latest = latest
        self.name = "TS|latest" if latest else "TS"

    @override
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
                f"'{value}' is not a real date or time: use a year, a month, a day or "
                "a time in UTC, such as 2003, 2003-06, 2003-06-01 or "
                f"2003-06-01T12:30:00Z, also with digits only{also}."
            )
            self.fail(message, param, ctx)
        return digits


class DayType(click.ParamType[str]):
    """A year, a month or a day, with or without hyphens, as 4, 6 or 8 digits."""

    name = "DATE"
    pattern = re.compile(r"[0-9]{4}([0-9]{2}){0,2}")

    @override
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
TIMES = ListType(TIME)
INDEXES = ListType(IndexType())
NAMES = ListType(NameType())
TIMESTAMP = TimestampType()
DAY = DayType()
SIZE = SizeType()
# The service checks the path, so each wrong path has the code of its cause.
PATH = click.Path(readable=False, path_type=Path)
CAPTURE_TIME = TimestampType(latest=True)


def period_options[F: Callable[..., Result]](func: F) -> F:
    """Add the options --from and --to, whose values are `since` and `until`."""
    last = click.option(
        "--to",
        "until",
        type=TIMESTAMP,
        help="The last time, such as 1999, 2003-06 or 2003-06-01.",
    )
    first = click.option(
        "--from",
        "since",
        type=TIMESTAMP,
        help="The first time, such as 1999, 2003-06 or 2003-06-01.",
    )
    return first(last(func))


def date_options[F: Callable[..., Result]](func: F) -> F:
    """Add --from and --to for a search, whose service takes only a day."""
    last = click.option(
        "--to",
        "until",
        type=DAY,
        help="Only pages with a date up to this year, month or day.",
    )
    first = click.option(
        "--from",
        "since",
        type=DAY,
        help="Only pages with a date from this year, month or day, such as 2005, "
        "2005-06 or 2005-06-01.",
    )
    return first(last(func))


def check_period(since: str | None, until: str | None) -> None:
    """Stop when a period starts after its end."""
    if since is not None and until is not None and after(since, until):
        message = f"the first time {iso(since)} is after the last time {iso(until)}."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step="give a --from that is before the --to.",
            code="bad_range",
        )


def folder_option[F: Callable[..., Result] | click.Command](
    use: str,
) -> Callable[[F], F]:
    """Give the option that names the investigation folder, with its use as the help."""
    return click.option(
        "--investigation",
        type=PATH,
        metavar="DIR",
        help=f"The investigation folder, which holds INVESTIGATION.md{use}. The "
        "default is the nearest one from the current folder upward.",
    )


def investigation_option[F: Callable[..., Result]](func: F) -> F:
    """Add the option that names the investigation folder of a paid command."""
    use = " and gets the ledger of the paid calls, the search log and the result files"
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
            not_done=NOTHING_SENT,
            next_step="run the command again with options that go together.",
            code="invalid_input",
        )


def _option_name(context: click.Context, name: str) -> str:
    return next(param.opts[0] for param in context.command.params if param.name == name)
