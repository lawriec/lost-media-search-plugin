"""The command `lmt init`: the folder of a new investigation."""

from datetime import date
from importlib.resources import files
from pathlib import Path
from string import Template
from typing import TypedDict, Unpack

import click

from lost_media_toolkit import output
from lost_media_toolkit.errors import InvalidInputError

FOLDERS = ("contacts", "posts", "files")


class InitOptions(TypedDict):
    """The options of `lmt init`."""

    name: str
    parent: Path


def entry_text(title: str, today: date) -> str:
    """Give the text of INVESTIGATION.md from the template of the package."""
    template = files("lost_media_toolkit").joinpath("templates", "INVESTIGATION.md")
    return Template(template.read_text(encoding="utf-8")).substitute(
        title=title, date=today.isoformat()
    )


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
def init(**options: Unpack[InitOptions]) -> output.Result:
    """Make the folder of a new investigation, with its entry file INVESTIGATION.md."""
    name = options["name"].strip()
    slug = output.slugify(name)
    if not slug:
        message = f"the name '{name}' has no letters or digits."
        raise InvalidInputError(
            message,
            not_done="the command made no folder.",
            next_step="give a name with letters or digits.",
            code="invalid_name",
        )
    folder = options["parent"].resolve() / slug
    try:
        folder.mkdir()
    except FileExistsError as error:
        message = f"the folder {folder} exists."
        raise InvalidInputError(
            message,
            not_done="the command wrote no file, because it never writes over a file.",
            next_step="give another name, or continue the investigation there.",
            code="folder_exists",
        ) from error
    except OSError as error:
        message = f"the folder {folder} cannot be made: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="the command made no folder.",
            next_step="give --in with a folder that you can write.",
            code="folder_not_made",
        ) from error
    entry = folder / output.ENTRY_FILE
    entry.write_text(entry_text(name, output.now().date()), encoding="utf-8")
    (folder / "search-log.md").write_text("", encoding="utf-8")
    for each in FOLDERS:
        (folder / each).mkdir()
    return output.Result(
        summary=f"made the investigation folder {folder}",
        text=f"Made the investigation folder {folder}.\n"
        f"Next: write the brief in {entry} after the intake.",
        data={"path": str(folder), "slug": slug},
        files=[entry],
    )
