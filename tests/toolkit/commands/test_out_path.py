"""An --out path that cannot be written: one code, before the first request."""

import errno
import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.media_server import MediaServer
from tests.toolkit.model_web import ASK, VIDEO, answer_with, investigation, model_web

USAGE = 2


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web and a key, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


@pytest.fixture
def no_folder(tmp_path: Path) -> Path:
    """Give a path below a file, so its folder cannot exist."""
    (tmp_path / "file").touch()
    return tmp_path / "file" / "result"


def error_of(*args: str) -> dict[str, Any]:
    """Run a command that must stop, and give its error."""
    result = CliRunner().invoke(main, [*args, "--json"])
    error = json.loads(result.stdout)["error"]
    assert result.exit_code == error["exit"]
    return error


def is_not_writable(error: dict[str, Any]) -> bool:
    """Tell if the error is the one for a path, with its next step."""
    found = (error["code"], error["exit"], error["next"])
    return found == (
        "not_writable",
        USAGE,
        "give --out with a path that you can write.",
    )


def test_a_paid_transcript_stops_before_its_request(
    web: FakeWeb, no_folder: Path
) -> None:
    """The user does not pay for an answer that has no place."""
    error = error_of("transcribe", VIDEO, "--end", "60", "--out", str(no_folder))

    assert is_not_writable(error)
    assert web.requests == []


def test_a_capture_stops_before_its_request(web: FakeWeb, no_folder: Path) -> None:
    """The archives get no request for a file that has no place."""
    error = error_of("archive", "get", "example.com", "--out", str(no_folder))

    assert is_not_writable(error)
    assert web.requests == []


def test_a_wiki_page_stops_before_its_request(web: FakeWeb, no_folder: Path) -> None:
    """The wiki gets no request for a text that has no place."""
    error = error_of("wiki", "page", "wikipedia", "Clockman", "--out", str(no_folder))

    assert is_not_writable(error)
    assert web.requests == []


@pytest.mark.parametrize(
    "args",
    [
        ("archive", "summary", "example.com"),
        ("archive", "changes", "example.com"),
        ("archive", "get", "example.com"),
        ("wiki", "page", "en.wikipedia.org", "Clockman"),
        ("wiki", "search", "en.wikipedia.org", "Clockman", "--text"),
        ("wiki", "category", "en.wikipedia.org", "Clockman", "--text"),
    ],
    ids=" ".join,
)
def test_a_command_that_always_writes_a_file_checks_the_usual_folder(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, args: tuple[str, ...]
) -> None:
    """With no --out, the answer of the service must not get lost."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "files").touch()

    error = error_of(*args)

    assert error["code"] == "not_writable"
    assert error["next"] == "run the command from a folder that you can write."
    assert web.requests == []


def test_the_text_of_a_capture_has_the_same_check(web: FakeWeb, tmp_path: Path) -> None:
    """With --text, the command writes a second file next to the first one."""
    (tmp_path / "p.html.txt").mkdir()

    error = error_of(
        "archive", "get", "example.com", "--text", "--out", str(tmp_path / "p.html")
    )

    assert is_not_writable(error)
    assert web.requests == []
    assert not (tmp_path / "p.html").exists()


def test_an_empty_path_is_not_writable(web: FakeWeb) -> None:
    """A variable of the shell with no value gives it, and it names a folder."""
    error = error_of("transcribe", VIDEO, "--end", "60", "--out", "")

    assert is_not_writable(error)
    assert web.requests == []


@pytest.mark.usefixtures("no_network_variables")
def test_the_frames_of_a_url_stop_before_their_request(
    no_folder: Path, tmp_path: Path
) -> None:
    """Here --out is a folder, and the command does not open the video."""
    film = tmp_path / "film.mkv"
    film.touch()
    server = MediaServer(film)

    error = error_of("frame", server.url, "--at", "1", "--out", str(no_folder))
    server.close()

    assert is_not_writable(error)
    assert server.agents == []


def test_the_text_of_captions_has_the_same_code(
    no_folder: Path, tmp_path: Path
) -> None:
    """The command sends no request, and it has the same check."""
    source = tmp_path / "a.srt"
    source.write_text("1\n00:00:01,000 --> 00:00:02,000\nHi\n", encoding="utf-8")

    assert is_not_writable(error_of("captions", str(source), "--out", str(no_folder)))


@pytest.mark.parametrize("is_there", [True, False], ids=["old-file", "bad-name"])
def test_a_file_that_the_system_refuses_is_not_writable(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, is_there: bool
) -> None:
    """The folder accepts another file, but not a change of this one.

    Windows also refuses a new name with `?`, which is usual in a title.
    """
    path = tmp_path / "who.txt"
    if is_there:
        path.touch()
    opened = Path.open

    def refuse(self: Path, mode: str = "r", encoding: str | None = None) -> object:
        if self == path:
            raise PermissionError(errno.EACCES, "Permission denied")
        return opened(self, mode, encoding=encoding)

    monkeypatch.setattr(Path, "open", refuse)

    error = error_of("transcribe", VIDEO, "--end", "60", "--out", str(path))

    assert is_not_writable(error)
    assert "Permission denied" in error["message"]
    assert error["not_done"] == "the command did not start its work."
    assert web.requests == []


def test_the_check_keeps_the_file_that_is_there(web: FakeWeb, tmp_path: Path) -> None:
    """When the service then fails, the old file has its old text."""
    path = tmp_path / "old.txt"
    path.write_text("old", encoding="utf-8")
    web.add(ASK, answer_with(""))

    error = error_of("transcribe", VIDEO, "--end", "60", "--out", str(path))

    assert error["code"] == "no_answer_text"
    assert path.read_text(encoding="utf-8") == "old"
    assert [each.name for each in tmp_path.glob(".*.part")] == []


def test_the_check_leaves_no_file_when_the_service_fails(
    web: FakeWeb, tmp_path: Path
) -> None:
    """An empty file at --out looks like a result."""
    path = tmp_path / "new" / "a.txt"
    web.add(ASK, answer_with(""))

    error_of("transcribe", VIDEO, "--end", "60", "--out", str(path))

    assert list(path.parent.iterdir()) == []


def test_a_dry_run_makes_no_folder(web: FakeWeb, tmp_path: Path) -> None:
    """It writes no result, so it does not check the path."""
    path = tmp_path / "new" / "a.txt"
    args = ["transcribe", VIDEO, "--end", "60", "--dry-run", "--out", str(path)]

    assert CliRunner().invoke(main, args).exit_code == 0
    assert not path.parent.exists()
    assert web.requests == []
