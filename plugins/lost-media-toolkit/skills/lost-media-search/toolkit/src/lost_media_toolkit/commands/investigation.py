"""The commands `lmt init` and `lmt check-stop`: the folder and its entry file."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import files
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH, folder_option
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import investigation, stop_check

DECIDE = (
    "do each open part that you can do alone, and then write the true state. Do not "
    "change a line only to make this list empty. An avenue that is done in part is "
    "`working`. When you continue the work, make the line `Reason of the stop` empty "
    "again. An open avenue agrees with a stop for the full target or for a probable "
    "find. It also agrees when the depth leaves the avenue out. You decide, because "
    "this command does not know if the reason is true. It does not judge the leads, "
    "and it does not read the plan and the search log."
)
LOOK_FURTHER = (
    "make sure that the reason is true, and that no avenue has an open part, because "
    "this command knows only some words for it. Look also at each step of the plan, "
    "which it does not read. The total of the downloads counts each byte of a media "
    "file from the network, also of a stream and of a sample."
)
OPEN_STEPS = (
    "For each open lead and each open entry below, make sure that you cannot do the "
    "step alone by another route. This is a list to read, and no point:"
)
NO_LONG_RUN = (
    "when the user looks for media that the public cannot get now, send the message "
    "of the alignment, and give no report before the brief. Give the report only for a "
    "task that needs no brief. When the user approved a brief, write its depth "
    "into `### Depth` and the state of the investigation into `## State`, and run "
    "this command again."
)


class InitOptions(TypedDict):
    """The options of `lmt init`."""

    name: str
    parent: Path


@output.command("init", short_help="Make the folder of a new investigation.")
@click.argument("name")
@click.option(
    "--in",
    "parent",
    type=PATH,
    default=Path(),
    show_default="the current folder",
    metavar="DIR",
    help="Make the folder in this folder.",
)
def init(**options: Unpack[InitOptions]) -> Result:
    """Make the folder of a new investigation, with its entry file INVESTIGATION.md."""
    folder, slug = investigation.make(options["name"], options["parent"])
    entry = folder / files.ENTRY_FILE
    next_step = (
        f"write the brief in {entry} after the alignment with the user. "
        "Read that file before you write in it, and keep its headings and the lines "
        f"of its state. Run each lmt command in {folder}.\n"
        "Keep records also when there is no brief. Write each finding, each contact "
        f"and each step for the user into {files.ENTRY_FILE}. "
        f"Write one line into {investigation.LOG_FILE} for each search and each "
        "command that gets a page, in this form:\n"
        f"{investigation.log_form()}"
    )
    return Result(
        summary=f"made the investigation folder {folder}",
        text=f"Made the investigation folder {folder}.\nNext: {next_step}",
        data={"path": str(folder), "slug": slug, "next": next_step},
        files=[entry],
    )


class CheckStopOptions(TypedDict):
    """The options of `lmt check-stop`."""

    investigation: Path | None


@output.command("check-stop", short_help="Compare INVESTIGATION.md with a stop.")
@folder_option("")
def check_stop(**options: Unpack[CheckStopOptions]) -> Result:
    """Name what in INVESTIGATION.md does not agree with a stop of the work alone.

    Run it before each stop. It reads the states of the avenues with their entries
    for the user, the reason of the stop, and the total of the downloads. It is an
    aid: it changes no file, and the agent decides if the stop is correct.

    Result: brief is false when the file has no approved depth, and then the command
    checks nothing. points, not_read, open_leads and open_entries have line and text.
    not_read names the parts that the command could not read. open_leads and
    open_entries are a list to read, and no point. With points, the exit code is also 0.
    """
    folder = files.require_investigation(
        options["investigation"], not_done="the command checked nothing."
    )
    entry = folder / files.ENTRY_FILE
    files.require_file(entry, not_done="the command checked nothing.")
    found = stop_check.read(entry)
    count = len(found.points)
    if not found.brief:
        summary = f"{entry} has no brief with an approved depth, so this is no long run"
        next_step = NO_LONG_RUN
    elif count:
        verb = "does" if count == 1 else "do"
        points = output.count_text(count, "point")
        summary = f"{points} in {entry} {verb} not agree with a stop"
        next_step = DECIDE
    else:
        summary = f"the command found nothing in {entry} that is against a stop"
        next_step = LOOK_FURTHER
    unread = [f"- {each}" for each in found.not_read]
    steps = [f"- {each}" for each in (*found.open_leads, *found.open_entries)]
    return Result(
        summary=summary,
        text=f"{summary}{':' if count else '.'}",
        data={**asdict(found), "next": next_step},
        items=[f"- {point}" for point in found.points],
        items_field="points",
        more=[
            *(["The command could not read these parts:", *unread] if unread else []),
            *([OPEN_STEPS, *steps] if steps else []),
        ],
        last_line=f"next: {next_step}",
        whole=True,
    )
