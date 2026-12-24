"""The output contract: plain text for a person, or one JSON envelope with --json.

A large result goes to a file in the investigation folder.
No output shows a key or a proxy password.
"""

import functools
import json
from collections.abc import Callable
from pathlib import Path

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.client.files import result_path
from lost_media_toolkit.models.config import VERSION, redact, redact_data
from lost_media_toolkit.models.errors import (
    DefectError,
    InvalidInputError,
    Partial,
    ToolkitError,
)
from lost_media_toolkit.models.results import Result

MAX_CHARACTERS = 4000
MAX_ITEMS = 25
SHOWN_ITEMS = 5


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
    `name` is the full name, for example "torrent info".
    The click name is its last word.
    `short_help` is the line in the list of the commands, for a command whose help
    starts with a sentence that is too long for it.
    """

    def decorate(func: Callable[..., Result]) -> click.Command:
        @functools.wraps(func)
        def run(*, json_output: bool, **options: object) -> None:
            _run(name, json_output=json_output, call=lambda: func(**options))

        made = click.command(name.rsplit(maxsplit=1)[-1], short_help=short_help)(run)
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
    return _fail(line.removeprefix("lmt "), failure, json_output=True)


def _run(name: str, *, json_output: bool, call: Callable[[], Result]) -> None:
    terminal.clear_warnings()
    try:
        result = call()
    except click.ClickException:
        raise
    except ToolkitError as error:
        raise _fail(name, error, json_output=json_output) from error
    except Exception as error:
        defect = DefectError(
            f"an unexpected error: {type(error).__name__}: {error}",
            not_done="the command stopped before its end.",
            next_step="run 'lmt doctor'. If each check passes, "
            "report this message to the maintainer of the toolkit.",
            code="defect",
        )
        raise _fail(name, defect, json_output=json_output) from error
    else:
        _succeed(name, result, json_output=json_output)


def _plain_lines(result: Result) -> tuple[list[str], list[str]]:
    heading = result.text.splitlines() if result.items is not None else []
    body = result.items if result.items is not None else result.text.splitlines()
    return heading, body


def _shown_lines(result: Result, body: list[str]) -> list[str]:
    return body[:SHOWN_ITEMS] if result.shown is None else result.shown.lines


def _item_count(result: Result) -> int:
    if result.items is not None:
        return len(result.items)
    if result.data is not None and result.items_field is not None:
        return len(result.data[result.items_field])
    return 0


def _is_large(result: Result) -> bool:
    if result.whole:
        return False
    if result.shown is not None:
        return True
    heading, body = _plain_lines(result)
    characters = len("\n".join([*heading, *body]))
    return characters > MAX_CHARACTERS or _item_count(result) > MAX_ITEMS


def _note(result: Result, shown: int, total: int, kind: str, path: Path) -> str:
    if result.shown is not None and result.shown.note:
        return f"{result.shown.note} {path}."
    others = ", and the other lists," if result.more else ""
    return f"These are {shown} of {total} {kind}. All of them{others} are in {path}."


def _write(name: str, result: Result, extension: str, text: str) -> Path | None:
    try:
        path = result_path(name, result.subject, extension, investigation=result.folder)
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


def _succeed(name: str, result: Result, *, json_output: bool) -> None:
    large = _is_large(result)
    if json_output:
        short = _short(name, result, large=large)
        click.echo(_envelope(name, summary=short.summary, result=short, error=None))
        return
    terminal.echo(_plain(name, result, large=large) or result.summary)


def _plain(name: str, result: Result, *, large: bool) -> str:
    """Give the plain text, or its start when all of it goes to a file."""
    heading, body = _plain_lines(result)
    last = [] if result.last_line is None else [result.last_line]
    text = "\n".join([*heading, *body, *result.more, *last])
    path = _write(name, result, "txt", redact(text) + "\n") if large else None
    if path is None:
        return text
    kind = "items" if result.items is not None else "lines"
    shown = _shown_lines(result, body)
    note = _note(result, len(shown), len(body), kind, path)
    return "\n".join([*heading, *shown, note, *last])


def partial(name: str, result: Result) -> Partial:
    """Give the result of a command that a service stopped, for its error."""
    large = _is_large(result)
    short = _short(name, result, large=large)
    text = _plain(name, result, large=large)
    return Partial(result=short.data, files=short.files, text=text)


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
            note = _note(result, len(kept[field_name]), count, "items", path)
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


def _fail(name: str, error: ToolkitError, *, json_output: bool) -> SystemExit:
    if json_output:
        click.echo(_envelope(name, summary=error.message, result=None, error=error))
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
