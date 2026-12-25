"""The layer over Playwright: the download of Chromium, its start, and one page.

Playwright comes from the extra `browser`, so the base install does not have it.
No option changes the client name, the window or the sandbox of Chromium.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import sys
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal, cast

from lost_media_toolkit.client import network, process, state, terminal
from lost_media_toolkit.client.policies import CHALLENGES
from lost_media_toolkit.models.config import variable
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)

if TYPE_CHECKING:
    from collections.abc import Generator

    import httpx

try:
    from playwright import sync_api
except ImportError as error:
    LOAD_ERROR: ImportError | None = error
else:
    LOAD_ERROR = None

type Picture = Literal["window", "full"]

WIDTH, HEIGHT = 1280, 720
MOST_HEIGHT = 10_000
DOCUMENT_WAIT = 30
INSTALL_WAIT = 1200.0
DOWNLOAD_SIZE = "200 to 330 MB"
DOWNLOAD_HOSTS = "cdn.playwright.dev and storage.googleapis.com"
# `-I` keeps the current folder out of the imports: it can hold downloaded files.
INSTALL = ("-I", "-m", "playwright", "install", "--no-shell", "chromium")
NO_PAGE = "no page was opened."
LOG_LINE = re.compile(r"\[err\] (.*\S)")
# The name of the call at the start of an error, such as "Page.goto: ".
CALL = re.compile(r"^\w+\.\w+: ")
BOX = "╔═╗║╚╝ "
SHOWN_LINES = 3
SHOWN_CHARACTERS = 600
PAGE_TYPES = frozenset(
    {"", "application/xhtml+xml", "application/xml", "application/json"}
)
LINKS = (
    "a[href], area[href], frame[src], iframe[src], embed[src], object[data], "
    "audio[src], video[src], source[src]"
)
# An old library of a page can add `toJSON` to each array and object, which changes the
# form of the JSON. An own `toJSON` with no value hides it.
# An element with the name "title" or "body" hides this property of the document, and a
# script can have its own `Document`, so `shown` goes through the prototypes.
READ = f"""() => {{
  const own = (value) => Object.assign(value, {{toJSON: undefined}});
  const parent = Object.getPrototypeOf(Object.getPrototypeOf(document));
  const shown = (name) =>
    Object.getOwnPropertyDescriptor(parent, name).get.call(document);
  const links = new Map();
  for (const element of document.querySelectorAll("{LINKS}")) {{
    const address = element.href ?? element.src ?? element.data;
    if (typeof address !== "string" || !address) continue;
    if (/^(javascript|data|blob|about):/i.test(address)) continue;
    const name = element.innerText || element.title || element.ariaLabel
      || element.alt || element.querySelector("img")?.alt || "";
    if (!links.get(address)) links.set(address, name.replace(/\\s+/g, " ").trim());
  }}
  return JSON.stringify(own({{
    title: shown("title"),
    text: shown("body")?.innerText ?? "",
    links: own([...links].map(own)),
    client: navigator.userAgent,
    height: document.documentElement.scrollHeight,
  }}));
}}"""


@dataclass(frozen=True)
class OpenedPage:
    """What the window shows at the end of the wait.

    `status` is the one of the first answer. `challenge` tells if the last document
    had the header of a check.
    """

    final_url: str
    status: int
    title: str
    text: str
    links: list[tuple[str, str]]
    client: str
    challenge: bool
    picture: bytes | None


def has_display() -> bool:
    """Tell if a window can open. Only Linux can have no display."""
    names = ("DISPLAY", "WAYLAND_DISPLAY")
    return sys.platform != "linux" or any(variable(name) for name in names)


@contextmanager
def _driver() -> Generator[sync_api.Playwright]:
    """Start the driver, a program of Node.js, and stop it at the end."""
    # The driver and its install read the folder from the environment.
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(state.ensure("browser"))
    # A driver that does not run gives an `Exception` with no class of Playwright.
    try:
        driver = sync_api.sync_playwright().start()
    except Exception as error:
        raise _not_started(str(error)) from error
    try:
        yield driver
    finally:
        driver.stop()


def _program(driver: sync_api.Playwright) -> Path:
    try:
        return Path(driver.chromium.executable_path)
    except sync_api.Error as error:
        raise _not_started(error.message) from error


def _install(executable: Path) -> None:
    """Download Chromium when it is not there. One process at a time does it.

    The call takes less than half a second when Chromium is there, and it repairs a
    download that stopped before its end.
    """
    folder = state.ensure("browser")
    if not executable.is_file():
        terminal.progress(
            "Chromium is not on this computer. If another lmt process downloads it "
            "now, this command waits for the end of that download."
        )
    with state.held("browser-install", timeout=INSTALL_WAIT):
        if not executable.is_file():
            terminal.progress(
                f"Downloading Chromium ({DOWNLOAD_SIZE}) to {folder}. "
                "Only the first run does this."
            )
            # Playwright keeps the browser of each package that has a link here, and
            # the cache of uv keeps the old packages.
            shutil.rmtree(folder / ".links", ignore_errors=True)
        try:
            process.run([sys.executable, *INSTALL], timeout=INSTALL_WAIT)
        except ToolkitError as error:
            message = f"Chromium was not installed: {error.message}"
            raise SetupMissingError(
                message,
                not_done=NO_PAGE,
                next_step=f"allow access to {DOWNLOAD_HOSTS}, then run the command "
                "again. If this is not possible, give the page to the user.",
                code="browser_not_installed",
            ) from error


def _reason(message: str) -> str:
    """Give the useful lines of the long error of a start that failed."""
    log = LOG_LINE.findall(message)
    fatal = [line for line in log if ":FATAL:" in line]
    before = (line.strip(BOX) for line in message.partition("Call log:")[0].split("\n"))
    lines = fatal or log[-SHOWN_LINES:] or [line for line in before if line]
    return " / ".join(lines)[:SHOWN_CHARACTERS]


def _permit_command() -> str:
    """Give the shell command that lets Ubuntu start Chromium with its sandbox."""
    program = state.ensure("browser") / "chromium-*" / "chrome-linux*" / "chrome"
    profile = (
        "abi <abi/4.0>, include <tunables/global> "
        f'profile lmt-browser "{program}" flags=(unconfined) {{ userns, }}'
    )
    file = "/etc/apparmor.d/lmt-browser"
    return (
        f"echo {shlex.quote(profile)} | sudo tee {file} && "
        f"sudo apparmor_parser --replace {file}"
    )


def _not_started(error: str) -> SetupMissingError:
    next_step = (
        "correct the cause that the message gives. The user can install missing "
        "system libraries with `uvx playwright install-deps chromium`. "
        "If this is not possible, give the page to the user."
    )
    if "No usable sandbox" in error:
        next_step = (
            "in a sandbox of the harness, ask the user to approve this command "
            "outside that sandbox. Ubuntu 23.10 and later can also stop Chromium. "
            f"The user can then permit it with `{_permit_command()}`. Tell the user "
            "that each program at this path gets the permission. "
            "If this is not possible, give the page to the user."
        )
    elif "proxy authentication" in error:
        next_step = (
            "Chromium cannot use a SOCKS proxy with a password. Ask the user for an "
            "http:// proxy, or for a proxy with no password, in HTTPS_PROXY."
        )
    return SetupMissingError(
        f"Chromium did not start: {_reason(error)}",
        not_done=NO_PAGE,
        next_step=next_step,
        code="browser_not_started",
    )


def _proxy(url: httpx.URL) -> sync_api.ProxySettings | None:
    proxy = network.proxy_for(url)
    if proxy is None:
        return None
    # The proxy looks up each host name for the two forms of SOCKS in Chromium.
    scheme = proxy.url.scheme.removesuffix("h")
    settings = sync_api.ProxySettings(
        server=f"{scheme}://{proxy.url.netloc.decode()}",
        bypass=",".join(network.direct_hosts()),
    )
    if proxy.url.username:
        settings["username"] = proxy.url.username
        settings["password"] = proxy.url.password
    return settings


@contextmanager
def _start(
    driver: sync_api.Playwright, proxy: sync_api.ProxySettings | None = None
) -> Generator[sync_api.Browser]:
    """Start Chromium in a window, with its sandbox and a new empty profile."""
    try:
        chromium = driver.chromium.launch(
            headless=False, chromium_sandbox=True, proxy=proxy
        )
    except sync_api.Error as error:
        raise _not_started(error.message) from error
    try:
        yield chromium
    finally:
        # A Chromium that stopped before gives one more error here, which would take
        # the place of the first one.
        with suppress(sync_api.Error):
            chromium.close()


def _check_kind(url: httpx.URL, content_type: str) -> None:
    kind = content_type.partition(";")[0].strip().lower()
    if (
        kind in PAGE_TYPES
        or kind.startswith("text/")
        or kind.endswith(("+xml", "+json"))
    ):
        return
    raise _not_a_page(url, f"a file of the type {kind}")


def _not_a_page(url: httpx.URL, what: str) -> InvalidInputError:
    return InvalidInputError(
        f"{url} is {what}, and not a page.",
        not_done="nothing was saved.",
        next_step="download the file, when an approval of the user covers it.",
        code="not_a_page",
    )


def _picture(page: sync_api.Page, picture: Picture | None, height: int) -> bytes | None:
    if picture is None:
        return None
    full = picture == "full"
    height = min(max(height, HEIGHT), MOST_HEIGHT) if full else HEIGHT
    clip = sync_api.FloatRect(x=0, y=0, width=WIDTH, height=height)
    try:
        return page.screenshot(full_page=full, clip=clip)
    except sync_api.Error as error:
        terminal.warn(f"there is no screenshot: {_first_line(error)}.")
        return None


def _first_line(error: sync_api.Error) -> str:
    return CALL.sub("", error.message.split("\n")[0]).rstrip(".")


def _read(
    chromium: sync_api.Browser, url: httpx.URL, wait: float, picture: Picture | None
) -> OpenedPage:
    context = chromium.new_context(
        accept_downloads=False, viewport={"width": WIDTH, "height": HEIGHT}
    )
    page = context.new_page()
    context.on("page", lambda window: window.close())
    documents: list[sync_api.Response] = []

    def keep(answer: sync_api.Response) -> None:
        if answer.request.is_navigation_request() and answer.frame == page.main_frame:
            documents.append(answer)

    page.on("response", keep)
    # Playwright gives no answer only for an address such as about:blank.
    first = cast(
        "sync_api.Response",
        page.goto(
            str(url), wait_until="domcontentloaded", timeout=DOCUMENT_WAIT * 1000
        ),
    )
    _check_kind(url, first.headers.get("content-type", ""))
    page.wait_for_timeout(wait * 1000)
    # `evaluate` has no time limit, and a script of the page can run with no end.
    # A handle holds its text, so `json_value` does not go to the page again.
    handle = page.wait_for_function(READ, timeout=DOCUMENT_WAIT * 1000)
    shown = json.loads(handle.json_value())
    return OpenedPage(
        final_url=page.url,
        status=first.status,
        title=shown["title"],
        text=shown["text"],
        links=[(address, name) for address, name in shown["links"]],
        client=shown["client"],
        challenge=any(name in documents[-1].headers for name in CHALLENGES),
        picture=_picture(page, picture, shown["height"]),
    )


def open_page(url: httpx.URL, *, wait: float, picture: Picture | None) -> OpenedPage:
    """Open one page in a new Chromium, wait, and read what the window shows.

    The function does nothing on the page. It closes each new window and accepts no
    download.
    """
    proxy = _proxy(url)
    with _driver() as driver:
        _install(_program(driver))
        with _start(driver, proxy) as chromium:
            try:
                return _read(chromium, url, wait, picture)
            except sync_api.Error as error:
                reason = _first_line(error)
                if "Download is starting" in reason:
                    raise _not_a_page(url, "a download") from error
                message = f"{url.host} gave no page: {reason}."
                raise ServiceFailedError(
                    message,
                    not_done="nothing was saved.",
                    next_step="check the address and the network. If they are "
                    "correct, take the next route: the user.",
                    code="page_failed",
                ) from error


def check() -> str | None:
    """Open an empty page, and give the version of Chromium.

    Give None when Chromium is not on this computer. The function downloads nothing.
    """
    with _driver() as driver:
        if not _program(driver).is_file():
            return None
        with _start(driver) as chromium:
            try:
                chromium.new_page()
            except sync_api.Error as error:
                raise _not_started(error.message) from error
            return chromium.version
