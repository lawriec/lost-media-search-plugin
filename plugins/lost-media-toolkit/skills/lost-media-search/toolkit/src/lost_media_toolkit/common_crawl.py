"""Common Crawl: the list of crawls, the loop over their indexes, and one record."""

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import httpx

from lost_media_toolkit import http, output, pages, records
from lost_media_toolkit.crawls import Crawl, crawls, select
from lost_media_toolkit.errors import (
    Partial,
    RateLimitedError,
    ServiceFailedError,
)

DATA_URL = "https://data.commoncrawl.org/"
NOT_FOUND = 404
TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
TIMESTAMP_PADDING = "00000101000000"
GET_LIMIT = 1000
FAILURES_IN_A_ROW = 3
TIMESTAMP_DIGITS = 14


@dataclass(frozen=True)
class Filters:
    """The options of an index query."""

    match: str = "exact"
    mime: str | None = None
    status: int | None = None


@dataclass
class CrawlResults:
    """The captures of a loop over crawls, and the crawls that it used or missed."""

    url: str
    captures: list[dict[str, object]] = field(default_factory=list)
    searched: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    not_searched: list[str] = field(default_factory=list)

    def as_data(self) -> dict[str, object]:
        """Give the fields of the result."""
        return {
            "url": self.url,
            "crawls_searched": self.searched,
            "crawls_failed": self.failed,
            "crawls_not_searched": self.not_searched,
            "count": len(self.captures),
            "captures": self.captures,
        }


def _bad_answer(host: str, detail: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"{host} gave an answer that the command cannot read: {detail}.",
        not_done="the command got no data from this request.",
        next_step="try again later.",
        code="bad_answer",
    )


def _lines(response: httpx.Response, crawl: Crawl) -> list[dict[str, object]]:
    http.check_ok(response)
    rows: list[dict[str, object]] = []
    for text in response.text.splitlines():
        if not text.strip():
            continue
        try:
            row = json.loads(text)
        except ValueError as error:
            detail = "a line is not JSON"
            raise _bad_answer(response.url.host, detail) from error
        if not isinstance(row, dict):
            detail = "a line is not an object"
            raise _bad_answer(response.url.host, detail)
        rows.append(_capture(row, crawl, response.url.host))
    return rows


def _capture(row: dict[str, object], crawl: Crawl, host: str) -> dict[str, object]:
    timestamp, offset, length = (
        row.get(key) for key in ("timestamp", "offset", "length")
    )
    texts = [value for value in (timestamp, offset, length) if isinstance(value, str)]
    if (
        len(texts) != len(("timestamp", "offset", "length"))
        or not all(value.isdigit() for value in texts)
        or len(texts[0]) != TIMESTAMP_DIGITS
    ):
        detail = "a capture has no full timestamp, offset or length"
        raise _bad_answer(host, detail)
    return {
        "crawl": crawl.id,
        "timestamp": texts[0],
        "url": row.get("url"),
        "mime": row.get("mime"),
        "status": row.get("status"),
        "filename": row.get("filename"),
        "offset": int(texts[1]),
        "length": int(texts[2]),
    }


def _pages(client: http.Client, crawl: Crawl, params: http.Params) -> int:
    response = client.get(crawl.api, params={**params, "showNumPages": "true"})
    if response.status_code == NOT_FOUND:
        return 0
    data = http.json_body(response)
    count = data.get("pages") if isinstance(data, dict) else None
    if not isinstance(count, int):
        detail = "the number of pages is missing"
        raise _bad_answer(response.url.host, detail)
    return count


def query(
    client: http.Client, crawl: Crawl, url: str, filters: Filters, limit: int
) -> list[dict[str, object]]:
    """Give the captures of one crawl, a page of the index at a time.

    Each query has a page number, because a query with no page can give 504
    again and again where the same query with `page=0` passes.
    A 404 means that the crawl has no captures.
    """
    params: dict[str, str | int | list[str]] = {"url": url, "output": "json"}
    if filters.match != "exact":
        params["matchType"] = filters.match
    checks = [
        f"{name}:{value}"
        for name, value in (("mime", filters.mime), ("status", filters.status))
        if value is not None
    ]
    if checks:
        params["filter"] = checks
    count = 1 if filters.match == "exact" else _pages(client, crawl, params)
    rows: list[dict[str, object]] = []
    for page in range(count):
        wanted = {**params, "limit": limit - len(rows), "page": page}
        response = client.get(crawl.api, params=wanted)
        if response.status_code == NOT_FOUND:
            break
        rows += _lines(response, crawl)
        if len(rows) >= limit:
            break
    return rows[:limit]


def search_crawls(
    client: http.Client,
    chosen: list[Crawl],
    url: str,
    filters: Filters,
    limit: int,
) -> CrawlResults:
    """Search each crawl, the oldest first, until the limit is full.

    A crawl that fails is named, and the loop continues, but after 3 failures
    one after the other the loop stops and names the crawls that it missed,
    because an index that fails takes about 80 s for each crawl.
    At a rate limit, the error holds the captures of the crawls before.
    """
    found = CrawlResults(url)
    in_a_row = 0
    for number, crawl in enumerate(chosen, start=1):
        if len(found.captures) >= limit:
            break
        if in_a_row == FAILURES_IN_A_ROW:
            found.not_searched = [crawl.id for crawl in chosen[number - 1 :]]
            output.warn(
                f"{FAILURES_IN_A_ROW} crawls failed one after the other, so the "
                f"command did not search {', '.join(found.not_searched)}."
            )
            break
        output.progress(f"crawl {number} of {len(chosen)}: {crawl.id}")
        try:
            rows = query(client, crawl, url, filters, limit - len(found.captures))
        except RateLimitedError as error:
            error.partial = Partial(
                result=found.as_data(),
                text=f"The command stopped at the rate limit, after "
                f"{len(found.searched)} crawls.",
            )
            raise
        except ServiceFailedError as error:
            found.failed.append(crawl.id)
            in_a_row += 1
            output.warn(f"the crawl {crawl.id} failed: {error.message}")
            continue
        in_a_row = 0
        found.searched.append(crawl.id)
        found.captures += rows
    return found


def _moment(timestamp: str) -> datetime:
    padded = timestamp + TIMESTAMP_PADDING[len(timestamp) :]
    return datetime.strptime(padded, TIMESTAMP_FORMAT).replace(tzinfo=UTC)


def valid_timestamp(timestamp: str) -> bool:
    """Tell if a timestamp of 4 to 14 digits is a real date and time."""
    try:
        _moment(timestamp)
    except ValueError:
        return False
    return True


def find(
    client: http.Client, chosen: list[Crawl], url: str, requested: str
) -> dict[str, object] | None:
    """Give the capture of the exact URL that is nearest to `requested`, or None."""
    found = search_crawls(client, chosen, url, Filters(), GET_LIMIT)
    if not found.searched:
        raise each_failed(found.failed)
    target = _moment(requested)
    return min(
        found.captures,
        key=lambda row: abs(_moment(str(row["timestamp"])) - target),
        default=None,
    )


def each_failed(failed: list[str]) -> ServiceFailedError:
    """Give the error for a search where each crawl failed."""
    return ServiceFailedError(
        f"each crawl failed: {', '.join(failed)}.",
        not_done="the command got no captures.",
        next_step="try again later, or search fewer crawls with --crawl or --from.",
        code="each_crawl_failed",
    )


def fetch(client: http.Client, capture: dict[str, object]) -> records.Record:
    """Get one record with a Range request to data.commoncrawl.org.

    Anonymous S3 gives 403, so the request goes to the HTTPS host.
    A record of 2008 to 2012 is ARC, and a record of a later crawl is WARC.
    """
    offset, length = int(str(capture["offset"])), int(str(capture["length"]))
    response = client.get(
        f"{DATA_URL}{capture['filename']}",
        headers={"Range": f"bytes={offset}-{offset + length - 1}"},
    )
    return records.parse(http.check_ok(response).content)


def charset(record: records.Record) -> str | None:
    """Give the charset that decodes the body of a text record, or the declared one."""
    declared = pages.charset(record.content_type)
    if not pages.is_text(record.content_type):
        return declared
    return pages.decode(record.body, declared)[1]


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def list_result(found: CrawlResults) -> output.Result:
    """Give the result of a search, or stop when each crawl failed."""
    if not found.searched:
        raise each_failed(found.failed)
    crawls = _count(len(found.searched), "crawl")
    count = len(found.captures)
    summary = (
        f"{_count(count, 'capture')} of {found.url} in {crawls}"
        if count
        else f"no captures of {found.url} in {crawls}"
    )
    return output.Result(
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
) -> output.Result:
    """Write the body of the capture nearest to `requested`, and give the result.

    The crawls are the ones that the user named, or else the crawls of that year.
    """
    year = int(requested[:4])
    with http.Client() as client:
        every = crawls(client)
        chosen = (
            select(every, ids, None, None)
            if ids
            else [crawl for crawl in every if crawl.overlaps(year, year)]
        )
        if not chosen:
            output.warn(f"Common Crawl has no crawl of {year}.")
        capture = find(client, chosen, url, requested) if chosen else None
        record = None if capture is None else fetch(client, capture)
    if capture is None or record is None:
        summary = f"no capture of {url} in {_count(len(chosen), 'crawl')}"
        return output.Result(summary, text=f"{summary}.")
    path = output.result_path(
        "commoncrawl", url, pages.extension(record.content_type), out=out
    )
    path.write_bytes(record.body)
    text_path = (
        pages.write_text("commoncrawl", url, path, record.content_type, out=out)
        if text
        else None
    )
    if record.truncated:
        output.warn("the crawler kept only the start of this body.")
    mime = pages.mime_type(record.content_type)
    data: dict[str, object] = {
        "crawl": capture["crawl"],
        "timestamp": capture["timestamp"],
        "url": capture["url"],
        "format": record.format,
        "status": record.status,
        "mime": mime,
        "charset": charset(record),
        "length": len(record.body),
        "truncated": record.truncated,
        "path": str(path),
        "text_path": None if text_path is None else str(text_path),
    }
    detail = (
        f"{record.format}, status {record.status}, {mime}, {len(record.body)} bytes"
    )
    heading = (
        f"The record of {capture['url']} at {capture['timestamp']} in "
        f"{capture['crawl']} ({detail}) is in:"
    )
    lines, files = pages.saved(path, text_path)
    return output.Result(
        f"the record of {url} at {capture['timestamp']} is in {path}",
        text="\n".join([heading, *lines]),
        data=data,
        files=files,
    )
