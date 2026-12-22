"""The command `lmt search`: a web search through a local SearXNG process."""

from typing import Any, TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import NAMES, REGION, refuse
from lost_media_toolkit.models.config import REGIONS
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result, sentence
from lost_media_toolkit.services import searxng, searxng_server

CATEGORIES = ("general", "videos", "files", "images", "news", "music")
TIME_RANGES = ("day", "week", "month", "year")
DATE_CHARACTERS = len("2026-12-21")
NOT_WITH_STOP = (
    "query",
    "region",
    "category",
    "engines",
    "time_range",
    "page",
    "limit",
)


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
    help=f"Search in the language of a region: {', '.join(REGIONS)}.",
)
@click.option(
    "--category",
    type=click.Choice(CATEGORIES),
    default="general",
    show_default=True,
    help="The kind of result. Each category asks other engines.",
)
@click.option(
    "--engines",
    type=NAMES,
    help="Ask only these engines, for example --engines 'google cse,yahoo'. It "
    "does not go with --category.",
)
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
def search(**options: Unpack[SearchOptions]) -> Result:
    """Search the web through a local SearXNG process.

    The process runs on this computer and asks the search engines, with the
    operators of your query.
    It runs on after the search, so that the next search is fast, and --stop
    ends it.
    The first run downloads about 150 MB.

    Put QUERY in single quotation marks, because the double ones are a part of
    the query.

    results gives the title, the url, the content and the engines of each result,
    and magnet is the link of a torrent.
    unresponsive_engines gives each engine that did not answer, with its reason.
    empty_engines gives each engine that answered with no result.
    suggestions gives the searches that an engine proposes.

    --region gives the language and the country to each engine that can use them,
    and adds the engines of the region.
    It does not translate the query.

    LMT_PROXY_JP can hold a proxy in Japan for --region jp, and each region has
    such a variable.
    Its form is socks5h://user:password@host:port.

    LMT_CONTACT can hold an e-mail address or a web page of the user.
    It turns on the engines wikipedia, wikidata and openstreetmap, and it goes to
    these and to some other engines.
    """
    if options["stop"]:
        refuse(NOT_WITH_STOP, "cannot go with --stop")
        return stop_result(searxng_server.stop())
    text = (options["query"] or "").strip()
    if not text:
        message = "the query is missing."
        raise InvalidInputError(
            message,
            not_done=searxng_server.NOT_DONE,
            next_step='give a query, for example `lmt search "lost media"`.',
        )
    if options["engines"]:
        refuse(("category",), "cannot go with --engines")
    query = searxng.Query(
        text=text,
        region=options["region"],
        category=options["category"],
        engines=options["engines"] or (),
        time_range=options["time_range"],
        page=options["page"],
    )
    return search_result(query, searxng.search(query), options["limit"])


def stop_result(names: list[str]) -> Result:
    """Give the names of the processes that the command stopped."""
    summary = (
        f"stopped each SearXNG process: {', '.join(names)}"
        if names
        else "no SearXNG process ran"
    )
    return Result(summary, text=f"{sentence(summary)}.", data={"stopped": names})


def _line(row: dict[str, Any]) -> str:
    published = row["published"]
    parts = [row["title"], row["url"], ", ".join(row["engines"])]
    parts += [published[:DATE_CHARACTERS]] if published else []
    parts += [row["magnet"]] if row["magnet"] else []
    return " | ".join(parts)


def search_result(
    query: searxng.Query, found: searxng.Found, limit: int | None
) -> Result:
    """Give the results, the engines that did not answer, and the suggestions."""
    rows = found.results[:limit]
    failed = [{"name": name, "reason": reason} for name, reason in found.failed.items()]
    noun = "result" if len(rows) == 1 else "results"
    summary = f"{len(rows) or 'no'} {noun} for '{query.text}'"
    if query.region is not None:
        summary = f"{summary} in the region {query.region} ({found.language})"
    heading = [f"{summary}{':' if rows else '.'}"]
    if failed:
        heading.append(f"No answer from: {searxng.reasons(found.failed)}.")
    # Some sites refuse with a page that SearXNG reads as an empty answer.
    with_results = {name for row in found.results for name in row["engines"]}
    empty = [name for name in found.answered if name not in with_results]
    if empty:
        heading.append(f"An answer with no result from: {', '.join(empty)}.")
    if found.suggestions:
        heading.append(f"Suggestions: {' | '.join(found.suggestions)}")
    return Result(
        summary,
        text="\n".join(heading),
        data={
            "query": query.text,
            "region": query.region,
            "language": found.language,
            "proxy": found.proxy,
            "results": rows,
            "answered_engines": found.answered,
            "empty_engines": empty,
            "unresponsive_engines": failed,
            "suggestions": found.suggestions,
        },
        items=[_line(row) for row in rows],
        items_field="results",
        subject=query.text,
    )
