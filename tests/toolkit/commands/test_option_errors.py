"""An error that click finds before the body of a command, with and without --json."""

import json
import sys

import click
import pytest
from lost_media_toolkit.client import process
from lost_media_toolkit.commands import cli, output
from lost_media_toolkit.models.config import VERSION

USAGE = click.UsageError.exit_code


def start(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], *args: str
) -> tuple[object, str, str]:
    """Start `lmt` as the system does, and give the exit code, stdout and stderr."""
    monkeypatch.setattr(sys, "argv", ["lmt", *args])
    with pytest.raises(SystemExit) as ended:
        cli.start()
    shown = capsys.readouterr()
    return ended.value.code, shown.out, shown.err


@pytest.mark.parametrize(
    ("args", "command", "message"),
    [
        (("search", "x", "--kind", "maps"), "search", "'maps' is not one of"),
        (("search",), "search", "Missing argument 'QUERY'"),
        (("frame", "film.mp4", "--at", "soon"), "frame", "'soon' is not a time"),
        (("torrent", "get", "a.torrent"), "torrent get", "Missing option '--files'"),
        (("doctor", "--fast"), "doctor", "No such option"),
        (("captions", "none.vtt"), "captions", "'none.vtt' does not exist"),
        (("torrent", "seed"), "torrent", "No such command 'seed'"),
        (("fetch",), "lmt", "No such command 'fetch'"),
        ((), "lmt", "No such option"),
    ],
)
def test_with_json_an_option_error_gives_the_envelope(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    args: tuple[str, ...],
    command: str,
    message: str,
) -> None:
    """A script that reads JSON gets the same form for each error."""
    code, stdout, stderr = start(monkeypatch, capsys, *args, "--json")

    envelope = json.loads(stdout)
    line = "lmt" if command == "lmt" else f"lmt {command}"
    assert code == USAGE
    assert stderr == ""
    assert (envelope["ok"], envelope["command"]) == (False, command)
    assert (envelope["version"], envelope["result"]) == (VERSION, None)
    assert message in envelope["error"].pop("message")
    assert envelope["error"] == {
        "code": "usage",
        "exit": USAGE,
        "not_done": "the command did not start.",
        "next": f"correct the command line. '{line} --help' gives the options.",
    }


@pytest.mark.parametrize(
    "args",
    [("search", "x", "--kind", "maps"), ("search", "x", "y", "--", "--json")],
    ids=["no-json", "json-as-an-argument"],
)
def test_with_no_json_the_text_of_click_stays(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    args: tuple[str, ...],
) -> None:
    """After `--`, the word --json is an argument and not the option."""
    code, stdout, stderr = start(monkeypatch, capsys, *args)

    assert code == USAGE
    assert stdout == ""
    assert stderr.startswith("Usage: lmt search [OPTIONS] QUERY\n")


def test_the_envelope_of_an_option_error_shows_no_key(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Click repeats the bad value, which can hold a key."""
    monkeypatch.setenv("KAGI_API_KEY", "s-secret-123")

    _, stdout, _ = start(
        monkeypatch, capsys, "search", "x", "--kind", "s-secret-123", "--json"
    )

    assert "s-secret-123" not in stdout
    assert "***" in stdout


def test_an_error_with_no_command_names_the_program() -> None:
    """An error of click does not always know its command."""
    assert output.usage_error(click.ClickException("bad.")).code == USAGE


def test_the_help_and_the_errors_of_a_body_stay_with_json(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The option changes only the errors of click."""
    code, stdout, _ = start(monkeypatch, capsys, "doctor", "--json", "--help")
    assert (code, stdout.startswith("Usage: lmt doctor")) == (0, True)

    code, stdout, _ = start(monkeypatch, capsys, "init", "?", "--json")
    assert (code, json.loads(stdout)["error"]["code"]) == (USAGE, "invalid_name")


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_a_stop_by_the_user_shows_no_traceback(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    options: tuple[str, ...],
) -> None:
    """Ctrl+C has the same end with --json and without it."""

    def stopped(*_args: object, **_options: object) -> process.Completed:
        raise KeyboardInterrupt

    monkeypatch.setattr(process, "run", stopped)

    code, stdout, stderr = start(
        monkeypatch, capsys, "doctor", "--only", "uv", *options
    )

    assert (code, stdout, stderr.strip()) == (1, "", "Aborted!")
