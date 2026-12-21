"""The output contract: plain text, the JSON envelope, errors and exit codes."""

import json

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit import output
from lost_media_toolkit.config import VERSION
from lost_media_toolkit.errors import (
    InvalidInputError,
    NotBuiltError,
    RateLimitedError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.output import Result


def make(behaviour: str) -> click.Command:
    """Make a command that has the given behaviour."""

    @output.command("demo")
    @click.argument("word")
    def demo(*, word: str) -> Result:
        if behaviour == "not built":
            raise NotBuiltError(command="demo")
        if behaviour == "service":
            message = f"the service refused '{word}'."
            raise ServiceFailedError(
                message,
                not_done="nothing was saved.",
                next_step="try again later.",
                code="refused",
            )
        if behaviour == "defect":
            message = "boom"
            raise RuntimeError(message)
        if behaviour == "usage":
            message = "a bad word"
            raise click.UsageError(message)
        output.warn("a small problem")
        return Result(
            summary=f"said {word}", text=f"I say {word}.", data={"word": word}
        )

    return demo


def test_plain_success_prints_text_and_warnings() -> None:
    """The text goes to stdout, and a warning goes to stderr."""
    result = CliRunner().invoke(make("ok"), ["hello"])

    assert result.exit_code == 0
    assert result.stdout == "I say hello.\n"
    assert result.stderr == "warning: a small problem\n"


def test_json_success_gives_the_envelope() -> None:
    """With --json, stdout holds one object with each field of the envelope."""
    result = CliRunner().invoke(make("ok"), ["hello", "--json"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == {
        "ok": True,
        "command": "demo",
        "version": VERSION,
        "summary": "said hello",
        "result": {"word": "hello"},
        "files": [],
        "warnings": ["a small problem"],
        "error": None,
    }


def test_warnings_of_one_run_do_not_go_into_the_next() -> None:
    """Each run starts with no warnings."""
    CliRunner().invoke(make("ok"), ["one", "--json"])

    second = CliRunner().invoke(make("ok"), ["two", "--json"])

    assert json.loads(second.stdout)["warnings"] == ["a small problem"]


def test_a_text_that_is_empty_prints_the_summary() -> None:
    """A result with no text shows its summary."""

    @output.command("quiet")
    def quiet() -> Result:
        return Result(summary="nothing to say")

    result = CliRunner().invoke(quiet, [])

    assert result.stdout == "nothing to say\n"


def test_plain_error_gives_three_lines_and_its_exit_code() -> None:
    """An error gives three lines on stderr, and the exit code of its class."""
    result = CliRunner().invoke(make("service"), ["hello"])

    assert result.exit_code == ServiceFailedError.exit_code
    assert result.stdout == ""
    assert result.stderr.splitlines() == [
        "error: the service refused 'hello'.",
        "not done: nothing was saved.",
        "next: try again later.",
    ]


def test_json_error_gives_the_envelope_with_the_error() -> None:
    """With --json, an error is in the envelope, and ok is false."""
    result = CliRunner().invoke(make("service"), ["hello", "--json"])

    assert result.exit_code == ServiceFailedError.exit_code
    envelope = json.loads(result.stdout)
    assert envelope["ok"] is False
    assert envelope["summary"] == "the service refused 'hello'."
    assert envelope["result"] is None
    assert envelope["error"] == {
        "code": "refused",
        "exit": ServiceFailedError.exit_code,
        "message": "the service refused 'hello'.",
        "not_done": "nothing was saved.",
        "next": "try again later.",
    }


def test_not_built_has_exit_code_one() -> None:
    """A command that is not built stops with exit code 1."""
    result = CliRunner().invoke(make("not built"), ["hello", "--json"])

    assert result.exit_code == 1
    error = json.loads(result.stdout)["error"]
    assert error["code"] == "not_built"
    assert (
        error["message"]
        == "the command 'lmt demo' is not built yet in this version of the toolkit."
    )


def test_an_unexpected_exception_is_a_defect_with_exit_code_one() -> None:
    """An exception that the toolkit did not expect is a defect."""
    result = CliRunner().invoke(make("defect"), ["hello"])

    assert result.exit_code == 1
    assert result.stderr.startswith("error: an unexpected error: RuntimeError: boom\n")


def test_a_usage_error_from_the_body_keeps_the_click_exit_code() -> None:
    """Click shows a usage error from the body in its own form."""
    result = CliRunner().invoke(make("usage"), ["hello"])

    assert result.exit_code == click.UsageError.exit_code
    assert "a bad word" in result.stderr


@pytest.mark.parametrize("args", [[], ["--json"]])
def test_a_missing_argument_is_a_usage_error(args: list[str]) -> None:
    """Click stops a missing argument before the body runs."""
    result = CliRunner().invoke(make("ok"), args)

    assert result.exit_code == click.UsageError.exit_code


@pytest.mark.parametrize(
    ("error_class", "code", "exit_code"),
    [
        (ToolkitError, "defect", 1),
        (InvalidInputError, "invalid_input", 2),
        (SetupMissingError, "setup_missing", 3),
        (ServiceFailedError, "service_failed", 4),
        (RateLimitedError, "rate_limited", 5),
    ],
)
def test_each_error_class_has_its_code_and_exit_code(
    error_class: type[ToolkitError], code: str, exit_code: int
) -> None:
    """The exit code tells an agent what kind of failure it is."""
    error = error_class("a problem.", not_done="nothing.", next_step="wait.")

    assert (error.code, error.exit_code) == (code, exit_code)


def test_now_is_the_local_time_with_its_zone() -> None:
    """The name of a result file uses the local time of the user."""
    assert output.now().tzinfo is not None
