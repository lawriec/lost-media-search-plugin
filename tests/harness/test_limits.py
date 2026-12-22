"""The `harness limits` and the `harness raise-limits` commands."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from harness.commands.cli import main

PACKAGE = """[project]
name = "kit"
requires-python = ">=3.20,<3.21"
dependencies = [
  "whole>=4.7.0,<5",
  "early[more]>=0.29.0,<0.30",
  "Year_ly>=2026.11.20,<2028",
]

[project.optional-dependencies]
extra = ["marked>=2.1.3,<2.2 ; sys_platform != 'win32'"]
"""
LOCK = """version = 1
[[package]]
name = "whole"
version = "5.1.0"
[[package]]
name = "early"
version = "0.31.2"
[[package]]
name = "year-ly"
version = "2027.1.4"
[[package]]
name = "marked"
version = "2.1.3"
[[package]]
name = "trial"
version = "0"
"""


@pytest.fixture
def package(tmp_path: Path) -> Path:
    """Write a project file where each package has its two limits."""
    path = tmp_path / "pyproject.toml"
    path.write_text(PACKAGE, encoding="utf-8")
    return path


@pytest.fixture
def uv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put a fake `uv` first on PATH, which locks each project to `LOCK`."""
    folder = tmp_path / "bin"
    folder.mkdir()
    (folder / "lock").write_text(LOCK, encoding="utf-8")
    program = folder / "uv"
    program.write_text(
        f'#!/bin/sh\ncp pyproject.toml "{folder}/trial"\ncp "{folder}/lock" uv.lock\n',
        encoding="utf-8",
    )
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(folder), prepend=":")
    return folder


def test_a_package_with_two_limits_for_each_dependency_passes(package: Path) -> None:
    """An extra, a marker and each form of a version are permitted."""
    result = CliRunner().invoke(main, ["limits", str(package)])

    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.parametrize("line", ["whole>=4.7.0", "whole<5", "whole"])
def test_a_dependency_with_a_missing_limit_fails(package: Path, line: str) -> None:
    """The report names the dependency as the file gives it."""
    text = package.read_text(encoding="utf-8").replace("whole>=4.7.0,<5", line)
    package.write_text(text, encoding="utf-8")

    result = CliRunner().invoke(main, ["limits", str(package)])

    assert result.exit_code == 1
    assert result.output == (
        f"{package}: '{line}' needs a lower and an upper limit, "
        "for example 'name>=1.2.0,<2'\n"
    )


def test_a_dependency_of_an_extra_with_no_upper_limit_fails(package: Path) -> None:
    """A user gets the extra with the same start command."""
    text = package.read_text(encoding="utf-8").replace("2.1.3,<2.2", "2.1.3")
    package.write_text(text, encoding="utf-8")

    result = CliRunner().invoke(main, ["limits", str(package)])

    assert result.exit_code == 1
    assert "marked>=2.1.3 ;" in result.output


@pytest.mark.usefixtures("uv")
def test_the_limits_follow_the_newest_version(package: Path) -> None:
    """The upper limit keeps its number of parts and its distance.

    The parts show which number of the version changes when a package breaks.
    """
    result = CliRunner().invoke(main, ["raise-limits", str(package)])

    assert result.exit_code == 0
    assert result.output == (
        "whole: >=5.1.0,<6\nearly: >=0.31.2,<0.32\nYear_ly: >=2027.1.4,<2029\n"
    )
    assert package.read_text(encoding="utf-8") == (
        PACKAGE.replace(">=4.7.0,<5", ">=5.1.0,<6")
        .replace(">=0.29.0,<0.30", ">=0.31.2,<0.32")
        .replace(">=2026.11.20,<2028", ">=2027.1.4,<2029")
    )


def test_the_trial_has_no_upper_limit(uv: Path, package: Path) -> None:
    """With the old limit, uv does not see the version after it."""
    CliRunner().invoke(main, ["raise-limits", str(package)])

    trial = (uv / "trial").read_text(encoding="utf-8")
    assert '"whole>=4.7.0"' in trial
    assert '"early[more]>=0.29.0"' in trial
    assert "marked>=2.1.3 ; sys_platform != 'win32'" in trial
    assert 'requires-python = ">=3.20,<3.21"' in trial


def test_packages_that_do_not_go_together_stop_the_step(
    uv: Path, package: Path
) -> None:
    """Uv gives the reason on stderr, and the file does not change."""
    (uv / "uv").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["raise-limits", str(package)])

    assert result.exit_code == 1
    assert "uv finds no set of packages" in result.output
    assert package.read_text(encoding="utf-8") == PACKAGE
