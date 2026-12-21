"""The `lmt` group: each command of the toolkit, with its options and its help."""

import json
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.cli import main
from lost_media_toolkit.config import VERSION
from lost_media_toolkit.errors import NotBuiltError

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

NOT_BUILT = (
    ("search", "lost media"),
    ("search", "--stop"),
    ("wayback", "example.com", "--from", "2005", "--match", "prefix"),
    ("commoncrawl", "example.com", "--crawl", "CC-MAIN-2008-2009", "--get", "2009"),
    ("ask", "clip.mp4", "What is the title?", "--start", "1:00", "--high-detail"),
    ("transcribe", "clip.mp4", "--part-minutes", "5"),
    ("frame", "film.mp4", "--at", "1:00,2:00", "--format", "jpg"),
    ("torrent", "info", "magnet:?xt=urn:btih:0"),
    ("torrent", "get", "a.torrent", "--files", "0,2", "--dest", "out"),
    ("init", "test case"),
    ("doctor",),
)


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


@pytest.mark.parametrize("args", NOT_BUILT, ids=" ".join)
def test_a_command_that_is_not_built_gives_its_error(args: tuple[str, ...]) -> None:
    """Each command reads its options, then stops with the error "not built yet"."""
    result = CliRunner().invoke(main, [*args, "--json"])

    assert result.exit_code == NotBuiltError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == NotBuiltError.code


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


def test_captions_with_a_file_that_exists_is_not_built(tmp_path: Path) -> None:
    """With a file that exists, `lmt captions` reads its options and is not built."""
    captions = tmp_path / "clip.en.json3"
    captions.write_text("{}", encoding="utf-8")

    result = CliRunner().invoke(main, ["captions", str(captions)])

    assert result.exit_code == NotBuiltError.exit_code
