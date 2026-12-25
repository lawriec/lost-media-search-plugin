"""The items that give no sheet to `lmt sheet`, and the errors that stop it."""

import shlex
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit import recorded
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.internet_archive import CLOSED, MISSING, SOUND
from tests.toolkit.sheet_run import item, jpeg, run, zip_answer, zip_file

SHEETLESS = {"sound": SOUND, "closed": CLOSED, "missing": MISSING}
LATER = {"Retry-After": "500"}


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with one good item, a sound, a closed and a missing item."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    item(web, "tape", {"a_000001.jpg": jpeg()})
    for name, identifier in (
        ("sound", SOUND),
        ("closed", CLOSED),
        ("missing", MISSING),
    ):
        answer = recorded.answer(f"internet-archive/{name}")
        web.add(f"archive.org/metadata/{identifier}", answer)
    return web


@pytest.mark.usefixtures("web")
def test_an_item_with_no_sheet_does_not_stop_the_others() -> None:
    """The result names each of them, with the reason."""
    code, envelope = run(SOUND, CLOSED, MISSING, "tape")

    result = envelope["result"]
    assert (code, envelope["ok"]) == (0, True)
    assert [sheet["item"] for sheet in result["sheets"]] == ["tape"]
    assert result["no_frames"] == [SOUND]
    assert [each["item"] for each in result["skipped"]] == [CLOSED, MISSING]
    assert "not give its frames to the public" in result["skipped"][0]["reason"]
    assert "no item with this identifier" in result["skipped"][1]["reason"]
    assert envelope["summary"] == (
        "1 sheet, 1 item with no preview frames, 2 items skipped"
    )
    assert envelope["warnings"] == []


def test_closed_frames_get_no_request(web: FakeWeb) -> None:
    """The server closes the connection for such a zip file, with no answer."""
    run(CLOSED)

    assert web.to("archive.org/compress/") == []


def test_no_frames_is_an_empty_result(web: FakeWeb) -> None:
    """The item is there, and it has only sound."""
    result = CliRunner().invoke(main, ["sheet", SOUND])

    assert result.exit_code == 0
    assert result.stdout == f"{SOUND} has no preview frames.\n0 sheets.\n"
    assert web.to("archive.org/compress/") == []


def test_no_usable_item_is_an_error_with_each_reason(web: FakeWeb) -> None:
    """The result also holds the reasons."""
    code, envelope = run(MISSING, CLOSED)

    error = envelope["error"]
    assert (code, error["code"]) == (2, "invalid_input")
    assert MISSING in error["message"]
    assert CLOSED in error["message"]
    assert [each["item"] for each in envelope["result"]["skipped"]] == [MISSING, CLOSED]
    assert web.to("archive.org/compress/") == []


def test_a_dark_item_is_skipped(web: FakeWeb) -> None:
    """The answer is made by hand, because a dark item can be of a person."""
    web.add("archive.org/metadata/dark", json_answer({"is_dark": True}))

    _, envelope = run("dark", "tape")

    [skipped] = envelope["result"]["skipped"]
    assert skipped["item"] == "dark"
    assert skipped["reason"] == "the Internet Archive removed the item from the public."


def test_an_item_with_too_much_data_is_skipped(web: FakeWeb) -> None:
    """The list of the files gives the size before the download."""
    row = {"name": "big.thumbs/a_000001.jpg", "format": "Thumbnail"}
    files = [{**row, "size": str(600 * 10**6)}]
    web.add("archive.org/metadata/big", json_answer({"files": files}))

    _, envelope = run("big", "tape")

    [skipped] = envelope["result"]["skipped"]
    assert skipped["reason"] == (
        "its 1 frames have 600000000 bytes, and the most is 500000000 bytes."
    )
    assert web.to("archive.org/compress/big") == []


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"no zip file", "archive.org gave a damaged zip file for bad."),
        (zip_file({}), "none of the frames of bad can be read."),
    ],
)
def test_a_damaged_zip_file_skips_its_item(
    web: FakeWeb, data: bytes, reason: str
) -> None:
    """The other items continue."""
    item(web, "bad", {"a_000001.jpg": jpeg()}, data)

    _, envelope = run("bad", "tape")

    assert envelope["result"]["skipped"] == [{"item": "bad", "reason": reason}]


def test_a_failure_of_the_service_skips_its_item(web: FakeWeb) -> None:
    """The message of the failure is the reason."""
    web.add("archive.org/metadata/lost", html_answer(404))

    code, envelope = run("lost", "tape")

    [skipped] = envelope["result"]["skipped"]
    assert code == 0
    assert skipped["reason"].startswith("archive.org gave 404 Not Found")
    assert "Run the command for them again" in envelope["warnings"][0]


def test_a_failure_for_each_item_is_the_error_of_the_service(web: FakeWeb) -> None:
    """The same command can work later, so the exit code is not the one of an input."""
    web.add("archive.org/metadata/lost", html_answer(404))

    code, envelope = run(MISSING, "lost")

    assert (code, envelope["error"]["code"]) == (4, "http_status")
    assert len(envelope["result"]["skipped"]) == len([MISSING, "lost"])


def test_a_rate_limit_keeps_the_sheets_and_names_the_other_items(
    web: FakeWeb,
) -> None:
    """The user does not make the first sheet again."""
    web.add("archive.org/metadata/two", httpx.Response(429, headers=LATER))

    code, envelope = run("tape", "two", "three")

    assert (code, envelope["error"]["code"]) == (5, "rate_limited")
    step = "run the command with the same options for the other items: two three"
    assert step in envelope["error"]["next"]
    assert [sheet["item"] for sheet in envelope["result"]["sheets"]] == ["tape"]
    assert len(envelope["files"]) == 1


def test_the_next_step_gives_the_last_item_its_file(web: FakeWeb) -> None:
    """With one item, --out is a file, and the folder of the first command is there."""
    web.add("archive.org/metadata/two", httpx.Response(429, headers=LATER))

    _, envelope = run("tape", "two", "--out", "my sheets")

    place = shlex.quote(str(Path("my sheets", "two.png")))
    assert f"for the other items: two --out {place}" in envelope["error"]["next"]


def test_a_damaged_zip_file_of_one_item_is_a_failure_of_the_service(
    web: FakeWeb,
) -> None:
    """The identifier is correct, so the user tries the command again."""
    item(web, "bad", {"a_000001.jpg": jpeg()}, b"<html>busy</html>")

    code, envelope = run("bad")

    assert (code, envelope["error"]["code"]) == (4, "bad_answer")
    assert "try again later" in envelope["error"]["next"]


@pytest.mark.parametrize("answer", [["a list"], [], {"files": None}, {"files": {}}])
def test_data_with_an_unknown_form_does_not_stop_the_others(
    web: FakeWeb, answer: object
) -> None:
    """The answers are made by hand, because the service does not give them."""
    web.add("archive.org/metadata/odd", json_answer(answer))

    code, envelope = run("odd", "tape")

    assert code == 0
    assert [each["item"] for each in envelope["result"]["skipped"]] == ["odd"]
    assert [each["item"] for each in envelope["result"]["sheets"]] == ["tape"]


@pytest.mark.parametrize("size", ["", None, "1.5"])
def test_a_frame_with_no_size_and_no_name_of_its_video_is_on_the_sheet(
    web: FakeWeb, size: str | None
) -> None:
    """The name of the frame gives the video. The rows are made by hand."""
    name = "odd.thumbs/a_000001.jpg"
    row = {"name": name, "format": "Thumbnail", "size": size, "original": None}
    web.add("archive.org/metadata/odd", json_answer({"files": ["a row", row]}))
    zip_answer(web, "odd", zip_file({name: jpeg()}))

    _, envelope = run("odd")

    [sheet] = envelope["result"]["sheets"]
    assert sheet["videos"] == [{"number": 1, "name": "a"}]
