"""The command `lmt browser`: one page in a visible Chromium."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import PATH, TimeType
from lost_media_toolkit.models.errors import Partial, ServiceRefusedError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import web_page
from lost_media_toolkit.services.web_page import Saved

MOST_WAIT = 60


class BrowserOptions(TypedDict):
    """The options of `lmt browser`."""

    url: str
    screenshot: bool
    full_page: bool
    wait: float
    out: Path | None


def _data(url: str, saved: Saved) -> dict[str, object]:
    page = saved.page
    return {
        "url": url,
        "final_url": page.final_url,
        "title": page.title,
        "status": page.status,
        "client": page.client,
        "characters": len(page.text),
        "link_count": len(page.links),
        "check_seen": saved.check_seen,
        "path": str(saved.path),
        "screenshot_path": None
        if saved.picture_path is None
        else str(saved.picture_path),
    }


def _text(saved: Saved) -> str:
    page = saved.page
    lines = [
        f"{page.title} ({page.final_url}, status {page.status})",
        f"{len(page.text)} characters of text and {len(page.links)} links are in:",
        str(saved.path),
    ]
    if saved.picture_path is not None:
        lines += ["The screenshot is in:", str(saved.picture_path)]
    return "\n".join(lines)


@output.command("browser")
@click.argument("url")
@click.option(
    "--screenshot", is_flag=True, help="Also save a PNG of the window, 1280 by 720."
)
@click.option(
    "--full-page",
    is_flag=True,
    help="Also save a PNG of the full page, to at most 10,000 pixels of height.",
)
@click.option(
    "--wait",
    type=TimeType(most=MOST_WAIT),
    default="5",
    show_default=True,
    help="The time for the scripts of the page, after its document arrived. T is "
    f"seconds or MM:SS, up to {MOST_WAIT} s.",
)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the text here, and a screenshot to PATH.png.",
)
def browser(**options: Unpack[BrowserOptions]) -> Result:
    """Open one page in a visible browser.

    This command is for an app that has no browser. It is not for a page that a
    browser of the harness refused: that page goes to the user.

    It needs the extra browser and a display. The first run downloads Chromium,
    200 to 330 MB. Each run has a new empty profile with no cookies.
    The command does not click, type, scroll or sign in. A form that has no address
    for its results needs a browser of the harness, or the user.

    path is a text file with the title, the address, the visible text, and each link
    with its full address. A frame, an audio and a video are also links.
    The text of a frame is not in the file: open its link.
    status is the status of the first answer, and it is no proof: read the text.
    A sign-in wall and an error page of the site come back as a normal page.
    So does a check that the command does not know.

    The code page_refused means that a check for a person stays on the page. The
    files show it, and the page goes to the user.
    The code not_a_page means that the address is a file.
    The code browser_not_started can mean that a sandbox of the harness stops
    Chromium, and the message gives the next step.
    """
    url = options["url"]
    saved = web_page.save(
        url,
        wait=options["wait"],
        screenshot=options["screenshot"],
        full_page=options["full_page"],
        out=options["out"],
    )
    data, text = _data(url, saved), _text(saved)
    paths = [path for path in (saved.path, saved.picture_path) if path is not None]
    if saved.check_seen:
        name = saved.page.title or saved.page.final_url
        message = f"a check for a person stays on the page: '{name}'."
        raise ServiceRefusedError(
            message,
            not_done="the command did not get the content of the page.",
            next_step="give the page to the user. Do not try the check.",
            code="page_refused",
            partial=Partial(result=data, files=paths, text=text),
        )
    return Result(
        summary=f"{saved.page.title}: {len(saved.page.text)} characters of text, "
        f"{len(saved.page.links)} links",
        text=text,
        data=data,
        files=paths,
    )
