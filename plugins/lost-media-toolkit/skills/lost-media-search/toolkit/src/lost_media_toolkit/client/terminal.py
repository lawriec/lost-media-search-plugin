"""The terminal: plain text on stdout and stderr, with each secret as ***.

Each warning also stays in a list, for the `warnings` field of the JSON envelope.
"""

import click

from lost_media_toolkit.models.config import redact

_warnings: list[str] = []


def echo(text: str, *, err: bool = False) -> None:
    """Show text on stdout, or on stderr, with each secret as ***."""
    click.echo(redact(text), err=err)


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
