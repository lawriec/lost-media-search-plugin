"""The output contract: plain text for a person, or one JSON envelope with --json.

A large result goes to a file in the investigation folder.
A command that sends a request for an investigation adds one line to its search log.
No output shows a key or a proxy password.
"""

import functools
import json
import shlex
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast

import click

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.commands import examples, log_rules
from lost_media_toolkit.commands.params import folder_option
from lost_media_toolkit.models.clean_text import clean
from lost_media_toolkit.models.config import VERSION, redact, redact_data
from lost_media_toolkit.models.errors import (
    DefectError,
    InvalidInputError,
    Partial,
    ToolkitError,
)
from lost_media_toolkit.models.results import Result, sentence
from lost_media_toolkit.services import search_log

MAX_CHARACTERS = 4000
MAX_ITEMS = 25
SHOWN_ITEMS = 5
WORDS = "lost_media_toolkit.words"
FOLDER = "investigation"


class _Command(click.Command):
    """A command that keeps the words of its command line for the search log."""

    def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
        """Read the options, after a copy of the words."""
        ctx.meta[WORDS] = tuple(args)
        return super().parse_args(ctx, args)


@dataclass(frozen=True)
class _Run:
    """One run of a command: its name, the form of its output, and its log.

    `log` is the folder of the search log and the time of the start, or None when this
    run writes no line.
    """

    name: str
    json_output: bool
    log: tuple[Path, str] | None = None

    def write_line(
        self,
        paths: Iterable[Path],
        *,
        results: int | None = None,
        error: str | None = None,
    ) -> None:
        """Add the line of this run to the search log. A failure is only a warning."""
        if self.log is None:
            return
        folder, time = self.log
        words = click.get_current_context().meta[WORDS]
        try:
            entry = search_log.Entry(
                time=time,
                command=self.name,
                # The quotation marks of the shell could divide a secret.
                input=shlex.join(map(clean, words)),
                results=results,
                error=error,
                files=search_log.paths_from(folder, paths),
            )
            search_log.add(folder, entry)
        except (ToolkitError, OSError) as problem:
            reason = getattr(problem, "message", f"{problem}.")
            terminal.warn(
                "the search log has no line for this command, because "
                f"{reason} Add it with `lmt log add`."
            )


def _dumps(data: object, *, indent: int | None = None) -> str:
    return json.dumps(redact_data(data), ensure_ascii=False, indent=indent)


def count_text(number: int, noun: str) -> str:
    """Give a count with its noun, for example "1 page" or "3 entries"."""
    if number == 1:
        return f"1 {noun}"
    if noun.endswith("y"):
        return f"{number} {noun[:-1]}ies"
    return f"{number} {noun}{'es' if noun.endswith('s') else 's'}"


def saved(path: Path, text_path: Path | None) -> tuple[list[str], list[Path]]:
    """Give the plain-text lines and the files of a saved file and its text."""
    if text_path is None:
        return [str(path)], [path]
    return [str(path), "Its text is in:", str(text_path)], [path, text_path]


def command(
    name: str, *, short_help: str | None = None
) -> Callable[[Callable[..., Result]], click.Command]:
    """Make a click command from a function that returns a Result.

    The command gets the option --json, and each toolkit error gives its exit code.
    Its help ends with its lines of the table of `examples`.
    A command that the table of `log_rules` names also gets its line in the search log,
    and the option --investigation when it does not have it.
    `name` is the full name, for example "torrent info".
    The click name is its last word.
    `short_help` is the line in the list of the commands, for a command whose help
    starts with a sentence that is too long for it.
    """
    rule = log_rules.rule_of(name)

    def decorate(func: Callable[..., Result]) -> click.Command:
        @functools.wraps(func)
        def run(*, json_output: bool, **options: object) -> None:
            logs = rule is not None and rule(options)
            folder = None if rule is None else options[FOLDER]
            if rule is not None and not has_folder:
                del options[FOLDER]
            _run(
                _Run(name, json_output),
                lambda: func(**options),
                folder=cast("Path | None", folder),
                logs=logs,
            )

        made = click.command(
            name.rsplit(maxsplit=1)[-1],
            cls=_Command,
            short_help=short_help,
            epilog=examples.help_of(name),
        )(run)
        has_folder = any(param.name == FOLDER for param in made.params)
        if rule is not None and not has_folder:
            folder_option(" and gets the search log and the result files")(made)
        made.params.append(
            click.Option(
                ["--json", "json_output"],
                is_flag=True,
                help="Give one JSON object on stdout.",
            )
        )
        return made

    return decorate


def usage_error(error: click.ClickException) -> SystemExit:
    """Write the envelope of an error that click found, and give the exit code.

    Click finds such an error before the body of the command starts.
    """
    context = getattr(error, "ctx", None)
    line = "lmt" if context is None else context.command_path
    failure = InvalidInputError(
        error.format_message(),
        not_done="the command did not start.",
        next_step=f"correct the command line. '{line} --help' gives the options.",
        code="usage",
    )
    return _fail(_Run(line.removeprefix("lmt "), json_output=True), failure)


def _run(
    run: _Run, call: Callable[[], Result], *, folder: Path | None, logs: bool
) -> None:
    """Run the command in its investigation folder, and write its output."""
    terminal.clear_warnings()
    time = search_log.now()
    try:
        place = folder and files.require_investigation(
            folder, not_done="the command sent no request."
        )
    except ToolkitError as error:
        raise _fail(run, error) from error
    with files.selected(place):
        log = _current() if logs else None
        _answer(run if log is None else replace(run, log=(log, time)), call)


def _current() -> Path | None:
    """Give the investigation folder, or None, also when the current folder is gone."""
    try:
        return files.find_investigation()
    except OSError:
        return None


def _answer(run: _Run, call: Callable[[], Result]) -> None:
    try:
        result = call()
    except click.ClickException:
        raise
    except ToolkitError as error:
        raise _fail(run, error) from error
    except Exception as error:
        defect = DefectError(
            f"an unexpected error: {type(error).__name__}: {error}",
            not_done="the command stopped before its end.",
            next_step="run 'lmt doctor'. If each check passes, "
            "report this message to the maintainer of the toolkit.",
            code="defect",
        )
        raise _fail(run, defect) from error
    else:
        _succeed(run, result)


def _plain_lines(result: Result) -> tuple[list[str], list[str]]:
    heading = result.text.splitlines() if result.items is not None else []
    body = result.items if result.items is not None else result.text.splitlines()
    return heading, body


def _shown_lines(result: Result, body: list[str]) -> list[str]:
    return body[:SHOWN_ITEMS] if result.shown is None else result.shown.lines


def _item_count(result: Result) -> int | None:
    if result.items is not None:
        return len(result.items)
    if result.data is not None and result.items_field is not None:
        return len(result.data[result.items_field])
    return None


def _is_large(result: Result) -> bool:
    if result.whole:
        return False
    if result.shown is not None:
        return True
    heading, body = _plain_lines(result)
    characters = len("\n".join([*heading, *body]))
    return characters > MAX_CHARACTERS or (_item_count(result) or 0) > MAX_ITEMS


def _note(result: Result, shown: int, total: int, unit: str, path: Path) -> str:
    """Give the sentence that names the file, and tells if the file has more rows."""
    if result.shown is not None and result.shown.note:
        return f"{result.shown.note} {path}."
    if shown < total:
        # The summary can also give a larger number, which the service has.
        every = f"all {total}{' and the other lists' if result.more else ''}"
        return f"The first {shown}{unit} are here, and {every} are in {path}."
    if not result.more:
        return f"The full text is in {path}."
    return f"The {'full text and the ' if total else ''}other lists are in {path}."


def _with_note(result: Result, lines: list[str], note: str) -> list[str]:
    """Put the note into the first line, because an agent can cut the output."""
    summary = sentence(result.summary).rstrip(".")
    if lines and sentence(lines[0]).rstrip(".:") == summary:
        return [f"{summary}. {note}", *lines[1:]]
    return [note if result.items is None else f"{summary}. {note}", *lines]


def _write(name: str, result: Result, extension: str, text: str) -> Path | None:
    try:
        path = files.result_path(
            name, result.subject, extension, investigation=result.folder
        )
        # A file name can have a byte that is not UTF-8, which Python keeps as a
        # character that UTF-8 cannot write.
        path.write_text(text, encoding="utf-8", errors="backslashreplace")
    except OSError as error:
        terminal.warn(
            f"the result file cannot be written ({error.strerror}), "
            "so stdout holds the full result."
        )
        return None
    return path


def _succeed(run: _Run, result: Result) -> None:
    large = _is_large(result)
    count = _item_count(result) if result.count is None else result.count
    if run.json_output:
        short = _short(run.name, result, large=large)
        run.write_line(short.files, results=count)
        click.echo(_envelope(run.name, summary=short.summary, result=short, error=None))
        return
    text, paths = _plain(run.name, result, large=large)
    run.write_line([*result.files, *paths], results=count)
    terminal.echo(text or result.summary)


def _plain(name: str, result: Result, *, large: bool) -> tuple[str, list[Path]]:
    """Give the plain text, or its start and the file that holds all of it."""
    heading, body = _plain_lines(result)
    last = [] if result.last_line is None else [result.last_line]
    text = "\n".join([*heading, *body, *result.more, *last])
    path = _write(name, result, "txt", redact(text) + "\n") if large else None
    if path is None:
        return text, []
    shown = _shown_lines(result, body)
    unit = " lines" if result.items is None else ""
    note = _note(result, len(shown), len(body), unit, path)
    return "\n".join([*_with_note(result, [*heading, *shown], note), *last]), [path]


def partial(name: str, result: Result) -> Partial:
    """Give the result of a command that a service stopped, for its error."""
    large = _is_large(result)
    short = _short(name, result, large=large)
    text, paths = _plain(name, result, large=large)
    return Partial(result=short.data, files=[*short.files, *paths], text=text)


def _short(name: str, result: Result, *, large: bool) -> Result:
    """Give the result, or its first items when all of them go to a file."""
    data, field_name = result.data, result.items_field
    if large and data is not None and field_name is not None:
        path = _write(name, result, "json", _dumps(data, indent=2))
        if path is not None:
            count = len(data[field_name])
            kept = {**data, field_name: data[field_name][:SHOWN_ITEMS]}
            if result.shown is not None:
                kept = result.shown.data
            note = _note(result, len(kept[field_name]), count, "", path)
            return Result(
                summary=f"{result.summary}. {note}",
                data=kept,
                files=[*result.files, path],
            )
    return result


def _envelope(
    name: str,
    *,
    summary: str,
    result: Result | None,
    error: ToolkitError | None,
) -> str:
    if error is not None:
        data, files = error.partial.result, error.partial.files
    else:
        data, files = (result.data, result.files) if result else (None, [])
    told: dict[str, object] = {
        "summary": summary,
        "result": data,
        "files": [str(path.resolve()) for path in files],
        "warnings": terminal.warnings(),
        "error": None
        if error is None
        else {
            "code": error.code,
            "exit": error.exit_code,
            "message": error.message,
            "not_done": error.not_done,
            "next": error.next_step,
        },
    }
    envelope = {"ok": error is None, "command": name, "version": VERSION}
    envelope.update({key: redact_data(value) for key, value in told.items()})
    return json.dumps(envelope, ensure_ascii=False)


def _fail(run: _Run, error: ToolkitError) -> SystemExit:
    run.write_line(error.partial.files, error=error.code)
    if run.json_output:
        click.echo(_envelope(run.name, summary=error.message, result=None, error=error))
    else:
        if error.partial.text:
            terminal.echo(error.partial.text)
        lines = (
            f"error: {error.message}",
            f"not done: {error.not_done}",
            f"next: {error.next_step}",
        )
        terminal.echo("\n".join(lines), err=True)
    return SystemExit(error.exit_code)
