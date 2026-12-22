"""The command `lmt wayback`: the captures of a page in the Wayback Machine."""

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
from lost_media_toolkit.services import pages, wayback_machine

LIST_ONLY = (
    "since",
    "until",
    "match",
    "mime",
    "status",
    "collapse",
    "limit",
    "resume",
)
GET_ONLY = ("text", "out")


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


@output.command("wayback")
@click.argument("url")
@click.option(
    "--from",
    "since",
    type=WAYBACK_TIMESTAMP,
    help="The first time, such as 1999 or 200306.",
)
@click.option(
    "--to",
    "until",
    type=WAYBACK_TIMESTAMP,
    help="The last time, such as 1999 or 200306.",
)
@archive_options
@click.option(
    "--collapse",
    type=click.Choice(("urlkey", "digest")),
    help="urlkey gives the first capture of each URL. digest gives one capture "
    "for each change of the content.",
)
@click.option(
    "--resume",
    metavar="KEY",
    help="Continue a list from the resume key of the call before.",
)
@click.option(
    "--get",
    metavar="TS|latest",
    help="Get the capture nearest to this timestamp, or the newest one.",
)
@get_options
def wayback(**options: Unpack[WaybackOptions]) -> Result:
    """List the captures of a page in the Wayback Machine, or get one capture.

    Give URL with no http:// and no www., because the archive then finds each
    form of the address.
    A timestamp has 4 to 14 digits, from YYYY to YYYYMMDDhhmmss.

    The list has the fields timestamp, original, mimetype, statuscode, digest
    and length of each capture, and --json adds the playback_url of each
    capture.
    The mimetype warc/revisit means that the content did not change.
    When there are more captures than --limit, the result gives resume_key.

    --get writes the original bytes of one capture to files/, with no toolbar
    of the archive, also of a warc/revisit capture.
    It follows a redirect capture to its target, and warnings name the two.
    A warning gives the distance when the capture is not from the time that
    you asked for.

    The command waits between its requests, also when several copies run.

    The error code site_excluded means that the archive shows no capture of
    this site, and that a retry does not help.
    """
    url, requested = options["url"], options["get"]
    if requested is not None:
        refuse(LIST_ONLY, "cannot go with --get")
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
        return get_result(url, requested, text=options["text"], out=options["out"])
    refuse(GET_ONLY, "can only go with --get")
    check_range(options["since"], options["until"])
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
    return list_result(url, *wayback_machine.captures(query))


def list_result(url: str, captures: list[dict[str, str]], resume: str | None) -> Result:
    """Give the result of a list, with the resume key when there are more."""
    data: dict[str, object] = {
        "url": url,
        "count": len(captures),
        "captures": captures,
        "resume_key": resume,
    }
    if not captures:
        summary = f"no captures of {url}"
        return Result(summary, text=f"{summary} in the Wayback Machine.", data=data)
    noun = "capture" if len(captures) == 1 else "captures"
    summary = f"{len(captures)} {noun} of {url}"
    heading = [f"{summary} in the Wayback Machine:"]
    if resume is not None:
        more = f"There are more captures: add --resume {resume} to get the next part."
        summary = f"{summary}. {more}"
        heading.append(more)
    return Result(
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


def get_result(url: str, requested: str, *, text: bool, out: Path | None) -> Result:
    """Write the capture nearest to `requested` to a file, and give the result."""
    saved = wayback_machine.save(url, requested, text=text, out=out)
    if saved is None:
        summary = f"no capture of {url}"
        return Result(summary, text=f"{summary} in the Wayback Machine.")
    got, text_path = saved
    mime = pages.mime_type(got.content_type)
    data: dict[str, object] = {
        "requested": requested,
        "timestamp": got.timestamp,
        "original": got.original,
        "statuscode": got.statuscode,
        "mimetype": mime,
        "length": got.length,
        "path": str(got.path),
        "text_path": None if text_path is None else str(text_path),
    }
    detail = f"status {got.statuscode}, {mime}, {got.length} bytes"
    lines, files = output.saved(got.path, text_path)
    return Result(
        f"the capture of {url} at {got.timestamp} is in {got.path}",
        text="\n".join(
            [f"The capture of {url} at {got.timestamp} ({detail}) is in:", *lines]
        ),
        data=data,
        files=files,
    )
