"""The skill text agrees with the toolkit: commands, options and the template."""

import re
from pathlib import Path

import click
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import web_page

SKILL = (
    Path(__file__).resolve().parents[3]
    / "plugins"
    / "lost-media-toolkit"
    / "skills"
    / "lost-media-search"
)
NAMED = re.compile(r"\blmt ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")
CALL = re.compile(r"\blmt ([a-z][a-z-]*)((?: [^`\n|;&#]*)?)")
OPTION = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")
QUOTED = re.compile(r"\"[^\"]*\"|'[^']*'")
WEB_REQUEST = re.compile(r"\bcurl (?:\\\n|[^`\n])*https?://(?:\\\n|[^`\n])*")
CLIENT = '-A "lost-media-toolkit"'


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

    The command ends at the end of its code span or line, or at `|`, `;`, `&` or `#`.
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


def unnamed_requests(text: str) -> list[str]:
    """Give each `curl` line to a web address that does not name the product."""
    return [line for line in WEB_REQUEST.findall(text) if CLIENT not in line]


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


def test_an_option_that_the_command_does_not_have_is_found() -> None:
    """An option after a command must be an option of that command."""
    text = (
        'Run `lmt search "show" --region jp --lang ja --json`, or `lmt doctor --help`.'
    )

    assert unknown_options(text) == ["lmt search --lang"]


def test_an_option_after_a_command_of_a_group_is_checked() -> None:
    """The options of `lmt torrent get` are the options of its command."""
    text = "```text\nlmt torrent get <magnet> --files 1 --seed\n```"

    assert unknown_options(text) == ["lmt torrent get --seed"]


def test_an_option_after_a_pipe_belongs_to_the_next_program() -> None:
    """Only the options up to the end of the command belong to `lmt`."""
    text = "`lmt doctor --json | jq --raw-output .ok`"

    assert unknown_options(text) == []


def test_a_quoted_argument_and_a_shell_comment_hold_no_option() -> None:
    """A query in quotes and the text after `#` are not options of the command."""
    text = '`lmt search "--lang" --region jp  # then grep --color`'

    assert unknown_options(text) == []


def test_each_skill_file_gives_only_options_of_the_toolkit() -> None:
    """Each option that a skill file gives to an `lmt` command exists."""
    unknown = [
        f"{path.relative_to(SKILL)}: {name}"
        for path in sorted(SKILL.rglob("*.md"))
        for name in unknown_options(path.read_text(encoding="utf-8"))
    ]

    assert unknown == []


def test_the_template_has_the_sections_that_the_skill_describes() -> None:
    """`lmt init` writes the level 2 headings that the skill text describes.

    The template and the skill text each hold the headings, so they must agree.
    """
    template = (
        SKILL
        / "toolkit"
        / "src"
        / "lost_media_toolkit"
        / "templates"
        / "INVESTIGATION.md"
    ).read_text(encoding="utf-8")
    skill_text = (SKILL / "techniques" / "intake-and-records.md").read_text(
        encoding="utf-8"
    )

    described = re.findall(r"^\| `(## [^`]+)` \|", skill_text, re.MULTILINE)
    written = re.findall(r"^## .+$", template, re.MULTILINE)

    assert written == described


def test_a_curl_line_with_another_client_name_is_found() -> None:
    """A web request names the product, and an FTP request has no such name."""
    text = (
        'curl -s -A "lost-media-toolkit" https://example.org/a\n'
        'curl -s -A "other-client/1.0" https://example.org/b\n'
        "curl -s --list-only ftp://example.org/c\n"
        "1. A step:\n"
        "   curl -s https://example.org/d\n"
        "- Run `curl -s https://example.org/e` one time.\n"
        "curl -s \\\n  https://example.org/f\n"
    )

    assert unnamed_requests(text) == [
        'curl -s -A "other-client/1.0" https://example.org/b',
        "curl -s https://example.org/d",
        "curl -s https://example.org/e",
        "curl -s \\\n  https://example.org/f",
    ]


def test_each_curl_line_of_the_skill_names_the_product() -> None:
    """Each `curl` line to a web address in a skill file names the product."""
    unnamed = [
        f"{path.relative_to(SKILL)}: {line}"
        for path in sorted(SKILL.rglob("*.md"))
        for line in unnamed_requests(path.read_text(encoding="utf-8"))
    ]

    assert unnamed == []


def test_the_error_and_the_skill_give_the_same_start_line_for_the_browser() -> None:
    """The tests with the real Chromium use the line of the skill."""
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    assert web_page.START_LINE in text.splitlines()
