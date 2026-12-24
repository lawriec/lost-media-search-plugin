"""The options of the commands of `lmt wiki`."""

from collections.abc import Callable
from pathlib import Path
from typing import TypedDict

import click

from lost_media_toolkit.commands.params import check_period
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services.wiki import Kind, Period

type Decorator = Callable[[Callable[..., Result]], Callable[..., Result]]

RESUME = click.option(
    "--resume",
    metavar="KEY",
    help="Continue a list with its resume_key. Give the same arguments again.",
)
TEXT = click.option(
    "--text",
    is_flag=True,
    help="Also write the wikitext of each page to one file. The text of 50 pages is "
    "about 700 KB on the Lost Media Wiki.",
)


def limit_option(default: str) -> Decorator:
    """Add the option for the most rows of a list."""
    return click.option(
        "--limit",
        type=click.IntRange(min=1),
        metavar="N",
        help=f"The most rows.  [default: {default}]",
    )


class SearchOptions(TypedDict):
    """The options of `lmt wiki search`."""

    wiki: str
    words: str
    kind: Kind
    namespace: int
    text: bool
    limit: int | None
    resume: str | None


class ListOptions(TypedDict):
    """The options that `lmt wiki history` and `lmt wiki log` share."""

    wiki: str
    title: str
    since: str | None
    until: str | None
    limit: int | None
    resume: str | None


class HistoryOptions(ListOptions):
    """The options of `lmt wiki history`."""

    newest: bool


class LogOptions(ListOptions):
    """The options of `lmt wiki log`."""

    kind: str | None


def period_of(options: ListOptions) -> Period:
    """Give the period of a list, or stop when it starts after its end."""
    check_period(options["since"], options["until"])
    return Period(options["since"], options["until"])


class PageOptions(TypedDict):
    """The options of `lmt wiki page`."""

    wiki: str
    titles: tuple[str, ...]
    section: int | None
    revision: int | None
    plain: bool
    out: Path | None
