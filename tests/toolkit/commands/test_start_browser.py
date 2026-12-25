"""`lmt browser` with the real Chromium, as an agent starts it.

The tests get Playwright from pypi.org and Chromium from cdn.playwright.dev, and they
need a display. Each page comes from a server on 127.0.0.1.
"""

import json
import shutil
import threading
from collections.abc import Iterator
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, override

import pytest
from lost_media_toolkit.client.ports import free_port

from tests.toolkit.commands.test_start import SKILL, start, without_keys
from tests.toolkit.local_proxy import HOST

pytestmark = pytest.mark.start

PNG_START = b"\x89PNG\r\n\x1a\n"
PAGE = """<!doctype html><title>日本 page</title>
<h1>A lost film</h1><p style="display:none">hidden</p>
<a href="/film">The film</a> <a href="/film">again</a>
<a href="javascript:void 0">script</a> <a href="mailto:a@example.org">mail</a>
<img name="title"><iframe name="body" src="/frame"></iframe>
<map name="m"><area href="/map" alt="Episode 1"></map>
<video src="clip.mp4"></video><p id="late"></p>
<script>
  Array.prototype.toJSON = Object.prototype.toJSON = () => "changed";
  var Document = function () {};
  window.open("/window");
  setTimeout(() => {
    document.querySelector("#late").textContent =
      "webdriver " + navigator.webdriver + ", cookie " + document.cookie;
  }, 300);
</script>"""


class LocalSite:
    """A server that sets a cookie, and that keeps the headers of each request."""

    def __init__(self) -> None:
        """Start the server on a free port."""
        self.requests: list[tuple[str, dict[str, str]]] = []
        site = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                site.requests.append((self.path, dict(self.headers)))
                file = self.path == "/file.zip"
                self.send_response(HTTPStatus.OK)
                kind = "application/zip" if file else "text/html; charset=utf-8"
                self.send_header("Content-Type", kind)
                self.send_header("Set-Cookie", "seen=yes; Max-Age=9999")
                self.send_header("Content-Security-Policy", "connect-src 'none'")
                self.end_headers()
                self.wfile.write(PAGE.encode())

            @override
            def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
                """Keep the test output clean. An error still shows."""

        self._http = ThreadingHTTPServer((HOST, 0), Handler)
        self.url = f"http://{HOST}:{self._http.server_port}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def headers_of(self, path: str) -> list[dict[str, str]]:
        """Give the headers of each request for a path."""
        return [headers for asked, headers in self.requests if asked == path]

    def close(self) -> None:
        """Stop the server."""
        self._http.shutdown()
        self._http.server_close()


@pytest.fixture
def site() -> Iterator[LocalSite]:
    """Give a site on 127.0.0.1."""
    made = LocalSite()
    yield made
    made.close()


@pytest.fixture(scope="module")
def home(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Give one state folder for the module, so that Chromium arrives one time."""
    return tmp_path_factory.mktemp("home")


@pytest.fixture(scope="module")
def skill(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Give a copy of the skill folder outside the repo."""
    copy = tmp_path_factory.mktemp("cache") / SKILL.name
    return Path(shutil.copytree(SKILL, copy))


def open_page(skill: Path, home: Path, *args: str) -> dict[str, Any]:
    """Run `lmt browser` with its extra, and give the envelope."""
    done = start(
        skill,
        "browser",
        *args,
        "--json",
        cwd=Path.cwd(),
        env=without_keys(home),
        browser=True,
    )
    assert done.stdout, done.stderr
    return json.loads(done.stdout)


def test_two_runs_read_a_page_and_share_no_cookie(
    skill: Path, home: Path, site: LocalSite
) -> None:
    """The text, the links, the PNG and the true client name come from Chromium."""
    first = open_page(skill, home, f"{site.url}/", "--wait", "1", "--full-page")
    second = open_page(skill, home, f"{site.url}/", "--wait", "1")

    assert first["ok"], first["error"]
    assert second["ok"], second["error"]
    result = first["result"]
    text = Path(result["path"]).read_text(encoding="utf-8")
    assert text.startswith(f"日本 page\n{site.url}/\n\nA lost film\n")
    assert "webdriver true, cookie seen=yes" in text
    assert "hidden" not in text
    assert text.split("Links:\n")[1].splitlines() == [
        f"{site.url}/film  The film",
        "mailto:a@example.org  mail",
        f"{site.url}/frame",
        f"{site.url}/map  Episode 1",
        f"{site.url}/clip.mp4",
    ]
    assert list((home / "browser").glob("chromium-*"))
    assert Path(result["screenshot_path"]).read_bytes().startswith(PNG_START)
    asked = site.headers_of("/")
    assert [headers["User-Agent"] for headers in asked] == [result["client"]] * 2
    assert "Chrome/" in result["client"]
    assert "Headless" not in result["client"]
    assert ["Cookie" in headers for headers in asked] == [False, False]


def test_a_download_is_refused(skill: Path, home: Path, site: LocalSite) -> None:
    """The browser accepts no file, and the error tells that this is no page."""
    envelope = open_page(skill, home, f"{site.url}/file.zip")

    assert envelope["error"]["code"] == "not_a_page"


def test_a_site_that_does_not_answer_gives_the_reason(skill: Path, home: Path) -> None:
    """The message has the reason of Chromium, from the first line of its error."""
    envelope = open_page(skill, home, f"http://{HOST}:{free_port()}/")

    error = envelope["error"]
    assert error["code"] == "page_failed"
    assert error["message"].startswith(f"{HOST} gave no page: net::ERR_")
