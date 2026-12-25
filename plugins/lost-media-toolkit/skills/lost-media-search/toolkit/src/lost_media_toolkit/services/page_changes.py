"""How one page changed: captures over a period, each compared with the one before."""

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.models.captures import Answer, Capture, Question
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.timestamps import first_second, iso
from lost_media_toolkit.services import archived_page, archives, pages

GOOD = 200
EXAMPLES = 5
# The same link with another scheme, with `www.` or with `:80` is no change.
SITE_FORM = re.compile(r"https?://(?:www\d*\.)?([^/:?]+)(?::(?:80|443))?(?=[/?]|$)")
KINDS = ("links_added", "links_removed", "lines_added", "lines_removed")
COMMAND = "archive changes"


@dataclass(frozen=True)
class _Page:
    """The links and the text lines of one capture in a file.

    `links` has the address of each link by its form with no scheme. `charset` is None
    when the bytes are ASCII, which many charsets decode.
    """

    row: Capture
    got: archived_page.Got
    links: dict[str, str]
    lines: frozenset[str]
    charset: str | None


@dataclass
class Changes:
    """The versions of a page, and what the command did not compare."""

    question: Question
    answers: dict[str, Answer]
    captures: int = 0
    different_digests: int = 0
    compared: int = 0
    left_out: int = 0
    no_difference: int = 0
    longest_gap: dict[str, str] | None = None
    versions: list[dict[str, Any]] = field(default_factory=list)
    files: list[Path] = field(default_factory=list)
    failure: ToolkitError | None = None


def choose(rows: list[Capture], most: int) -> list[Capture]:
    """Take the first row, the last one, and others at equal distances in time."""
    if len(rows) <= most:
        return rows
    times = [first_second(row.timestamp) for row in rows]
    step = (times[-1] - times[0]) / (most - 1)
    chosen = {0, len(rows) - 1}
    for number in range(1, most - 1):
        target = times[0] + number * step
        free = (at for at in range(len(rows)) if at not in chosen)
        chosen.add(min(free, key=lambda at: abs(times[at] - target)))
    return [rows[at] for at in sorted(chosen)]


def _different(rows: Iterable[Capture]) -> list[Capture]:
    """Give the first capture of each digest over the archives, in the order of time."""
    seen: set[str] = set()
    kept = []
    for row in sorted(rows, key=lambda row: row.timestamp):
        if row.digest is not None:
            if row.digest in seen:
                continue
            seen.add(row.digest)
        kept.append(row)
    return kept


def _is_text(rows: list[Capture]) -> bool:
    kinds = Counter(pages.is_text(row.mime or "text/html") for row in rows)
    return kinds[True] >= kinds[False]


def _read(row: Capture, before: str | None) -> _Page | None:
    """Get one capture, or give a warning and None when it has no text.

    `before` is the charset of the captures before it, or None when they do not show it.
    """
    time = iso(row.timestamp)
    got = archived_page.save(row)
    if got is None:
        terminal.warn(f"the archive has no body for the capture at {time}.")
        return None
    if got.status not in {GOOD, None}:
        # Two crawls of 2015 give no status in their index, and only the record has it.
        got.path.unlink()
        terminal.warn(f"the capture at {time} has the status {got.status}.")
        return None
    body = got.path.read_bytes()
    charset = got.charset
    if not got.declares_charset and not body.isascii():
        if got.truncated is True:
            body = pages.with_no_cut_character(body)
        charset = pages.charset_after(body, before) or charset
    page = pages.page_of(body, got.mime, charset, got.url)
    if page is None:
        got.path.unlink()
        terminal.warn(f"the capture at {time} is {got.mime}, and not text.")
        return None
    forms = {SITE_FORM.sub(r"\1", link, count=1): link for link in sorted(page.links)}
    known = None if body.isascii() else charset
    return _Page(row, got, forms, frozenset(page.text.splitlines()), known)


def _pages(chosen: list[Capture]) -> tuple[list[_Page], ToolkitError | None]:
    """Get the captures, and stop at a rate limit, which the next one also meets."""
    read: list[_Page] = []
    failure: ToolkitError | None = None
    charset: str | None = None
    for number, row in enumerate(chosen, start=1):
        time = iso(row.timestamp)
        terminal.progress(f"capture {number} of {len(chosen)}: {time}")
        try:
            page = _read(row, charset)
        except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
            failure = error
            terminal.warn(f"the capture at {time} failed: {error.message}")
            if isinstance(error, ServiceFailedError):
                continue
            break
        if page is not None:
            read.append(page)
            charset = page.charset or charset
    return read, failure


def _version(row: Capture) -> dict[str, Any]:
    return {
        "archive": row.archive,
        "crawl": row.extra.get("crawl"),
        "timestamp": iso(row.timestamp),
        "url": row.url,
        "digest": row.digest,
        "path": None,
        "truncated": None,
        **dict.fromkeys(KINDS),
        "diff_path": None,
    }


def _difference(before: _Page, page: _Page) -> dict[str, list[str]]:
    sets = (
        {page.links[form] for form in page.links.keys() - before.links.keys()},
        {before.links[form] for form in before.links.keys() - page.links.keys()},
        page.lines - before.lines,
        before.lines - page.lines,
    )
    return {kind: sorted(values) for kind, values in zip(KINDS, sets, strict=True)}


def _write_difference(
    url: str, before: _Page, page: _Page, found: dict[str, list[str]]
) -> Path:
    first, last = iso(before.row.timestamp), iso(page.row.timestamp)
    head = f"The changes of {url} from {first} to {last}"
    parts = [
        f"{kind.replace('_', ' ')}: {len(values)}\n"
        + "".join(f"{'+' if 'added' in kind else '-'} {value}\n" for value in values)
        for kind, values in found.items()
    ]
    text = "\n".join([f"{head}\n", *parts])
    return files.write_result(COMMAND, f"{url} difference", "txt", file_text(text))


def _compare(changes: Changes, read: list[_Page], different: list[Capture]) -> None:
    gaps = []
    for number, page in enumerate(read):
        version = {
            **_version(page.row),
            "path": str(page.got.path),
            "truncated": page.got.truncated,
        }
        changes.files.append(page.got.path)
        if number:
            before = read[number - 1]
            period = (before.row.timestamp, page.row.timestamp)
            if any(period[0] < row.timestamp < period[1] for row in different):
                gaps.append(period)
            found = _difference(before, page)
            if not any(found.values()):
                changes.no_difference += 1
                continue
            path = _write_difference(changes.question.url, before, page, found)
            changes.files.append(path)
            version["diff_path"] = str(path)
            version |= {
                kind: {"count": len(values), "examples": values[:EXAMPLES]}
                for kind, values in found.items()
            }
        changes.versions.append(version)
    if gaps:
        since, until = max(
            gaps, key=lambda gap: first_second(gap[1]) - first_second(gap[0])
        )
        changes.longest_gap = {"since": iso(since), "until": iso(until)}


def changes_of(
    question: Question, selected: tuple[str, ...], most: int, max_crawls: int | None
) -> Changes:
    """Compare at most `most` captures with status 200 of the period.

    A redirect, an error page and a check for a browser have their own digest, so
    without the status they look like a change.
    """
    part = archives.list_all(replace(question, status=GOOD), selected, max_crawls)
    different = _different(part.rows)
    changes = Changes(
        question,
        part.answers,
        captures=len(part.rows),
        different_digests=len(different),
        failure=part.failure,
    )
    if not different or part.failure is not None:
        return changes
    if not _is_text(different):
        changes.versions = [_version(row) for row in different]
        return changes
    chosen = choose(different, most)
    read, failure = _pages(chosen)
    if not read and failure is not None:
        changes.failure = failure
        return changes
    changes.compared = len(read)
    changes.left_out = len(different) - len(read)
    _compare(changes, read, different)
    return changes
