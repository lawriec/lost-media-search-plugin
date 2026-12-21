"""One record of a crawl file: ARC or WARC, with the HTTP response that it holds.

The crawls of 2008 to 2012 are ARC, and the later crawls are WARC.
"""

import io
import zlib
from dataclasses import dataclass

from warcio.archiveiterator import ArchiveIterator
from warcio.exceptions import ArchiveLoadFailed

from lost_media_toolkit.models.errors import ServiceFailedError

DATA_HOST = "data.commoncrawl.org"
GZIP = 31
WARC = b"WARC/"


@dataclass(frozen=True)
class Record:
    """The HTTP response that one record holds."""

    format: str
    status: int | None
    content_type: str
    body: bytes
    truncated: bool


def _unreadable(detail: str) -> ServiceFailedError:
    message = f"{DATA_HOST} gave a record that the command cannot read: {detail}."
    return ServiceFailedError(
        message,
        not_done="the command wrote no file.",
        next_step="try again later, or get another capture.",
        code="bad_answer",
    )


def parse(raw: bytes) -> Record:
    """Read one gzipped record, and give its HTTP status, type and body.

    A record is truncated when it says so, or when its body is shorter than its
    Content-Length and has no Content-Encoding, because an ARC record has no
    field for truncation.
    """
    try:
        start = zlib.decompressobj(wbits=GZIP).decompress(raw, len(WARC))
        record = next(iter(ArchiveIterator(io.BytesIO(raw), arc2warc=True)), None)
        headers = None if record is None else record.http_headers
        if record is None or headers is None:
            detail = "the record holds no HTTP response"
            raise _unreadable(detail)
        body = record.content_stream().read()
    except (ArchiveLoadFailed, OSError, EOFError, zlib.error) as error:
        raise _unreadable(str(error)) from error
    declared = headers.get_header("Content-Length") or ""
    short = declared.isdigit() and int(declared) > len(body)
    encoded = headers.get_header("Content-Encoding") is not None
    status = headers.get_statuscode() or ""
    return Record(
        format="warc" if start == WARC else "arc",
        status=int(status) if status.isdigit() else None,
        content_type=headers.get_header("Content-Type") or "",
        body=body,
        truncated=bool(record.rec_headers.get_header("WARC-Truncated"))
        or (short and not encoded),
    )
