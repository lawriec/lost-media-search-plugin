"""The commands `lmt init` and `lmt check-stop`: the folder and its entry file."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import files
from lost_media_toolkit.commands import output
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import investigation, stop_check

DECIDE = (
    "correct each line that is wrong, and do each step that you can do alone. An open "
    "avenue agrees with a stop when you found the full target, when only the user can "
    "confirm a probable find, or when the depth leaves the avenue out. You decide, "
    "because this command does not know if the reason is true, and it does not read "
    "the leads, the plan and the search log. When you continue the work, make the "
    "line `Reason of the stop` empty again."
)
LOOK_FURTHER = (
    "make sure that the reason is true. Look also at each open lead and each step of "
    "the plan, because this command does not check them."
)
NO_LONG_RUN = (
    "with no brief, give the report. When the user approved a brief, write its depth "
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
    type=click.Path(exists=True, file_okay=False, path_type=Path),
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
@click.option(
    "--investigation",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    metavar="DIR",
    help="The investigation folder, which holds INVESTIGATION.md. The default is the "
    "nearest one from the current folder upward.",
)
def check_stop(**options: Unpack[CheckStopOptions]) -> Result:
    """Name what in INVESTIGATION.md does not agree with a stop of the work alone.

    Run it before each stop. It reads the states of the avenues with their entries
    for the user, the reason of the stop, and the total of the downloads. It is an
    aid: it changes no file, and the agent decides if the stop is correct.

    Result: brief is false when the file has no approved depth, and then the command
    checks nothing. points and not_read have line and text. not_read names the parts
    that the command could not read. With points, the exit code is also 0.
    """
    folder = files.require_investigation(
        options["investigation"], not_done="the command checked nothing."
    )
    entry = folder / files.ENTRY_FILE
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
    return Result(
        summary=summary,
        text=f"{summary}{':' if count else '.'}",
        data={**asdict(found), "next": next_step},
        items=[f"- {point}" for point in found.points],
        items_field="points",
        more=["The command could not read these parts:", *unread] if unread else [],
        last_line=f"next: {next_step}",
        whole=True,
    )
