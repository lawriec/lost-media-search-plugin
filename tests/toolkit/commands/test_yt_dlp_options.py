"""The start command of yt-dlp with the options file, as an agent runs it.

uvx gets yt-dlp from pypi.org, and each web address is a server on this computer.
"""

import json
import re
import shlex
import shutil
import sys
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest
from lost_media_toolkit.client import ports, process

SKILL = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search"
)
START = re.compile(r'^uvx .*yt-dlp\.conf"', re.MULTILINE)
INVENTED = "invented-value"
COOKIES = f"""# Netscape HTTP Cookie File
{ports.LOCAL}\tFALSE\t/\tFALSE\t0\tinvented\t{INVENTED}
"""
NO_WAIT = ("--min-sleep-interval", "0", "--max-sleep-interval", "0")
PLAYLIST = """#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:1
#EXTINF:1,
part-1.ts
#EXTINF:1,
lost.ts
#EXTINF:1,
part-3.ts
#EXT-X-ENDLIST
"""

pytestmark = pytest.mark.start


class Site:
    """A web server on this computer that keeps the cookies of each request."""

    def __init__(self) -> None:
        """Start with one video, and a stream that lost its second part."""
        self.files = {
            "/tape.mp4": ("video/mp4", b"first copy"),
            "/stream.m3u8": ("application/vnd.apple.mpegurl", PLAYLIST.encode()),
            "/part-1.ts": ("video/mp2t", b"one"),
            "/part-3.ts": ("video/mp2t", b"three"),
        }
        self.cookies: list[str | None] = []
        site = self

        class Handler(BaseHTTPRequestHandler):
            """Give each file of the site."""

            def do_GET(self) -> None:
                """Send the file, or 404."""
                site.cookies.append(self.headers["Cookie"])
                kind, body = site.files.get(self.path, ("text/plain", b""))
                self.send_response(200 if body else 404)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
                """Keep the test output clean. An error still shows."""

        self.server = ThreadingHTTPServer((ports.LOCAL, 0), Handler)
        self.address = f"http://{ports.LOCAL}:{self.server.server_port}"


@pytest.fixture
def site() -> Iterator[Site]:
    """Run the web server during one test."""
    made = Site()
    thread = Thread(target=made.server.serve_forever)
    thread.start()
    yield made
    made.server.shutdown()
    thread.join()
    made.server.server_close()


@pytest.fixture
def skill(tmp_path: Path) -> Path:
    """Give a copy of the skill in a folder that has a space in its name."""
    copy = tmp_path / "the plugins" / SKILL.name
    shutil.copytree(SKILL, copy)
    return copy


@pytest.fixture(autouse=True)
def investigation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Work in an empty folder, with a user who has a cookies file for yt-dlp."""
    settings = tmp_path / "settings"
    (settings / "yt-dlp").mkdir(parents=True)
    cookies = tmp_path / "cookies.txt"
    cookies.write_text(COOKIES, encoding="utf-8")
    (settings / "yt-dlp" / "config").write_text(
        f'--cookies "{cookies}"\n', encoding="utf-8"
    )
    if sys.platform == "win32":
        monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
        monkeypatch.setenv("APPDATA", str(settings))
    else:
        monkeypatch.setenv("XDG_CONFIG_HOME", str(settings))
    folder = tmp_path / "the investigation"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def yt_dlp(skill: Path, *options: str) -> process.Completed:
    """Run yt-dlp with the start command that the text of the skill gives."""
    text = (skill / "sources" / "video-sites.md").read_text(encoding="utf-8")
    [command] = START.findall(text)
    args = [part.replace("<skill folder>", str(skill)) for part in shlex.split(command)]
    return process.run([*args, *options], timeout=300, allow=range(256))


def names(folder: Path) -> set[str]:
    """Give the name of each file of the investigation, with no date."""
    found = [path.name for path in (folder / "files").iterdir()]
    assert all(re.match(r"20\d{6}-", name) for name in found), found
    return {name[9:] for name in found}


def test_a_download_uses_the_cookies_of_the_user_and_does_not_keep_them(
    skill: Path, site: Site, investigation: Path
) -> None:
    """The configuration file of the user loads together with the options file.

    The data file goes into an investigation that the user can publish.
    """
    done = yt_dlp(skill, *NO_WAIT, f"{site.address}/tape.mp4")

    assert done.code == 0, done.stderr
    assert set(site.cookies) == {f"invented={INVENTED}"}
    assert names(investigation) == {"generic-tape.mp4", "generic-tape.info.json"}
    for path in (investigation / "files").iterdir():
        assert INVENTED not in path.read_text(encoding="utf-8"), path


def test_a_second_download_does_not_replace_the_first(
    skill: Path, site: Site, investigation: Path
) -> None:
    """A site can replace a video, and the first copy is then the only one."""
    yt_dlp(skill, *NO_WAIT, f"{site.address}/tape.mp4")
    first = {path: path.read_bytes() for path in (investigation / "files").iterdir()}
    site.files["/tape.mp4"] = ("video/mp4", b"another video")

    done = yt_dlp(skill, *NO_WAIT, f"{site.address}/tape.mp4")

    assert done.code == 0, done.stderr
    assert b"first copy" in first.values()
    assert first == {
        path: path.read_bytes() for path in (investigation / "files").iterdir()
    }


def test_a_stream_with_a_missing_part_is_an_error(
    skill: Path, site: Site, investigation: Path
) -> None:
    """A copy with a hole must not look like a complete copy."""
    done = yt_dlp(
        skill, *NO_WAIT, "--fragment-retries", "0", f"{site.address}/stream.m3u8"
    )

    assert done.code != 0
    assert not list((investigation / "files").glob("*.mp4"))


@pytest.mark.parametrize(
    ("options", "name"),
    [
        ((), "site-x1-1080p.mp4"),
        (("-S", "res:480"), "site-x1-480p.mp4"),
        (("--download-sections", "*5-9"), "site-x1-1080p-from-5s.mp4"),
        (("-o", "other/%(id)s.%(ext)s"), "x1.mp4"),
    ],
)
def test_each_copy_of_a_video_has_its_own_name(
    skill: Path, tmp_path: Path, options: tuple[str, ...], name: str
) -> None:
    """A small copy or a cut does not stop the download of the best copy.

    The data of the video is made by hand, so yt-dlp sends no request.
    """
    formats = [
        {"format_id": str(height), "height": height, "ext": "mp4", "url": "http://x"}
        for height in (480, 1080)
    ]
    data = {
        "id": "x1",
        "title": "The tape",
        "extractor": "site",
        "extractor_key": "Site",
        "webpage_url": "http://x/x1",
        "duration": 60,
        "epoch": 1_700_000_000,
        "formats": formats,
    }
    saved = tmp_path / "data.json"
    saved.write_text(json.dumps(data), encoding="utf-8")

    done = yt_dlp(
        skill, "--load-info-json", str(saved), "--print", "filename", *options
    )

    assert done.stdout.strip().endswith(name), done.stdout + done.stderr
