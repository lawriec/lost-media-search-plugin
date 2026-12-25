"""The examples at the end of the help of each command have a form that click takes."""

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.examples import EXAMPLES
from lost_media_toolkit.models.results import Result

from tests.toolkit.command_lines import (
    NAMES,
    found,
    unknown_commands,
    unknown_options,
    wrong_values,
)

LEAST, MOST = 2, 3


def examples_in(command: click.Command) -> list[str]:
    """Give each line after the title "Examples:" in the help of a command."""
    text = CliRunner().invoke(command, ["--help"], terminal_width=80).stdout
    return [line.strip() for line in text.partition("Examples:")[2].splitlines()[2:]]


def problems(line: str) -> list[str]:
    """Give each reason why an example is not a command line of the toolkit."""
    return [*unknown_commands(line), *unknown_options(line), *wrong_values(line)]


@pytest.mark.parametrize("name", NAMES)
def test_the_help_of_each_command_ends_with_its_examples(name: str) -> None:
    """An agent copies a line, so the help does not break it into two lines."""
    examples = examples_in(found(name))

    assert LEAST <= len(examples) <= MOST
    assert [line for line in examples if f"lmt {name}" not in line] == []


@pytest.mark.parametrize("name", NAMES)
def test_each_example_is_a_command_line_of_the_toolkit(name: str) -> None:
    """The command and each option exist, and each value has a valid form."""
    assert [
        problem for line in examples_in(found(name)) for problem in problems(line)
    ] == []


@pytest.mark.parametrize("name", NAMES)
def test_no_help_shows_the_mark_that_keeps_the_lines(name: str) -> None:
    """In a raw docstring, click prints this mark as text."""
    assert "\\b" not in CliRunner().invoke(found(name), ["--help"]).stdout


def test_the_command_ends_at_a_pipe() -> None:
    """The words after the pipe are for the next program."""
    assert problems("lmt archive list example.com --json | jq .result") == []


def test_the_table_has_examples_only_for_a_command() -> None:
    """An entry for a command that is gone is in no help."""
    assert set(EXAMPLES) == set(NAMES)


def test_a_command_with_no_entry_in_the_table_has_no_examples() -> None:
    """The first test of this file then fails for a new command."""

    @output.command("wiki club")
    def club() -> Result:
        """Give the club."""
        raise NotImplementedError

    assert examples_in(club) == []


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ("lmt fetch example.com", "lmt fetch"),
        ("lmt wiki pages en.wikipedia.org Film", "lmt wiki pages"),
        ("lmt doctor --quick", "lmt doctor --quick"),
        ('lmt torrent get "magnet:?a&b" --files 1 --out x --seed', "--seed"),
        ("cat list.txt | lmt wiki page en.wikipedia.org --titles -", "--titles"),
        ("lmt frame film.mp4 --at 48x", "'48x' is not a time"),
        ("lmt search 'tape' --kind music", "'music' is not one of"),
        ("lmt torrent get film.torrent --out x", "Missing option '--files'"),
        ("lmt archive get", "Missing argument 'URL'"),
        ("lmt torrent info magnet:?a&dn=b", "reads & as an operator"),
        ("lmt wiki page en.wikipedia.org Film (1972)", "reads ( as an operator"),
        ("lmt wiki page en.wikipedia.org 'Film", "No closing quotation"),
    ],
)
def test_a_line_that_does_not_work_is_found(line: str, problem: str) -> None:
    """The command, an option, a value or a part that is missing can be wrong."""
    assert any(problem in each for each in problems(line))
