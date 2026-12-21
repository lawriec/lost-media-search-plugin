"""The `lmt` group: each command of the toolkit, with its options and its help."""

import json

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.config import VERSION
from lost_media_toolkit.models.errors import NotBuiltError

COMMANDS = (
    "search",
    "wayback",
    "commoncrawl",
    "ask",
    "transcribe",
    "frame",
    "captions",
    "torrent",
    "init",
    "doctor",
)


def assert_not_built(*args: str) -> None:
    """Run a command with --json, and check that it stops with "not built"."""
    result = CliRunner().invoke(main, [*args, "--json"])

    assert result.exit_code == NotBuiltError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == NotBuiltError.code


def listed_commands(help_text: str) -> set[str]:
    """Give the names in the Commands section of a help text."""
    section = help_text.split("Commands:")[1]
    return {line.split()[0] for line in section.splitlines() if line.strip()}


def test_help_names_each_command() -> None:
    """`lmt --help` shows each command of the toolkit."""
    result = CliRunner().invoke(main, ["--help"])

    assert result.exit_code == 0
    assert listed_commands(result.output) == set(COMMANDS)


def test_torrent_help_names_info_and_get() -> None:
    """The torrent commands are a group with two commands."""
    result = CliRunner().invoke(main, ["torrent", "--help"])

    assert listed_commands(result.output) == {"info", "get"}


def test_version_gives_the_package_version() -> None:
    """`lmt --version` gives the version of the package."""
    result = CliRunner().invoke(main, ["--version"])

    assert result.output == f"lmt, version {VERSION}\n"


@pytest.mark.parametrize(
    "args",
    [
        ("search", "x", "--region", "xx"),
        ("frame", "film.mp4", "--at", "soon"),
        ("torrent", "get", "a.torrent", "--dest", "out"),
    ],
    ids=" ".join,
)
def test_a_bad_option_is_a_usage_error(args: tuple[str, ...]) -> None:
    """Click stops a bad option with exit code 2, before the body runs."""
    result = CliRunner().invoke(main, list(args))

    assert result.exit_code == click.UsageError.exit_code
