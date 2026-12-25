"""The job of `lmt browser`: one page in a visible Chromium, saved as text and links.

It needs the extra `browser`, which installs Playwright.
"""

from dataclasses import dataclass, replace
from pathlib import Path

import httpx

from lost_media_toolkit.client import browser, files, state
from lost_media_toolkit.client.browser import OpenedPage, Picture
from lost_media_toolkit.models.errors import InvalidInputError, SetupMissingError
from lost_media_toolkit.models.results import Check, DoctorCheck, sentence

COMMAND = "browser"
START_LINE = (
    'uvx --python 3.13 --from "<skill folder>/toolkit[browser]" lmt browser <URL>'
)
EXTRA_MISSING = "the extra browser is not installed: Playwright is missing."
NO_DISPLAY = "there is no display: DISPLAY and WAYLAND_DISPLAY are not set."
LOAD_STEP = (
    "on Windows, install the Microsoft Visual C++ Redistributable from "
    "https://aka.ms/vc14/vc_redist.x64.exe. If the message stays, tell the maintainer "
    "the platform and this message, and give the page to the user."
)
INTERVAL = 5.0
# The words of the known checks, in lower case.
CHECKS = (
    "just a moment...",
    "let's confirm you are human",
    "prove your humanity",
    "enter the characters seen in the image",
    "making sure you're not a bot!",
    "verifying your browser",
    "verifying connection",
    "please verify to continue",
    "protect the collection from automated traffic",
    "please enter the 4 digits displayed in the image",
    "öryggisathugun",
    "百度安全验证",
)
# These checks are in a frame, so the page has no text, and the address shows them.
CHECK_FRAMES = ("//geo.captcha-delivery.com/", "/_Incapsula_Resource?")
# A check has little text: the longest one of these has 611 characters. A page about
# such a check has more.
MOST_IN_A_CHECK = 1000
MOST_TITLE = 200


@dataclass(frozen=True)
class Saved:
    """A page that was open, with its files."""

    page: OpenedPage
    path: Path
    picture_path: Path | None
    check_seen: bool


def _require() -> None:
    """Stop with exit code 3 when Playwright is not installed or does not load."""
    error = browser.LOAD_ERROR
    if error is None:
        return
    if isinstance(error, ModuleNotFoundError):
        raise SetupMissingError(
            EXTRA_MISSING,
            not_done=browser.NO_PAGE,
            next_step=f"start the command with the extra: {START_LINE}. "
            "If this is not possible, take the next route: the user.",
            code="extra_missing",
        )
    message = f"Playwright does not load on this platform: {error}"
    raise SetupMissingError(
        message,
        not_done=browser.NO_PAGE,
        next_step=LOAD_STEP,
        code="browser_not_started",
    )


def _require_display() -> None:
    if browser.has_display():
        return
    raise SetupMissingError(
        NO_DISPLAY,
        not_done=browser.NO_PAGE,
        next_step="give the page to the user. Do not use a virtual display.",
        code="no_display",
    )


def _address(url: str) -> httpx.URL:
    try:
        address = httpx.URL(url)
    except httpx.InvalidURL:
        address = httpx.URL()
    if address.userinfo:
        message = "the address holds a user name or a password."
        raise InvalidInputError(
            message,
            not_done=browser.NO_PAGE,
            next_step="give the address with no user name and no password. If the page "
            "needs them, give the page to the user.",
            code="not_a_page",
        )
    if address.scheme in {"http", "https"} and address.host:
        return address
    message = "the text is not the address of a page."
    raise InvalidInputError(
        message,
        not_done=browser.NO_PAGE,
        next_step="give a full address that starts with http:// or https://.",
        code="not_a_page",
    )


def _shows_a_check(page: OpenedPage) -> bool:
    shown = f"{page.title}\n{page.text}".lower()
    if not page.text.strip() and any(
        frame in address for address, _ in page.links for frame in CHECK_FRAMES
    ):
        return True
    known = page.challenge or any(words in shown for words in CHECKS)
    return known and len(page.text) <= MOST_IN_A_CHECK


def _file_text(page: OpenedPage) -> str:
    links = [f"{address}  {name}".rstrip() for address, name in page.links]
    parts = [page.title, page.final_url, "", page.text, "", "Links:", *links]
    return "\n".join(parts) + "\n"


def _picture_beside(out: Path | None) -> Path | None:
    return None if out is None else out.with_name(f"{out.name}.png")


def save(
    url: str, *, wait: float, screenshot: bool, full_page: bool, out: Path | None = None
) -> Saved:
    """Open a page one time, and write its text, its links and its picture to files."""
    _require()
    address = _address(url)
    _require_display()
    files.check_out(out)
    if screenshot or full_page:
        files.check_out(_picture_beside(out))
    state.pace(address.host, INTERVAL)
    picture: Picture | None = "window" if screenshot else None
    page = browser.open_page(
        address, wait=wait, picture="full" if full_page else picture
    )
    # A page can hold half of a pair of UTF-16, which UTF-8 does not have.
    data = _file_text(page).encode("utf-8", errors="replace")
    path = files.write_result(COMMAND, url, "txt", data, out=out)
    picture_path = None
    if page.picture is not None:
        picture_path = files.write_result(
            COMMAND, url, "png", page.picture, out=_picture_beside(out)
        )
    short = replace(page, title=page.title[:MOST_TITLE])
    return Saved(short, path, picture_path, check_seen=_shows_a_check(page))


def check_browser() -> Check:
    """Open an empty page, with the extra browser and with Chromium."""
    name = "browser"
    error = browser.LOAD_ERROR
    if isinstance(error, ModuleNotFoundError):
        remedy = f"Start the command with the extra: {START_LINE}"
        return Check(name, "skip", EXTRA_MISSING, remedy)
    if error is not None:
        detail = f"Playwright does not load: {error}"
        return Check(name, "fail", detail, sentence(LOAD_STEP))
    if not browser.has_display():
        return Check(name, "skip", NO_DISPLAY)
    version = browser.check()
    if version is None:
        detail = "Chromium is not on this computer."
        remedy = (
            "The first run of `lmt browser` downloads it: "
            f"{browser.DOWNLOAD_SIZE} from {browser.DOWNLOAD_HOSTS}."
        )
        return Check(name, "skip", detail, remedy)
    return Check(name, "ok", f"Chromium {version} opens a page.")


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of the browser for `lmt doctor`."""
    return [DoctorCheck(("browser",), check_browser, local=True)]
