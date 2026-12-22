"""The help of the media commands, which is the place that documents their options."""

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.model_web import VIDEO


def help_of(command: str) -> str:
    """Give the help of a command as one line, because click breaks its lines."""
    result = CliRunner().invoke(main, [command, "--help"])
    assert result.exit_code == 0
    return " ".join(result.output.split())


@pytest.mark.parametrize("command", ["ask", "transcribe", "frame"])
def test_the_help_gives_the_forms_of_a_time(command: str) -> None:
    """The name `T` in the list of options does not tell which forms it accepts."""
    assert "T is a time in seconds, MM:SS or HH:MM:SS" in help_of(command)


@pytest.mark.parametrize("command", ["ask", "transcribe"])
def test_the_help_tells_what_a_source_needs(command: str) -> None:
    """The command cannot know the length of a YouTube video before it reads it."""
    text = help_of(command)

    assert "the URL of a public YouTube video" in text
    assert "A YouTube video needs --end for" in text
    assert "The free tier takes 8 hours of YouTube video a day" in text
    assert "Download media from another site first" in text


@pytest.mark.parametrize("command", ["ask", "transcribe"])
def test_the_help_tells_the_agent_to_speak_to_the_user_before_the_upload(
    command: str,
) -> None:
    """An agent reads this help directly before its first upload."""
    text = help_of(command)

    assert "The media goes to Google" in text
    assert "Before your first upload, write a message to the user" in text
    assert "the daily limit of the free tier" in text
    assert "techniques/audio-and-video.md" in text


@pytest.mark.parametrize(
    "fact",
    [
        "A file of more than 2 GB needs --start and --end",
        "With no range, the model selects the parts of a video itself",
        "count from the start of the full media",
        "costs about three times as much for each second",
        "one upload for 47 hours",
    ],
)
def test_the_help_of_ask_tells_how_a_range_and_the_detail_work(fact: str) -> None:
    """A wrong range or detail costs money, so the help tells what each one does."""
    assert fact in help_of("ask")


@pytest.mark.parametrize(
    "fact",
    [
        "[HH:MM:SS] Speaker: text",
        "After a limit, run the same command again to continue with the next part",
        "After an error, do the step that the message gives",
        "The number of a speaker can change from one part to the next",
        "A new length starts again from the first part, and you pay for it again",
    ],
)
def test_the_help_of_transcribe_tells_how_the_parts_work(fact: str) -> None:
    """A stop at the daily limit is usual, so the help tells how to continue."""
    assert fact in help_of("transcribe")


@pytest.mark.parametrize(
    "fact",
    [
        "a warning gives the first time that is left out",
        "With --every, continue from there with --start",
        "With --at, give the times that are left",
        "Download the file first when you need more than 5 frames of a URL",
    ],
)
def test_the_help_of_frame_tells_how_to_continue_after_the_limit(fact: str) -> None:
    """The command stops at --max, and a searcher must not miss the remainder."""
    assert fact in help_of("frame")


def test_the_help_of_captions_gives_the_form_of_a_line() -> None:
    """The agent searches the file for a time or for words."""
    assert "[HH:MM:SS] text" in help_of("captions")


@pytest.mark.parametrize("options", [(), ("--json",)])
@pytest.mark.parametrize("command", [("ask", VIDEO, "What?"), ("transcribe", VIDEO)])
def test_a_dry_run_gives_the_message_to_the_user_as_the_next_step(
    command: tuple[str, ...], options: tuple[str, ...]
) -> None:
    """An agent makes the estimate directly before it sends the media."""
    result = CliRunner().invoke(main, [*command, "--end", "9", "--dry-run", *options])

    text = " ".join(result.stdout.split())
    assert "Before the first upload, write a message to the user" in text
    assert "how long Google keeps it, who can read it" in text
    assert "the daily limit of the free tier, and the expected cost" in text
