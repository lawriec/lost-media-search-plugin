"""Common Crawl: the list of crawls, the loop over their indexes, and one record."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from lost_media_toolkit.client import files, http, terminal
from lost_media_toolkit.models.errors import (
    Partial,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, service_problem
from lost_media_toolkit.models.timestamps import moment
from lost_media_toolkit.services import pages, records
from lost_media_toolkit.services.crawls import Crawl, crawls, select

DATA_URL = "https://data.commoncrawl.org/"
NOT_FOUND = 404
GET_LIMIT = 1000
FAILURES_IN_A_ROW = 3
TIMESTAMP_DIGITS = 14
CHECK_URL = "example.com"
HOSTS = "index.commoncrawl.org and data.commoncrawl.org"
INSTEAD = "Use `lmt wayback`."
LATER = (
    "The index often gives 504 for a short time, and `lmt commoncrawl` sends a "
    "request again by itself, so it can still work."
)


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

    The number of pages comes first. Then each query has a page number, because a
    query with no page can give 504 again and again where the same query with
    `page=0` passes.
    A 404 means that the page has no capture that agrees with the query. The
    index counts the pages before it uses the filters, and the captures of one
    address can start on the second page, so a later page can still have one.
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
    rows: list[dict[str, object]] = []
    for page in range(_pages(client, crawl, params)):
        wanted = {**params, "limit": limit - len(rows), "page": page}
        response = client.get(crawl.api, params=wanted)
        if response.status_code == NOT_FOUND:
            continue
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
            terminal.warn(
                f"{FAILURES_IN_A_ROW} crawls failed one after the other, so the "
                f"command did not search {', '.join(found.not_searched)}."
            )
            break
        terminal.progress(f"crawl {number} of {len(chosen)}: {crawl.id}")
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
            terminal.warn(f"the crawl {crawl.id} failed: {error.message}")
            continue
        in_a_row = 0
        found.searched.append(crawl.id)
        found.captures += rows
    return found


def search(
    url: str,
    ids: tuple[str, ...],
    years: tuple[int | None, int | None],
    filters: Filters,
    limit: int,
) -> CrawlResults:
    """Search the crawls that the user named, or else the crawls of the years."""
    since, until = years
    with http.Client() as client:
        chosen = select(crawls(client), ids, since, until)
        return search_crawls(client, chosen, url, filters, limit)


def find(
    client: http.Client, chosen: list[Crawl], url: str, requested: str
) -> dict[str, object] | None:
    """Give the capture of the exact URL that is nearest to `requested`, or None."""
    found = search_crawls(client, chosen, url, Filters(), GET_LIMIT)
    if not found.searched:
        raise each_failed(found.failed)
    target = moment(requested)
    return min(
        found.captures,
        key=lambda row: abs(moment(str(row["timestamp"])) - target),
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


@dataclass(frozen=True)
class Saved:
    """One record, with its body at `path` and its text at `text_path`."""

    capture: dict[str, object]
    record: records.Record
    path: Path
    text_path: Path | None


def save(
    url: str, requested: str, ids: tuple[str, ...], *, text: bool, out: Path | None
) -> tuple[list[Crawl], Saved | None]:
    """Write the body of the capture nearest to `requested`, and its text when asked.

    The crawls are the ones that the user named, or else the crawls of that year.
    Give the crawls that the search used, and the saved record or None.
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
            terminal.warn(f"Common Crawl has no crawl of {year}.")
        capture = find(client, chosen, url, requested) if chosen else None
        record = None if capture is None else fetch(client, capture)
    if capture is None or record is None:
        return chosen, None
    path = files.result_path(
        "commoncrawl", url, pages.extension(record.content_type), out=out
    )
    path.write_bytes(record.body)
    text_path = (
        pages.write_text("commoncrawl", url, path, record.content_type, out=out)
        if text
        else None
    )
    if record.truncated:
        terminal.warn("the crawler kept only the start of this body.")
    return chosen, Saved(capture, record, path, text_path)


def check_common_crawl() -> Check:
    """Ask the index of the newest crawl for the number of pages of one address.

    The list of crawls is one more request, when its cache is too old.
    """
    try:
        with http.Client(probe=True) as client:
            newest = crawls(client)[-1]
            _pages(client, newest, {"url": CHECK_URL, "output": "json"})
    except ToolkitError as error:
        return service_problem(
            "Common Crawl", error, hosts=HOSTS, instead=INSTEAD, later=LATER
        )
    detail = f"the index of {newest.id} answers. The check reads no saved page."
    return Check("Common Crawl", "ok", detail)


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the check of Common Crawl for `lmt doctor`."""
    return [check_common_crawl]
