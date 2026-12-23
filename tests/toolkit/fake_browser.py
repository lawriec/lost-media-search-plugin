"""A false Playwright: Chromium with one page, and no driver and no window."""

from __future__ import annotations

import json
import os
from types import SimpleNamespace
from typing import TYPE_CHECKING, Self

from lost_media_toolkit.client import process
from playwright import sync_api

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

    import pytest

CLIENT = "Mozilla/5.0 (X11; Linux x86_64) Chrome/161.0.0.0 Safari/537.36"
VERSION = "161.0.8219.4"
PICTURE = b"\x89PNG\r\n"
HTML = {"content-type": "text/html; charset=utf-8"}


class FakeBrowser:
    """The driver, the browser, its context and its page in one object.

    A test sets what the page shows, or an error in place of a step. The lists keep
    what the toolkit asked.
    """

    def __init__(self, folder: Path) -> None:
        """Show a small page, with a Chromium that is not installed."""
        self.executable = folder / "chromium" / "chrome"
        self.url = "https://example.org/shown"
        self.shown: dict[str, object] = {
            "title": "A page",
            "text": "Some text.",
            "links": [["https://example.org/a", "A link"], ["https://b.test/", ""]],
            "client": CLIENT,
            "height": 3000,
        }
        self.answers = [(200, HTML)]
        self.errors: dict[str, sync_api.Error] = {}
        self.install_error: Exception | None = None
        self.launches: list[dict[str, object]] = []
        self.contexts: list[dict[str, object]] = []
        self.visits: list[str] = []
        self.waits: list[float] = []
        self.limits: list[float] = []
        self.folder = ""
        self.pictures: list[dict[str, object]] = []
        self.installs: list[tuple[str, ...]] = []
        self.driver_error: Exception | None = None
        self.stopped = 0
        self.closed = 0
        self.closed_windows = 0
        self.main_frame = object()
        self._listeners: dict[str, Callable[..., None]] = {}

    @classmethod
    def install(cls, monkeypatch: pytest.MonkeyPatch, folder: Path) -> Self:
        """Give the toolkit this Playwright, and a display."""
        fake = cls(folder)
        monkeypatch.setattr(sync_api, "sync_playwright", lambda: fake)
        monkeypatch.setenv("DISPLAY", ":0")
        # The toolkit sets this variable, and the end of the test puts it back.
        monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", "")
        return fake

    def put_chromium(self) -> None:
        """Make the program of Chromium, as its download does."""
        self.executable.parent.mkdir(exist_ok=True)
        self.executable.touch()

    def run(self, args: Sequence[str], *, timeout: float) -> process.Completed:
        """Take the place of the process that installs Chromium."""
        assert timeout > 0
        self.installs.append(tuple(args))
        if self.install_error is not None:
            raise self.install_error
        self.put_chromium()
        return process.Completed(tuple(args), 0, "", "")

    def _step(self, name: str) -> None:
        if name in self.errors:
            raise self.errors[name]

    def start(self) -> Self:
        """Start the driver, which reads its folder from the environment."""
        self.folder = os.environ["PLAYWRIGHT_BROWSERS_PATH"]
        if self.driver_error is not None:
            raise self.driver_error
        return self

    def stop(self) -> None:
        """Stop the driver."""
        self.stopped += 1

    @property
    def chromium(self) -> Self:
        """Give the type of the browser."""
        return self

    @property
    def executable_path(self) -> str:
        """Give the path of the program of Chromium."""
        self._step("platform")
        return str(self.executable)

    def launch(self, **options: object) -> Self:
        """Start the browser."""
        self._step("launch")
        self.launches.append(options)
        return self

    @property
    def version(self) -> str:
        """Give the version of the browser."""
        return VERSION

    def close(self) -> None:
        """Close the browser."""
        self.closed += 1
        self._step("close")

    def new_context(self, **options: object) -> Self:
        """Make a context with an empty profile."""
        self.contexts.append(options)
        return self

    def new_page(self) -> Self:
        """Open the one page."""
        self._step("new_page")
        return self

    def on(self, event: str, listener: Callable[..., None]) -> None:
        """Keep a listener."""
        self._listeners[event] = listener

    def goto(self, url: str, *, wait_until: str, timeout: float) -> SimpleNamespace:
        """Open the address: the page opens a window, and each answer arrives."""
        assert wait_until == "domcontentloaded"
        self.limits.append(timeout)
        self.visits.append(url)
        self._step("goto")
        self._listeners["page"](SimpleNamespace(close=self._close_window))
        for frame, navigation in ((self.main_frame, False), (object(), True)):
            self._listeners["response"](
                answer_of(500, {}, frame, navigation=navigation)
            )
        given = [
            answer_of(status, headers, self.main_frame, navigation=True)
            for status, headers in self.answers
        ]
        for answer in given:
            self._listeners["response"](answer)
        return given[0]

    def _close_window(self) -> None:
        self.closed_windows += 1

    def wait_for_timeout(self, milliseconds: float) -> None:
        """Pass the time of --wait."""
        self.waits.append(milliseconds)

    def wait_for_function(self, _script: str, *, timeout: float) -> SimpleNamespace:
        """Read the page."""
        self.limits.append(timeout)
        self._step("read")
        return SimpleNamespace(json_value=lambda: json.dumps(self.shown))

    def screenshot(self, **options: object) -> bytes:
        """Give a PNG."""
        self._step("screenshot")
        self.pictures.append(options)
        return PICTURE


def answer_of(
    status: int,
    headers: dict[str, str],
    frame: object,
    *,
    navigation: bool,
) -> SimpleNamespace:
    """Give an answer in the form of Playwright."""
    request = SimpleNamespace(is_navigation_request=lambda: navigation)
    return SimpleNamespace(status=status, headers=headers, frame=frame, request=request)
