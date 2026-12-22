"""The command `lmt commoncrawl`: the captures of a page in the Common Crawl index."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import (
    WAYBACK_TIMESTAMP,
    archive_options,
    check_range,
    get_options,
    refuse,
)
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.models.timestamps import valid_timestamp
from lost_media_toolkit.services import common_crawl, pages

LIST_ONLY = ("since", "until", "match", "mime", "status", "limit")
GET_ONLY = ("text", "out")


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
    "--crawl",
    multiple=True,
    metavar="ID",
    help="An ID such as CC-MAIN-2016-50. Search only this crawl. Repeat the option "
    "for more crawls. It does not go with --from and --to.",
)
@archive_options
@click.option(
    "--get",
    type=WAYBACK_TIMESTAMP,
    help="Get the record of the capture nearest to this timestamp.",
)
@get_options
def commoncrawl(**options: Unpack[CommonCrawlOptions]) -> Result:
    """List the captures of a page in the Common Crawl index, or get one record.

    Common Crawl has crawls of the web from 2008, with one index for each crawl.
    A search costs one or more requests for each crawl, and a year has up to 12
    crawls, so give the years or one crawl.

    The list gives the timestamp and the crawl of each capture, and --get with
    --crawl takes them.
    crawls_failed and crawls_not_searched name the crawls that gave no answer.

    --get writes the body of the record to files/.
    truncated is true when the crawler kept only the first part of the file.
    """
    url, requested, ids = options["url"], options["get"], options["crawl"]
    since, until = options["since"], options["until"]
    if requested is not None:
        refuse(LIST_ONLY, "cannot go with --get")
        if not valid_timestamp(requested):
            message = f"'{requested}' is not a real date and time."
            raise InvalidInputError(
                message,
                not_done="the command sent no request.",
                next_step="give a timestamp from YYYY to YYYYMMDDhhmmss.",
            )
        return get_result(url, requested, ids, text=options["text"], out=options["out"])
    refuse(GET_ONLY, "can only go with --get")
    if ids:
        refuse(("since", "until"), "cannot go with --crawl")
    check_range(
        None if since is None else str(since), None if until is None else str(until)
    )
    filters = common_crawl.Filters(options["match"], options["mime"], options["status"])
    found = common_crawl.search(url, ids, (since, until), filters, options["limit"])
    return list_result(found)


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def list_result(found: common_crawl.CrawlResults) -> Result:
    """Give the result of a search, or stop when each crawl failed."""
    if not found.searched:
        raise common_crawl.each_failed(found.failed)
    searched = _count(len(found.searched), "crawl")
    count = len(found.captures)
    summary = (
        f"{_count(count, 'capture')} of {found.url} in {searched}"
        if count
        else f"no captures of {found.url} in {searched}"
    )
    return Result(
        summary,
        text=f"{summary}:" if count else f"{summary}.",
        data=found.as_data(),
        items=[
            f"{row['crawl']} {row['timestamp']} {row['status']} {row['mime']} "
            f"{row['url']}"
            for row in found.captures
        ],
        items_field="captures",
        subject=found.url,
    )


def get_result(
    url: str, requested: str, ids: tuple[str, ...], *, text: bool, out: Path | None
) -> Result:
    """Write the body of the capture nearest to `requested`, and give the result."""
    chosen, saved = common_crawl.save(url, requested, ids, text=text, out=out)
    if saved is None:
        summary = f"no capture of {url} in {_count(len(chosen), 'crawl')}"
        return Result(summary, text=f"{summary}.")
    capture, record, path = saved.capture, saved.record, saved.path
    mime = pages.mime_type(record.content_type)
    data: dict[str, object] = {
        "crawl": capture["crawl"],
        "timestamp": capture["timestamp"],
        "url": capture["url"],
        "format": record.format,
        "status": record.status,
        "mime": mime,
        "charset": common_crawl.charset(record),
        "length": len(record.body),
        "truncated": record.truncated,
        "path": str(path),
        "text_path": None if saved.text_path is None else str(saved.text_path),
    }
    detail = (
        f"{record.format}, status {record.status}, {mime}, {len(record.body)} bytes"
    )
    heading = (
        f"The record of {capture['url']} at {capture['timestamp']} in "
        f"{capture['crawl']} ({detail}) is in:"
    )
    lines, files = output.saved(path, saved.text_path)
    return Result(
        f"the record of {url} at {capture['timestamp']} is in {path}",
        text="\n".join([heading, *lines]),
        data=data,
        files=files,
    )
