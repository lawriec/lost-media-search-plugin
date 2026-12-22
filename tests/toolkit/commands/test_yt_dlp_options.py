"""The start command of yt-dlp with the options file, as an agent runs it.

uvx gets yt-dlp from pypi.org, and each web address is a server on this computer.
"""

import json
import re
import shlex
import shutil
import time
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
ONE_MINUTE = 60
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
    """Work in an empty folder, with a user who has a configuration of yt-dlp.

    It has a cookies file, a folder for all videos, and a list of the videos that
    the user has, which holds the test video.
    """
    settings = tmp_path / "settings"
    (settings / "yt-dlp").mkdir(parents=True)
    cookies = tmp_path / "cookies.txt"
    cookies.write_text(COOKIES, encoding="utf-8")
    seen = tmp_path / "seen.txt"
    seen.write_text("generic tape\n", encoding="utf-8")
    (settings / "yt-dlp" / "config").write_text(
        f'--cookies "{cookies}"\n'
        f'-P "{tmp_path / "videos"}"\n'
        f'--download-archive "{seen}"\n',
        encoding="utf-8",
    )
    # yt-dlp looks there first on each system, so no file of the developer loads.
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
    assert names(investigation) == {
        "generic-tape-mp4.mp4",
        "generic-tape-mp4.info.json",
    }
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
    """A copy with a hole must not look like a complete copy.

    The limit of an agent for one command is often two minutes.
    """
    start = time.monotonic()

    done = yt_dlp(skill, *NO_WAIT, f"{site.address}/stream.m3u8")

    assert done.code != 0
    assert time.monotonic() - start < ONE_MINUTE
    assert not list((investigation / "files").glob("*.mp4"))


def saved_video(folder: Path, **fields: str) -> str:
    """Write the data of a video, made by hand, so that yt-dlp sends no request."""
    formats = [
        {"format_id": name, "height": height, "ext": "mp4", "url": "http://x"}
        for name, height in (("small", 480), ("sharp", 480), ("best", 1080))
    ]
    captions = [{"ext": "json3", "data": '{"events": []}'}]
    data = {
        "id": "x 1",
        "title": "The tape",
        "description": "From a tape of 1998.",
        "extractor": "site",
        "extractor_key": "Site",
        "webpage_url": "http://x/x1",
        "duration": 60,
        "epoch": 1_700_000_000,
        "formats": formats,
        "automatic_captions": {"en-orig": captions},
        **fields,
    }
    path = folder / "data.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


@pytest.mark.parametrize(
    ("options", "name"),
    [
        ((), "-site-x_1-1080p-best.mp4"),
        (("-f", "small"), "-site-x_1-480p-small.mp4"),
        (("-f", "sharp"), "-site-x_1-480p-sharp.mp4"),
        (("--download-sections", "*5-9"), "-site-x_1-1080p-best-from-5s-to-9s.mp4"),
        (("--download-sections", "*5-20"), "-site-x_1-1080p-best-from-5s-to-20s.mp4"),
        (("-o", "other/%(id)s.%(ext)s"), "/x_1.mp4"),
    ],
)
def test_each_copy_of_a_video_has_its_own_name(
    skill: Path, tmp_path: Path, options: tuple[str, ...], name: str
) -> None:
    """With one name for two copies, yt-dlp does not download the second one."""
    data = saved_video(tmp_path)

    done = yt_dlp(skill, "--load-info-json", data, "--print", "filename", *options)

    shown = done.stdout.strip().replace("\\", "/")
    assert shown.endswith(name), done.stdout + done.stderr


def test_the_captions_have_the_name_that_the_skill_gives_to_lmt_captions(
    skill: Path, tmp_path: Path, investigation: Path
) -> None:
    """The page of a video goes away with it, so its text is also in a file."""
    done = yt_dlp(
        skill,
        *("--load-info-json", saved_video(tmp_path), "--skip-download"),
        *("--write-auto-subs", "--sub-langs", "en-orig", "--sub-format", "json3"),
        *("--sleep-subtitles", "0"),
    )

    assert done.code == 0, done.stderr
    assert names(investigation) == {
        "site-x_1.en-orig.json3",
        "site-x_1-1080p-best.description",
        "site-x_1-1080p-best.info.json",
    }
    [data] = (investigation / "files").glob("*.info.json")
    seen = json.loads(data.read_text(encoding="utf-8"))["all_formats"]
    assert {each["format_id"] for each in json.loads(seen)} == {
        "small",
        "sharp",
        "best",
    }


@pytest.mark.parametrize(
    ("uploader", "kept"), [("person@example.com", ""), ("A Person", "A Person")]
)
def test_the_data_file_keeps_no_email_address_of_an_uploader(
    skill: Path, tmp_path: Path, investigation: Path, uploader: str, kept: str
) -> None:
    """The Internet Archive gives the address of the person as the uploader."""
    data = saved_video(tmp_path, uploader=uploader)

    done = yt_dlp(skill, "--load-info-json", data, "--skip-download")

    assert done.code == 0, done.stderr
    [written] = (investigation / "files").glob("*.info.json")
    assert json.loads(written.read_text(encoding="utf-8"))["uploader"] == kept


def test_an_item_with_many_videos_keeps_no_email_address(
    skill: Path, tmp_path: Path, investigation: Path
) -> None:
    """yt-dlp copies the uploader of the item into the data file of each video."""
    video = json.loads(Path(saved_video(tmp_path)).read_text(encoding="utf-8"))
    item = {
        "_type": "playlist",
        "id": "tapes",
        "extractor": "site",
        "extractor_key": "Site",
        "uploader": "person@example.com",
        "entries": [video | {"id": "a"}, video | {"id": "b"}],
    }
    path = tmp_path / "item.json"
    path.write_text(json.dumps(item), encoding="utf-8")

    done = yt_dlp(
        skill,
        *("--no-clean-infojson", "--load-info-json", str(path), "--skip-download"),
    )

    assert done.code == 0, done.stderr
    written = list((investigation / "files").glob("*.info.json"))
    assert len(written) == len(item["entries"])
    for each in written:
        assert "person@example.com" not in each.read_text(encoding="utf-8")


def test_each_download_waits_ten_seconds_or_more(skill: Path) -> None:
    """yt-dlp refuses a longest wait that is less than the shortest wait."""
    done = yt_dlp(skill, "--max-sleep-interval", "9", "http://x")

    assert 'greater than or equal to min sleep interval "10.0"' in done.stderr
