"""The commands `lmt log` and `lmt log add`: the search log of an investigation."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack, override

import click
from click.core import ParameterSource

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import (
    PATH,
    ListType,
    check_period,
    folder_option,
    join,
    period_options,
)
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.config import redact
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result, Shown, count_text, sentence
from lost_media_toolkit.models.timestamps import first_second, last_second
from lost_media_toolkit.services import search_log
from lost_media_toolkit.services.search_log import Entry

SHOWN_ENTRIES = 25
START = """# Search log

<!-- `lmt log --out` wrote this file, and it can write over it. -->
"""
NOT_SHOWN = "the command gives no log."
FOLDER_USE = " and the search log"


def _exists(path: Path) -> bool:
    """Tell if a path exists. A list of many names can be too long for a path."""
    try:
        return path.exists()
    except OSError:
        return False


class PathsType(ListType[Path]):
    """A list of paths with commas. The name of a file can also have a comma."""

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> tuple[Path, ...]:
        """Give one path when a file has this name, or else one for each comma."""
        if value and _exists(Path(value)):
            return (Path(value),)
        if not all(map(str.strip, value.split(","))):
            self.fail("a path is empty.", param, ctx)
        return super().convert(value, param, ctx)


class LogOptions(TypedDict):
    """The options of `lmt log`."""

    investigation: Path | None
    since: str | None
    until: str | None
    errors: bool
    empty: bool
    out: Path | None


class AddOptions(TypedDict):
    """The options of `lmt log add`."""

    tool: str
    query: str
    result: str
    file: tuple[Path, ...]
    investigation: Path | None


def _fits(entry: Entry, options: LogOptions) -> bool:
    """Tell if an entry goes through the filters. Two kinds together give both."""
    since, until = options["since"], options["until"]
    kinds = [
        *([entry.error is not None] if options["errors"] else []),
        *([entry.is_empty] if options["empty"] else []),
    ]
    return (
        (not kinds or any(kinds))
        and (since is None or entry.moment >= first_second(since))
        and (until is None or entry.moment <= last_second(until))
    )


def _check_own(out: Path, folder: Path) -> None:
    """Stop when the file of --out is not a file that this command wrote."""
    message = f"the file {out} exists, and `lmt log` did not write it."
    start = b""
    try:
        if out.resolve() == folder / search_log.FILE:
            message = f"the file {out} is the search log itself."
        elif not out.exists():
            return
        elif out.is_file():
            with out.open("rb") as file:
                # An editor can put the line ends of Windows into the file.
                start = file.read(2 * len(START)).replace(b"\r\n", b"\n")
    except OSError as error:
        message = f"the file {out} cannot be written: {error.strerror}."
    if start.startswith(START.encode()):
        return
    raise InvalidInputError(
        message,
        not_done="the command wrote no file, and it did not change this one.",
        next_step="give --out with the path of a new file.",
        code="not_writable",
    )


@output.command("log")
@folder_option(FOLDER_USE)
@period_options
@click.option("--errors", is_flag=True, help="Only the entries with an error.")
@click.option(
    "--empty",
    is_flag=True,
    help="Only the entries with no result. A step of `lmt log add` has no number of "
    "results, so it is not in this list.",
)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the log to this Markdown file. The command writes only over a file "
    "that it wrote itself, and it replaces each note in that file.",
)
def show(**options: Unpack[LogOptions]) -> Result:
    """Print the search log of the investigation, or add a step to it.

    Each `lmt` command that sends a request for the investigation writes one line into
    search-log.jsonl. `lmt log` prints the log as a Markdown list in the order of the
    time: the time in UTC, the command, its input, the number of results or the error,
    and the files. With more than 25 entries, it prints the last 25, and a file has all
    of them. With --errors and --empty together, it gives the entries of the two kinds.

    entries has time, command, input, results, error, files, note and by. files are
    paths from the investigation folder. note is the result that the agent wrote, and
    by is lmt or agent.

    Read the log when you continue an investigation in a new session, and before a stop.
    """
    check_period(options["since"], options["until"])
    folder = files.require_investigation(options["investigation"], not_done=NOT_SHOWN)
    log = search_log.read(folder)
    if log.problem is not None:
        raise InvalidInputError(
            log.problem,
            not_done=NOT_SHOWN,
            next_step="make this file a file that you can read.",
            code="no_file",
        )
    for problem in log.problems():
        terminal.warn(problem)
    found = [entry for entry in log.entries if _fits(entry, options)]
    count = count_text(len(log.entries), "entry")
    if len(found) < len(log.entries):
        count = f"{len(found)} of {count}"
    summary = f"{count} in the search log"
    if not log.entries:
        summary = "the search log is empty"
    lines = [entry.text() for entry in found]
    data = {"count": len(found), "entries": [asdict(entry) for entry in found]}
    if options["out"] is not None:
        return _written(options["out"], folder, summary, lines)
    result = Result(
        summary,
        text=f"{sentence(summary)}{':' if lines else '.'}",
        data=data,
        items=lines,
        items_field="entries",
        folder=folder,
        whole=True,
    )
    if len(found) > SHOWN_ENTRIES:
        result.whole = False
        result.shown = Shown(
            lines[-SHOWN_ENTRIES:],
            {**data, "entries": data["entries"][-SHOWN_ENTRIES:]},
            f"These are the last {SHOWN_ENTRIES} entries. All {len(found)} are in",
        )
    return result


def _written(out: Path, folder: Path, summary: str, lines: list[str]) -> Result:
    _check_own(out, folder)
    files.check_out(out)
    text = "\n".join([START, *lines])
    path = files.write_result("log", "", "md", file_text(redact(f"{text}\n")), out=out)
    summary = f"{summary}: {path}"
    return Result(
        summary,
        text=sentence(summary),
        data={"count": len(lines), "path": str(path)},
        files=[path],
    )


@output.command("log add")
@click.argument("tool", metavar="TOOL")
@click.argument("query", metavar="QUERY")
@click.option(
    "--result",
    required=True,
    metavar="TEXT",
    help="What the step gave, with counts, also when it found nothing.",
)
@click.option(
    "--file",
    type=PathsType(PATH),
    multiple=True,
    callback=join,
    help="A file that the step saved.",
)
@folder_option(FOLDER_USE)
def add(**options: Unpack[AddOptions]) -> Result:
    """Add a step that `lmt` does not see to the search log.

    Use it at once after each search in a browser, each search with yt-dlp, each web
    search of the harness, and each page that you or the user opened. An `lmt` command
    writes its own line.

    TOOL is the tool or the site. QUERY is the exact query or the full address, in
    single quotation marks.
    """
    not_done = "the search log did not get this line."
    folder = files.require_investigation(options["investigation"], not_done=not_done)
    for path in options["file"]:
        if not _exists(path):
            files.require_file(path, not_done=not_done)
    entry = Entry(
        time=search_log.now(),
        command=options["tool"],
        input=options["query"],
        files=search_log.paths_from(folder, options["file"]),
        note=options["result"],
        by=search_log.AGENT,
    )
    search_log.add(folder, entry)
    path = folder / search_log.FILE
    return Result(
        f"added one line to {path}",
        text=f"Added one line to {path}.",
        data={"path": str(path)},
    )


@click.group(
    "log",
    invoke_without_command=True,
    params=show.params,
    help=show.help,
    epilog=show.epilog,
    short_help="Print the search log, or add a step to it.",
)
@click.pass_context
def group(context: click.Context, /, **options: object) -> None:
    """Run `lmt log`, or go to `lmt log add`."""
    if context.invoked_subcommand is None:
        context.invoke(show, **options)
        return
    given = [
        param.opts[0]
        for param in show.params
        if context.get_parameter_source(str(param.name)) is ParameterSource.COMMANDLINE
    ]
    if given:
        message = f"give {', '.join(given)} after the name of the command."
        raise click.UsageError(message)


group.add_command(add)
