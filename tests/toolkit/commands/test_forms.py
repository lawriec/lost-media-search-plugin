"""One thing has one form in all commands: its name, its type and its error."""

import json
import os
from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.commands.params import ListType, TimestampType, TimeType, join
from lost_media_toolkit.models.errors import InvalidInputError


def options_of(
    command: click.Command, path: str = ""
) -> Iterator[tuple[str, click.Option]]:
    """Give each option of each command below `command`, with the command line."""
    if isinstance(command, click.Group):
        for param in command.params:
            if isinstance(param, click.Option) and param.name != "version":
                yield path, param
        for name, child in command.commands.items():
            yield from options_of(child, f"{path} {name}".strip())
        return
    for param in command.params:
        if isinstance(param, click.Option):
            yield path, param


OPTIONS = [
    pytest.param(option, id=f"{path} {option.opts[-1]}")
    for path, option in options_of(main)
]


def error_of(*args: str) -> tuple[int, dict[str, object]]:
    """Run a command, and give its exit code and its error."""
    result = CliRunner().invoke(main, [*args, "--json"])
    return result.exit_code, json.loads(result.stdout)["error"]


@pytest.mark.parametrize("option", OPTIONS)
def test_an_option_has_one_name_and_the_help_shows_it(option: click.Option) -> None:
    """A second name or a hidden option is a second form."""
    assert len(option.opts) == 1
    assert not option.hidden


@pytest.mark.parametrize("option", OPTIONS)
def test_an_option_with_more_than_one_value_takes_commas_and_repeats(
    option: click.Option,
) -> None:
    """The user does not have to know which of the two an option takes."""
    is_list = isinstance(option.type, ListType)

    assert option.multiple is is_list
    assert (option.callback is join) is is_list


@pytest.mark.parametrize("option", OPTIONS)
def test_a_time_shows_its_type_and_not_a_unit(option: click.Option) -> None:
    """The help gives T for a time in media, and TS for a date and time."""
    if isinstance(option.type, TimeType | TimestampType):
        assert option.metavar in {None, option.type.name}
    assert "SECONDS" not in str(option.metavar)
    assert "minutes" not in str(option.name)


@pytest.mark.parametrize(
    "args",
    [
        ("frame", "none.mp4", "--at", "1"),
        ("captions", "none.vtt"),
        ("find-clip", "none.wav", "tape.wav"),
        ("compare", "none.mp4", "tape.mp4"),
        ("game-names", "none.swf"),
        ("torrent", "info", "none.torrent"),
        ("torrent", "get", "none.torrent", "--files", "0", "--out", "out"),
    ],
)
def test_a_file_that_does_not_exist_has_one_code(args: tuple[str, ...]) -> None:
    """The message names the path."""
    exit_code, error = error_of(*args)

    assert (exit_code, error["code"]) == (InvalidInputError.exit_code, "no_file")
    assert "none." in str(error["message"])


@pytest.mark.parametrize(
    "args",
    [
        ("cost", "total"),
        ("check-stop",),
        ("cost", "limit", "5"),
    ],
)
def test_an_investigation_folder_that_does_not_exist_has_one_code(
    args: tuple[str, ...],
) -> None:
    """It is the code of a folder with no INVESTIGATION.md."""
    exit_code, error = error_of(*args, "--investigation", "none")

    assert exit_code == InvalidInputError.exit_code
    assert error["code"] == "no_investigation"


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("captions", "locked/a.srt"), "no_file"),
        (("torrent", "info", " magnet:?xt=urn:btih:" + "a" * 300), "no_file"),
        (("check-stop", "--investigation", "locked/case"), "no_investigation"),
        (("check-stop",), "no_investigation"),
    ],
)
def test_a_path_that_the_system_does_not_examine_is_no_defect(
    monkeypatch: pytest.MonkeyPatch, args: tuple[str, ...], code: str
) -> None:
    """A folder can be locked, and a name can be too long."""

    def refuse(_path: Path) -> bool:
        message = "Permission denied"
        raise PermissionError(message)

    monkeypatch.setattr(Path, "is_file", refuse)

    exit_code, error = error_of(*args)

    assert (exit_code, error["code"]) == (InvalidInputError.exit_code, code)


@pytest.mark.skipif(os.name != "posix", reason="Windows has no pipe with a path")
def test_the_names_of_a_game_can_come_from_a_pipe(tmp_path: Path) -> None:
    """A shell gives the output of another program as a pipe."""
    pipe = tmp_path / "pipe"
    os.mkfifo(pipe)
    writer = Thread(target=pipe.write_bytes, args=(b"http://a.org/b.swf ",))
    writer.start()

    result = CliRunner().invoke(main, ["game-names", str(pipe)])
    writer.join()

    assert result.exit_code == 0, result.output
    assert "http://a.org/b.swf" in result.stdout


@pytest.mark.parametrize(
    "command",
    [
        ("captions",),
        ("find-clip", "case"),
        ("compare", "case"),
        ("frame", "--at", "1"),
        ("game-names",),
        ("torrent", "info"),
    ],
)
def test_a_folder_in_place_of_a_file_is_no_file(
    tmp_path: Path, command: tuple[str, ...]
) -> None:
    """The user corrects the path, as for a file that does not exist."""
    (tmp_path / "case").mkdir()

    exit_code, error = error_of(*command, "case")

    assert (exit_code, error["code"]) == (InvalidInputError.exit_code, "no_file")


@pytest.mark.parametrize(
    ("name", "args"),
    [("a.vtt", ("captions", "a.vtt")), ("INVESTIGATION.md", ("check-stop",))],
)
def test_a_file_that_is_locked_names_the_permission(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, args: tuple[str, ...]
) -> None:
    """The file is there, so the message does not say that it is missing."""
    (tmp_path / name).write_text("WEBVTT", encoding="utf-8")
    monkeypatch.setattr(os, "access", lambda _path, _mode: False)

    exit_code, error = error_of(*args)

    assert (exit_code, error["code"]) == (InvalidInputError.exit_code, "no_file")
    assert "permission to read the file" in str(error["message"])
    assert name in str(error["message"])


@pytest.mark.parametrize(
    "args",
    [
        ("captions", "a.vtt", "--out", "case"),
        ("frame", "https://example.com/a.mp4", "--at", "1", "--out", "a.vtt"),
        ("init", "new", "--in", "none"),
    ],
)
def test_a_result_that_has_no_place_has_one_code(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    """A folder can be in the place of the file, and a file in that of the folder."""
    (tmp_path / "case").mkdir()
    (tmp_path / "a.vtt").write_text("WEBVTT\n", encoding="utf-8")

    exit_code, error = error_of(*args)

    assert (exit_code, error["code"]) == (InvalidInputError.exit_code, "not_writable")
