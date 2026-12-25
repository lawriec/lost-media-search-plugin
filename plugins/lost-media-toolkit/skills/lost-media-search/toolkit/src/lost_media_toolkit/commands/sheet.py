"""The command `lmt sheet`: the preview frames of an item of the Internet Archive."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client.contact_sheet import MOST_COLUMNS
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import preview_frames


class SheetOptions(TypedDict):
    """The options of `lmt sheet`."""

    items: tuple[str, ...]
    columns: int
    limit: int
    out: Path | None


@output.command("sheet", short_help="Show the preview frames of an archive.org item.")
@click.argument("items", metavar="ITEM...", nargs=-1, required=True)
@click.option(
    "--columns",
    type=click.IntRange(min=2, max=MOST_COLUMNS),
    default=10,
    show_default=True,
    metavar="N",
    help="The most frames in a row. With fewer, a large frame keeps more of its size.",
)
@click.option(
    "--limit",
    type=click.IntRange(min=2, max=preview_frames.MOST_FRAMES),
    default=120,
    show_default=True,
    metavar="N",
    help="The most frames on a sheet.",
)
@click.option(
    "--out",
    type=PATH,
    help="The PNG file of the sheet. With more than one item, the folder.",
)
def sheet(**options: Unpack[SheetOptions]) -> Result:
    """Make one picture of the preview frames of each video item of archive.org.

    ITEM is the identifier of an item, such as DuckandC1951, or its address. The
    Internet Archive makes these small frames, so the command does not download the
    video. An item needs about 10 seconds, and an item with many videos needs more.

    Each frame has its time in the video below it. The picture can be from a moment up
    to 3 seconds before this time. When the item has more than one video, #1, #2 and so
    on tell the video, and the time is the time in that video.
    When there are more frames than --limit, the sheet has frames at equal distances,
    and always the first and the last one.

    sheets gives the item, frame_count (the frames on the sheet), of (the frames of the
    item), the videos with their number and name, and the path of the PNG file.
    no_frames gives the items with no preview frames, such as an item with only sound.
    skipped gives each item that the command cannot use, with the reason.
    The code invalid_input means that an argument is no item, or that no item is
    usable. The code too_large means that each item has too many frames.
    """
    job = preview_frames.Job(
        items=options["items"],
        columns=options["columns"],
        limit=options["limit"],
        out=options["out"],
    )
    made = preview_frames.make(job)
    summary = count_text(len(made.sheets), "sheet")
    if made.no_frames:
        count = count_text(len(made.no_frames), "item")
        summary += f", {count} with no preview frames"
    if made.skipped:
        summary += f", {count_text(len(made.skipped), 'item')} skipped"
    return Result(
        summary,
        text=made.heading(),
        data=made.data(),
        files=made.paths(),
        items=made.lines(),
        count=len(made.sheets),
        problem=made.problem,
        items_field="sheets",
        subject=made.sheets[0].item if made.sheets else made.no_frames[0],
    )
