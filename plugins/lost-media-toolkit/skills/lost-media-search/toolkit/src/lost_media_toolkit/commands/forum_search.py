"""The command `lmt forum search`: `lmt search` with the community sites built in."""

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.output import count_text
from lost_media_toolkit.commands.params import (
    DAY,
    ListType,
    investigation_option,
    join,
)
from lost_media_toolkit.commands.search_options import SiteType, question
from lost_media_toolkit.commands.search_text import (
    NO_PROOF,
    row_line,
    short_fields,
    warn_of_dates,
)
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import Partial, SetupMissingError
from lost_media_toolkit.models.results import Result, Shown
from lost_media_toolkit.models.search import WEB, Row
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import community, ledger
from lost_media_toolkit.services.community import PLACES, SiteSearch

SHOWN_ROWS = 10
IS_SEARCH = "This is `lmt search` with the three community sites"
IS_LIMITED = "This is `lmt search` with a limit to community sites"
NOTE = f"These are at most {SHOWN_ROWS} results of each site. All of them are in"


class PlaceType(SiteType):
    """The short name of a community site, or a part of one."""

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the part of the web to search, or stop when no reader reads it."""
        place = PLACES.get(value.lower())
        if place is not None:
            return place
        if "." not in value:
            names = ", ".join(PLACES)
            self.fail(
                f"'{value}' is not one of {names}, and not a part of a site such as "
                "reddit.com/r/tipofmytongue.",
                param,
                ctx,
            )
        return super().convert(value, param, ctx)


class ForumSearchOptions(TypedDict):
    """The options of `lmt forum search`."""

    query: str
    site: tuple[str, ...]
    since: str | None
    until: str | None
    investigation: Path | None


@output.command("forum search", short_help="Find threads with a paid web search.")
@click.argument("query", metavar="WORDS")
@click.option(
    "--site",
    type=ListType(PlaceType()),
    multiple=True,
    callback=join,
    help="Search only this site: forum, fandom, reddit, or a part of a site such as "
    "reddit.com/r/tipofmytongue or spongebob.fandom.com/f. Each site is one paid "
    "call.  [default: forum,fandom,reddit]",
)
@click.option(
    "--from",
    "since",
    type=DAY,
    help="Only pages with a date from this year, month or day, such as 2005-06.",
)
@click.option(
    "--to",
    "until",
    type=DAY,
    help="Only pages with a date up to this year, month or day.",
)
@investigation_option
def search(**options: Unpack[ForumSearchOptions]) -> Result:
    """Find the threads of the community sites for WORDS.

    This is `lmt search` with the three community sites. It sends one paid call for
    each site, and nothing to the search of a site. The sites are
    forums.lostmediawiki.com, lostmediaarchive.fandom.com/f and
    reddit.com/r/lostmedia.

    Put WORDS in single quotation marks, because they take the syntax of lmt search,
    such as "exact phrase" and -word.

    groups has the site and the results of each search, and each result has the title,
    url, snippet, date and language. thread_url is the address for lmt forum thread, or
    null when the page is not a thread. The output has the first 10 results of each
    site, and the file that it names has all of them.

    The search finds only a part of the threads, so an empty list is no proof that no
    thread exists. Search also with other words.

    The command needs KAGI_API_KEY. With no key it stops with no_key: use the web
    search of the harness with site:, and lmt forum list with --match.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit before
    the first call. When one call fails, the groups of the others are the partial
    result, and not_read names the sites with no result.
    """
    places = _apart(options["site"] or tuple(PLACES.values()))
    for place in places:
        community.site_of(place)
    query = question(
        {
            **options,
            "site": places,
            "kind": WEB,
            "region": None,
            "page": 1,
            "not_sites": (),
            "file_type": None,
        }
    )
    try:
        config.require_kagi_key()
    except SetupMissingError as error:
        if error.code == "no_key":
            error.next_step = (
                "use the web search of the harness with site:, such as "
                f"'{query.text} site:{places[0]}'. For the forum and for Fandom, "
                "`lmt forum list <board> --match <words>` also finds the newest "
                "threads. The key is optional, and `lmt doctor` tells how to get one."
            )
        raise
    book = ledger.of_investigation("forum search", options["investigation"])
    searched = community.search(query, places, book)
    warn_of_dates(query)
    result = _result(options, searched)
    result.folder = book.folder
    if searched.failure is None:
        return result
    if searched.found:
        # The ledger can fail after the answer, and the error then has a paid result.
        paid = searched.failure.partial
        kept = output.partial("forum search", result)
        searched.failure.partial = Partial(
            result={**(kept.result or {}), **(paid.result or {})},
            files=kept.files,
            text="\n".join(filter(None, (kept.text, paid.text))),
        )
    raise searched.failure


def _apart(places: tuple[str, ...]) -> tuple[str, ...]:
    """Leave out a place that is a part of another one, because each one costs money."""
    known = {place.lower(): place for place in places}
    return tuple(
        place
        for folded, place in known.items()
        if not any(folded.startswith(f"{other}/") for other in known)
    )


def _lines(
    searched: SiteSearch, *, most: int | None = None, full: bool
) -> Iterator[str]:
    """Give one line for each site, and one for each of its results."""
    for place, rows in searched.found.items():
        yield f"{place}, {count_text(len(rows), 'result')}:"
        yield from (row_line(row, full=full) for row in rows[:most])


def _groups(
    searched: SiteSearch,
    fields: Callable[[Row], dict[str, object]],
    most: int | None = None,
) -> list[dict[str, Any]]:
    return [
        {
            "site": place,
            "results": [
                {**fields(row), "thread_url": community.thread_url(row.url)}
                for row in rows[:most]
            ],
        }
        for place, rows in searched.found.items()
    ]


def _result(options: ForumSearchOptions, searched: SiteSearch) -> Result:
    """Give the first results of each site for stdout, and all of them for the file."""
    facts = {
        "query": options["query"].strip(),
        "since": options["since"] and iso(options["since"]),
        "until": options["until"] and iso(options["until"]),
        "not_read": searched.not_read,
    }
    counts = [
        f"{count_text(len(rows), 'result')} on {place}"
        for place, rows in searched.found.items()
    ]
    count = sum(map(len, searched.found.values()))
    is_full = [*searched.found, *searched.not_read] == list(PLACES.values())
    kind = IS_SEARCH if is_full else IS_LIMITED
    summary = f"{', '.join(counts)} for '{facts['query']}'. {kind}"
    shown = Shown(
        lines=list(_lines(searched, most=SHOWN_ROWS, full=False)),
        data={**facts, "groups": _groups(searched, short_fields, SHOWN_ROWS)},
        note=NOTE,
    )
    is_empty = any(not rows for rows in searched.found.values())
    return Result(
        summary,
        text=summary,
        data={**facts, "groups": _groups(searched, Row.as_dict)},
        items=list(_lines(searched, full=True)),
        items_field="groups",
        shown=shown if count else None,
        last_line=NO_PROOF if is_empty else None,
        subject=str(facts["query"]),
        count=count,
    )
