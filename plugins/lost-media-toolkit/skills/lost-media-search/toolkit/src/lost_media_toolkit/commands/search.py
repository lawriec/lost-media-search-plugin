"""The command `lmt search`: a paid web search for one query."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import investigation_option
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result, Shown, sentence
from lost_media_toolkit.models.search import KINDS, NEWS, WEB, Found, Query, Row
from lost_media_toolkit.models.site_sets import SITE_SETS
from lost_media_toolkit.services import kagi, ledger

SHOWN_ROWS = 20
SHORT_SNIPPET = 300
MAX_PAGE = 10
DATE_CHARACTERS = len("2026-12-21")
DATES = {"before", "after"}
REGION_CHARACTERS = 2
NO_PROOF = (
    "The service gives no reason, so an empty list does not prove that no page exists."
)


class RegionType(click.ParamType):
    """The code of a country in ISO 3166-1, with two letters, as capital letters."""

    name = "CODE"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the code, or stop with a usage error."""
        code = value.upper()
        if code == "UK":
            self.fail("the code of the United Kingdom is gb.", param, ctx)
        if len(code) != REGION_CHARACTERS or not (code.isascii() and code.isalpha()):
            message = f"'{value}' is not a country code of two letters, such as jp."
            self.fail(message, param, ctx)
        return code


class SearchOptions(TypedDict):
    """The options of `lmt search`."""

    query: str
    kind: str
    region: str | None
    page: int
    sites: str | None
    investigation: Path | None


def _with_sets[F](func: F) -> F:
    """Add each set of sites with its hosts to the help."""
    sets = "\n\n".join(
        f"{name}, {each.description}: {', '.join(each.hosts)}."
        for name, each in SITE_SETS.items()
    )
    func.__doc__ = f"{func.__doc__}\n{sets}\n"
    return func


@output.command("search", short_help="Search the web with operators. It costs money.")
@click.argument("query")
@click.option(
    "--kind",
    type=click.Choice(KINDS),
    default=WEB,
    show_default=True,
    help="The kind of result.",
)
@click.option(
    "--region",
    type=RegionType(),
    help="Prefer one country, by its ISO 3166-1 code of two letters, such as jp.",
)
@click.option(
    "--page",
    type=click.IntRange(1, MAX_PAGE),
    default=1,
    show_default=True,
    metavar="N",
    help=f"The page of results, from 1 to {MAX_PAGE}. Each page is one more paid call.",
)
@click.option(
    "--sites",
    type=click.Choice(tuple(SITE_SETS)),
    help="Search only in one set of sites.",
)
@investigation_option
@_with_sets
def search(**options: Unpack[SearchOptions]) -> Result:
    """Search the web with the operators of your query.

    Put QUERY in single quotation marks, because the double ones are a part of
    the query.

    The output has the first 20 results, with at most 300 characters of each
    snippet. The file that it names has all of them, with the full snippets.

    results gives the title, url, snippet, date and language of each page.
    A video also has its duration, channel and views, and a podcast its duration.
    An image has no snippet: image gives the address and the size of a copy, and
    the page in url has the original.
    With --kind web, videos and archived give the videos and the archived pages
    that the search also found. channels gives the channels for videos, and the
    shows for podcasts.
    date is the day when the page was made or changed, and it can be null.

    --region is a weak preference and not a filter, and it does not translate the
    query.

    The command needs KAGI_API_KEY. With no key it stops with no_key: use the web
    search of the harness.
    kagi_limit is the rate limit of the service or the spending cap of the account.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit.

    --sites takes one of these sets, and a host covers its subdomains:
    """
    query = _query(options)
    config.require_kagi_key()
    book = ledger.of_investigation("search", options["investigation"])
    found = kagi.search(query, book)
    if query.operators & DATES:
        terminal.warn(
            "a date filter can remove pages with no known date, and the media can "
            "have another date than its page. Search also with no date."
        )
    result = _result(query, options["sites"], found)
    result.folder = book.folder
    return result


def _query(options: SearchOptions) -> Query:
    """Give the query, or stop when its parts do not go together."""
    text = options["query"].strip()
    if not text:
        message = "the query is empty."
        raise InvalidInputError(
            message,
            not_done=ledger.NOTHING_SENT,
            next_step="give a query, for example `lmt search 'lost media'`.",
            code="no_query",
        )
    name = options["sites"]
    query = Query(
        text=text,
        kind=options["kind"],
        region=options["region"],
        page=options["page"],
        sites=SITE_SETS[name].hosts if name else (),
    )
    if name and "site" in query.operators:
        message = f"the query has site:, and --sites {name} is a second limit."
        raise InvalidInputError(
            message,
            not_done=ledger.NOTHING_SENT,
            next_step="use one of the two, because the service obeys only the set.",
            code="two_site_filters",
        )
    return query


def _short(row: Row) -> dict[str, object]:
    """Give the fields of a row with a snippet that is not too long for stdout."""
    fields = row.as_dict()
    if row.snippet and "snippet" in fields:
        fields["snippet"] = _cut(row.snippet)
    return fields


def _cut(snippet: str) -> str:
    if len(snippet) <= SHORT_SNIPPET:
        return snippet
    return f"{snippet[: SHORT_SNIPPET - 1].rstrip()}…"


def _line(row: Row, *, full: bool) -> str:
    snippet = " ".join((row.snippet or "").split())
    parts = (
        " ".join(row.title.split()),
        row.url,
        (row.date or "")[:DATE_CHARACTERS],
        row.facts.get("duration"),
        row.facts.get("channel"),
        snippet if full else _cut(snippet),
    )
    return " | ".join(str(part) for part in parts if part)


def _causes(query: Query) -> list[str]:
    """Give each cause of an empty list that fits the query."""
    operators = query.operators
    causes = {
        "No page in the index has these exact words. Use fewer words, or another form "
        "of the title.": query.has_phrase,
        "The site is gone, or the index does not have it. Look in the web archives "
        "with `lmt archive`.": bool(query.sites) or "site" in operators,
        "The date filter can remove a page with no known date. Search with no date.": (
            bool(operators & DATES)
        ),
        "inurl: and intitle: make a very short list. Put the word into the query with "
        "no operator.": bool(operators & {"inurl", "intitle"}),
        "The kind news gave few results in the tests. Use --kind web.": (
            query.kind == NEWS
        ),
        "The page before this one was the last one.": query.page > 1,
    }
    return [
        *(cause for cause, fits in causes.items() if fits),
        NO_PROOF,
    ]


def _count(number: int, noun: str) -> str:
    return f"{number or 'no'} {noun}{'' if number == 1 else 's'}"


def _result(query: Query, sites: str | None, found: Found) -> Result:
    """Give the first rows for stdout, and all rows for the file."""
    others = {
        "videos": ("video", found.videos),
        "archived": ("archived page", found.archived),
        "channels": ("channel", found.channels),
    }
    summary = f"{_count(len(found.results), 'result')} for '{query.text}'"
    also = [_count(len(rows), noun) for noun, rows in others.values() if rows]
    if also:
        summary = f"{summary}, and {' and '.join(also)}"
    facts = {
        "query": query.text,
        "kind": query.kind,
        "region": query.region,
        "sites": sites,
        "page": query.page,
        "service": found.service,
    }
    heading, more = [f"{summary}:"], []
    if not found.results:
        heading = [f"{sentence(summary)}.", "Possible causes:"]
        heading += [f"- {cause}" for cause in _causes(query)]
    for noun, rows in others.values():
        if rows:
            more += ["", f"{noun.capitalize()}s:", *(_line(r, full=True) for r in rows)]
    first = found.results[:SHOWN_ROWS]
    groups = {"results": found.results, **{name: r for name, (_, r) in others.items()}}
    shown = Shown(
        lines=[_line(row, full=False) for row in first],
        data={
            **facts,
            **{name: [_short(row) for row in rows] for name, rows in groups.items()},
            "results": [_short(row) for row in first],
        },
    )
    return Result(
        summary,
        text="\n".join(heading),
        data={
            **facts,
            **{name: [row.as_dict() for row in rows] for name, rows in groups.items()},
        },
        items=[_line(row, full=True) for row in found.results],
        items_field="results",
        shown=shown if any(groups.values()) else None,
        more=more,
        subject=query.text,
    )
