"""The skill text agrees with the toolkit: commands, options and the template."""

import re
from pathlib import Path

from lost_media_toolkit.services import web_page

from tests.toolkit.command_lines import unknown_commands, unknown_options

SKILL = (
    Path(__file__).resolve().parents[3]
    / "plugins"
    / "lost-media-toolkit"
    / "skills"
    / "lost-media-search"
)
WEB_REQUEST = re.compile(r"\bcurl (?:\\\n|[^`\n])*https?://(?:\\\n|[^`\n])*")
CLIENT = '-A "lost-media-toolkit"'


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


def test_a_mark_in_quotes_does_not_end_the_command() -> None:
    """An address can hold `&`, and an apostrophe in prose opens no quotation."""
    quoted = '`lmt archive get "example.com/?a=1&b=2" --txt`'
    prose = (
        "Run lmt text on the page's file; then lmt doctor --bad gives the tool's state"
    )

    assert unknown_options(quoted) == ["lmt archive get --txt"]
    assert unknown_options(prose) == ["lmt doctor --bad"]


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
