"""The click parameters that several commands share.

They are the parameter types, the options of the two archive commands, the option of
the investigation folder, and the check of options that do not go together.
"""

import math
import re
from collections.abc import Callable, Iterable
from pathlib import Path

import click
from click.core import ParameterSource

from lost_media_toolkit.models.config import REGIONS
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result

SECONDS_IN_A_MINUTE = 60
MAX_PARTS = 3
MATCH_TYPES = ("exact", "prefix", "host", "domain")
DEFAULT_LIMIT = 1000
TIMESTAMP_DIGITS = 14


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


TIME = TimeType()
TIMES = ListType(TIME, "T[,T...]")
INDEXES = ListType(IndexType(), "N[,N...]")
NAMES = ListType(NameType(), "NAME[,NAME...]")
WAYBACK_TIMESTAMP = WaybackTimestampType()
REGION = click.Choice(sorted(REGIONS))


def investigation_option[F: Callable[..., Result]](func: F) -> F:
    """Add the option that names the investigation folder of a paid command."""
    return click.option(
        "--investigation",
        type=click.Path(exists=True, file_okay=False, path_type=Path),
        metavar="DIR",
        help="The investigation folder, which holds INVESTIGATION.md and gets the "
        "ledger of the paid calls and the result files. The default is the nearest "
        "one from the current folder upward.",
    )(func)


def archive_options[F: Callable[..., Result]](func: F) -> F:
    """Add the options of a list that the two archive commands share."""
    for option in reversed(
        [
            click.option(
                "--match",
                type=click.Choice(MATCH_TYPES),
                default="exact",
                show_default=True,
                help="exact is this URL, prefix is each URL that starts with it, "
                "host is the full host, and domain adds its subdomains.",
            ),
            click.option(
                "--mime",
                metavar="M",
                help="Only captures with this MIME type, such as video/mp4.",
            ),
            click.option(
                "--status",
                type=int,
                metavar="N",
                help="Only captures with this HTTP status, such as 200.",
            ),
            click.option(
                "--limit",
                type=click.IntRange(min=1),
                default=DEFAULT_LIMIT,
                show_default=True,
                metavar="N",
                help="The most captures to give.",
            ),
        ]
    ):
        func = option(func)
    return func


def get_options[F: Callable[..., Result]](func: F) -> F:
    """Add the options of `--get` that the two archive commands share."""
    for option in reversed(
        [
            click.option(
                "--text",
                is_flag=True,
                help="With --get, also write the text of the page to a file.",
            ),
            click.option(
                "--out",
                type=click.Path(dir_okay=False, path_type=Path),
                metavar="PATH",
                help="With --get, write the capture to this file and not to files/.",
            ),
        ]
    ):
        func = option(func)
    return func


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


def _padded(timestamp: str) -> str:
    return timestamp.ljust(TIMESTAMP_DIGITS, "0")


def check_range(since: str | None, until: str | None) -> None:
    """Stop with a usage error when the first time is after the last time."""
    if since is not None and until is not None and _padded(since) > _padded(until):
        message = f"the first time {since} is after the last time {until}."
        raise InvalidInputError(
            message,
            not_done="the command sent no request.",
            next_step="give a --from that is before the --to.",
        )
