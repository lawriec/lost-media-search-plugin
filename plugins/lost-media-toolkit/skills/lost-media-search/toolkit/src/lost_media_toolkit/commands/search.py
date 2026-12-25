"""The command `lmt search`: a paid web search for one query."""

import inspect
from typing import Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import investigation_option
from lost_media_toolkit.commands.search_options import (
    SearchOptions,
    given,
    has_period,
    question,
    with_options,
)
from lost_media_toolkit.commands.search_text import (
    NO_PROOF,
    row_line,
    short_fields,
    warn_of_dates,
)
from lost_media_toolkit.models import config
from lost_media_toolkit.models.results import Result, Shown, sentence
from lost_media_toolkit.models.search import NEWS, Found, Query
from lost_media_toolkit.models.site_sets import SITE_SETS
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import kagi, ledger

SHOWN_ROWS = 20
EXAMPLES = (
    """lmt search '"Pinwheel" Nickelodeon' --to 2011""",
    "lmt search 'clockman' --site reddit.com/r/lostmedia",
    """lmt search '"Nickelodeon" schedule' --filetype pdf --from 2005 --to 2010""",
)


def _with_examples_and_sets[F](func: F) -> F:
    """Put the examples after the paragraph on the query, and the sets at the end."""
    parts = inspect.cleandoc(func.__doc__ or "").split("\n\n")
    lines = "\n".join(f"  {example}" for example in EXAMPLES)
    examples = f"Examples:\n\n\b\n{lines}"
    sets = [
        f"{name}, {each.description}: {', '.join(each.hosts)}."
        for name, each in SITE_SETS.items()
    ]
    func.__doc__ = "\n\n".join([*parts[:2], examples, *parts[2:], *sets])
    return func


@output.command("search", short_help="Search the web with filters. It costs money.")
@click.argument("query")
@with_options
@investigation_option
@_with_examples_and_sets
def search(**options: Unpack[SearchOptions]) -> Result:
    """Search the web.

    Put QUERY in single quotation marks, because the double ones are a part of
    the query. In QUERY, "exact phrase" keeps the words together, -word removes
    each page with the word, and intitle:word wants the word in the title. Each
    other filter is an option.

    The output has the first 20 results, with at most 300 characters of each
    snippet. The file that it names has all of them, with the full snippets.

    results gives the title, url, snippet, date and language of each page.
    A video also has its duration in seconds, its channel and its views, and a podcast
    its duration.
    An image has no snippet: image gives the address and the size of a copy, and
    the page in url has the original.
    With --kind web, videos and archived give the videos and the archived pages
    that the search also found. channels gives the channels for videos, and the
    shows for podcasts.
    date is the day when the page was made or changed, and it can be null.

    --from and --to include their year, month or day. They use the date of the page,
    and not of the media, and they can remove a page with no known date.

    --region is a weak preference and not a filter, and it does not translate the
    query.

    The command needs KAGI_API_KEY. With no key it stops with no_key: use the web
    search of the harness.
    kagi_limit is the rate limit of the service or the spending cap of the account.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit.

    --site and --not-site take a host, which covers its subdomains, a part of a
    site, or a set. The service documents only a host for them, and a part of a site
    works. The sets:
    """
    query = question(options)
    config.require_kagi_key()
    book = ledger.of_investigation("search", options["investigation"])
    found = kagi.search(query, book)
    warn_of_dates(query)
    result = _result(query, options, found)
    result.folder = book.folder
    return result


def _causes(query: Query) -> list[str]:
    """Give each cause of an empty list that fits the query."""
    operators = query.operators
    causes = {
        "No page in the index has these exact words. Use fewer words, or another form "
        "of the title.": query.has_phrase,
        "The site is gone, or the index does not have it. Look in the web archives "
        "with `lmt archive`.": bool(query.sites) or "site" in operators,
        "The date filter can remove a page with no known date. Search with no date.": (
            has_period(query)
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


def _filters(query: Query, options: SearchOptions) -> str:
    """Give the filters of the options as text for the summary."""
    period = [
        f"{word} {day}"
        for word, day in (("from", query.first_day), ("to", query.last_day))
        if day is not None
    ]
    parts = {
        " ".join(period): bool(period),
        f"on {', '.join(given(options))}": bool(query.sites),
        f"not on {', '.join(dict.fromkeys(options['not_sites']))}": bool(
            query.not_sites
        ),
        f"of the type {query.file_type}": query.file_type is not None,
    }
    return "".join(f", {part}" for part, used in parts.items() if used)


def _result(query: Query, options: SearchOptions, found: Found) -> Result:
    """Give the first rows for stdout, and all rows for the file."""
    others = {
        "videos": ("video", found.videos),
        "archived": ("archived page", found.archived),
        "channels": ("channel", found.channels),
    }
    summary = f"{_count(len(found.results), 'result')} for '{query.text}'"
    summary = f"{summary}{_filters(query, options)}"
    also = [_count(len(rows), noun) for noun, rows in others.values() if rows]
    if also:
        summary = f"{summary}, and {' and '.join(also)}"
    facts = {
        "query": query.text,
        "kind": query.kind,
        "region": query.region,
        "since": options["since"] and iso(options["since"]),
        "until": options["until"] and iso(options["until"]),
        "site": list(given(options)),
        "not_site": list(dict.fromkeys(options["not_sites"])),
        "filetype": query.file_type,
        "page": query.page,
        "service": found.service,
    }
    heading, more = [f"{summary}:"], []
    if not found.results:
        heading = [f"{sentence(summary)}.", "Possible causes:"]
        heading += [f"- {cause}" for cause in _causes(query)]
    for noun, rows in others.values():
        if rows:
            more += [
                "",
                f"{noun.capitalize()}s:",
                *(row_line(r, full=True) for r in rows),
            ]
    first = found.results[:SHOWN_ROWS]
    groups = {"results": found.results, **{name: r for name, (_, r) in others.items()}}
    shown = Shown(
        lines=[row_line(row, full=False) for row in first],
        data={
            **facts,
            **{
                name: [short_fields(row) for row in rows]
                for name, rows in groups.items()
            },
            "results": [short_fields(row) for row in first],
        },
    )
    return Result(
        summary,
        text="\n".join(heading),
        data={
            **facts,
            **{name: [row.as_dict() for row in rows] for name, rows in groups.items()},
        },
        items=[row_line(row, full=True) for row in found.results],
        items_field="results",
        shown=shown if any(groups.values()) else None,
        more=more,
        subject=query.text,
        count=sum(map(len, groups.values())),
    )
