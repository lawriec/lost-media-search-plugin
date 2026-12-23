"""The options of the commands of `lmt wiki`."""

from collections.abc import Callable
from pathlib import Path
from typing import TypedDict

import click

from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services.wiki import Kind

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


class PageOptions(TypedDict):
    """The options of `lmt wiki page`."""

    wiki: str
    titles: tuple[str, ...]
    section: int | None
    revision: int | None
    plain: bool
    out: Path | None
