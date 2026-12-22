"""The `harness next-python` command."""

from pathlib import Path

import click
import pytest
from click.testing import CliRunner, Result

from harness.commands.cli import main

RELEASED = '[{"version": "3.21.4"}, {"version": "3.20.9"}]'
PACKAGE = """[project]
name = "kit"
requires-python = ">=3.20,<3.21"
dependencies = ["new-package>=1.0,<2"]

[project.optional-dependencies]
extra = ["{extra}>=2.0"]
"""


@pytest.fixture
def uv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put a fake `uv` first on PATH, and give the folder that records its calls.

    It releases Python 3.21, and `old-package` has no build for it.
    `lost-package` stands for a service that does not answer.
    """
    folder = tmp_path / "bin"
    folder.mkdir()
    (folder / "releases.json").write_text(RELEASED, encoding="utf-8")
    program = folder / "uv"
    program.write_text(
        f"""#!/bin/sh
if [ "$1" = python ]; then cat "{folder}/releases.json"; exit; fi
cat pyproject.toml >> "{folder}/trials"
if grep -q old-package pyproject.toml; then echo "no wheels" >&2; exit 1; fi
if grep -q lost-package pyproject.toml; then echo "no network" >&2; exit 2; fi
printf '[[package]]\\nname = "trial"\\nversion = "0"\\n' > uv.lock
""",
        encoding="utf-8",
    )
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(folder), prepend=":")
    return folder


def write_repo(folder: Path, extra: str) -> list[Path]:
    """Write a package with one extra, and files that name its Python version."""
    package = folder / "pyproject.toml"
    package.write_text(PACKAGE.replace("{extra}", extra), encoding="utf-8")
    pin = folder / ".python-version"
    pin.write_text("3.20\n", encoding="utf-8")
    skill = folder / "SKILL.md"
    skill.write_text(
        "Run `uvx --python 3.20 --from toolkit lmt`.\n"
        "Another tool: `uvx --python 3.2 other`.\n"
        "Version 3.20 of a book.\n",
        encoding="utf-8",
    )
    return [package, pin, skill]


def next_python(files: list[Path]) -> Result:
    """Run the command for the package in the first file."""
    return CliRunner().invoke(main, ["next-python", *map(str, [files[0], *files])])


def test_a_package_with_no_build_is_named_and_nothing_changes(
    uv: Path, tmp_path: Path
) -> None:
    """The exit code is 0, so the other steps of the upgrade continue."""
    files = write_repo(tmp_path, "old-package")
    before = [path.read_text(encoding="utf-8") for path in files]

    result = next_python(files)

    assert result.exit_code == 0
    assert result.stdout == (
        "uv finds no build of old-package for Python 3.21, or of a package that it "
        "needs.\nThe version stays 3.20.\n"
    )
    assert [path.read_text(encoding="utf-8") for path in files] == before
    assert "new-package" in (uv / "trials").read_text(encoding="utf-8")


@pytest.mark.usefixtures("uv")
def test_when_each_package_has_a_build_each_place_gets_the_new_version(
    tmp_path: Path,
) -> None:
    """The places are the project file, the pin and the start command."""
    files = write_repo(tmp_path, "good-package")
    other = tmp_path / "notes.md"
    other.write_text("No version here.\n", encoding="utf-8")

    result = next_python([*files, other])

    assert result.exit_code == 0
    assert result.stdout == "".join(f"{path}: Python 3.21\n" for path in files)
    package, pin, skill = (path.read_text(encoding="utf-8") for path in files)
    assert 'requires-python = ">=3.21,<3.22"' in package
    assert pin == "3.21\n"
    assert skill == (
        "Run `uvx --python 3.21 --from toolkit lmt`.\n"
        "Another tool: `uvx --python 3.2 other`.\n"
        "Version 3.20 of a book.\n"
    )


def test_each_trial_asks_for_a_build_on_each_platform_of_a_user(
    uv: Path, tmp_path: Path
) -> None:
    """A trial takes no source package, because a user may have no compiler.

    It has no upper limit, because only a newer version may have the build.
    """
    next_python(write_repo(tmp_path, "good-package"))

    trials = (uv / "trials").read_text(encoding="utf-8")
    assert trials.count("no-build = true") == len(["new-package", "good-package"])
    assert 'requires-python = ">=3.21,<3.22"' in trials
    assert '"new-package>=1.0"' in trials
    for platform in ("linux", "darwin", "win32"):
        assert f"sys_platform == '{platform}'" in trials


def test_a_python_with_only_a_test_release_changes_nothing(
    uv: Path, tmp_path: Path
) -> None:
    """The packages can have builds for a Python that is not released yet."""
    (uv / "releases.json").write_text('[{"version": "3.21.0rc2"}]', encoding="utf-8")
    files = write_repo(tmp_path, "good-package")

    result = next_python(files)

    assert result.exit_code == 0
    assert result.stdout == (
        "Python 3.21 has no stable release.\nThe version stays 3.20.\n"
    )
    assert files[1].read_text(encoding="utf-8") == "3.20\n"
    assert not (uv / "trials").exists()


@pytest.mark.usefixtures("uv")
def test_a_file_that_is_not_text_stops_the_step_before_each_change(
    tmp_path: Path,
) -> None:
    """The step reads each file first, so it changes all of the places or none."""
    files = write_repo(tmp_path, "good-package")
    binary = tmp_path / "picture.md"
    binary.write_bytes(b"\xff\xfe")

    result = next_python([*files, binary])

    assert result.exit_code == 1
    assert files[1].read_text(encoding="utf-8") == "3.20\n"


@pytest.mark.usefixtures("uv")
def test_a_failure_of_uv_is_not_a_package_with_no_build(tmp_path: Path) -> None:
    """With no network, the step fails and changes nothing."""
    files = write_repo(tmp_path, "lost-package")

    result = next_python(files)

    assert result.exit_code == 1
    assert result.stdout == ""
    assert files[1].read_text(encoding="utf-8") == "3.20\n"


@pytest.mark.usefixtures("uv")
def test_a_package_with_another_form_of_the_version_is_a_usage_error(
    tmp_path: Path,
) -> None:
    """The step raises only a range of one minor version."""
    files = write_repo(tmp_path, "good-package")
    text = files[0].read_text(encoding="utf-8").replace(",<3.21", "")
    files[0].write_text(text, encoding="utf-8")

    result = next_python(files)

    assert result.exit_code == click.UsageError.exit_code
    assert "one minor version" in result.stderr
