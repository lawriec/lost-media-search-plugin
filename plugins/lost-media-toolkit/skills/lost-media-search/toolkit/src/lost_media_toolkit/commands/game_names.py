"""The command `lmt game-names`: the addresses and the file names in a game file."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import game_names as service


class GameNamesOptions(TypedDict):
    """The options of `lmt game-names`."""

    files: tuple[Path, ...]


@output.command(
    "game-names", short_help="Give the addresses and the names in a game file."
)
@click.argument(
    "files",
    metavar="FILE...",
    nargs=-1,
    required=True,
    type=PATH,
)
def game_names(**options: Unpack[GameNamesOptions]) -> Result:
    """Give the addresses and the file names in a .swf, Shockwave or .class file.

    The command reads each file as data and does not run it. It also reads a file
    whose end is missing.

    files gives the format of each file: FWS, CWS or ZWS for a .swf file, and the
    word other for each other file.
    complete is false when the packed data is damaged, when the end of a .swf or
    Shockwave file is missing, or when the file unpacks to more than 200 MB. A name
    can then be missing. The command cannot see damage in plain data or in a packed
    part of less than 4 KB.
    names gives each name with its kind (address or file) and the file that holds it.
    No name is not an error.
    """
    found = service.read(options["files"])
    several = len(found.files) > 1
    where = f"{len(found.files)} files" if several else found.files[0].file
    summary = f"{count_text(len(found.names), 'name')} in {where}"
    if not found.names:
        summary += (
            ". Next: the user can open the file with a program that shows its code, "
            "such as JPEXS for .swf or ProjectorRays for Shockwave"
        )
    return Result(
        summary,
        text=f"{summary}{':' if found.names else '.'}",
        data=asdict(found),
        items=[
            f"{each.name}  [{each.file}]" if several else each.name
            for each in found.names
        ],
        items_field="names",
        subject=options["files"][0].name,
    )
