"""The option --only of `lmt doctor`: one check after a command that failed."""

import json

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, SetupMissingError

from tests.toolkit.commands.test_doctor import CHECKS, Calls, tools
from tests.toolkit.services.test_video_sites import SIGN_IN

__all__ = ["tools"]

NAMES = [name.lower().replace(" ", "-") for name in CHECKS if name != "network"]


def run(*names: str) -> Result:
    """Run the doctor with --only for each name."""
    options = [word for name in names for word in ("--only", name)]
    return CliRunner().invoke(main, ["doctor", *options, "--json"])


def names_of(result: Result) -> list[str]:
    """Give the names of the checks in the result."""
    return [check["name"] for check in json.loads(result.stdout)["result"]["checks"]]


@pytest.mark.parametrize("name", NAMES)
def test_each_check_runs_alone_by_the_name_that_the_doctor_prints(name: str) -> None:
    """The result has only this check, and no line for the network."""
    result = run(name)

    assert result.exit_code == 0, result.output
    assert [found.lower().replace(" ", "-") for found in names_of(result)] == [name]


def test_the_printed_form_of_a_name_is_good_too() -> None:
    """An agent copies the name from the output of the doctor."""
    result = run("YouTube captions", "Wikipedia")

    assert result.exit_code == 0, result.output
    assert names_of(result) == ["YouTube captions", "Wikipedia"]


def test_no_other_check_runs(tools: Calls) -> None:
    """A service that already refuses gets no request for another check."""
    result = run("wikipedia")

    assert names_of(result) == ["Wikipedia"]
    assert [request.url.host for request in tools.web.requests] == ["en.wikipedia.org"]
    assert tools.calls == []
    assert tools.sites.commands == []


def test_the_option_can_repeat() -> None:
    """The checks have the order of the full run, and not of the command line."""
    result = run("torrent", "youtube-captions", "uv")

    assert names_of(result) == ["uv", "YouTube captions", "torrent"]


def test_an_unknown_name_gives_all_the_names(tools: Calls) -> None:
    """The state of the network comes from the other checks, so it has no name."""
    result = run("uv", "network", "you tube")

    error = json.loads(result.stdout)["error"]
    assert result.exit_code == InvalidInputError.exit_code
    assert error["code"] == "unknown_check"
    assert error["message"] == "no check has the name network, you tube."
    assert error["next"].endswith(f": {', '.join(NAMES)}.")
    assert tools.calls == []


def test_only_does_not_go_with_local(tools: Calls) -> None:
    """The two options select checks in different ways."""
    result = CliRunner().invoke(main, ["doctor", "--only", "uv", "--local"])

    assert result.exit_code == InvalidInputError.exit_code
    assert "--local cannot go with --only" in result.stderr
    assert tools.calls == []


def test_the_summary_tells_only_about_the_named_checks(tools: Calls) -> None:
    """One check does not prove that the set-up is good."""
    good = json.loads(run("youtube").stdout)
    tools.sites.ends["YouTube"] = (1, "", SIGN_IN)
    refused = json.loads(run("youtube").stdout)

    assert good["summary"] == (
        "no check that you named failed, "
        "and no service of these checks refuses or is down"
    )
    assert refused["summary"].endswith("or are down: YouTube (refused)")
    assert refused["warnings"] == [
        "these services refuse the check or are down: YouTube (refused)."
    ]


def test_a_failure_names_the_same_checks_to_run_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The next step repeats the command with its options."""
    monkeypatch.setenv("SSL_CERT_FILE", "/no/such.pem")

    result = run("uv", "proxy-and-certificates")

    error = json.loads(result.stdout)["error"]
    assert result.exit_code == SetupMissingError.exit_code
    assert error["code"] == "checks_failed"
    command = "lmt doctor --only uv --only proxy-and-certificates"
    assert f"run '{command}' again" in error["next"]


def test_a_gemini_key_that_no_request_can_use_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The check and the commands agree, and no request goes out."""
    monkeypatch.setenv("GEMINI_API_KEY", "a b")

    result = CliRunner().invoke(main, ["doctor", "--only", "gemini-key", "--json"])

    [check] = json.loads(result.stdout)["result"]["checks"]
    assert check["state"] == "fail"
    assert "copy the key again" in check["remedy"]
