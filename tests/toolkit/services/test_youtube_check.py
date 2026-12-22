"""The doctor check of YouTube: one video, read with yt-dlp as the skill starts it.

The messages of yt-dlp are the real ones of the version 2026.12.12.
"""

from collections.abc import Collection, Sequence

import pytest
from lost_media_toolkit.client import process
from lost_media_toolkit.models.errors import (
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import local_setup

SIGN_IN = (
    "WARNING: [youtube] No title found in player responses; falling back to title "
    "from initial data. Other metadata may also be missing\n"
    "ERROR: [youtube] jNQXAC9IVRw: Sign in to confirm you\u2019re not a bot. "
    "This helps protect our community. "
    "Use --cookies-from-browser or --cookies for the authentication. "
    "See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp  "
    "for how to manually pass cookies.\n"
)


def check_with(
    monkeypatch: pytest.MonkeyPatch, code: int, stdout: str = "", stderr: str = ""
) -> tuple[Check, list[str]]:
    """Run the check with this end of yt-dlp, and give also its command line.

    The check must allow the exit code: the error of a code that is not allowed
    repeats the last lines of yt-dlp.
    """
    commands: list[list[str]] = []

    def run(
        args: Sequence[str], *, timeout: float, allow: Collection[int] = ()
    ) -> process.Completed:
        assert timeout > 0
        assert code == 0 or code in allow
        commands.append(list(args))
        return process.Completed(tuple(args), code, stdout, stderr)

    monkeypatch.setattr(local_setup.process, "run", run)
    check = local_setup.check_youtube()
    assert len(commands) == 1
    return check, commands[0]


def test_a_video_that_yt_dlp_reads_is_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    """The check downloads nothing, and yt-dlp keeps the configuration of the user."""
    check, command = check_with(monkeypatch, 0, stdout="jNQXAC9IVRw\n")

    assert check == Check("YouTube", "ok", "yt-dlp reads a YouTube video")
    assert command[:5] == [
        "uvx",
        "--from",
        "yt-dlp[default,deno,curl-cffi]",
        "yt-dlp",
        "--no-update",
    ]
    assert "--simulate" in command
    assert "--ignore-config" not in command


def test_a_question_for_a_sign_in_fails_with_the_remedies_in_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The routes with no account come first, and the cookies file is the last one."""
    check, _ = check_with(monkeypatch, 1, stderr=SIGN_IN)

    assert (check.name, check.state) == ("YouTube", "fail")
    assert "Sign in to confirm you're not a bot" in check.detail
    assert "'--cookies \"<file>\"', with the quotation marks" in check.remedy
    assert "~/.config/yt-dlp/config" in check.remedy
    assert "%APPDATA%\\yt-dlp\\config" in check.remedy
    assert "a second Google account, never the main one" in check.remedy
    assert "YouTube can close the account" in check.remedy
    assert "Do not give the cookies in the conversation" in check.remedy
    assert "'lmt ask' or 'lmt transcribe'" in check.remedy
    assert "can cost money" in check.remedy
    assert "This check then continues to fail" in check.remedy
    order = [check.remedy.index(word) for word in ("VPN", "'lmt ask'", "cookies file")]
    assert order == sorted(order)


def test_another_error_of_yt_dlp_is_not_a_question_for_a_sign_in(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The detail is the error line, and the remedy does not name cookies."""
    error = "ERROR: [youtube] jNQXAC9IVRw: Video unavailable"

    check, _ = check_with(monkeypatch, 1, stderr=f"WARNING: x\n{error}\n")

    assert (check.name, check.state, check.detail) == ("YouTube", "fail", error)
    assert "Allow access to youtube.com" in check.remedy
    assert "uvx --refresh" in check.remedy
    assert "cookies" not in check.remedy


@pytest.mark.parametrize(
    "stderr",
    [
        "WARNING: skipping cookie file entry due to invalid length 1: 'k-1'\n",
        "ERROR: invalid Netscape format cookies file 'c.txt': '.a.com\\tSID\\tk-1'\n",
    ],
)
def test_no_line_of_a_cookies_file_is_in_the_result(
    monkeypatch: pytest.MonkeyPatch, stderr: str
) -> None:
    """yt-dlp repeats a damaged line of the cookies file in its messages."""
    check, _ = check_with(monkeypatch, 1, stderr=stderr)

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video")
    assert "exports the cookies file again" in check.remedy
    assert "k-1" not in str(check)


def test_a_yt_dlp_that_a_signal_stops_shows_no_line_of_its_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The error of the process repeats the last lines of yt-dlp."""

    def run(*_args: object, **_options: object) -> process.Completed:
        message = "'uvx' stopped with exit code -9: k-1"
        raise ServiceFailedError(
            message, not_done="x.", next_step="y.", code="program_failed"
        )

    monkeypatch.setattr(local_setup.process, "run", run)

    check = local_setup.check_youtube()

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video")
    assert "k-1" not in str(check)


def test_an_end_with_no_video_is_not_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    """A download archive of the user can hold the video, and then yt-dlp skips it."""
    check, _ = check_with(monkeypatch, 0)

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video")


@pytest.mark.parametrize(
    ("error", "remedy"),
    [
        (SetupMissingError, "https://docs.astral.sh/uv/"),
        (ServiceFailedError, "Allow access to youtube.com"),
    ],
)
def test_a_yt_dlp_that_does_not_run_or_end_fails(
    monkeypatch: pytest.MonkeyPatch, error: type[ToolkitError], remedy: str
) -> None:
    """With no uvx the remedy is uv, and after the time limit it is the access."""

    def run(*_args: object, **_options: object) -> process.Completed:
        message = "the program stopped."
        raise error(message, not_done="x.", next_step="y.")

    monkeypatch.setattr(local_setup.process, "run", run)

    check = local_setup.check_youtube()

    assert (check.name, check.state) == ("YouTube", "fail")
    assert check.detail == "the program stopped."
    assert remedy in check.remedy
