"""The skill names only the commands that the toolkit has."""

import re
from pathlib import Path

import click
from lost_media_toolkit.cli import main

SKILL = (
    Path(__file__).resolve().parents[2]
    / "plugins"
    / "lost-media-toolkit"
    / "skills"
    / "lost-media-search"
)
NAMED = re.compile(r"\blmt ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")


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


def test_a_command_that_the_toolkit_does_not_have_is_found() -> None:
    """A name that is not a command of `lmt` is a finding."""
    assert unknown_commands("Run `lmt fetch` and then `lmt search`.") == ["lmt fetch"]


def test_a_word_after_a_group_must_be_one_of_its_commands() -> None:
    """`lmt torrent` is a group, so the next word is one of its commands."""
    text = "Use `lmt torrent info`, then `lmt torrent seed`."

    assert unknown_commands(text) == ["lmt torrent seed"]


def test_each_skill_file_names_only_commands_of_the_toolkit() -> None:
    """Each `lmt` command in a Markdown file of the skill exists."""
    unknown = [
        f"{path.relative_to(SKILL)}: {name}"
        for path in sorted(SKILL.rglob("*.md"))
        for name in unknown_commands(path.read_text(encoding="utf-8"))
    ]

    assert unknown == []
