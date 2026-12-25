"""The Wayback Machine: the CDX list of captures, and the bytes of one capture."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import (
    BY_ADDRESS,
    WAYBACK,
    Answer,
    Capture,
    Collector,
    Question,
    State,
)
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem
from lost_media_toolkit.models.timestamps import LATEST, in_period, iso

CDX_URL = "https://web.archive.org/cdx/search/cdx"
AVAILABLE_URL = "https://archive.org/wayback/available"
FIELDS = (
    "urlkey",
    "timestamp",
    "original",
    "mimetype",
    "statuscode",
    "digest",
    "length",
)
SERVED = re.compile(r"/web/([0-9]{14})id_/(.+)$")
RESUME_ROWS = 2
NOT_FOUND = 404
ARCHIVED_STATUSES = tuple(range(400, 500))
NO_VALUE = "-"
RUNTIME_ERROR = "x-archive-wayback-runtime-error"
BLOCKED_SITE = "Blocked Site Error"
SITE_EXCLUDED = "site_excluded"
CHECK_URL = "example.com"
HOSTS = "archive.org and web.archive.org"
INSTEAD = "Use `lmt archive` with `--in commoncrawl`, which has other captures."
LATER = "Try `lmt archive` again after some minutes."


@dataclass(frozen=True)
class Saved:
    """The facts of one capture in a file. `note` is a warning for its user."""

    timestamp: str
    url: str
    status: int
    content_type: str
    note: str | None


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
        next_step="a retry does not help. Common Crawl can have captures: "
        f'`lmt archive list "{url}" --in commoncrawl`. So can the other web archives '
        "that list captures, such as the UK Web Archive, Archive-It, Arquivo.pt, "
        "and Library and Archives Canada, and archive.today for single pages.",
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
    if any(len(row) != len(header) for row in rows):
        detail = "a row has another number of cells"
        raise _bad_answer(detail)
    return [dict(zip(header, row, strict=True)) for row in rows], resume


def _number(text: str) -> int | None:
    return int(text) if text.isdigit() else None


def _capture(row: dict[str, str]) -> Capture:
    timestamp, url = row["timestamp"], row["original"]
    return Capture(
        archive=WAYBACK,
        key=row["urlkey"],
        timestamp=timestamp,
        url=url,
        mime=row["mimetype"],
        status=_number(row["statuscode"]),
        digest=None if row["digest"] == NO_VALUE else row["digest"],
        record_size=_number(row["length"]),
        extra={"playback_url": playback_url(timestamp, url)},
    )


def _filters(question: Question) -> list[str]:
    """Give the filters of the CDX server, which are patterns for the full field.

    The URL key has small letters, and its parameters are in another order than in
    the address, so a parameter can come after the extension.
    """
    filters = []
    if question.mime is not None:
        filters.append(f"mimetype:{re.escape(question.mime)}")
    if question.status is not None:
        filters.append(f"statuscode:{question.status}")
    if question.extensions:
        either = "|".join(map(re.escape, question.extensions))
        filters.append(rf"urlkey:.*\.({either})([?&].*)?")
    if question.word is not None:
        word = question.word.lower()
        forms = {re.escape(word), re.escape(quote(word).lower())}
        filters.append(rf"urlkey:[^)]*\).*({'|'.join(sorted(forms))}).*")
    return filters


def list_captures(
    client: http.Client, question: Question, lines: int, resume: str | None = None
) -> tuple[list[Capture], str | None]:
    """Give the captures of one CDX query, and the resume key when there are more."""
    params: dict[str, str | int | list[str]] = {
        "url": question.url,
        "output": "json",
        "fl": ",".join(FIELDS),
        "limit": lines,
        "showResumeKey": "true",
    }
    # The server compares only the digests of lines that are next to each other, and
    # these can be different addresses when the match is not exact.
    is_exact = question.match == "exact"
    collapses = is_exact or question.collapse == BY_ADDRESS
    optional = {
        "matchType": "" if is_exact else question.match,
        "from": question.since or "",
        "to": question.until or "",
        "collapse": (question.collapse or "") if collapses else "",
        "resumeKey": resume or "",
    }
    params.update({key: value for key, value in optional.items() if value})
    filters = _filters(question)
    if filters:
        params["filter"] = filters
    rows, more = _rows(_cdx(client, question.url, params))
    return [_capture(row) for row in rows], more


def ask(
    question: Question,
    collector: Collector,
    place: dict[str, Any] | None,
    lines: int,
) -> Answer:
    """Read one part of the captures, which starts at the resume key in `place`."""
    resume = place["resume"] if place is not None else None
    try:
        with http.Client() as client:
            rows, more = list_captures(client, question, lines, resume)
    except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
        answer = _failed(error)
        if answer.state == "failed":
            answer.place = {"resume": resume}
        return answer
    for row in rows:
        collector.offer(row)
    if more is None:
        return Answer(count=collector.count)
    return Answer("more", count=collector.count, place={"resume": more})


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
    rows, _resume = _rows(_cdx(client, url, params))
    return rows[0].get("timestamp") if rows else None


def find(client: http.Client, url: str, requested: str) -> str | None:
    """Give the timestamp of the capture nearest to `requested`, or None.

    The availability API comes first.
    The CDX query is next, because the API can find nothing, for example for a
    URL with parentheses.
    The API gives only captures with status 200, and the nearest capture can be
    a redirect.
    So the CDX query also comes when the capture of the API is outside the
    requested period.
    """
    found = _available(client, url, requested)
    if found is not None and in_period(found, requested):
        return found
    return _closest(client, url, requested) or found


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
                f"the capture of {moved} at {iso(moved_at)} is a redirect with status "
                f"{step.status_code}"
            )
    return None


def download(client: http.Client, url: str, time: str, path: Path) -> Saved | None:
    """Write the original bytes of the capture at `time` to `path`.

    The archive goes to the nearest capture when there is none at that time. The
    notes name a redirect capture that the playback followed to another address.
    Give None when there is no capture, and a warning when the reason is a redirect
    to an address with no capture.
    """
    response = client.download(playback_url(time, url), path, allow=ARCHIVED_STATUSES)
    served = SERVED.search(response.url.raw_path.decode())
    timestamp, original = served.groups() if served else (time, url)
    redirect = _redirect(response)
    if response.is_client_error and "Memento-Datetime" not in response.headers:
        if BLOCKED_SITE in response.headers.get(RUNTIME_ERROR, ""):
            raise _excluded(original)
        http.check_ok(response, allow=(NOT_FOUND,))
        if redirect is not None:
            terminal.warn(
                f"{redirect} to {original}, and the archive has no capture of that "
                f"address. Search for {original} in other archives."
            )
        return None
    note = (
        f"{redirect}, so the file holds the capture of {original} at {iso(timestamp)}."
        if redirect is not None
        else None
    )
    return Saved(
        timestamp=timestamp,
        url=original,
        status=response.status_code,
        content_type=response.headers.get("Content-Type", ""),
        note=note,
    )


def _get(url: str, requested: str, path: Path) -> Saved | None:
    """Write the original bytes of the capture nearest to `requested` to `path`.

    When the availability API and the CDX query fail, the playback URL with the
    requested time is the last step, because the archive redirects it to the
    nearest capture. Give None when there is no capture.
    """
    with http.Client() as client:
        try:
            timestamp = find(client, url, requested)
        except ServiceFailedError as error:
            if error.code == SITE_EXCLUDED:
                raise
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
        return download(client, url, timestamp, path)


def _failed(error: ToolkitError) -> Answer:
    state: State = "excluded" if error.code == SITE_EXCLUDED else "failed"
    return Answer(state, error=error, nothing=True)


def nearest(url: str, requested: str, path: Path) -> tuple[Saved | None, Answer]:
    """Write the capture nearest to a time to `path`, and tell what the archive did."""
    try:
        saved = _get(url, requested, path)
    except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
        return None, _failed(error)
    return saved, Answer(count=0 if saved is None else 1)


def body(row: Capture, path: Path) -> Saved | None:
    """Write the original bytes of one capture of a list to `path`."""
    with http.Client() as client:
        return download(client, row.url, row.timestamp, path)


def check_wayback() -> Check:
    """Ask the availability API and the CDX server about example.com."""
    try:
        with http.Client(probe=True) as client:
            http.json_body(client.get(AVAILABLE_URL, params={"url": CHECK_URL}))
            list_captures(client, Question(CHECK_URL), 1)
    except ToolkitError as error:
        return service_problem(
            "Wayback", error, hosts=HOSTS, instead=INSTEAD, later=LATER
        )
    return Check("Wayback", "ok", "the availability API and the CDX server answer.")


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of the Wayback Machine for `lmt doctor`."""
    return [DoctorCheck(("Wayback",), check_wayback)]
