"""The `lmt` group: each command of the toolkit, with its options and its help."""

import io
import json
import os
import sys
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands import cli
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.config import VERSION

COMMANDS = (
    "search",
    "archive",
    "wiki",
    "forum",
    "browser",
    "text",
    "ask",
    "transcribe",
    "frame",
    "sheet",
    "captions",
    "find-clip",
    "compare",
    "game-names",
    "torrent",
    "cost",
    "init",
    "log",
    "check-stop",
    "doctor",
)


GROUPS = [name for name in COMMANDS if isinstance(main.commands[name], click.Group)]


def listed_commands(help_text: str) -> list[str]:
    """Give the names in the Commands section of a help text, in their order."""
    section = help_text.split("Commands:")[1]
    return [line.split()[0] for line in section.splitlines() if line.strip()]


def test_help_names_each_command_in_the_order_of_the_work() -> None:
    """`lmt --help` starts with the search and ends with the set-up."""
    result = CliRunner().invoke(main, ["--help"])

    assert result.exit_code == 0
    assert listed_commands(result.output) == list(COMMANDS)


@pytest.mark.parametrize("group", [None, *GROUPS])
def test_each_command_has_one_full_line_in_the_list(group: str | None) -> None:
    """The list is the first thing that an agent reads, so no line is cut."""
    args = ["--help"] if group is None else [group, "--help"]
    result = CliRunner().invoke(main, args)

    section = result.output.split("Commands:\n")[1]
    lines = section.split("\n\n")[0].splitlines()
    owner = main if group is None else main.commands[group]
    assert isinstance(owner, click.Group)
    assert {line.split()[0] for line in lines} == set(owner.commands)
    assert len(lines) == len(owner.commands)
    assert [line for line in lines if not line.endswith(".") or "..." in line] == []


def test_torrent_help_names_each_command() -> None:
    """The torrent commands are a group with three commands."""
    result = CliRunner().invoke(main, ["torrent", "--help"])

    assert set(listed_commands(result.output)) == {"search", "info", "get"}


def test_version_gives_the_package_version() -> None:
    """`lmt --version` gives the version of the package."""
    result = CliRunner().invoke(main, ["--version"])

    assert result.output == f"lmt, version {VERSION}\n"


@pytest.mark.parametrize(
    "args",
    [
        ("search", "x", "--region", "jpn"),
        ("frame", "film.mp4", "--at", "soon"),
        ("torrent", "get", "a.torrent", "--out", "out"),
    ],
    ids=" ".join,
)
def test_a_bad_option_is_a_usage_error(args: tuple[str, ...]) -> None:
    """Click stops a bad option with exit code 2, before the body runs."""
    result = CliRunner().invoke(main, list(args))

    assert result.exit_code == click.UsageError.exit_code


def test_an_argument_goes_to_the_command_as_the_user_wrote_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Click changes `*` and `$NAME` in each argument on Windows, also in quotes."""
    (tmp_path / "film.mp4").touch()
    monkeypatch.setattr(sys, "argv", ["lmt", "f*4"])
    monkeypatch.setattr(os, "name", "nt")

    with pytest.raises(SystemExit):
        cli.start()

    assert "No such command 'f*4'" in capsys.readouterr().err


def test_a_closed_stream_does_not_stop_the_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Python gives None for a stream that the caller closed."""
    monkeypatch.setattr(sys, "stdout", None)
    monkeypatch.setattr(sys, "argv", ["lmt", "init", "a"])

    with pytest.raises(SystemExit) as ended:
        cli.start()

    assert ended.value.code == 0
    assert (tmp_path / "a").is_dir()


def test_the_output_is_utf_8_on_each_system(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A pipe on Windows has the code page of the system, such as cp1252.

    That code page has no Japanese, so a name or a result would stop the command.
    """
    stdout = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    stderr = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)
    monkeypatch.setattr(sys, "argv", ["lmt", "init", "ノストラダムス", "--json"])

    with pytest.raises(SystemExit) as ended:
        cli.start()

    stdout.seek(0)
    envelope = json.loads(stdout.buffer.read().decode("utf-8"))
    assert ended.value.code == 0
    assert envelope["result"]["path"] == str(tmp_path / "ノストラダムス")
    assert stderr.encoding == "utf-8"
    assert stderr.errors == "backslashreplace"
