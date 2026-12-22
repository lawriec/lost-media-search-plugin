"""The `harness copies` command."""

from pathlib import Path

import click
from click.testing import CliRunner

from harness.commands.cli import main


def write(path: Path, text: str) -> Path:
    """Write a text file, and give its path."""
    path.write_text(text, encoding="utf-8")
    return path


def test_equal_copies_pass(tmp_path: Path) -> None:
    """Each copy holds the same bytes as the source."""
    files = [write(tmp_path / name, "The text.\n") for name in ("source", "a", "b")]

    result = CliRunner().invoke(main, ["copies", *map(str, files)])

    assert result.exit_code == 0
    assert result.output == ""


def test_each_copy_that_is_different_fails(tmp_path: Path) -> None:
    """The report names the copy and the source."""
    source = write(tmp_path / "source", "The text.\n")
    equal = write(tmp_path / "equal", "The text.\n")
    old = write(tmp_path / "old", "The old text.\n")

    result = CliRunner().invoke(main, ["copies", str(source), str(equal), str(old)])

    assert result.exit_code == 1
    assert result.output == f"{old}: not equal to {source}\n"


def test_a_copy_that_does_not_exist_fails(tmp_path: Path) -> None:
    """A copy that somebody deleted is not a copy that is equal."""
    source = write(tmp_path / "source", "The text.\n")

    result = CliRunner().invoke(main, ["copies", str(source), str(tmp_path / "gone")])

    assert result.exit_code == click.UsageError.exit_code
    assert "does not exist" in result.stderr
