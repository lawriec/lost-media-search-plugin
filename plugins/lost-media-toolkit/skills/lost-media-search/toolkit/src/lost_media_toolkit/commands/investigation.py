"""The commands `lmt init` and `lmt check-stop`: the folder and its entry file."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import files
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH, folder_option
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import (
    investigation,
    report_count,
    search_log,
    stop_check,
)
from lost_media_toolkit.services.search_log import Entry

DECIDE = (
    "do each open part that you can do alone, and then write the true state. Do not "
    "change a line only to make this list empty. An avenue that is done in part is "
    "`working`. When you continue the work, make the "
    "line `Reason of the stop` empty again. An open avenue agrees with a stop for the "
    "full target or for a probable find, or when the depth leaves the avenue out. You "
    "decide, because the command does not know if the reason is true. It does not read "
    "the plan."
)
LOOK_FURTHER = (
    "make sure that the reason is true. With no find, make sure also that you can do "
    "no open part of an avenue or a lead alone, and look at each step of the plan, "
    "which this command does not read. The total of the downloads counts each byte of "
    "a media file from the network, also of a stream and of a sample."
)
OPEN_STEPS = (
    "For each open lead and each open entry below, make sure that you cannot do the "
    "step alone by another route. This is a list to read, and it adds no point:"
)
LOG_REMINDER = (
    f"Compare the search log with {files.ENTRY_FILE}, and update the file before you "
    "stop: each result that you used, each dead end, and each place that gave an error."
)
EMPTY_LOG = (
    "The search log is empty: `lmt` writes its own searches there, and each other "
    "search goes into it with `lmt log add`."
)
MOST_ENTRIES = 10
MOST_CHARACTERS = 300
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
        f"Each lmt command that searches or gets a page writes its own line into "
        f"{search_log.FILE}. Use `lmt log add` for each other search and page, also "
        "when you found nothing. Write one line for each, with its exact input."
    )
    return Result(
        summary=f"made the investigation folder {folder}",
        text=f"Made the investigation folder {folder}.\nNext: {next_step}",
        data={"path": str(folder), "slug": slug, "next": next_step},
        files=[entry],
    )


def _last(entries: list[Entry], kind: str) -> list[str]:
    """Give the last entries of one kind, each one on a line that is not too long."""
    if not entries:
        return []
    count = f"{count_text(len(entries), 'entry')} with {kind}"
    if len(entries) > MOST_ENTRIES:
        count = f"{count}, and these are the last {MOST_ENTRIES}"
    lines = [entry.text() for entry in entries[-MOST_ENTRIES:]]
    short = [
        line if len(line) <= MOST_CHARACTERS else f"{line[: MOST_CHARACTERS - 1]}…"
        for line in lines
    ]
    return [f"{count}:", *short]


def _for_the_report(entry: Path) -> str:
    """Give the number of the findings and of the dead ends, or no text."""
    findings, dead_ends = report_count.read(entry)
    parts = []
    if findings:
        first, last = min(findings), max(findings)
        names = f"F{first}" if first == last else f"F{first} to F{last}"
        # With a gap in the numbers, the names do not agree with the count.
        is_full = last - first + 1 == len(findings)
        count = count_text(len(findings), "finding")
        parts.append(f"{count} ({names})" if is_full else count)
    if dead_ends:
        parts.append(count_text(dead_ends, "dead end"))
    if not parts:
        return ""
    return (
        f" {files.ENTRY_FILE} has {' and '.join(parts)}. The report gives a line for "
        "each one, with its method, and the status word."
    )


def _search_log(folder: Path) -> tuple[list[str], dict[str, object]]:
    """Give the section on the search log, as lines and as data."""
    log = search_log.read(folder)
    changed = files.changed(folder / files.ENTRY_FILE)
    later = [entry for entry in log.entries if entry.moment > changed]
    errors = [entry for entry in log.entries if entry.error is not None]
    empty = [entry for entry in log.entries if entry.is_empty]
    problems = log.problems()
    lines = [EMPTY_LOG]
    if log.entries or problems:
        count = count_text(len(log.entries), "entry")
        count = f"{count}, and {len(later)} after the last change of {files.ENTRY_FILE}"
        lines = [
            f"{count}. `lmt log` gives the full list.",
            *problems,
            *_last(errors, "an error"),
            *_last(empty, "no result"),
            LOG_REMINDER,
        ]
    data = {
        "entry_count": len(log.entries),
        "after_last_change": len(later),
        "error_count": len(errors),
        "errors": [asdict(entry) for entry in errors[-MOST_ENTRIES:]],
        "empty_count": len(empty),
        "empty": [asdict(entry) for entry in empty[-MOST_ENTRIES:]],
        "problems": problems,
        "reminder": lines[-1],
    }
    return ["The search log:", *lines], data


class CheckStopOptions(TypedDict):
    """The options of `lmt check-stop`."""

    investigation: Path | None


@output.command("check-stop", short_help="Compare INVESTIGATION.md with a stop.")
@folder_option("")
def check_stop(**options: Unpack[CheckStopOptions]) -> Result:
    """Name what in INVESTIGATION.md does not agree with a stop of the work alone.

    Run it before each stop. It reads the states of the avenues with their entries
    for the user, the reason of the stop, and the total of the downloads. It also
    names an open lead with no entry for the user, and an entry for a page that nobody
    opened in a browser. It is an aid: it changes no file, and the agent decides if the
    stop is correct.

    Result: brief is false when the file has no approved depth, and then the command
    checks nothing. points, not_read, open_leads and open_entries have line and text.
    not_read names the parts that the command could not read. open_leads and
    open_entries are a list to read, and no point. With points, the exit code is also 0.

    search_log gives entry_count, after_last_change (the number of entries after the
    last change of INVESTIGATION.md), error_count, empty_count, and the last 10 entries
    of the two kinds in errors and empty. It is no point.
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
        points = count_text(count, "point")
        summary = f"{points} in {entry} {verb} not agree with a stop"
        next_step = DECIDE
    else:
        summary = f"the command found nothing in {entry} that is against a stop"
        next_step = f"{LOOK_FURTHER}{_for_the_report(entry)}"
    unread = [f"- {each}" for each in found.not_read]
    steps = [f"- {each}" for each in (*found.open_leads, *found.open_entries)]
    log_lines, log_data = _search_log(folder)
    return Result(
        summary=summary,
        text=f"{summary}{':' if count else '.'}",
        data={**asdict(found), "search_log": log_data, "next": next_step},
        items=[f"- {point}" for point in found.points],
        items_field="points",
        more=[
            *(["The command could not read these parts:", *unread] if unread else []),
            *([OPEN_STEPS, *steps] if steps else []),
            *log_lines,
        ],
        last_line=f"next: {next_step}",
        whole=True,
    )
