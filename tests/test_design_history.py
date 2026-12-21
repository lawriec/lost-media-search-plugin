"""The `harness design-history` command."""

lazy from pathlib import Path

from click.testing import CliRunner
lazy import pytest

from harness.commands.cli import main


def make_history(root: Path) -> Path:
    """Make a design history with one design, its records and a README."""
    history = root / "designs"
    records = history / "0002-toolkit" / "records"
    records.mkdir(parents=True)
    (history / "README.md").write_text("# Designs\n", "utf-8")
    for name in ("prd.md", "plan.md", "spec-skill.md"):
        (history / "0002-toolkit" / name).write_text("# Design\n", "utf-8")
    (records / "2026-12-21-research-handbook.md").write_text("# Record\n", "utf-8")
    return history


def run(history: Path, *files: Path) -> tuple[int, str]:
    """Run the command on `files`, and return the exit code and the output."""
    result = CliRunner().invoke(
        main, ["design-history", "--history", str(history), *map(str, files)]
    )
    return result.exit_code, result.output


def test_a_file_that_tells_only_the_present_passes(tmp_path: Path) -> None:
    """A skill that tells what the system is now names no design."""
    skill = tmp_path / "SKILL.md"
    skill.write_text("# Search\n\nRead the README.md file of the toolkit.\n", "utf-8")

    assert run(make_history(tmp_path), skill) == (0, "")


def test_the_fixed_names_of_the_design_history_fail(tmp_path: Path) -> None:
    """The word PRD and a package number are history."""
    skill = tmp_path / "SKILL.md"
    skill.write_text(
        "# Search\n"
        "See the design history for the reason.\n"
        "The PRD and the PRDs decide. A prd is not the word.\n"
        "Package 7 and package 12 made this, not packages 3 or package x.\n",
        "utf-8",
    )

    assert run(make_history(tmp_path), skill) == (
        1,
        (
            f"{skill}:3: names the design history: PRD\n"
            f"{skill}:4: names the design history: Package 7\n"
            f"{skill}:4: names the design history: package 12\n"
        ),
    )


def test_the_names_that_the_history_holds_fail(tmp_path: Path) -> None:
    """A design folder, a design file, a record and a hyphenated stem are history.

    A name inside a longer name and the README of the history are not.
    """
    skill = tmp_path / "SKILL.md"
    skill.write_text(
        "The design 0002-toolkit gives the reason.\n"
        "Read prd.md, plan.md and 2026-12-21-research-handbook.md.\n"
        "The spec-skill file has more, but myplan.md and spec-skills do not.\n"
        "The README.md of the history is not a design.\n",
        "utf-8",
    )

    assert run(make_history(tmp_path), skill) == (
        1,
        (
            f"{skill}:1: names the design history: 0002-toolkit\n"
            f"{skill}:2: names the design history: prd.md\n"
            f"{skill}:2: names the design history: plan.md\n"
            f"{skill}:2: names the design history: 2026-12-21-research-handbook.md\n"
            f"{skill}:3: names the design history: spec-skill\n"
        ),
    )


def test_a_file_that_is_not_utf8_text_is_skipped(tmp_path: Path) -> None:
    """A binary file of the plugin can hold any bytes."""
    image = tmp_path / "logo.png"
    image.write_bytes(b"\x89PNG\xff PRD")

    assert run(make_history(tmp_path), image) == (0, "")


def test_the_path_of_the_history_as_given_is_a_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The folder of the history, as the command gets it, is history."""
    monkeypatch.chdir(tmp_path)
    history = make_history(tmp_path / "records")
    skill = tmp_path / "SKILL.md"
    skill.write_text("See records/designs for the reason.\n", "utf-8")

    assert run(history.relative_to(tmp_path), skill) == (
        1,
        f"{skill}:1: names the design history: records/designs\n",
    )
