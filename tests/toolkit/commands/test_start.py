"""The start command of the toolkit, as an agent runs it outside the repo.

These tests build the package with uvx, so they need pypi.org. CI runs them, so they
send no request to another service.
"""

import json
import os
import re
import shlex
import shutil
import stat
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import SetupMissingError
from lost_media_toolkit.services import web_page

from tests.toolkit.commands.test_cli import COMMANDS, listed_commands
from tests.toolkit.commands.test_doctor import LOCAL_CHECKS
from tests.toolkit.commands.test_investigation import SECTIONS, headings

SKILL = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search"
)
START = re.compile(r"^uvx .*lmt(?= )", re.MULTILINE)

pytestmark = pytest.mark.start


def start(
    skill: Path,
    *args: str,
    cwd: Path,
    env: dict[str, str] | None = None,
    torrent: bool = False,
    browser: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Run `lmt` with the start command that the text of the skill gives.

    The text gives one command for the base install and one with the torrent extra.
    The error of `lmt browser` gives the one with the browser extra.
    """
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    [command] = [
        line.replace("<skill folder>", str(skill))
        for line in START.findall(text)
        if ("[torrent]" in line) == torrent
    ]
    if browser:
        line = web_page.START_LINE.removesuffix(" browser <URL>")
        command = line.replace("<skill folder>", str(skill))
    return subprocess.run(
        [*shlex.split(command), *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        encoding="utf-8",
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


@pytest.fixture
def skill(tmp_path: Path) -> Iterator[Path]:
    """Give a read-only copy of the skill folder, and make it writable after.

    The copy is outside the repo, so it has no workspace and no lock file near it.
    """
    copy = tmp_path / "plugin-cache" / SKILL.name
    shutil.copytree(SKILL, copy)
    paths = [copy, *files_in(copy)]
    for path in paths:
        path.chmod(path.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    yield copy
    for path in paths:
        path.chmod(path.stat().st_mode | stat.S_IWUSR)


def test_help_names_each_command(skill: Path, tmp_path: Path) -> None:
    """A plugin cache can be read-only, so the build writes nothing in the skill."""
    before = files_in(skill)

    result = start(skill, "--help", cwd=tmp_path)

    assert result.returncode == 0, result.stderr
    assert listed_commands(result.stdout) == list(COMMANDS)
    assert files_in(skill) == before


def test_the_start_command_works_from_a_folder_that_is_read_only(
    skill: Path, read_only: Path
) -> None:
    """The start command writes nothing in the current folder."""
    result = start(skill, "--help", cwd=read_only)

    assert result.returncode == 0, result.stderr
    assert files_in(read_only) == set()


def without_keys(state: Path) -> dict[str, str]:
    """Give the environment with no key and with a new state folder."""
    env = {
        name: value
        for name, value in os.environ.items()
        if name not in config.KEY_VARIABLES and not name.startswith("LMT_")
    }
    env["LMT_HOME"] = str(state)
    return env


def test_init_and_doctor_write_nothing_in_the_skill_folder(
    skill: Path, tmp_path: Path
) -> None:
    """Lmt init makes the folder, and lmt doctor passes with no key.

    The programs of the toolkit run on each system.
    """
    before = files_in(skill)
    env = without_keys(tmp_path / "state")

    made = start(skill, "init", "test-case", cwd=tmp_path, env=env)
    doctor = start(skill, "doctor", "--local", "--json", cwd=tmp_path, env=env)

    assert made.returncode == 0, made.stderr
    entry = (tmp_path / "test-case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    assert headings(entry) == SECTIONS
    envelope = json.loads(doctor.stdout)
    assert doctor.returncode == 0, doctor.stderr
    checks = {check["name"]: check for check in envelope["result"]["checks"]}
    assert list(checks) == LOCAL_CHECKS
    assert checks["Gemini key"]["state"] == "skip"
    assert "https://aistudio.google.com/apikey" in checks["Gemini key"]["remedy"]
    assert checks["Kagi key"]["state"] == "skip"
    assert "https://kagi.com/api/keys" in checks["Kagi key"]["remedy"]
    assert checks["torrent"]["state"] == "skip"
    assert checks["browser"]["state"] == "skip"
    programs = [
        checks[name] for name in ("state folder", "uv", "ffmpeg", "yt-dlp", "ia")
    ]
    assert [check["state"] for check in programs] == ["ok"] * len(programs), programs
    assert files_in(skill) == before


def test_the_torrent_extra_installs_and_loads(skill: Path, tmp_path: Path) -> None:
    """With the extra, a torrent command gets past the check of libtorrent."""
    not_a_torrent = tmp_path / "notes.torrent"
    not_a_torrent.write_text("notes", encoding="utf-8")

    result = start(
        skill,
        "torrent",
        "info",
        str(not_a_torrent),
        "--json",
        cwd=tmp_path,
        torrent=True,
    )

    error = json.loads(result.stdout)["error"]
    assert (error["code"], result.returncode) == ("invalid_source", 2), result.stderr


def test_the_base_install_has_no_libtorrent_and_says_so(
    skill: Path, tmp_path: Path
) -> None:
    """With no extra, a torrent command gives exit code 3 and the start command."""
    magnet = "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10"

    result = start(skill, "torrent", "info", magnet, "--json", cwd=tmp_path)

    envelope = json.loads(result.stdout)
    assert result.returncode == SetupMissingError.exit_code, result.stderr
    assert envelope["error"]["code"] == "extra_missing"
    assert "toolkit[torrent]" in envelope["error"]["next"]


def test_the_base_install_has_no_playwright_and_says_so(
    skill: Path, tmp_path: Path
) -> None:
    """With no extra, `lmt browser` gives exit code 3 and the start command."""
    result = start(skill, "browser", "http://127.0.0.1:9/", "--json", cwd=tmp_path)

    envelope = json.loads(result.stdout)
    assert result.returncode == SetupMissingError.exit_code, result.stderr
    assert envelope["error"]["code"] == "extra_missing"
    assert "toolkit[browser]" in envelope["error"]["next"]


def test_the_search_of_the_indexes_starts_in_the_base_install(
    skill: Path, tmp_path: Path
) -> None:
    """It needs no libtorrent. A wrong name stops it before the first request."""
    args = ("torrent", "search", "x", "--index", "no-index", "--json")

    result = start(skill, *args, cwd=tmp_path)

    envelope = json.loads(result.stdout)
    assert envelope["error"]["code"] == "unknown_index", result.stderr
