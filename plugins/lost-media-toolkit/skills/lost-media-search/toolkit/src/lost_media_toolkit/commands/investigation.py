"""The command `lmt init`: the folder of a new investigation."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client.files import ENTRY_FILE
from lost_media_toolkit.commands import output
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import investigation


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
    entry = folder / ENTRY_FILE
    next_step = (
        f"write the brief in {entry} after the alignment with the user. "
        "Read that file before you write in it, and keep its headings and the lines "
        f"of its state. Run each lmt command in {folder}.\n"
        "Keep records also when there is no brief. Write each finding, each contact "
        f"and each step for the user into {ENTRY_FILE}. "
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
