"""The command `lmt doctor`: one real call for each tool, with each remedy."""

import json
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit import doctor, torrent
from lost_media_toolkit.cli import main
from lost_media_toolkit.errors import ServiceFailedError, SetupMissingError
from lost_media_toolkit.output import Check

CHECKS = ["state folder", "uv", "ffmpeg", "Gemini key", "torrent"]


@pytest.fixture(autouse=True)
def tools(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Give each tool and the key, with no real call."""
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "state"))
    monkeypatch.setattr(doctor.shutil, "which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(doctor.imageio_ffmpeg, "get_ffmpeg_version", lambda: "9.0")
    monkeypatch.setattr(doctor.archives, "doctor_checks", list)
    monkeypatch.setenv("GEMINI_API_KEY", "k-1")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)


def by_name(checks: list[Check]) -> dict[str, Check]:
    """Give the checks by their names."""
    return {check.name: check for check in checks}


def test_each_check_passes_when_each_tool_answers() -> None:
    """With each tool and the key, the doctor exits with 0."""
    result = CliRunner().invoke(main, ["doctor", "--json"])

    assert result.exit_code == 0, result.output
    checks = json.loads(result.stdout)["result"]["checks"]
    assert [check["name"] for check in checks] == CHECKS
    assert by_name([Check(**check) for check in checks])["ffmpeg"].detail == (
        "ffmpeg 9.0"
    )


def test_the_plain_text_gives_one_line_for_each_check() -> None:
    """A person sees the state, the name and the detail of each check."""
    result = CliRunner().invoke(main, ["doctor"])

    lines = result.stdout.splitlines()
    assert lines[0].startswith("ok    state folder: ")
    assert lines[1] == "ok    uv: /bin/uv. The check does not run uv."


def test_the_order_of_the_checks_includes_the_hook_of_each_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A command module adds its checks through its function doctor_checks."""
    extra = Check("SearXNG", "ok", "answers")
    monkeypatch.setattr(doctor.searxng, "doctor_checks", lambda: [lambda: extra])

    names = [check.name for check in doctor.run_checks()]

    assert names == ["state folder", "uv", "ffmpeg", "SearXNG", *CHECKS[3:]]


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
    assert result.stderr.startswith("error: 1 of 5 checks failed: Gemini key.")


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

    check = doctor.check_state_folder()

    assert check.state == "fail"
    assert check.remedy.startswith("Set LMT_HOME to a folder that you can write")


def test_uv_that_is_not_on_path_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """With no uv, the check gives the install remedy."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    check = doctor.check_uv()

    assert check.state == "fail"
    assert "https://docs.astral.sh/uv/" in check.remedy


@pytest.mark.parametrize(
    "error",
    [
        RuntimeError("No ffmpeg exe could be found."),
        OSError("exec format error"),
        subprocess.CalledProcessError(1, "ffmpeg"),
    ],
)
def test_an_ffmpeg_that_does_not_run_fails(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    """imageio-ffmpeg has no binary for some platforms."""

    def broken() -> str:
        raise error

    monkeypatch.setattr(doctor.imageio_ffmpeg, "get_ffmpeg_version", broken)

    check = doctor.check_ffmpeg()

    assert check.state == "fail"
    assert "tell the maintainer the platform" in check.remedy


def test_the_torrent_check_skips_with_no_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    """The base install has no torrent packages, and that is not a failure."""

    def missing(name: str) -> object:
        raise ModuleNotFoundError(name=name)

    monkeypatch.setattr(torrent.importlib, "import_module", missing)

    check = torrent.check_torrent()

    assert (check.state, check.remedy) == (
        "skip",
        "Start the torrent commands with toolkit[torrent].",
    )


def test_the_torrent_check_gives_the_libtorrent_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With the extra, the check names the version of libtorrent."""

    class Module:
        __version__ = "2.1.3.0"

    monkeypatch.setattr(torrent.importlib, "import_module", lambda _: Module)

    assert torrent.check_torrent() == Check("torrent", "ok", "libtorrent 2.1.3.0")


def test_a_libtorrent_that_does_not_load_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """On Windows, libtorrent can need a library that is missing."""

    def broken(_: str) -> object:
        message = "DLL load failed: MSVCP140.dll"
        raise ImportError(message)

    monkeypatch.setattr(torrent.importlib, "import_module", broken)

    check = torrent.check_torrent()

    assert check.state == "fail"
    assert "MSVCP140.dll" in check.detail


def test_a_check_that_raises_a_toolkit_error_is_a_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A network check that stops after its retries does not stop the doctor."""

    def check_wayback() -> Check:
        message = "web.archive.org did not answer."
        raise ServiceFailedError(message, not_done="x.", next_step="allow access.")

    monkeypatch.setattr(doctor.archives, "doctor_checks", lambda: [check_wayback])

    checks = by_name(doctor.run_checks())

    assert checks["wayback"] == Check(
        "wayback", "fail", "web.archive.org did not answer.", "Allow access."
    )
    assert "torrent" in checks
