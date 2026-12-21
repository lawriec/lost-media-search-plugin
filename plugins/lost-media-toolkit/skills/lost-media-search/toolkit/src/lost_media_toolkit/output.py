"""The output contract: plain text for a person, or one JSON envelope with --json."""

import functools
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import click

from lost_media_toolkit.config import VERSION
from lost_media_toolkit.errors import ToolkitError


@dataclass
class Result:
    """What a command gives when it did its work, also when the result is empty."""

    summary: str
    text: str = ""
    data: dict[str, Any] | None = None
    files: list[Path] = field(default_factory=list)


_warnings: list[str] = []


def warn(text: str) -> None:
    """Show a warning on stderr now, and keep it for the `warnings` field."""
    _warnings.append(text)
    click.echo(f"warning: {text}", err=True)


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


def _envelope(
    name: str, *, summary: str, result: Result | None, error: ToolkitError | None
) -> str:
    return json.dumps(
        {
            "ok": error is None,
            "command": name,
            "version": VERSION,
            "summary": summary,
            "result": result.data if result else None,
            "files": [str(path.resolve()) for path in result.files] if result else [],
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
        },
        ensure_ascii=False,
    )


def _succeed(name: str, result: Result, *, json_output: bool) -> None:
    if json_output:
        click.echo(_envelope(name, summary=result.summary, result=result, error=None))
    else:
        click.echo(result.text or result.summary)


def _fail(name: str, error: ToolkitError, *, json_output: bool) -> SystemExit:
    if json_output:
        click.echo(_envelope(name, summary=error.message, result=None, error=error))
    else:
        lines = (
            f"error: {error.message}",
            f"not done: {error.not_done}",
            f"next: {error.next_step}",
        )
        click.echo("\n".join(lines), err=True)
    return SystemExit(error.exit_code)
