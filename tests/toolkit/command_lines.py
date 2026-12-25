"""The check of the `lmt` command lines in a text, for the skill and for the help."""

import re
import shlex
from collections.abc import Iterator

import click
from lost_media_toolkit.commands.cli import main

NAMED = re.compile(r"\blmt ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")
CALL = re.compile(
    r"\blmt ([a-z][a-z-]*)"
    r"((?: (?:(?<=[ =])\"[^\"`\n]*\"|(?<=[ =])'[^'`\n]*'|[^`\n|;&#])*)?)"
)
OPTION = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")
QUOTED = re.compile(r"(?<=[ =])(?:\"[^\"]*\"|'[^']*')")
PIPE = "|"


def commands_of(command: click.Command, path: str = "") -> Iterator[str]:
    """Give the full name of each command, and of a group that is also a command."""
    if not isinstance(command, click.Group):
        yield path
        return
    if command.invoke_without_command:
        yield path
    for name, child in command.commands.items():
        yield from commands_of(child, f"{path} {name}".strip())


NAMES = list(commands_of(main))


def found(name: str) -> click.Command:
    """Give the command with this full name."""
    command: click.Command = main
    for word in name.split():
        assert isinstance(command, click.Group)
        command = command.commands[word]
    return command


def unknown_commands(text: str) -> list[str]:
    """Give each `lmt <command>` in `text` that the toolkit does not have.

    A word after a group, such as `torrent`, must be one of its commands.
    """
    context = click.Context(main)
    unknown: list[str] = []
    for match in NAMED.finditer(text):
        name, word = match.groups()
        command = main.get_command(context, name)
        if command is None:
            unknown.append(f"lmt {name}")
        elif (
            isinstance(command, click.Group)
            and word is not None
            and command.get_command(context, word) is None
        ):
            unknown.append(f"lmt {name} {word}")
    return unknown


def options_of(command: click.Command) -> set[str]:
    """Give each option name of `command`, with its help option."""
    names: set[str] = set()
    for param in command.get_params(click.Context(command)):
        names.update(param.opts)
        names.update(param.secondary_opts)
    return names


def unknown_options(text: str) -> list[str]:
    """Give each option after an `lmt` command in `text` that the command does not have.

    The command ends at the end of its code span or line, or at `|`, `;`, `&` or `#`
    outside of quotes.
    Text in quotes is an argument, not an option.
    """
    context = click.Context(main)
    unknown: list[str] = []
    for match in CALL.finditer(text):
        name, rest = match.groups()
        command = main.get_command(context, name)
        label = f"lmt {name}"
        word, _, after = rest.strip().partition(" ")
        if isinstance(command, click.Group) and not word.startswith("--"):
            command, rest = command.get_command(context, word), after
            label = f"{label} {word}"
        if command is None:
            continue
        unknown.extend(
            f"{label} {option}"
            for option in OPTION.findall(QUOTED.sub("", rest))
            if option not in options_of(command)
        )
    return unknown


def wrong_values(line: str) -> list[str]:
    """Give the error of the one `lmt` command in a shell line, or nothing.

    Click reads the options and changes each value to its type, and no command runs.
    A character that the shell reads as an operator is an error, apart from a pipe.
    """
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        words = list(lexer)
    except ValueError as error:
        return [f"{error}: {line}"]
    operators = [word for word in words if word != PIPE and set(word) <= set("();<>|&")]
    if operators:
        return [f"the shell reads {operators[0]} as an operator: {line}"]
    del words[: words.index("lmt") + 1]
    if PIPE in words:
        del words[words.index(PIPE) :]
    command: click.Command = main
    while words and isinstance(command, click.Group) and words[0] in command.commands:
        command = command.commands[words.pop(0)]
    try:
        command.make_context("lmt", words)
    except click.UsageError as error:
        return [error.format_message()]
    return []
