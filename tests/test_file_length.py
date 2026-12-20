"""The `harness file-length` command."""

lazy from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main


def write_lines(path: Path, count: int) -> Path:
    """Write a file that has `count` lines."""
    path.write_text("line\n" * count, encoding="utf-8")
    return path


def test_a_file_at_the_limit_passes(tmp_path: Path) -> None:
    """A file with as many lines as the limit is permitted."""
    short = write_lines(tmp_path / "short.py", 5)

    result = CliRunner().invoke(main, ["file-length", "--max-lines", "5", str(short)])

    assert result.exit_code == 0
    assert result.output == ""


def test_a_file_over_the_limit_fails_and_the_report_gives_the_count(
    tmp_path: Path,
) -> None:
    """A file with one line more than the limit stops the command."""
    long = write_lines(tmp_path / "long.py", 6)

    result = CliRunner().invoke(main, ["file-length", "--max-lines", "5", str(long)])

    assert result.exit_code == 1
    assert result.output == f"{long}: 6 lines, the limit is 5\n"
