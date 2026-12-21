"""The commands `lmt wayback` and `lmt commoncrawl`: the captures of a page."""

from collections.abc import Callable, Iterable
from pathlib import Path
from typing import TypedDict, Unpack

import click
from click.core import ParameterSource

from lost_media_toolkit import common_crawl, crawls, http, output, wayback_machine
from lost_media_toolkit.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.output import Check
from lost_media_toolkit.params import WAYBACK_TIMESTAMP, valid_timestamp

MATCH_TYPES = ("exact", "prefix", "host", "domain")
DEFAULT_LIMIT = 1000
TIMESTAMP_DIGITS = 14
WAYBACK_LIST_ONLY = (
    "since",
    "until",
    "match",
    "mime",
    "status",
    "collapse",
    "limit",
    "resume",
)
COMMONCRAWL_LIST_ONLY = ("since", "until", "match", "mime", "status", "limit")
GET_ONLY = ("text", "out")
CHECK_URL = "example.com"
WAYBACK_REMEDY = "Allow access to archive.org and web.archive.org."
COMMON_CRAWL_REMEDY = "Allow access to index.commoncrawl.org and data.commoncrawl.org."


class WaybackOptions(TypedDict):
    """The options of `lmt wayback`."""

    url: str
    since: str | None
    until: str | None
    match: str
    mime: str | None
    status: int | None
    collapse: str | None
    limit: int
    resume: str | None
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
    limit: int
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
                default=DEFAULT_LIMIT,
                show_default=True,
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
    "--resume",
    metavar="KEY",
    help="Continue a list from the resume key of the call before.",
)
@click.option(
    "--get",
    metavar="TS|latest",
    help="Get the bytes of the capture nearest to this timestamp.",
)
@_get_options
def wayback(**options: Unpack[WaybackOptions]) -> output.Result:
    """List the captures of a page in the Wayback Machine, or get one capture."""
    url, requested = options["url"], options["get"]
    if requested is not None:
        _refuse(WAYBACK_LIST_ONLY, "cannot go with --get")
        latest = requested == wayback_machine.LATEST
        digits = WAYBACK_TIMESTAMP.pattern.fullmatch(requested)
        if not latest and not (digits and valid_timestamp(requested)):
            message = f"'{requested}' is not a real timestamp or 'latest'."
            raise InvalidInputError(
                message,
                not_done="the command sent no request.",
                next_step="give a real date and time of 4 to 14 digits, "
                "from YYYY to YYYYMMDDhhmmss, or 'latest'.",
            )
        return wayback_machine.get_result(
            url, requested, text=options["text"], out=options["out"]
        )
    _refuse(GET_ONLY, "can only go with --get")
    _check_range(options["since"], options["until"])
    query = wayback_machine.Query(
        url=url,
        since=options["since"],
        until=options["until"],
        match=options["match"],
        mime=options["mime"],
        status=options["status"],
        collapse=options["collapse"],
        limit=options["limit"],
        resume=options["resume"],
    )
    with http.Client() as client:
        captures, resume = wayback_machine.list_captures(client, query)
    return wayback_machine.list_result(url, captures, resume)


def _refuse(names: Iterable[str], reason: str) -> None:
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


def _check_range(since: str | None, until: str | None) -> None:
    if since is not None and until is not None and _padded(since) > _padded(until):
        message = f"the first time {since} is after the last time {until}."
        raise InvalidInputError(
            message,
            not_done="the command sent no request.",
            next_step="give a --from that is before the --to.",
        )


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
def commoncrawl(**options: Unpack[CommonCrawlOptions]) -> output.Result:
    """List the captures of a page in the Common Crawl index, or get one record."""
    url, requested, ids = options["url"], options["get"], options["crawl"]
    since, until = options["since"], options["until"]
    if requested is not None:
        _refuse(COMMONCRAWL_LIST_ONLY, "cannot go with --get")
        if not valid_timestamp(requested):
            message = f"'{requested}' is not a real date and time."
            raise InvalidInputError(
                message,
                not_done="the command sent no request.",
                next_step="give a timestamp from YYYY to YYYYMMDDhhmmss.",
            )
        return common_crawl.get_result(
            url, requested, ids, text=options["text"], out=options["out"]
        )
    _refuse(GET_ONLY, "can only go with --get")
    if ids:
        _refuse(("since", "until"), "cannot go with --crawl")
    _check_range(
        None if since is None else str(since), None if until is None else str(until)
    )
    filters = common_crawl.Filters(options["match"], options["mime"], options["status"])
    with http.Client() as client:
        chosen = crawls.select(crawls.crawls(client), ids, since, until)
        found = common_crawl.search_crawls(
            client, chosen, url, filters, options["limit"]
        )
    return common_crawl.list_result(found)


def check_wayback() -> Check:
    """Ask the availability API and the CDX server about example.com."""
    try:
        with http.Client() as client:
            http.json_body(
                client.get(wayback_machine.AVAILABLE_URL, params={"url": CHECK_URL})
            )
            query = wayback_machine.Query(url=CHECK_URL, limit=1)
            wayback_machine.list_captures(client, query)
    except ToolkitError as error:
        return Check("Wayback", "fail", error.message, WAYBACK_REMEDY)
    return Check("Wayback", "ok", "the availability API and the CDX server answer.")


def check_common_crawl() -> Check:
    """Read the list of crawls, and ask the index of the newest crawl."""
    try:
        with http.Client() as client:
            newest = crawls.crawls(client)[-1]
            common_crawl.query(client, newest, CHECK_URL, common_crawl.Filters(), 1)
    except ToolkitError as error:
        return Check("Common Crawl", "fail", error.message, COMMON_CRAWL_REMEDY)
    return Check("Common Crawl", "ok", f"the index of {newest.id} answers.")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the Wayback Machine and Common Crawl for `lmt doctor`."""
    return [check_wayback, check_common_crawl]
