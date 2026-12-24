"""The command `lmt browser`, with a false Playwright in place of the library."""

import importlib
import importlib.abc
import json
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import browser, process
from lost_media_toolkit.commands import doctor
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import web_page
from playwright import sync_api

from tests.toolkit.fake_browser import CLIENT, HTML, PICTURE, VERSION, FakeBrowser

URL = "https://example.org/a"
SOCKS = "BrowserType.launch: Browser does not support socks5 proxy authentication"
SIGNED = ("https://me:secret@example.org/", "https://me:secret@a:b/")
START_LINE = 'toolkit[browser]" lmt browser <URL>'
CHALLENGE = {**HTML, "cf-mitigated": "challenge"}
NO_SANDBOX = """BrowserType.launch: Target page, context or browser has been closed
Browser logs:
Chromium sandboxing failed!
Call log:
  - <launched> pid=15
  - [pid=15][err] [15:15:ERROR:file_io_posix.cc:209] settings.dat: Read-only
  - [pid=15][err] [15:15:FATAL:zygote_host_impl_linux.cc:145] No usable sandbox!
  - [pid=15][err]
  - [pid=15][err] [15:15:ERROR:file_io_posix.cc:154] new.dmp: Read-only file system
"""
NO_SERVER = """BrowserType.launch: Target page, context or browser has been closed
Call log:
  - [pid=1][err] one
  - [pid=1][err] two
  - [pid=1][err] Missing X server or $DISPLAY
  - [pid=1][err] The platform failed to initialize.  Exiting.
"""
NO_LIBRARY = """BrowserType.launch:
╔══════════════════════════════════════════════════════╗
║ Host system is missing dependencies to run browsers. ║
║     libnss3.so                                       ║
╚══════════════════════════════════════════════════════╝
"""


@pytest.fixture
def fake(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_network_variables: None
) -> FakeBrowser:
    """Give a Playwright with a Chromium on this computer."""
    del no_network_variables
    made = FakeBrowser.install(monkeypatch, tmp_path)
    made.put_chromium()
    monkeypatch.setattr(process, "run", made.run)
    return made


def invoke(*args: str) -> Result:
    """Run `lmt browser`."""
    return CliRunner().invoke(main, ["browser", *args])


def envelope_of(*args: str) -> dict:
    """Run `lmt browser` with --json, and give the envelope."""
    return json.loads(invoke(*args, "--json").stdout)


@pytest.mark.usefixtures("fake")
def test_the_result_holds_the_page_and_the_path_of_its_text(tmp_path: Path) -> None:
    """The text file has the title, the address, the visible text and the links."""
    envelope = envelope_of(URL)

    [path] = envelope["files"]
    assert envelope["ok"]
    assert envelope["result"] == {
        "url": URL,
        "final_url": "https://example.org/shown",
        "title": "A page",
        "status": 200,
        "client": CLIENT,
        "characters": 10,
        "link_count": 2,
        "check_seen": False,
        "path": path,
        "screenshot_path": None,
    }
    assert Path(path).parent == tmp_path / "files"
    assert Path(path).read_text(encoding="utf-8") == (
        "A page\nhttps://example.org/shown\n\nSome text.\n\nLinks:\n"
        "https://example.org/a  A link\nhttps://b.test/\n"
    )


def test_the_plain_text_names_the_files(fake: FakeBrowser) -> None:
    """A person sees the title, the counts and the paths."""
    result = invoke(URL, "--screenshot", "--out", "page.txt")

    assert result.exit_code == 0, result.output
    assert result.stdout == (
        "A page (https://example.org/shown, status 200)\n"
        "10 characters of text and 2 links are in:\n"
        f"{Path('page.txt').resolve()}\n"
        "The screenshot is in:\n"
        f"{Path('page.txt.png').resolve()}\n"
    )
    assert fake.visits == [URL]


def test_chromium_has_a_window_its_sandbox_and_no_other_change(
    fake: FakeBrowser,
) -> None:
    """No option gives another client name, a header, a language or a script."""
    invoke(URL)

    assert fake.launches == [
        {"headless": False, "chromium_sandbox": True, "proxy": None}
    ]
    assert fake.contexts == [
        {"accept_downloads": False, "viewport": {"width": 1280, "height": 720}}
    ]


def test_each_new_window_closes_and_the_browser_closes(fake: FakeBrowser) -> None:
    """The command opens one page, and Playwright deletes the profile at the close."""
    invoke(URL, "--wait", "7")

    assert (fake.closed_windows, fake.closed, fake.stopped) == (1, 1, 1)
    assert fake.waits == [7000]
    assert fake.limits == [30_000, 30_000]


@pytest.mark.usefixtures("fake")
def test_the_command_keeps_the_time_of_its_visit_to_the_host() -> None:
    """The next request to the host waits for the rest of the interval."""
    invoke(URL)

    assert Path("lmt-state/pace/example.org").is_file()


@pytest.mark.parametrize(
    ("args", "asked"),
    [
        (["--screenshot"], (False, 720)),
        (["--full-page"], (True, 3000)),
        (["--full-page", "--screenshot"], (True, 3000)),
    ],
    ids=["window", "full", "both"],
)
def test_a_screenshot_shows_the_window_or_the_full_page(
    fake: FakeBrowser, args: list[str], asked: tuple[bool, int]
) -> None:
    """The screenshot comes from the same visit as the text."""
    envelope = envelope_of(URL, *args)

    [picture] = fake.pictures
    full, height = asked
    clip = {"x": 0, "y": 0, "width": 1280, "height": height}
    assert picture == {"full_page": full, "clip": clip}
    path = Path(envelope["result"]["screenshot_path"])
    assert path.read_bytes() == PICTURE
    assert path.suffix == ".png"
    assert envelope["files"] == [envelope["result"]["path"], str(path)]
    assert fake.visits == [URL]


@pytest.mark.parametrize(("page", "picture"), [(50, 720), (90_000, 10_000)])
def test_a_full_page_has_a_least_and_a_most_height(
    fake: FakeBrowser, page: int, picture: int
) -> None:
    """A page with no end gives no picture of 90,000 pixels."""
    fake.shown["height"] = page

    invoke(URL, "--full-page")

    assert fake.pictures[0]["clip"] == {
        "x": 0,
        "y": 0,
        "width": 1280,
        "height": picture,
    }


def test_a_screenshot_that_fails_keeps_the_text(fake: FakeBrowser) -> None:
    """A warning gives the reason."""
    fake.errors["screenshot"] = sync_api.TimeoutError(
        "Page.screenshot: Timeout 30000ms exceeded.\nCall log:"
    )

    envelope = envelope_of(URL, "--screenshot")

    assert envelope["ok"]
    assert envelope["result"]["screenshot_path"] is None
    assert envelope["warnings"] == ["there is no screenshot: Timeout 30000ms exceeded."]


@pytest.mark.parametrize("out", ["taken/page.txt", "page.txt"])
def test_a_file_that_has_no_place_stops_the_command_before_the_visit(
    fake: FakeBrowser, out: str
) -> None:
    """The site gets no visit for a text or a picture that cannot be written."""
    Path("taken").write_text("x", encoding="utf-8")
    Path("page.txt.png").mkdir()

    error = envelope_of(URL, "--full-page", "--out", out)["error"]

    assert (error["code"], error["exit"]) == ("not_writable", 2)
    assert fake.launches == []


def test_a_character_that_utf_8_does_not_have_does_not_stop_the_command(
    fake: FakeBrowser,
) -> None:
    """A script of a page can cut a pair of UTF-16 in two."""
    fake.shown["text"] = "a\ud800b"

    result = invoke(URL, "--out", "page.txt")

    assert result.exit_code == 0, result.output
    assert "a?b" in Path("page.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "url", ["a.test", "ftp://a.test/", "http://", "file:///a", *SIGNED]
)
def test_an_address_that_is_not_of_the_web_opens_nothing(
    fake: FakeBrowser, url: str
) -> None:
    """Only a full http or https address is a page."""
    result = invoke(url, "--json")

    assert result.exit_code == InvalidInputError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "not_a_page"
    assert "secret" not in result.output
    assert fake.launches == []


def test_only_the_file_has_all_of_a_long_title(fake: FakeBrowser) -> None:
    """A page can have a title of some megabytes."""
    fake.shown["title"] = "t" * 9000

    envelope = envelope_of(URL)

    assert len(envelope["result"]["title"]) == web_page.MOST_TITLE
    assert "t" * 9000 in Path(envelope["files"][0]).read_text(encoding="utf-8")


@pytest.mark.parametrize("kind", ["application/pdf", "image/png", "video/mp4"])
def test_a_file_that_the_window_can_show_is_not_a_page(
    fake: FakeBrowser, kind: str
) -> None:
    """Chromium shows a PDF or a picture, but it has no text of a page."""
    fake.answers = [(200, {"content-type": kind})]

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("not_a_page", 2)
    assert kind in error["message"]
    assert fake.closed == 1


@pytest.mark.parametrize(
    "headers",
    [{}, {"content-type": "application/rss+xml"}, {"content-type": "Text/Plain"}],
)
def test_a_text_that_is_not_html_is_a_page(
    fake: FakeBrowser, headers: dict[str, str]
) -> None:
    """The window shows such a text, and an answer can have no type."""
    fake.answers = [(200, headers)]

    assert envelope_of(URL)["ok"]


def test_a_download_is_not_a_page(fake: FakeBrowser) -> None:
    """The browser accepts no download, and Playwright then gives an error."""
    fake.errors["goto"] = sync_api.Error("Page.goto: Download is starting\nCall log:")

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("not_a_page", 2)


@pytest.mark.parametrize("step", ["goto", "read"])
def test_a_page_that_does_not_answer_fails(fake: FakeBrowser, step: str) -> None:
    """The time limit is also for a page whose script runs with no end."""
    fake.errors[step] = sync_api.TimeoutError(
        "Page.goto: Timeout 30000ms exceeded.\nCall log:\n  - navigating"
    )

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("page_failed", 4)
    assert error["message"] == ("example.org gave no page: Timeout 30000ms exceeded.")
    assert fake.closed == 1


@pytest.mark.parametrize(
    ("answers", "title", "text"),
    [
        ([(403, CHALLENGE)], "Un momento...", "Verifica"),
        ([(403, HTML)], "Just a moment...", "Performing a check"),
        ([(202, HTML)], "", "Let's confirm you are human"),
    ],
    ids=["header", "Cloudflare", "Amazon"],
)
def test_a_check_that_stays_is_a_refusal_with_its_files(
    fake: FakeBrowser, answers: list[tuple[int, dict[str, str]]], title: str, text: str
) -> None:
    """The command does nothing with the check, and the page goes to the user."""
    fake.answers = answers
    fake.shown |= {"title": title, "text": text}

    envelope = envelope_of(URL, "--screenshot")

    error, result = envelope["error"], envelope["result"]
    assert (error["code"], error["exit"]) == ("page_refused", 4)
    assert "the user" in error["next"]
    assert result["check_seen"] is True
    assert envelope["files"] == [result["path"], result["screenshot_path"]]
    assert text in Path(result["path"]).read_text(encoding="utf-8")


def test_a_check_that_passes_with_no_action_gives_the_page(fake: FakeBrowser) -> None:
    """The status is the one of the first answer, so it is no proof."""
    fake.answers = [(403, CHALLENGE), (200, HTML)]

    result = envelope_of(URL)["result"]

    assert (result["status"], result["check_seen"]) == (403, False)


def test_a_long_page_about_a_check_is_no_check(fake: FakeBrowser) -> None:
    """An article can hold the words of a check."""
    fake.shown["text"] = "Just a moment... " + "word " * 300

    assert envelope_of(URL)["ok"]


def test_the_first_run_downloads_chromium_and_says_so(fake: FakeBrowser) -> None:
    """The links of old packages go, because Playwright keeps their browsers."""
    fake.executable.unlink()
    links = Path("lmt-state/browser/.links")
    links.mkdir(parents=True)

    first = invoke(URL)
    second = invoke("https://b.test/")

    assert (first.exit_code, second.exit_code) == (0, 0)
    assert "If another lmt process downloads it now" in first.stderr
    assert "Downloading Chromium (200 to 330 MB) to " in first.stderr
    assert "Downloading" not in second.stderr
    assert not links.exists()
    assert fake.folder == str(links.parent.resolve())
    command = ["-I", "-m", "playwright", "install", "--no-shell", "chromium"]
    assert [list(call) for call in fake.installs] == [[sys.executable, *command]] * 2


def test_a_download_of_chromium_that_fails_names_the_hosts(fake: FakeBrowser) -> None:
    """A closed network must permit the two hosts."""
    fake.executable.unlink()
    fake.install_error = ServiceFailedError(
        "'playwright install' stopped with exit code 1: getaddrinfo ENOTFOUND",
        not_done="x.",
        next_step="y.",
        code="program_failed",
    )

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("browser_not_installed", 3)
    assert "ENOTFOUND" in error["message"]
    assert "cdn.playwright.dev and storage.googleapis.com" in error["next"]


@pytest.mark.parametrize(
    ("log", "message", "step"),
    [
        (NO_SANDBOX, "[15:15:FATAL:zygote_host_impl_linux.cc:145]", "outside that"),
        (NO_SERVER, "two / Missing X server or $DISPLAY / The", "install-deps"),
        (NO_LIBRARY, "missing dependencies to run browsers. / libnss3", "install-deps"),
        (SOCKS, "socks5 proxy authentication", "http:// proxy"),
    ],
    ids=["sandbox", "server", "library", "proxy"],
)
def test_a_chromium_that_does_not_start_gives_its_reason(
    fake: FakeBrowser, log: str, message: str, step: str
) -> None:
    """The command never starts Chromium again with no sandbox."""
    fake.errors["launch"] = sync_api.Error(log)

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("browser_not_started", 3)
    assert message in error["message"]
    assert step in error["next"]


def test_the_next_step_permits_the_chromium_of_the_state_folder(
    fake: FakeBrowser, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Ubuntu needs the real path, which can hold a space."""
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "my state"))
    fake.errors["launch"] = sync_api.Error(NO_SANDBOX)

    next_step = envelope_of(URL)["error"]["next"]

    folder = tmp_path.resolve() / "my state" / "browser"
    path = folder / "chromium-*" / "chrome-linux*" / "chrome"
    assert f'profile lmt-browser "{path}" flags=(unconfined) {{ userns, }}' in next_step
    assert "sudo apparmor_parser --replace /etc/apparmor.d/lmt-browser`" in next_step


def test_chromium_gets_the_proxy_of_the_environment(
    fake: FakeBrowser, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A host of NO_PROXY is also for its subdomains, and Chromium needs the two."""
    monkeypatch.setenv("HTTPS_PROXY", "http://me:p%40ss@proxy.test:3128")
    monkeypatch.setenv("NO_PROXY", "a.test, .b.test, [::1], fe80::/10, 10.0.0.0/8")

    invoke(URL)

    assert fake.launches[0]["proxy"] == {
        "server": "http://proxy.test:3128",
        "bypass": "a.test,.a.test,.b.test,[::1],fe80::/10,10.0.0.0/8",
        "username": "me",
        "password": "p@ss",
    }


def test_chromium_can_use_a_socks_proxy(
    fake: FakeBrowser, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Chromium has one name for the two forms."""
    monkeypatch.setenv("ALL_PROXY", "socks5h://proxy.test:1080")

    invoke(URL)

    assert fake.launches[0]["proxy"] == {
        "server": "socks5://proxy.test:1080",
        "bypass": "",
    }


@pytest.fixture
def no_display(fake: FakeBrowser, monkeypatch: pytest.MonkeyPatch) -> FakeBrowser:
    """Remove the display of Linux."""
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY")
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    return fake


def test_with_no_display_nothing_starts(no_display: FakeBrowser) -> None:
    """The next step is the user, and not a virtual display."""
    no_display.executable.unlink()

    error = envelope_of(URL)["error"]

    assert (error["code"], error["exit"]) == ("no_display", 3)
    assert "the user" in error["next"]
    assert no_display.installs == []
    assert web_page.check_browser() == Check("browser", "skip", web_page.NO_DISPLAY)


@pytest.mark.parametrize(
    ("platform", "variable"), [("linux", "WAYLAND_DISPLAY"), ("win32", None)]
)
def test_wayland_and_other_systems_have_a_display(
    no_display: FakeBrowser,
    monkeypatch: pytest.MonkeyPatch,
    platform: str,
    variable: str | None,
) -> None:
    """Only Linux names its display in a variable."""
    monkeypatch.setattr(sys, "platform", platform)
    if variable is not None:
        monkeypatch.setenv(variable, "wayland-0")

    invoke(URL)

    assert no_display.visits == [URL]


@pytest.fixture
def import_again(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Import the module again after the test changes how Playwright loads."""
    yield
    monkeypatch.undo()
    importlib.reload(browser)


class BrokenLibrary(importlib.abc.MetaPathFinder):
    """A finder that fails as a Playwright with a missing system library fails."""

    def find_spec(self, name: str, *_: object) -> None:
        """Fail for Playwright, and let the other finders find each other module."""
        if name == "playwright":
            message = "DLL load failed while importing _greenlet"
            raise ImportError(message)


@pytest.mark.usefixtures("import_again")
def test_with_no_extra_the_command_gives_the_start_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The base install has no Playwright, and that is no failure of the doctor."""
    monkeypatch.setitem(sys.modules, "playwright", None)
    importlib.reload(browser)

    error = envelope_of(URL)["error"]
    check = web_page.check_browser()

    assert (error["code"], error["exit"]) == ("extra_missing", 3)
    assert START_LINE in error["next"]
    assert "the user" in error["next"]
    assert check.state == "skip"
    assert START_LINE in check.remedy


@pytest.mark.usefixtures("import_again")
def test_a_playwright_that_does_not_load_is_a_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each other command still imports the toolkit."""
    for name in [name for name in sys.modules if name.startswith("playwright")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setattr(sys, "meta_path", [BrokenLibrary(), *sys.meta_path])
    importlib.reload(browser)

    error = envelope_of(URL)["error"]
    check = web_page.check_browser()

    assert (error["code"], error["exit"]) == ("browser_not_started", 3)
    assert "DLL load failed" in error["message"]
    assert check.state == "fail"
    assert "DLL load failed" in check.detail


def test_the_check_opens_an_empty_page(fake: FakeBrowser) -> None:
    """With the extra and Chromium, the check starts Chromium and visits no site."""
    assert web_page.check_browser() == Check(
        "browser", "ok", f"Chromium {VERSION} opens a page."
    )
    assert (fake.visits, fake.closed) == ([], 1)


@pytest.mark.parametrize("step", ["driver", "platform"])
def test_a_driver_that_does_not_run_is_no_defect(fake: FakeBrowser, step: str) -> None:
    """Playwright raises a plain Exception when its program ends at once."""
    reason = "Connection closed while reading from the driver"
    fake.driver_error = Exception(reason) if step == "driver" else None
    fake.errors["platform"] = sync_api.Error(reason)

    error = envelope_of(URL)["error"]
    [check] = doctor.run_check(*web_page.doctor_checks())

    assert (error["code"], error["exit"]) == ("browser_not_started", 3)
    assert reason in error["message"]
    assert (check.name, check.state) == ("browser", "fail")


def test_the_first_error_stays_when_chromium_stops(fake: FakeBrowser) -> None:
    """The close of a Chromium that stopped is one more error."""
    fake.errors["read"] = sync_api.Error("Playwright connection closed")
    fake.errors["close"] = sync_api.Error("Browser.close: Target closed")

    error = envelope_of(URL)["error"]

    assert error["code"] == "page_failed"
    assert error["message"] == (
        "example.org gave no page: Playwright connection closed."
    )


def test_the_check_tells_when_chromium_opens_no_page(fake: FakeBrowser) -> None:
    """An error after the start is also a failure of this check only."""
    fake.errors["new_page"] = sync_api.Error("Browser.new_page: Target crashed")

    [check] = doctor.run_check(*web_page.doctor_checks())

    assert (check.name, check.state) == ("browser", "fail")
    assert "Target crashed" in check.detail


def test_the_check_downloads_no_chromium(fake: FakeBrowser) -> None:
    """The first run of the command downloads it, so its absence is no failure."""
    fake.executable.unlink()

    check = web_page.check_browser()

    assert check.state == "skip"
    assert "The first run of `lmt browser` downloads it" in check.remedy
    assert fake.installs == []
