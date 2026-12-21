"""The command `lmt init`: the folder of a new investigation."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit import output
from lost_media_toolkit.errors import NotBuiltError


class InitOptions(TypedDict):
    """The options of `lmt init`."""

    name: str
    parent: Path


@output.command("init")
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
def init(**_options: Unpack[InitOptions]) -> output.Result:
    """Make the folder of a new investigation, with its entry file INVESTIGATION.md."""
    raise NotBuiltError(command="init")
