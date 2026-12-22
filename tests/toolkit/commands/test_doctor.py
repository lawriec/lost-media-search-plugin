"""The command `lmt doctor`: one real call for each tool, with each remedy."""

import json
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import process
from lost_media_toolkit.commands import doctor
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError, SetupMissingError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import local_setup

from tests.toolkit.commands.test_commoncrawl import COLLINFO, index
from tests.toolkit.commands.test_search import CONFIG, SEARCH
from tests.toolkit.commands.test_wayback import AVAILABLE, CDX, wayback
from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer
from tests.toolkit.services.test_archive_checks import (
    check_answers,
    crawl_list,
    newest_crawl,
)
from tests.toolkit.services.test_searxng_server import ARCHIVE, source_archive

CHECKS = [
    "state folder",
    "uv",
    "ffmpeg",
    "yt-dlp",
    "YouTube",
    "ia",
    "SearXNG",
    "contact address",
    "Wayback",
    "Common Crawl",
    "Gemini key",
    "Gemini model",
    "torrent",
]
MODELS = "generativelanguage.googleapis.com/v1/models"

ANSWERS = {
    ("uv", "--version"): "uv 0.14.1 (x86_64-unknown-linux-gnu)\n",
    ("/bin/ffmpeg", "-version"): "ffmpeg version 9.0 Copyright (c) 2000-2026\nmore\n",
    (
        "uvx",
        "--from",
        "yt-dlp[default,deno,curl-cffi]",
        "yt-dlp",
        "--version",
    ): "2026.12.01\n",
    (
        "uvx",
        "--from",
        "yt-dlp[default,deno,curl-cffi]",
        "yt-dlp",
        "--no-update",
        "--simulate",
        "--print",
        "id",
        local_setup.YOUTUBE_VIDEO,
    ): "jNQXAC9IVRw\n",
    ("uvx", "--from", "internetarchive", "ia", "--version"): "5.7.1\n",
}


class Calls:
    """The commands of the programs that the doctor runs, with an answer for each one.

    The fake programs of SearXNG answer each other command.
    """

    def __init__(self, programs: FakePrograms) -> None:
        """Start with no calls."""
        self.calls: list[tuple[str, ...]] = []
        self.programs = programs

    def run(
        self, args: Sequence[str], *, timeout: float, **options: object
    ) -> process.Completed:
        """Give the answer of the program, with no real process."""
        command = tuple(args)
        if command not in ANSWERS:
            return self.programs.run(args, timeout=timeout, **options)
        self.calls.append(command)
        assert timeout > 0
        return process.Completed(command, 0, ANSWERS[command], "")


@pytest.fixture(autouse=True)
def tools(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Calls:
    """Give each tool, the key, the model and the recorded answers of each service.

    The doctor makes no real call and starts no real process.
    """
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(MODELS, answer("model-service/model"), answer("model-service/models"))
    web.add(ARCHIVE, source_archive())
    web.add(CONFIG, answer("searxng/config"))
    web.add(SEARCH, answer("searxng/general"))
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())
    calls = Calls(FakePrograms.install(monkeypatch))
    monkeypatch.setattr(local_setup.process, "run", calls.run)
    monkeypatch.setattr(
        local_setup.imageio_ffmpeg, "get_ffmpeg_exe", lambda: "/bin/ffmpeg"
    )
    monkeypatch.setenv("GEMINI_API_KEY", "k-1")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("LMT_GEMINI_MODEL", raising=False)
    return calls


def fail_with(error: Exception) -> object:
    """Give a run function that raises the error."""

    def run(*_args: object, **_options: object) -> process.Completed:
        raise error

    return run


NOT_STARTED = SetupMissingError(
    "the program 'uvx' did not start: Permission denied.",
    not_done="x.",
    next_step="install.",
    code="program_not_started",
)
MISSING = SetupMissingError(
    "the program 'uvx' is not on PATH.",
    not_done="x.",
    next_step="install.",
    code="program_missing",
)
FAILED = ServiceFailedError(
    "'uvx --from internetarchive ia --version' stopped with exit code 2: "
    "error: Failed to fetch: https://pypi.org/simple/internetarchive/",
    not_done="x.",
    next_step="correct it.",
    code="program_failed",
)


def by_name(checks: list[Check]) -> dict[str, Check]:
    """Give the checks by their names."""
    return {check.name: check for check in checks}


def test_each_check_passes_when_each_tool_answers(tools: Calls) -> None:
    """With each tool, the key and each service, the doctor exits with 0.

    Each service module adds its checks through its function doctor_checks, in
    the order of the list.
    """
    result = CliRunner().invoke(main, ["doctor", "--json"])

    assert result.exit_code == 0, result.output
    checks = json.loads(result.stdout)["result"]["checks"]
    assert [check["name"] for check in checks] == CHECKS
    details = {check["name"]: check["detail"] for check in checks}
    assert details["uv"] == "uv 0.14.1 (x86_64-unknown-linux-gnu)"
    assert details["ffmpeg"] == "ffmpeg 9.0"
    assert details["yt-dlp"] == "yt-dlp 2026.12.01"
    assert details["ia"] == "ia 5.7.1"
    assert tools.calls == list(ANSWERS)


def test_the_plain_text_gives_one_line_for_each_check() -> None:
    """A person sees the state, the name and the detail of each check."""
    result = CliRunner().invoke(main, ["doctor"])

    lines = result.stdout.splitlines()
    assert lines[0].startswith("ok    state folder: ")
    assert lines[1] == "ok    uv: uv 0.14.1 (x86_64-unknown-linux-gnu)"


def test_with_no_key_the_doctor_gives_the_remedy_and_exit_code_3(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The other checks still run, and the key check tells how to get a key."""
    monkeypatch.delenv("GEMINI_API_KEY")

    result = CliRunner().invoke(main, ["doctor"])

    assert result.exit_code == SetupMissingError.exit_code
    assert "fail  Gemini key: GEMINI_API_KEY is not set." in result.stdout
    assert "https://aistudio.google.com/apikey" in result.stdout
    assert "ok    ffmpeg: ffmpeg 9.0" in result.stdout
    assert "\nerror: 1 of 13 checks failed: Gemini key." in result.stderr


def test_the_json_of_a_failure_holds_each_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With --json, the error envelope still has the list of checks."""
    monkeypatch.delenv("GEMINI_API_KEY")

    envelope = json.loads(CliRunner().invoke(main, ["doctor", "--json"]).stdout)

    assert envelope["error"]["code"] == "checks_failed"
    checks = [Check(**check) for check in envelope["result"]["checks"]]
    key = by_name(checks)["Gemini key"]
    assert key.state == "fail"
    assert "Do not give the key in the conversation" in key.remedy


def test_a_google_api_key_gives_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    """The Google library prefers GOOGLE_API_KEY, so the user must know."""
    monkeypatch.setenv("GOOGLE_API_KEY", "g-1")

    envelope = json.loads(CliRunner().invoke(main, ["doctor", "--json"]).stdout)

    assert envelope["warnings"] == [
        "GOOGLE_API_KEY is also set. The toolkit uses only GEMINI_API_KEY."
    ]


def test_a_state_folder_that_is_not_writable_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The check writes and deletes a file, and the remedy names LMT_HOME."""
    blocker = tmp_path / "file"
    blocker.write_text("", encoding="utf-8")
    monkeypatch.setenv("LMT_HOME", str(blocker / "state"))

    check = local_setup.check_state_folder()

    assert check.state == "fail"
    assert check.remedy.startswith("Set LMT_HOME to a folder that you can write")


@pytest.mark.parametrize("error", [MISSING, FAILED])
def test_a_uv_that_does_not_run_fails(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    """With no uv, or a uv that does not run, the check gives the install remedy."""
    monkeypatch.setattr(local_setup.process, "run", fail_with(error))

    check = local_setup.check_uv()

    assert check.state == "fail"
    assert check.detail == error.args[0]
    assert "https://docs.astral.sh/uv/" in check.remedy


@pytest.mark.parametrize(
    ("step", "error"),
    [
        ("get_ffmpeg_exe", RuntimeError("No ffmpeg exe could be found.")),
        ("run", MISSING),
        ("run", FAILED),
    ],
)
def test_an_ffmpeg_that_does_not_run_fails(
    monkeypatch: pytest.MonkeyPatch, step: str, error: Exception
) -> None:
    """imageio-ffmpeg has no binary for some platforms."""
    target = (
        local_setup.imageio_ffmpeg if step == "get_ffmpeg_exe" else local_setup.process
    )
    monkeypatch.setattr(target, step, fail_with(error))

    check = local_setup.check_ffmpeg()

    assert check.state == "fail"
    assert check.detail.startswith("ffmpeg does not run: ")
    assert "tell the maintainer the platform" in check.remedy


@pytest.mark.parametrize("check", [local_setup.check_yt_dlp, local_setup.check_ia])
def test_a_tool_that_uvx_cannot_get_fails_with_the_pypi_remedy(
    monkeypatch: pytest.MonkeyPatch, check: Callable[[], Check]
) -> None:
    """At the first call, uvx gets the tool from PyPI."""
    monkeypatch.setattr(local_setup.process, "run", fail_with(FAILED))

    result = check()

    assert result.state == "fail"
    assert result.detail == FAILED.message
    assert result.remedy == "Allow access to pypi.org."


@pytest.mark.parametrize("error", [MISSING, NOT_STARTED])
@pytest.mark.parametrize("check", [local_setup.check_yt_dlp, local_setup.check_ia])
def test_a_tool_with_no_uvx_that_runs_fails_with_the_uv_remedy(
    monkeypatch: pytest.MonkeyPatch,
    check: Callable[[], Check],
    error: SetupMissingError,
) -> None:
    """The program uvx comes with uv."""
    monkeypatch.setattr(local_setup.process, "run", fail_with(error))

    result = check()

    assert result.state == "fail"
    assert "https://docs.astral.sh/uv/" in result.remedy


def test_a_check_that_raises_a_toolkit_error_is_a_failure() -> None:
    """A check that stops with an error does not stop the doctor.

    The name of the failure comes from the name of the function.
    """

    def check_wayback() -> Check:
        message = "web.archive.org did not answer."
        raise ServiceFailedError(message, not_done="x.", next_step="allow access.")

    assert doctor.run_check(check_wayback) == Check(
        "wayback", "fail", "web.archive.org did not answer.", "Allow access."
    )
