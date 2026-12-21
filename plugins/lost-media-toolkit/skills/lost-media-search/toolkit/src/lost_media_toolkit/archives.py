"""The commands `lmt wayback` and `lmt commoncrawl`: the captures of a page."""

from collections.abc import Callable
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit import output
from lost_media_toolkit.errors import NotBuiltError
from lost_media_toolkit.output import Check
from lost_media_toolkit.params import WAYBACK_TIMESTAMP

MATCH_TYPES = ("exact", "prefix", "host", "domain")


class WaybackOptions(TypedDict):
    """The options of `lmt wayback`."""

    url: str
    since: str | None
    until: str | None
    match: str
    mime: str | None
    status: int | None
    collapse: str | None
    limit: int | None
    get: str | None
    text: bool
    out: Path | None


class CommonCrawlOptions(TypedDict):
    """The options of `lmt commoncrawl`."""

    url: str
    since: int | None
    until: int | None
    crawl: tuple[str, ...]
    match: str
    mime: str | None
    status: int | None
    limit: int | None
    get: str | None
    text: bool
    out: Path | None


def _shared_options[F: Callable[..., output.Result]](func: F) -> F:
    for option in reversed(
        [
            click.option(
                "--match",
                type=click.Choice(MATCH_TYPES),
                default="exact",
                show_default=True,
                help="Match the exact URL, the URLs under it, its host or its domain.",
            ),
            click.option(
                "--mime", metavar="M", help="Only captures with this MIME type."
            ),
            click.option(
                "--status",
                type=int,
                metavar="N",
                help="Only captures with this status.",
            ),
            click.option(
                "--limit",
                type=click.IntRange(min=1),
                metavar="N",
                help="The most captures to give.",
            ),
        ]
    ):
        func = option(func)
    return func


def _get_options[F: Callable[..., output.Result]](func: F) -> F:
    for option in reversed(
        [
            click.option(
                "--text", is_flag=True, help="With --get, also write the page text."
            ),
            click.option(
                "--out",
                type=click.Path(dir_okay=False, path_type=Path),
                metavar="PATH",
                help="With --get, write the capture to this file.",
            ),
        ]
    ):
        func = option(func)
    return func


@output.command("wayback")
@click.argument("url")
@click.option(
    "--from", "since", type=WAYBACK_TIMESTAMP, help="The first time, as a timestamp."
)
@click.option(
    "--to", "until", type=WAYBACK_TIMESTAMP, help="The last time, as a timestamp."
)
@_shared_options
@click.option(
    "--collapse",
    type=click.Choice(("urlkey", "digest")),
    help="Give one capture for each URL key, or for each content digest.",
)
@click.option(
    "--get",
    metavar="TS|latest",
    help="Get the bytes of the capture nearest to this timestamp.",
)
@_get_options
def wayback(**_options: Unpack[WaybackOptions]) -> output.Result:
    """List the captures of a page in the Wayback Machine, or get one capture."""
    raise NotBuiltError(command="wayback")


@output.command("commoncrawl")
@click.argument("url")
@click.option(
    "--from",
    "since",
    type=click.IntRange(min=2008),
    metavar="YEAR",
    help="The first year to search.",
)
@click.option(
    "--to",
    "until",
    type=click.IntRange(min=2008),
    metavar="YEAR",
    help="The last year to search.",
)
@click.option(
    "--crawl", multiple=True, metavar="ID", help="Search only this crawl. Repeat it."
)
@_shared_options
@click.option(
    "--get",
    type=WAYBACK_TIMESTAMP,
    help="Get the record of the capture at this timestamp.",
)
@_get_options
def commoncrawl(**_options: Unpack[CommonCrawlOptions]) -> output.Result:
    """List the captures of a page in the Common Crawl index, or get one record."""
    raise NotBuiltError(command="commoncrawl")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the Wayback Machine and Common Crawl for `lmt doctor`."""
    return []
