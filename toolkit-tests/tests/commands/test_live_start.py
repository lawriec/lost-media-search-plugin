"""The start command of the toolkit, as an agent runs it outside the repo."""

import json
import os
import shutil
import stat
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest
from lost_media_toolkit.models.errors import SetupMissingError

from tests.commands.test_cli import COMMANDS, listed_commands
from tests.commands.test_investigation import SECTIONS

TOOLKIT = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search/toolkit"
)

pytestmark = pytest.mark.live


def start(
    toolkit: Path, *args: str, cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Run `lmt` with the start command that the skill gives to the agent."""
    return subprocess.run(
        ["uvx", "--python", "3.13", "--from", str(toolkit), "lmt", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=600,
    )


def files_in(folder: Path) -> set[Path]:
    """Give each path under a folder."""
    return set(folder.rglob("*"))


@pytest.fixture
def read_only(tmp_path: Path) -> Iterator[Path]:
    """Give a folder that the user cannot write to, and make it writable after."""
    folder = tmp_path / "read-only"
    folder.mkdir()
    folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
    yield folder
    folder.chmod(stat.S_IRWXU)


def test_help_names_each_command_from_a_folder_outside_the_repo(
    tmp_path: Path,
) -> None:
    """The start command works from a folder of the user."""
    result = start(TOOLKIT, "--help", cwd=tmp_path)

    assert result.returncode == 0, result.stderr
    assert listed_commands(result.stdout) == set(COMMANDS)


def test_the_start_command_works_from_a_folder_that_is_read_only(
    read_only: Path,
) -> None:
    """The start command writes nothing in the current folder."""
    result = start(TOOLKIT, "--help", cwd=read_only)

    assert result.returncode == 0, result.stderr
    assert files_in(read_only) == set()


@pytest.fixture
def read_only_toolkit(tmp_path: Path) -> Iterator[Path]:
    """Give a read-only copy of the toolkit, and make it writable after."""
    copy = tmp_path / "toolkit"
    shutil.copytree(TOOLKIT, copy)
    paths = [copy, *files_in(copy)]
    for path in paths:
        path.chmod(path.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    yield copy
    for path in paths:
        path.chmod(path.stat().st_mode | stat.S_IWUSR)


def test_the_start_command_writes_nothing_in_a_skill_folder_that_is_read_only(
    read_only_toolkit: Path, tmp_path: Path
) -> None:
    """A plugin cache can be read-only, so the build writes nothing in the toolkit."""
    before = files_in(read_only_toolkit)

    result = start(read_only_toolkit, "--help", cwd=tmp_path)

    assert result.returncode == 0, result.stderr
    assert files_in(read_only_toolkit) == before


def without_keys(state: Path) -> dict[str, str]:
    """Give the environment with no key and with a new state folder."""
    env = {
        name: value
        for name, value in os.environ.items()
        if name not in {"GEMINI_API_KEY", "GOOGLE_API_KEY"}
        and not name.startswith("LMT_")
    }
    env["LMT_HOME"] = str(state)
    return env


def test_init_and_doctor_write_nothing_in_the_plugin_folder(tmp_path: Path) -> None:
    """Lmt init makes the folder, and lmt doctor with no key gives exit code 3."""
    plugin = TOOLKIT.parents[2]
    before = files_in(plugin)
    env = without_keys(tmp_path / "state")

    made = start(TOOLKIT, "init", "test-case", cwd=tmp_path, env=env)
    doctor = start(TOOLKIT, "doctor", "--json", cwd=tmp_path, env=env)
    stopped = start(TOOLKIT, "search", "--stop", cwd=tmp_path, env=env)

    assert made.returncode == 0, made.stderr
    entry = (tmp_path / "test-case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    assert [line for line in entry.splitlines() if line.startswith("##")] == SECTIONS
    envelope = json.loads(doctor.stdout)
    assert doctor.returncode == envelope["error"]["exit"] == SetupMissingError.exit_code
    checks = {check["name"]: check for check in envelope["result"]["checks"]}
    assert checks["Gemini key"]["state"] == "fail"
    assert "https://aistudio.google.com/apikey" in checks["Gemini key"]["remedy"]
    assert checks["torrent"]["state"] == "skip"
    assert checks["SearXNG"]["state"] == "ok", checks["SearXNG"]
    assert stopped.stdout == "Stopped each SearXNG process: default.\n"
    assert files_in(plugin) == before


def test_the_base_install_has_no_libtorrent_and_says_so(tmp_path: Path) -> None:
    """With no extra, a torrent command gives exit code 3 and the start command."""
    magnet = "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10"

    result = start(TOOLKIT, "torrent", "info", magnet, "--json", cwd=tmp_path)

    envelope = json.loads(result.stdout)
    assert result.returncode == SetupMissingError.exit_code, result.stderr
    assert envelope["error"]["code"] == "extra_missing"
    assert "toolkit[torrent]" in envelope["error"]["next"]
