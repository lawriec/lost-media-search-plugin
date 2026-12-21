"""The start command of the toolkit, as an agent runs it outside the repo."""

import shutil
import stat
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.test_cli import COMMANDS, listed_commands

TOOLKIT = Path(__file__).parents[2] / (
    "plugins/lost-media-toolkit/skills/lost-media-search/toolkit"
)

pytestmark = pytest.mark.live


def start(toolkit: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run `lmt` with the start command that the skill gives to the agent."""
    return subprocess.run(
        ["uvx", "--python", "3.13", "--from", str(toolkit), "lmt", *args],
        cwd=cwd,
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
