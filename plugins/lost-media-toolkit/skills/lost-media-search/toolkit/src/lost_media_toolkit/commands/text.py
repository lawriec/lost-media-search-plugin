"""The command `lmt text`: the readable text of web pages that are in files."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import saved_page


class TextOptions(TypedDict):
    """The options of `lmt text`."""

    files: tuple[Path, ...]
    out: Path | None
    charset: str | None


def _line(page: saved_page.SavedPage) -> str:
    counts = (
        f"{page.characters} characters, {output.count_text(page.link_count, 'link')}"
    )
    if page.frames:
        counts += f", {output.count_text(len(page.frames), 'frame')}"
    title = page.title or page.source
    return f"{page.path}  {title} ({page.charset}, {counts})"


@output.command("text", short_help="Give the readable text of a saved web page.")
@click.argument("files", metavar="FILE...", nargs=-1, required=True, type=PATH)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the text to this file. With more than one FILE, PATH is a folder.",
)
@click.option(
    "--charset",
    metavar="NAME",
    help="Read each page in this charset, such as windows-1251 or shift_jis, when its "
    "text is unreadable.",
)
def text(**options: Unpack[TextOptions]) -> Result:
    """Give the readable text of web pages that are saved in files.

    Use it for a page from curl or from "Save as" of a browser. For a page of a web
    archive, `lmt archive get --text` gives the text in one step.
    FILE is HTML or plain text, with any extension.

    Each text file has the title, the text and each link with its address. The text
    also has the names of pictures in brackets, and it has a tab between two cells of
    a table. A relative link stays relative.

    pages gives for each page its source, title, charset, characters, link_count,
    frames and path. frames has the address of each frame, and the text of a frame is
    not in the file.
    skipped gives each file that is no page, with the reason.

    With no --charset, the command uses the charset that the page names, then UTF-8,
    then detection. A short text can give a wrong charset.
    The code unsupported_format means that no FILE is a page: for example, it is
    empty, a picture, a PDF or an MHTML file. The code invalid_input means that the
    charset does not exist, or that --out names the page. The code too_large means
    that a file has more than 20 MB.
    """
    found = saved_page.convert(
        options["files"], out=options["out"], charset=options["charset"]
    )
    count = output.count_text(len(found.pages), "page")
    skipped = [f"Skipped {each.source}: {each.reason}" for each in found.skipped]
    summary = f"the text of {count}"
    if skipped:
        summary += f", and {output.count_text(len(skipped), 'file')} skipped"
    data = {
        "pages": [{**asdict(page), "path": str(page.path)} for page in found.pages],
        "skipped": [asdict(each) for each in found.skipped],
    }
    return Result(
        summary,
        text="\n".join([f"The text of {count} is in:", *skipped]),
        data=data,
        files=[page.path for page in found.pages],
        items=[_line(page) for page in found.pages],
        items_field="pages",
        subject=options["files"][0].name,
    )
