"""The Wayback Machine: the CDX list of captures, and the bytes of one capture."""

import calendar
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import httpx

from lost_media_toolkit import http, output, pages
from lost_media_toolkit.errors import ServiceFailedError
from lost_media_toolkit.params import moment

CDX_URL = "https://web.archive.org/cdx/search/cdx"
AVAILABLE_URL = "https://archive.org/wayback/available"
FIELDS = ("timestamp", "original", "mimetype", "statuscode", "digest", "length")
LATEST = "latest"
SERVED = re.compile(r"/web/([0-9]{14})id_/(.+)$")
RESUME_ROWS = 2
NOT_FOUND = 404
ARCHIVED_STATUSES = tuple(range(400, 500))
TIMESTAMP_DIGITS = 14
CLOCK = ((8, 23), (10, 59), (12, 59))
RUNTIME_ERROR = "x-archive-wayback-runtime-error"
BLOCKED_SITE = "Blocked Site Error"
SITE_EXCLUDED = "site_excluded"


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


def _excluded(url: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"the Wayback Machine excludes the site of {url}: "
        f"web.archive.org gave '{BLOCKED_SITE}'.",
        not_done="the command got no captures, because the archive shows no "
        "capture of an excluded site.",
        next_step=f"a retry does not help. Search Common Crawl with "
        f"'lmt commoncrawl {url}', and search other web archives.",
        code=SITE_EXCLUDED,
    )


def _cdx(client: http.Client, url: str, params: http.Params) -> object:
    response = client.get(CDX_URL, params=params)
    if BLOCKED_SITE in response.headers.get(RUNTIME_ERROR, ""):
        raise _excluded(url)
    return http.json_body(response)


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
    rows, resume = _rows(_cdx(client, query.url, params))
    for row in rows:
        row["playback_url"] = playback_url(row["timestamp"], row["original"])
    return rows, resume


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
        output.warn(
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
    rows, _resume = _rows(_cdx(client, url, params))
    return rows[0].get("timestamp") if rows else None


def _inside(timestamp: str, requested: str) -> bool:
    return requested == LATEST or timestamp.startswith(requested)


def find(client: http.Client, url: str, requested: str) -> str | None:
    """Give the timestamp of the capture nearest to `requested`, or None.

    The availability API comes first.
    The CDX query is next, because the API can find nothing, for example for a
    URL with parentheses.
    The API gives only captures with status 200, and the nearest capture can be
    a redirect.
    So the CDX query also comes when the capture of the API is outside the
    requested time.
    """
    found = _available(client, url, requested)
    if found is not None and _inside(found, requested):
        return found
    return _closest(client, url, requested) or found


def _edge(requested: str, fill: str) -> datetime:
    """Give the first second (fill "0") or the last second (fill "9") of a period.

    The digits of a loose timestamp are a period, such as a year or a month.
    """
    digits = requested.ljust(TIMESTAMP_DIGITS, fill)
    year = int(digits[:4])
    month = min(max(int(digits[4:6]), 1), 12)
    day = min(max(int(digits[6:8]), 1), calendar.monthrange(year, month)[1])
    hour, minute, second = (min(int(digits[at : at + 2]), top) for at, top in CLOCK)
    return datetime(year, month, day, hour, minute, second, tzinfo=UTC)


def _warn_far(requested: str, timestamp: str) -> None:
    if not _inside(timestamp, requested):
        first, last = _edge(requested, "0"), _edge(requested, "9")
        time = moment(timestamp)
        distance = first - time if time < first else time - last
        output.warn(
            f"the capture at {timestamp} is not at the requested time "
            f"{requested}: the distance is {distance}."
        )


def _redirect(response: httpx.Response) -> str | None:
    """Name a redirect capture that the playback followed to another address.

    An archive redirect to the nearest capture has no Memento-Datetime header,
    but the capture of a redirect has one.
    """
    for step in response.history:
        served = SERVED.search(step.url.raw_path.decode())
        if served and "Memento-Datetime" in step.headers:
            moved_at, moved = served.groups()
            return (
                f"the capture of {moved} at {moved_at} is a redirect with status "
                f"{step.status_code}"
            )
    return None


def get(client: http.Client, url: str, requested: str, path: Path) -> Capture | None:
    """Write the original bytes of the capture nearest to `requested` to `path`.

    When the availability API and the CDX query fail, the playback URL with the
    requested time is the last step, because the archive redirects it to the
    nearest capture.
    A warning names a capture outside the requested time, and a redirect
    capture that the playback followed to another address, also when that
    address has no capture.
    Give None when there is no capture.
    """
    try:
        timestamp = find(client, url, requested)
    except ServiceFailedError as error:
        if error.code == SITE_EXCLUDED:
            raise
        output.warn(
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
    served = SERVED.search(response.url.raw_path.decode())
    timestamp, original = served.groups() if served else (timestamp, url)
    redirect = _redirect(response)
    if response.status_code == NOT_FOUND and "Memento-Datetime" not in response.headers:
        path.unlink()
        if redirect is not None:
            output.warn(
                f"{redirect} to {original}, and the archive has no capture of that "
                f"address. Search for {original} in other archives."
            )
        return None
    if redirect is not None:
        output.warn(
            f"{redirect}, so the file holds the capture of {original} at {timestamp}."
        )
    _warn_far(requested, timestamp)
    return Capture(
        timestamp=timestamp,
        original=original,
        statuscode=response.status_code,
        content_type=response.headers.get("Content-Type", ""),
        length=path.stat().st_size,
        path=path,
    )


def list_result(
    url: str, captures: list[dict[str, str]], resume: str | None
) -> output.Result:
    """Give the result of a list, with the resume key when there are more."""
    data: dict[str, object] = {
        "url": url,
        "count": len(captures),
        "captures": captures,
        "resume_key": resume,
    }
    if not captures:
        summary = f"no captures of {url}"
        return output.Result(
            summary, text=f"{summary} in the Wayback Machine.", data=data
        )
    noun = "capture" if len(captures) == 1 else "captures"
    summary = f"{len(captures)} {noun} of {url}"
    heading = [f"{summary} in the Wayback Machine:"]
    if resume is not None:
        more = f"There are more captures: add --resume {resume} to get the next part."
        summary = f"{summary}. {more}"
        heading.append(more)
    return output.Result(
        summary,
        text="\n".join(heading),
        data=data,
        items=[
            f"{row.get('timestamp')} {row.get('statuscode')} "
            f"{row.get('mimetype')} {row.get('original')}"
            for row in captures
        ],
        items_field="captures",
        subject=url,
    )


def get_result(
    url: str, requested: str, *, text: bool, out: Path | None
) -> output.Result:
    """Write the capture nearest to `requested` to a file, and give the result.

    The bytes go to a temporary file first, so that no capture and no error
    leave a file, and a file at `out` changes only when a capture arrives.
    """
    if out is None:
        target = output.result_path("wayback", url, "part")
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
        summary = f"no capture of {url}"
        return output.Result(summary, text=f"{summary} in the Wayback Machine.")
    path = out or output.result_path("wayback", url, pages.extension(got.content_type))
    target.replace(path)
    text_path = (
        pages.write_text("wayback", url, path, got.content_type, out=out)
        if text
        else None
    )
    mime = pages.mime_type(got.content_type)
    data: dict[str, object] = {
        "requested": requested,
        "timestamp": got.timestamp,
        "original": got.original,
        "statuscode": got.statuscode,
        "mimetype": mime,
        "length": got.length,
        "path": str(path),
        "text_path": None if text_path is None else str(text_path),
    }
    detail = f"status {got.statuscode}, {mime}, {got.length} bytes"
    lines, files = pages.saved(path, text_path)
    return output.Result(
        f"the capture of {url} at {got.timestamp} is in {path}",
        text="\n".join(
            [f"The capture of {url} at {got.timestamp} ({detail}) is in:", *lines]
        ),
        data=data,
        files=files,
    )
