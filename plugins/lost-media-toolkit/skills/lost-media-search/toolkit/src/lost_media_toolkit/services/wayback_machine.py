"""The Wayback Machine: the CDX list of captures, and the bytes of one capture."""

import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

from lost_media_toolkit.client import files, http, terminal
from lost_media_toolkit.models.errors import ServiceFailedError, ToolkitError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import pages

CDX_URL = "https://web.archive.org/cdx/search/cdx"
AVAILABLE_URL = "https://archive.org/wayback/available"
FIELDS = ("timestamp", "original", "mimetype", "statuscode", "digest", "length")
LATEST = "latest"
SERVED = re.compile(r"/web/([0-9]{14})id_/(.+)$")
RESUME_ROWS = 2
NOT_FOUND = 404
ARCHIVED_STATUSES = tuple(range(400, 500))
CHECK_URL = "example.com"
REMEDY = "Allow access to archive.org and web.archive.org."


@dataclass(frozen=True)
class Query:
    """The options of one CDX list."""

    url: str
    since: str | None = None
    until: str | None = None
    match: str = "exact"
    mime: str | None = None
    status: int | None = None
    collapse: str | None = None
    limit: int = 1000
    resume: str | None = None


@dataclass(frozen=True)
class Capture:
    """The bytes of one capture, written to `path`."""

    timestamp: str
    original: str
    statuscode: int
    content_type: str
    length: int
    path: Path


def playback_url(timestamp: str, original: str) -> str:
    """Give the URL of the original bytes of a capture, with no Wayback toolbar."""
    return f"https://web.archive.org/web/{timestamp}id_/{original}"


def _bad_answer(detail: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"web.archive.org gave an answer that the command cannot read: {detail}.",
        not_done="the command got no captures from this request.",
        next_step="try again later.",
        code="bad_answer",
    )


def _table(data: object) -> list[list[str]]:
    if not isinstance(data, list):
        detail = "not a list"
        raise _bad_answer(detail)
    table: list[list[str]] = []
    for row in data:
        if not isinstance(row, list) or not all(isinstance(cell, str) for cell in row):
            detail = "a row is not a list of text"
            raise _bad_answer(detail)
        table.append([str(cell) for cell in row])
    return table


def _rows(data: object) -> tuple[list[dict[str, str]], str | None]:
    table = _table(data)
    resume = None
    end = table[-RESUME_ROWS:]
    if len(end) == RESUME_ROWS and end[0] == [] and end[1]:
        resume = end[1][0]
        table = table[:-RESUME_ROWS]
    if not table:
        return [], resume
    header, *rows = table
    return [dict(zip(header, row, strict=False)) for row in rows], resume


def list_captures(
    client: http.Client, query: Query
) -> tuple[list[dict[str, str]], str | None]:
    """Give the captures of a CDX query, and the resume key when there are more."""
    params: dict[str, str | int | list[str]] = {
        "url": query.url,
        "output": "json",
        "fl": ",".join(FIELDS),
        "limit": query.limit,
        "showResumeKey": "true",
    }
    optional = {
        "matchType": None if query.match == "exact" else query.match,
        "from": query.since,
        "to": query.until,
        "collapse": query.collapse,
        "resumeKey": query.resume,
    }
    params.update({key: value for key, value in optional.items() if value})
    filters = [
        f"{name}:{value}"
        for name, value in (("mimetype", query.mime), ("statuscode", query.status))
        if value is not None
    ]
    if filters:
        params["filter"] = filters
    rows, resume = _rows(http.json_body(client.get(CDX_URL, params=params)))
    for row in rows:
        row["playback_url"] = playback_url(row["timestamp"], row["original"])
    return rows, resume


def captures(query: Query) -> tuple[list[dict[str, str]], str | None]:
    """Give the captures of a CDX query, and the resume key when there are more."""
    with http.Client() as client:
        return list_captures(client, query)


def _dig(data: object, *keys: str) -> object:
    for key in keys:
        data = data.get(key) if isinstance(data, dict) else None
    return data


def _available(client: http.Client, url: str, requested: str) -> str | None:
    params = (
        {"url": url} if requested == LATEST else {"url": url, "timestamp": requested}
    )
    try:
        data = http.json_body(client.get(AVAILABLE_URL, params=params))
    except ServiceFailedError as error:
        terminal.warn(
            f"the availability API failed, so the CDX server is next: {error.message}"
        )
        return None
    if _dig(data, "archived_snapshots", "closest", "available") is not True:
        return None
    timestamp = _dig(data, "archived_snapshots", "closest", "timestamp")
    return timestamp if isinstance(timestamp, str) else None


def _closest(client: http.Client, url: str, requested: str) -> str | None:
    params: dict[str, str | int | list[str]] = {
        "url": url,
        "output": "json",
        "fl": "timestamp",
    }
    if requested == LATEST:
        params["limit"] = -1
    else:
        params.update({"sort": "closest", "closest": requested, "limit": 1})
    rows, _resume = _rows(http.json_body(client.get(CDX_URL, params=params)))
    return rows[0].get("timestamp") if rows else None


def find(client: http.Client, url: str, requested: str) -> str | None:
    """Give the timestamp of the capture nearest to `requested`, or None.

    The availability API comes first, and the CDX query is next, because the
    API can find nothing, for example for a URL with parentheses.
    """
    return _available(client, url, requested) or _closest(client, url, requested)


def get(client: http.Client, url: str, requested: str, path: Path) -> Capture | None:
    """Write the original bytes of the capture nearest to `requested` to `path`.

    When the availability API and the CDX query fail, the playback URL with the
    requested time is the last step, because the archive redirects it to the
    nearest capture.
    Give None when there is no capture.
    """
    try:
        timestamp = find(client, url, requested)
    except ServiceFailedError as error:
        terminal.warn(
            f"the CDX server failed, so the command asks for the capture "
            f"directly: {error.message}"
        )
        timestamp = (
            datetime.now(UTC).strftime("%Y%m%d%H%M%S")
            if requested == LATEST
            else requested
        )
    if timestamp is None:
        return None
    response = client.download(
        playback_url(timestamp, url), path, allow=ARCHIVED_STATUSES
    )
    if response.status_code == NOT_FOUND and "Memento-Datetime" not in response.headers:
        path.unlink()
        return None
    served = SERVED.search(response.url.raw_path.decode())
    timestamp, original = served.groups() if served else (timestamp, url)
    return Capture(
        timestamp=timestamp,
        original=original,
        statuscode=response.status_code,
        content_type=response.headers.get("Content-Type", ""),
        length=path.stat().st_size,
        path=path,
    )


def save(
    url: str, requested: str, *, text: bool, out: Path | None
) -> tuple[Capture, Path | None] | None:
    """Write the capture nearest to `requested` to a file, and its text when asked.

    The bytes go to a temporary file first, so that no capture and no error
    leave a file, and a file at `out` changes only when a capture arrives.
    Give the capture at its final path and the path of its text, or None when
    there is no capture.
    """
    if out is None:
        target = files.result_path("wayback", url, "part")
    else:
        out = out.resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        target = out.with_name(f".{out.name}.part")
    try:
        with http.Client() as client:
            got = get(client, url, requested, target)
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    if got is None:
        target.unlink(missing_ok=True)
        return None
    path = out or files.result_path("wayback", url, pages.extension(got.content_type))
    target.replace(path)
    text_path = (
        pages.write_text("wayback", url, path, got.content_type, out=out)
        if text
        else None
    )
    return replace(got, path=path), text_path


def check_wayback() -> Check:
    """Ask the availability API and the CDX server about example.com."""
    try:
        with http.Client() as client:
            http.json_body(client.get(AVAILABLE_URL, params={"url": CHECK_URL}))
            list_captures(client, Query(url=CHECK_URL, limit=1))
    except ToolkitError as error:
        return Check("Wayback", "fail", error.message, REMEDY)
    return Check("Wayback", "ok", "the availability API and the CDX server answer.")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the check of the Wayback Machine for `lmt doctor`."""
    return [check_wayback]
