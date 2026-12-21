"""The command `lmt search`: a web search through a local SearXNG process."""

from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import NAMES, REGION
from lost_media_toolkit.models.errors import NotBuiltError
from lost_media_toolkit.models.results import Result

CATEGORIES = ("general", "videos", "files", "images", "news", "music")
TIME_RANGES = ("day", "week", "month", "year")


class SearchOptions(TypedDict):
    """The options of `lmt search`."""

    query: str | None
    region: str | None
    category: str
    engines: tuple[str, ...] | None
    time_range: str | None
    page: int
    limit: int | None
    stop: bool


@output.command("search")
@click.argument("query", required=False)
@click.option(
    "--region",
    type=REGION,
    metavar="CODE",
    help="Search in the language of this region, for example jp.",
)
@click.option(
    "--category",
    type=click.Choice(CATEGORIES),
    default="general",
    show_default=True,
    help="The SearXNG category.",
)
@click.option("--engines", type=NAMES, help="Use only these engines.")
@click.option(
    "--time-range", type=click.Choice(TIME_RANGES), help="Only results of this period."
)
@click.option(
    "--page",
    type=click.IntRange(min=1),
    default=1,
    show_default=True,
    metavar="N",
    help="The page of results.",
)
@click.option(
    "--limit", type=click.IntRange(min=1), metavar="N", help="The most results to give."
)
@click.option(
    "--stop", is_flag=True, help="End each SearXNG process that the toolkit started."
)
def search(**_options: Unpack[SearchOptions]) -> Result:
    """Search the web through a local SearXNG process."""
    raise NotBuiltError(command="search")
