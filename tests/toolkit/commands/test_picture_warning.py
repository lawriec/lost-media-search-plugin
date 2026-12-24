"""The warning of `lmt ask` for a video whose picture the service did not read."""

import json
import shlex
from pathlib import Path

import imageio_ffmpeg
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.make_media import PICTURE, TONE, make
from tests.toolkit.model_web import (
    ASK,
    VIDEO,
    add_upload,
    answer_with,
    investigation,
    model_web,
)

RANGE = ("--start", "1", "--end", "11")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


def warnings_of(web: FakeWeb, tokens: int, source: str, *options: str) -> str:
    """Ask about a source, with an answer that used these tokens for the media."""
    add_upload(web)
    web.add(ASK, answer_with("I hear music.", media_tokens=tokens))
    result = CliRunner().invoke(main, ["ask", source, "What?", *options, "--json"])
    assert result.exit_code == 0, result.output
    return " ".join(json.loads(result.stdout)["warnings"])


@pytest.mark.parametrize(
    ("rate", "warned"), [(0, False), (10, False), (33, True), (70, False), (104, False)]
)
@pytest.mark.parametrize("seconds", [1, 10])
def test_the_tokens_of_the_sound_alone_give_a_warning(
    web: FakeWeb, tmp_path: Path, seconds: int, rate: int, *, warned: bool
) -> None:
    """Sound uses 33 tokens a second, a silent film 70, and a film with sound 104.

    A lower count shows that the length of the file is wrong, and not that the picture
    is missing (answers made by hand).
    """
    film = make(tmp_path / "film.avi", *PICTURE, *TONE, seconds=12)

    text = warnings_of(
        web, rate * seconds, str(film), "--start", "1", "--end", str(1 + seconds)
    )

    assert ("read only the sound of film.avi" in text) is warned


def test_high_detail_with_no_range_can_give_the_warning(
    web: FakeWeb, tmp_path: Path
) -> None:
    """High detail loads all of the video, so the count shows the picture."""
    film = make(tmp_path / "film.avi", *PICTURE, *TONE, seconds=10)

    assert "only the sound" in warnings_of(web, 330, str(film), "--high-detail")


def test_a_count_that_shows_nothing_gives_no_warning(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The model selects parts of a video with no range, and sound has no picture."""
    film = make(tmp_path / "film.avi", *PICTURE, *TONE, seconds=10)
    silent = make(tmp_path / "silent.avi", *PICTURE, seconds=12)
    sound = make(tmp_path / "tone.wav", *TONE, seconds=12)

    assert not warnings_of(web, 330, str(film))
    assert not warnings_of(web, 330, str(silent), *RANGE)
    assert not warnings_of(web, 330, str(sound), *RANGE)
    assert not warnings_of(web, 330, VIDEO, *RANGE)


def test_the_warning_gives_a_command_that_a_shell_can_run(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The computer can have no ffmpeg of its own, and a name can have a space."""
    folder = tmp_path / "my files"
    folder.mkdir()
    film = make(folder / "old $(film).avi", *PICTURE, *TONE, seconds=12)

    text = warnings_of(web, 330, str(film), *RANGE)

    words = shlex.split(text.partition("ask again: ")[2])
    assert words[0] == imageio_ffmpeg.get_ffmpeg_exe()
    assert words[words.index("-i") + 1] == str(film)
    assert words[-1] == str(folder / "old $(film)-h264.mp4")
    assert {"-nostdin", "-n", "0:a?"} <= set(words)
