"""The command `lmt doctor`: one real call for each tool, with each remedy."""

import json
import threading
from collections.abc import Callable, Collection, Sequence
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import process
from lost_media_toolkit.commands import doctor, output
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    NetworkBlockedError,
    ServiceFailedError,
    SetupMissingError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck
from lost_media_toolkit.services import local_setup

from tests.toolkit.commands import test_doctor_community, test_torrent_search
from tests.toolkit.commands.archive_run import AVAILABLE, CDX, wayback
from tests.toolkit.fake_browser import FakeBrowser
from tests.toolkit.fake_crawls import COLLINFO, DATA, FakeCrawls
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer
from tests.toolkit.services.test_video_sites import (
    BAD_GATEWAY,
    SIGN_IN,
    SITES,
    YtDlp,
)
from tests.toolkit.services.test_web_services import add_answers
from tests.toolkit.services.test_wiki_checks import add_wikis

CHECKS = [
    "state folder",
    "env file",
    "uv",
    "ffmpeg",
    "yt-dlp",
    "ia",
    "proxy and certificates",
    "network",
    "YouTube",
    "YouTube captions",
    "Dailymotion",
    "Vimeo",
    "Niconico",
    "Bilibili",
    "Internet Archive search",
    "Reddit archive",
    "Wikipedia",
    "Lost Media Wiki",
    "Lost Media Archive",
    "Wayback",
    "Common Crawl",
    "torrent indexes",
    "LMW forum",
    "Fandom Discussions",
    "Reddit captures",
    "Kagi key",
    "Gemini key",
    "Gemini model",
    "torrent",
    "browser",
]
LOCAL_CHECKS = [*CHECKS[:7], "Kagi key", "Gemini key", "torrent", "browser"]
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
    ("uvx", "--from", "internetarchive", "ia", "--version"): "5.7.1\n",
}


class Calls:
    """The programs that the doctor runs, with an answer for each one."""

    def __init__(self, web: FakeWeb) -> None:
        """Start with no calls."""
        self.calls: list[tuple[str, ...]] = []
        self.web = web
        self.sites = YtDlp()

    def run(
        self, args: Sequence[str], *, timeout: float, **_options: object
    ) -> process.Completed:
        """Give the answer of the program, with no real process."""
        command = tuple(args)
        if command not in ANSWERS:
            return self.sites.run(args, timeout=timeout, allow=range(256))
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
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    FakeCrawls.install(web)
    add_answers(web)
    FakeBrowser.install(monkeypatch, tmp_path)
    add_wikis(web)
    test_torrent_search.add_answers(web)
    test_doctor_community.add_answers(web)
    calls = Calls(web)
    monkeypatch.setattr(local_setup.process, "run", calls.run)
    monkeypatch.setattr(
        local_setup.imageio_ffmpeg, "get_ffmpeg_exe", lambda: "/bin/ffmpeg"
    )
    monkeypatch.setenv("GEMINI_API_KEY", "k-1")
    monkeypatch.setenv("KAGI_API_KEY", "s-1")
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
TIMEOUT = "program_timeout"
NO_PLACE = InvalidInputError(
    "the folder for temporary files cannot be written: No space left on device.",
    not_done="x.",
    next_step="set TMPDIR to a folder that you can write.",
    code="not_writable",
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
    assert set(tools.calls) == set(ANSWERS)


def test_the_local_form_sends_no_request(tools: Calls) -> None:
    """It checks only this computer, for a closed network and for CI."""
    result = CliRunner().invoke(main, ["doctor", "--local", "--json"])

    assert result.exit_code == 0, result.output
    envelope = json.loads(result.stdout)
    assert [check["name"] for check in envelope["result"]["checks"]] == LOCAL_CHECKS
    assert "did not check the services" in envelope["summary"]
    assert set(tools.calls) == set(ANSWERS)
    assert tools.web.requests == []
    assert tools.sites.commands == []


def test_the_local_form_checks_the_variables_of_the_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The toolkit reads them on this computer, also when the network is closed."""
    monkeypatch.setenv("SSL_CERT_FILE", "/no/such.pem")

    result = CliRunner().invoke(main, ["doctor", "--local"])

    assert result.exit_code == SetupMissingError.exit_code
    assert "fail    proxy and certificates: SSL_CERT_FILE names" in result.stdout


@pytest.mark.parametrize("form", [[], ["--local"]])
def test_with_no_key_the_doctor_passes_and_tells_how_to_get_one(
    monkeypatch: pytest.MonkeyPatch, form: list[str]
) -> None:
    """The keys are optional, and each check tells what its key adds."""
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.delenv("KAGI_API_KEY")

    result = CliRunner().invoke(main, ["doctor", *form])

    assert result.exit_code == 0
    assert "skip    Gemini key: GEMINI_API_KEY is not set." in result.stdout
    assert "The key adds `lmt ask` and `lmt transcribe`." in result.stdout
    assert "https://aistudio.google.com/apikey" in result.stdout
    assert "skip    Kagi key: KAGI_API_KEY is not set." in result.stdout
    assert (
        "The key adds `lmt search` and `lmt forum search`: searches with"
        in result.stdout
    )
    assert "a spending cap at https://kagi.com/api/billing" in result.stdout
    assert "https://kagi.com/api/keys" in result.stdout
    assert "`KAGI_API_KEY=<key>` to the file" in result.stdout
    assert "Do not give the key in the conversation" in result.stdout
    assert "ok      ffmpeg: ffmpeg 9.0" in result.stdout


def test_the_check_of_the_kagi_key_sends_no_request(tools: Calls) -> None:
    """A search costs money, so the check says that it did not test the key."""
    checks = by_name(doctor.run_checks())

    assert checks["Kagi key"].state == "ok"
    assert "does not test the key" in checks["Kagi key"].detail
    assert tools.web.to("kagi.com") == []


@pytest.mark.usefixtures("tools")
def test_a_kagi_key_that_no_header_can_hold_is_a_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A copy can hold a line break, and the check does not show the key."""
    monkeypatch.setenv("KAGI_API_KEY", "s-one\ns-two")

    check = by_name(doctor.run_checks())["Kagi key"]

    assert check.state == "fail"
    assert "a line break" in check.detail
    assert "copy the key again" in check.remedy
    assert "s-one" not in check.detail


def test_a_failure_names_the_form_to_run_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The error of the local form also says what the command left out."""
    monkeypatch.setenv("SSL_CERT_FILE", "/no/such.pem")

    local = CliRunner().invoke(main, ["doctor", "--local"])
    full = CliRunner().invoke(main, ["doctor"])

    assert "then run 'lmt doctor --local' again" in local.stderr
    assert "did not check the services" in local.stderr
    assert "then run 'lmt doctor' again" in full.stderr
    assert "did not check the services" not in full.stderr
    assert f" of {len(CHECKS)} checks failed: proxy and certificates" in full.stderr


def test_the_plain_text_gives_one_line_for_each_check() -> None:
    """A person sees the state, the name and the detail of each check."""
    result = CliRunner().invoke(main, ["doctor"])

    lines = result.stdout.splitlines()
    assert lines[0].startswith("ok      state folder: ")
    assert lines[2] == "ok      uv: uv 0.14.1 (x86_64-unknown-linux-gnu)"


def test_the_json_of_a_failure_holds_each_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With --json, the error envelope still has the list of checks."""
    monkeypatch.setenv("SSL_CERT_FILE", "/no/such.pem")

    envelope = json.loads(
        CliRunner().invoke(main, ["doctor", "--local", "--json"]).stdout
    )

    assert envelope["error"]["code"] == "checks_failed"
    message = f"1 of {len(LOCAL_CHECKS)} checks failed: proxy and certificates."
    assert envelope["error"]["message"] == message
    checks = [Check(**check) for check in envelope["result"]["checks"]]
    assert [check.name for check in checks] == LOCAL_CHECKS
    assert by_name(checks)["proxy and certificates"].state == "fail"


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
    assert check.remedy.startswith("Correct the set-up: set LMT_HOME to a folder")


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


@pytest.mark.parametrize(
    "check",
    [
        local_setup.check_ffmpeg,
        local_setup.check_ia,
        local_setup.check_uv,
        local_setup.check_yt_dlp,
    ],
)
def test_with_no_temporary_folder_each_program_has_its_remedy(
    monkeypatch: pytest.MonkeyPatch, check: Callable[[], Check]
) -> None:
    """A new install of the program does not help."""
    monkeypatch.setattr(local_setup.process, "run", fail_with(NO_PLACE))

    result = check()

    assert result.state == "fail"
    assert result.remedy == "Set TMPDIR to a folder that you can write."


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

    Each check of the call fails, because none of them has a result.
    """

    def ask() -> Check:
        message = "web.archive.org did not answer."
        raise ServiceFailedError(
            message, not_done="x.", next_step="allow access.", code="no_answer"
        )

    assert doctor.run_check(DoctorCheck(("Wayback", "Captures"), ask)) == [
        Check(name, "fail", "web.archive.org did not answer.", "Allow access.")
        for name in ("Wayback", "Captures")
    ]


def test_a_service_that_refuses_or_is_down_gives_a_warning_and_no_failure(
    tools: Calls,
) -> None:
    """The set-up is good, so the exit code is 0, and each check has its state."""
    tools.sites.ends["YouTube"] = (1, "", SIGN_IN)
    tools.sites.ends["Dailymotion"] = (1, "", BAD_GATEWAY)

    result = CliRunner().invoke(main, ["doctor", "--json"])

    assert result.exit_code == 0, result.output
    envelope = json.loads(result.stdout)
    assert envelope["ok"]
    names = "YouTube (refused), YouTube captions (refused), Dailymotion (down)"
    trouble = f"these services refuse the check or are down: {names}"
    assert envelope["summary"] == f"the set-up is good, and {trouble}"
    assert envelope["warnings"] == [f"{trouble}."]
    states = {check["name"]: check["state"] for check in envelope["result"]["checks"]}
    assert states["YouTube"] == "refused"
    assert states["Dailymotion"] == "down"
    assert states["Vimeo"] == "ok"


def test_a_long_report_is_on_stdout_and_in_no_file(
    tools: Calls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The agent needs each check, and the current folder is no investigation."""
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.delenv("KAGI_API_KEY")
    late = ServiceFailedError("x", not_done="x.", next_step="x.", code=TIMEOUT)
    tools.sites.ends = {site.name: late for site in SITES}
    for route in (AVAILABLE, COLLINFO, DATA):
        tools.web.routes[route] = [httpx.ConnectError("refused")]

    result = CliRunner().invoke(main, ["doctor"])

    assert result.exit_code == 0
    assert len(result.stdout) > output.MAX_CHARACTERS
    for name in CHECKS:
        assert f" {name}: " in result.stdout
    assert not Path("files").exists()


def test_a_closed_network_is_a_defect_of_the_set_up(tools: Calls) -> None:
    """When no service on the web answers, the cause is the network."""
    closed = ServiceFailedError("x", not_done="x.", next_step="x.", code=TIMEOUT)
    tools.sites.ends = {site.name: closed for site in SITES}
    for route in [*tools.web.routes, DATA]:
        tools.web.routes[route] = [httpx.ConnectError("refused")] * 5

    result = CliRunner().invoke(main, ["doctor", "--json"])

    assert result.exit_code == SetupMissingError.exit_code
    envelope = json.loads(result.stdout)
    checks = by_name([Check(**check) for check in envelope["result"]["checks"]])
    assert checks["network"].state == "fail"
    assert checks["network"].detail == "no service on the web answers this computer."
    assert "allow access" in checks["network"].remedy
    assert checks["Wikipedia"].state == "down"


def test_a_dead_proxy_is_no_answer_of_the_web(tools: Calls) -> None:
    """Each web service then has the state `fail`, and none of them answered."""
    closed = ServiceFailedError("x", not_done="x.", next_step="x.", code=TIMEOUT)
    tools.sites.ends = {site.name: closed for site in SITES}
    dead = NetworkBlockedError(
        "x.", not_done="x.", next_step="start the proxy.", code="dead_proxy"
    )
    for route in [*tools.web.routes, DATA]:
        tools.web.routes[route] = [dead]

    checks = by_name(doctor.run_checks())

    assert checks["Wikipedia"].state == "fail"
    assert checks["Wikipedia"].remedy == "Start the proxy."
    assert checks["network"].state == "fail"


def test_the_plain_text_aligns_each_state(tools: Calls) -> None:
    """The remedy of a service that refuses is on the next line."""
    tools.sites.ends["YouTube"] = (1, "", SIGN_IN)

    lines = CliRunner().invoke(main, ["doctor"]).stdout.splitlines()

    assert "ok      uv: uv 0.14.1 (x86_64-unknown-linux-gnu)" in lines
    [place] = [n for n, line in enumerate(lines) if line.startswith("refused YouTube:")]
    assert lines[place + 1].startswith("        remedy: YouTube probably")


def test_the_checks_of_the_services_run_at_the_same_time(
    tools: Calls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each site waits until all sites have their process.

    One after the other, the first site waits for ever, and the barrier breaks.
    """
    together = threading.Barrier(len(SITES), timeout=10)
    run = tools.sites.run

    def wait(
        args: Sequence[str], *, timeout: float, allow: Collection[int] = ()
    ) -> process.Completed:
        together.wait()
        return run(args, timeout=timeout, allow=allow)

    monkeypatch.setattr(tools.sites, "run", wait)

    result = CliRunner().invoke(main, ["doctor"])

    assert result.exit_code == 0, result.output


def test_the_set_up_ends_before_the_checks_of_the_services(
    tools: Calls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first run of yt-dlp gets it from PyPI, which can take a minute."""
    ready: list[int] = []
    run = tools.sites.run

    def count(
        args: Sequence[str], *, timeout: float, allow: Collection[int] = ()
    ) -> process.Completed:
        ready.append(len(tools.calls))
        return run(args, timeout=timeout, allow=allow)

    monkeypatch.setattr(tools.sites, "run", count)

    CliRunner().invoke(main, ["doctor"])

    assert set(ready) == {len(ANSWERS)}
