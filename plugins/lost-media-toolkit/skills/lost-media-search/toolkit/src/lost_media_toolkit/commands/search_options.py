"""The options of `lmt search`, and the query that they make."""

import re
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import TypedDict

import click

from lost_media_toolkit.commands.params import DAY
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.models.search import KINDS, WEB, Query
from lost_media_toolkit.models.site_sets import SITE_SETS
from lost_media_toolkit.models.timestamps import first_day, last_day
from lost_media_toolkit.services import ledger

MAX_PAGE = 10
DATES = {"before", "after"}
REGION_CHARACTERS = 2
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*://", re.IGNORECASE)
HOST = re.compile(r"\w[\w-]*(\.\w[\w-]*)+")
SPACE = re.compile(r"\s")
NO_SIGN = "because the service does not tell which of the two it obeys"
FILE_TYPE = re.compile(r"[a-z0-9]{1,10}")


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


class SiteType(click.ParamType):
    """A host, a part of a site such as a.org/films, or the name of a set of sites."""

    name = "SITE"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the set, or the site with no scheme and no www, or stop."""
        if value in SITE_SETS:
            return value
        host, slash, path = SCHEME.sub("", value).rstrip("/").partition("/")
        host = host.lower().removeprefix("www.")
        if not HOST.fullmatch(host) or SPACE.search(path):
            sets = ", ".join(SITE_SETS)
            message = (
                f"'{value}' is not a site, such as reddit.com or "
                f"reddit.com/r/lostmedia, and not one of the sets {sets}. Give the "
                "option again for each site."
            )
            self.fail(message, param, ctx)
        return f"{host}{slash}{path}"


class FileTypeType(click.ParamType):
    """The extension of a file, in small letters and with no dot."""

    name = "TYPE"

    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> str:
        """Give the type, or stop with a usage error."""
        file_type = value.lower().removeprefix(".")
        if not FILE_TYPE.fullmatch(file_type):
            self.fail(f"'{value}' is not a type of file, such as pdf.", param, ctx)
        return file_type


class SearchOptions(TypedDict):
    """The options of `lmt search`. `sites` is a second name of `site` for one set."""

    query: str
    kind: str
    region: str | None
    page: int
    since: str | None
    until: str | None
    site: tuple[str, ...]
    not_sites: tuple[str, ...]
    file_type: str | None
    sites: str | None
    investigation: Path | None


OPTIONS = (
    click.option(
        "--kind",
        type=click.Choice(KINDS),
        default=WEB,
        show_default=True,
        help="The kind of result.",
    ),
    click.option(
        "--region",
        type=RegionType(),
        help="Prefer one country, by its ISO 3166-1 code of two letters, such as jp.",
    ),
    click.option(
        "--page",
        type=click.IntRange(1, MAX_PAGE),
        default=1,
        show_default=True,
        metavar="N",
        help=f"The page of results, from 1 to {MAX_PAGE}. Each page is one more paid "
        "call.",
    ),
    click.option(
        "--from",
        "since",
        type=DAY,
        help="Only pages with a date from this year, month or day, such as 2005, "
        "2005-06 or 2005-06-01.",
    ),
    click.option(
        "--to",
        "until",
        type=DAY,
        help="Only pages with a date up to this year, month or day.",
    ),
    click.option(
        "--site",
        type=SiteType(),
        multiple=True,
        help="Search only this site, such as reddit.com, a part of it, such as "
        "reddit.com/r/lostmedia, or a set of sites. Give the option again for one "
        "more.",
    ),
    click.option(
        "--not-site",
        "not_sites",
        type=SiteType(),
        multiple=True,
        help="Give no result from this site, part of a site or set. Give the option "
        "again for one more.",
    ),
    click.option(
        "--filetype",
        "file_type",
        type=FileTypeType(),
        help="Only files of this type, such as pdf.",
    ),
    click.option("--sites", type=click.Choice(tuple(SITE_SETS)), hidden=True),
)


def with_options[F: Callable[..., Result]](func: F) -> F:
    """Add the options to the command, in this order in its help."""
    for option in reversed(OPTIONS):
        func = option(func)
    return func


def _has_days(query: Query) -> bool:
    return query.first_day is not None or query.last_day is not None


def has_period(query: Query) -> bool:
    """Tell if an option or an operator of the query filters by the date of a page."""
    return bool(query.operators & DATES) or _has_days(query)


def given(options: SearchOptions) -> tuple[str, ...]:
    """Give each site and each set that limits the search, as the user gave it."""
    return tuple(dict.fromkeys((*options["site"], *filter(None, [options["sites"]]))))


def _hosts(names: Iterable[str]) -> tuple[str, ...]:
    """Give each site, and each host of a set, one time."""
    hosts = [
        host
        for name in names
        for host in (SITE_SETS[name].hosts if name in SITE_SETS else (name,))
    ]
    return tuple(dict.fromkeys(hosts))


def _twice(query: Query) -> None:
    """Stop when an option and an operator of the query give the same filter."""
    if "site" in query.operators and (
        query.sites or query.not_sites or query.file_type
    ):
        message = (
            "the query has site:, and the service can ignore it in a search with "
            "--site, --not-site or --filetype."
        )
        raise InvalidInputError(
            message,
            not_done=ledger.NOTHING_SENT,
            next_step="take site: out of the query and give the site with --site.",
            code="two_site_filters",
        )
    days = ("--from and --to", "the period", "two_date_filters", _has_days(query))
    file_type = ("--filetype", "the type of file", "two_type_filters", query.file_type)
    filters = {"before": days, "after": days, "filetype": file_type}
    for operator in sorted(query.operators & set(filters)):
        option, thing, code, with_option = filters[operator]
        if with_option:
            message = (
                f"the query has {operator}:, which is a second filter for {thing}, "
                f"next to {option}."
            )
            raise InvalidInputError(
                message,
                not_done=ledger.NOTHING_SENT,
                next_step=f"take {operator}: out of the query and give {thing} only "
                f"with {option}, {NO_SIGN}.",
                code=code,
            )


def question(options: SearchOptions) -> Query:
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
    since, until = options["since"], options["until"]
    query = Query(
        text=text,
        kind=options["kind"],
        region=options["region"],
        page=options["page"],
        sites=_hosts(given(options)),
        not_sites=_hosts(options["not_sites"]),
        file_type=options["file_type"],
        first_day=first_day(since) if since else None,
        last_day=last_day(until) if until else None,
    )
    if query.first_day and query.last_day and query.first_day > query.last_day:
        message = (
            f"the first day {query.first_day} is after the last day {query.last_day}."
        )
        raise InvalidInputError(
            message,
            not_done=ledger.NOTHING_SENT,
            next_step="give a --from that is before the --to.",
        )
    both = sorted(set(query.sites) & set(query.not_sites))
    if both:
        message = f"{', '.join(both)} is in --site and in --not-site."
        raise InvalidInputError(
            message,
            not_done=ledger.NOTHING_SENT,
            next_step="give a site to only one of the two options.",
        )
    _twice(query)
    return query
