"""One capture of a web archive in a file, with its text."""

from dataclasses import dataclass
from pathlib import Path

from lost_media_toolkit.client import files, state, terminal
from lost_media_toolkit.models.captures import (
    COMMON_CRAWL,
    TITLES,
    WAYBACK,
    Answer,
    Capture,
)
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
)
from lost_media_toolkit.models.timestamps import distance, in_period, iso
from lost_media_toolkit.services import archives, common_crawl, pages, wayback_machine

FIELDS = (
    "archive",
    "timestamp",
    "url",
    "status",
    "mime",
    "charset",
    "size",
    "truncated",
    "path",
    "text_path",
)


@dataclass(frozen=True)
class Got:
    """One capture in a file, with the fields that only its archive has."""

    archive: str
    timestamp: str
    url: str
    status: int | None
    mime: str
    charset: str | None
    size: int
    truncated: bool | None
    path: Path
    text_path: Path | None
    extra: dict[str, object]
    declares_charset: bool

    def as_data(self) -> dict[str, object]:
        """Give the shared fields, then the fields of the archive."""
        text_path = None if self.text_path is None else str(self.text_path)
        data = {name: getattr(self, name) for name in FIELDS}
        return {
            **data,
            "timestamp": iso(self.timestamp),
            "path": str(self.path),
            "text_path": text_path,
            **self.extra,
        }


@dataclass(frozen=True)
class Target:
    """Where one capture goes: the address for the name of the file, and the options."""

    url: str
    out: Path | None = None
    text: bool = False

    def check(self) -> None:
        """Stop when the file of --out, or the file with its text, has no place."""
        files.check_out(self.out)
        if self.out is not None and self.text:
            files.check_out(pages.text_beside(self.out.resolve()))


@dataclass(frozen=True)
class _Facts:
    timestamp: str
    url: str
    status: int | None
    content_type: str
    truncated: bool | None
    extra: dict[str, object]


def _of_wayback(saved: wayback_machine.Saved) -> _Facts:
    playback = wayback_machine.playback_url(saved.timestamp, saved.url)
    return _Facts(
        saved.timestamp,
        saved.url,
        saved.status,
        saved.content_type,
        None,
        {"playback_url": playback},
    )


def _write_record(row: Capture, part: Path) -> _Facts:
    record = common_crawl.body(row)
    part.write_bytes(record.body)
    if row.extra["redirect"]:
        terminal.warn(
            f"the capture at {iso(row.timestamp)} is a redirect to "
            f"{row.extra['redirect']}, and the file is not the page of that address."
        )
    if record.truncated:
        terminal.warn(
            f"the crawler kept only the start of the body at {iso(row.timestamp)}."
        )
    return _Facts(
        row.timestamp,
        row.url,
        record.status,
        record.content_type,
        record.truncated,
        {"crawl": row.extra["crawl"], "format": record.format},
    )


def _record_or(
    saved: wayback_machine.Saved | None, row: Capture, part: Path
) -> _Facts | None:
    """Write a record, or keep the capture of the other archive when it fails."""
    try:
        return _write_record(row, part)
    except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
        if saved is None:
            raise
        terminal.warn(f"the record at {iso(row.timestamp)} failed: {error.message}")
        return None


def _finish(archive: str, part: Path, facts: _Facts, target: Target) -> Got:
    """Move the bytes to the result file, and write their text when asked."""
    body = part.read_bytes()
    kind, url, out = facts.content_type, target.url, target.out
    path = files.result_path(archive, url, pages.extension(kind), out=out)
    state.replace(part, path)
    text_path = (
        pages.write_text(archive, url, path, kind, out=out) if target.text else None
    )
    return Got(
        archive=archive,
        timestamp=facts.timestamp,
        url=facts.url,
        status=facts.status,
        mime=pages.mime_type(kind),
        charset=pages.charset_of(body, kind),
        size=len(body),
        truncated=facts.truncated,
        path=path,
        text_path=text_path,
        extra=facts.extra,
        declares_charset=pages.declares_charset(body, kind),
    )


def save(row: Capture) -> Got | None:
    """Write the body of one capture of a list to a file of the investigation."""
    with files.part_file() as part:
        if row.archive == COMMON_CRAWL:
            facts = _write_record(row, part)
        else:
            saved = wayback_machine.body(row, part)
            if saved is None:
                return None
            facts = _of_wayback(saved)
        return _finish(row.archive, part, facts, Target(row.url))


def get(
    target: Target,
    requested: str,
    selected: tuple[str, ...],
    crawls: tuple[str, ...],
) -> tuple[Got | None, dict[str, Answer]]:
    """Write the capture that is nearest to a time, and tell what each archive did.

    Common Crawl comes only when the Wayback Machine has no capture in the period of
    the time, hides the site or fails.
    """
    target.check()
    asked: dict[str, Answer] = {}
    url = target.url
    saved = row = None
    with files.part_file(target.out) as part:
        if WAYBACK in selected:
            saved, asked[WAYBACK] = wayback_machine.nearest(url, requested, part)
        is_near = saved is not None and in_period(saved.timestamp, requested)
        if COMMON_CRAWL in selected and not is_near:
            row, asked[COMMON_CRAWL] = common_crawl.nearest(url, requested, crawls)
        failure = archives.failure_of(asked, only=saved is None and row is None)
        if failure is not None:
            raise failure
        archives.warn_problems(asked)
        got = None
        facts = None
        if row is not None and (
            saved is None
            or distance(row.timestamp, requested) < distance(saved.timestamp, requested)
        ):
            facts = _record_or(saved, row, part)
        if facts is not None:
            got = _finish(COMMON_CRAWL, part, facts, target)
            if WAYBACK in asked:
                terminal.warn(f"the capture is from {TITLES[COMMON_CRAWL]}.")
        elif saved is not None:
            got = _finish(WAYBACK, part, _of_wayback(saved), target)
            if saved.note is not None:
                terminal.warn(saved.note)
    if got is not None and not in_period(got.timestamp, requested):
        terminal.warn(
            f"the capture at {iso(got.timestamp)} is not at the requested time "
            f"{iso(requested)}: the distance is {distance(got.timestamp, requested)}."
        )
    return got, {name: asked.get(name) or Answer("not_asked") for name in TITLES}
