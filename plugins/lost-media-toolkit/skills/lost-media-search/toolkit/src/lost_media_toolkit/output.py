"""The output contract: plain text for a person, or one JSON envelope with --json.

A large result goes to a file in the investigation folder.
No output shows a key or a proxy password.
"""

import functools
import json
import unicodedata
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import click

from lost_media_toolkit import config
from lost_media_toolkit.config import VERSION
from lost_media_toolkit.errors import ToolkitError

ENTRY_FILE = "INVESTIGATION.md"
RESULT_FOLDER = "files"
MAX_CHARACTERS = 4000
MAX_ITEMS = 25
SHOWN_ITEMS = 5
MAX_SLUG = 60
MAX_SLUG_BYTES = 120
RESERVED_NAMES = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"{port}{number}" for port in ("com", "lpt") for number in range(1, 10)}
)
HIDDEN = "***"


@dataclass
class Result:
    """What a command gives when it did its work, also when the result is empty.

    `text` is the plain text for a person, or the heading above `items`.
    `items` holds one line of plain text for each item of the list `items_field`
    in `data`, so that a large list can go to a file.
    `subject` is the query, the URL or the file, for the name of a result file.
    """

    summary: str
    text: str = ""
    data: dict[str, Any] | None = None
    files: list[Path] = field(default_factory=list)
    items: list[str] | None = None
    items_field: str | None = None
    subject: str = ""


@dataclass(frozen=True)
class Check:
    """The result of one check of `lmt doctor`."""

    name: str
    state: Literal["ok", "fail", "skip"]
    detail: str
    remedy: str = ""

    def as_dict(self) -> dict[str, str]:
        """Give the fields of the check for the JSON result."""
        return asdict(self)


_warnings: list[str] = []


def now() -> datetime:
    """Give the local time, for the names of result files."""
    return datetime.now().astimezone()


def redact(text: str) -> str:
    """Give the text with each secret of the environment as ***."""
    for secret in config.secrets():
        text = text.replace(secret, HIDDEN)
    return text


def redact_data(data: object) -> object:
    """Give the data with each secret in each text value as ***."""
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {key: redact_data(value) for key, value in data.items()}
    if isinstance(data, list | tuple):
        return [redact_data(value) for value in data]
    return data


def _dumps(data: object, *, indent: int | None = None) -> str:
    return json.dumps(redact_data(data), ensure_ascii=False, indent=indent)


def _echo(text: str, *, err: bool = False) -> None:
    click.echo(redact(text), err=err)


def progress(text: str) -> None:
    """Show a progress line on stderr, for example a retry or a long download."""
    _echo(text, err=True)


def warn(text: str) -> None:
    """Show a warning on stderr now, and keep it for the `warnings` field."""
    _warnings.append(text)
    _echo(f"warning: {text}", err=True)


def investigation_folder(start: Path | None = None) -> Path:
    """Give the nearest folder upward that holds INVESTIGATION.md.

    With no such folder, give the start folder, which is the current folder.
    """
    first = (start or Path.cwd()).resolve()
    for folder in (first, *first.parents):
        if (folder / ENTRY_FILE).is_file():
            return folder
    return first


def _kept(char: str) -> bool:
    return char.isalnum() or unicodedata.category(char).startswith("M")


def slugify(text: str) -> str:
    """Give a short name for a file: letters and digits of each script, and hyphens.

    The name has at most 60 characters and 120 bytes, and it is never a name
    that Windows reserves for a device.
    """
    words = "".join(char if _kept(char) else " " for char in text.lower()).split()
    slug = "-".join(words)[:MAX_SLUG]
    slug = slug.encode()[:MAX_SLUG_BYTES].decode(errors="ignore").strip("-")
    return f"{slug}-1" if slug in RESERVED_NAMES else slug


def result_path(
    command: str, subject: str, extension: str, *, out: Path | None = None
) -> Path:
    """Give a new path for a result file, and make its folder.

    The path is `out` when the user gave it, or else
    `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<extension>`.
    A default path never names a file that exists: the function makes the file
    empty, so that another process gets another name.
    """
    if out is not None:
        path = out.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    folder = investigation_folder() / RESULT_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    parts = [now().strftime("%Y%m%d-%H%M%S"), slugify(command), slugify(subject)]
    stem = "-".join(part for part in parts if part)
    path = folder / f"{stem}.{extension}"
    number = 2
    while True:
        try:
            path.open("x").close()
        except FileExistsError:
            path = folder / f"{stem}-{number}.{extension}"
            number += 1
        else:
            return path


def command(name: str) -> Callable[[Callable[..., Result]], click.Command]:
    """Make a click command from a function that returns a Result.

    The command gets the option --json, and each toolkit error gives its exit code.
    `name` is the full name, for example "torrent info".
    The click name is its last word.
    """

    def decorate(func: Callable[..., Result]) -> click.Command:
        @functools.wraps(func)
        def run(*, json_output: bool, **options: object) -> None:
            _run(name, json_output=json_output, call=lambda: func(**options))

        made = click.command(name.rsplit(maxsplit=1)[-1])(run)
        made.params.append(
            click.Option(
                ["--json", "json_output"],
                is_flag=True,
                help="Give one JSON object on stdout.",
            )
        )
        return made

    return decorate


def _run(name: str, *, json_output: bool, call: Callable[[], Result]) -> None:
    _warnings.clear()
    try:
        result = call()
    except click.ClickException:
        raise
    except ToolkitError as error:
        raise _fail(name, error, json_output=json_output) from error
    except Exception as error:
        defect = ToolkitError(
            f"an unexpected error: {type(error).__name__}: {error}",
            not_done="the command stopped before its end.",
            next_step="run 'lmt doctor'. If each check passes, "
            "report this message to the maintainer of the toolkit.",
        )
        raise _fail(name, defect, json_output=json_output) from error
    else:
        _succeed(name, result, json_output=json_output)


def _plain_lines(result: Result) -> tuple[list[str], list[str]]:
    heading = result.text.splitlines() if result.items is not None else []
    body = result.items if result.items is not None else result.text.splitlines()
    return heading, body


def _item_count(result: Result) -> int:
    if result.items is not None:
        return len(result.items)
    if result.data is not None and result.items_field is not None:
        return len(result.data[result.items_field])
    return 0


def _is_large(result: Result) -> bool:
    heading, body = _plain_lines(result)
    characters = len("\n".join([*heading, *body]))
    return characters > MAX_CHARACTERS or _item_count(result) > MAX_ITEMS


def _note(shown: int, total: int, kind: str, path: Path) -> str:
    return f"These are {shown} of {total} {kind}. All of them are in {path}."


def _write(name: str, result: Result, extension: str, text: str) -> Path | None:
    try:
        path = result_path(name, result.subject, extension)
        path.write_text(text, encoding="utf-8")
    except OSError as error:
        warn(
            f"the result file cannot be written ({error.strerror}), "
            "so stdout holds the full result."
        )
        return None
    return path


def _succeed(name: str, result: Result, *, json_output: bool) -> None:
    large = _is_large(result)
    if json_output:
        _succeed_json(name, result, large=large)
        return
    heading, body = _plain_lines(result)
    text = "\n".join([*heading, *body])
    path = _write(name, result, "txt", redact(text) + "\n") if large else None
    if path is None:
        _echo(text or result.summary)
        return
    kind = "items" if result.items is not None else "lines"
    note = _note(min(SHOWN_ITEMS, len(body)), len(body), kind, path)
    _echo("\n".join([*heading, *body[:SHOWN_ITEMS], note]))


def _succeed_json(name: str, result: Result, *, large: bool) -> None:
    data, field_name = result.data, result.items_field
    if large and data is not None and field_name is not None:
        path = _write(name, result, "json", _dumps(data, indent=2))
        if path is not None:
            rows = data[field_name]
            note = _note(min(SHOWN_ITEMS, len(rows)), len(rows), "items", path)
            result = Result(
                summary=f"{result.summary}. {note}",
                data={**data, field_name: rows[:SHOWN_ITEMS]},
                files=[*result.files, path],
            )
    click.echo(_envelope(name, summary=result.summary, result=result, error=None))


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
        "warnings": list(_warnings),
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
            _echo(error.partial.text)
        lines = (
            f"error: {error.message}",
            f"not done: {error.not_done}",
            f"next: {error.next_step}",
        )
        _echo("\n".join(lines), err=True)
    return SystemExit(error.exit_code)
