"""The terminal: stdin, and plain text on stdout and stderr with each secret as ***.

Each warning also stays in a list, for the `warnings` field of the JSON envelope.
"""

import sys
from typing import TYPE_CHECKING, cast

import click

from lost_media_toolkit.models.clean_text import safe
from lost_media_toolkit.models.config import redact

if TYPE_CHECKING:
    import io

_warnings: list[str] = []


def use_utf_8() -> None:
    """Write stdout and stderr as UTF-8 on each system.

    A pipe on Windows has the code page of the system, which does not have the
    characters of each script. A character that UTF-8 cannot hold, from a name of
    a file, shows as its escape sequence.
    """
    for stream in (sys.stdout, sys.stderr):
        # Python gives None for a stream that the caller closed.
        if stream is not None:
            cast("io.TextIOWrapper", stream).reconfigure(
                encoding="utf-8", errors="backslashreplace"
            )


def read_input() -> bytes:
    """Give all bytes of the standard input, which a program can also close."""
    return b"" if sys.stdin is None else sys.stdin.buffer.read()


def echo(text: str, *, err: bool = False) -> None:
    """Show text on stdout, or on stderr, with each secret as ***.

    A text of a site can hold a character that the terminal reads as a command.
    """
    click.echo(safe(redact(text)), err=err)


def progress(text: str) -> None:
    """Show a progress line on stderr, for example a retry or a long download."""
    echo(text, err=True)


def warn(text: str) -> None:
    """Show a warning on stderr now, and keep it for the `warnings` field."""
    _warnings.append(text)
    echo(f"warning: {text}", err=True)


def warnings() -> list[str]:
    """Give the warnings of the command so far."""
    return list(_warnings)


def clear_warnings() -> None:
    """Forget the warnings, before a command starts."""
    _warnings.clear()
