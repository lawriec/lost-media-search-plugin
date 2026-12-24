"""One thing has one form in all commands: its name, its type and its error."""

import json
from collections.abc import Iterator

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
        ("torrent", "get", "a.torrent", "--files", "0", "--dest", "out"),
        ("frame", "film.mp4", "--at", "1", "--max", "2"),
        ("find-clip", "clip.wav", "tape.wav", "--places", "1"),
        ("transcribe", "film.mp4", "--part-minutes", "5"),
        ("search", "cat", "--sites", "wikis"),
    ],
)
def test_another_name_of_an_option_is_an_unknown_option(args: tuple[str, ...]) -> None:
    """Click names the option that it does not know, and the command does not start."""
    result = CliRunner().invoke(main, args)

    assert result.exit_code == click.UsageError.exit_code
    assert "No such option" in result.stderr


@pytest.mark.parametrize(
    "args",
    [
        ("frame", "none.mp4", "--at", "1"),
        ("captions", "none.vtt"),
        ("find-clip", "none.wav", "tape.wav"),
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
