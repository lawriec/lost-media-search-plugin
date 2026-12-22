"""The `harness word-count` command."""

from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main


def write_words(path: Path, count: int) -> Path:
    """Write a file that has `count` words, on lines of 10 words or less."""
    words = ["word"] * count
    lines = [" ".join(words[start : start + 10]) for start in range(0, count, 10)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_a_file_over_the_limit_fails_and_the_report_gives_the_count(
    tmp_path: Path,
) -> None:
    """A file with one word more than the limit stops the command."""
    long = write_words(tmp_path / "SKILL.md", 3501)

    result = CliRunner().invoke(main, ["word-count", "--max-words", "3500", str(long)])

    assert result.output == f"{long}: 3501 words, the limit is 3500\n"
    assert result.exit_code == 1


def test_a_file_at_the_limit_passes(tmp_path: Path) -> None:
    """A file with as many words as the limit is permitted."""
    short = write_words(tmp_path / "SKILL.md", 3500)

    result = CliRunner().invoke(main, ["word-count", "--max-words", "3500", str(short)])

    assert result.exit_code == 0
    assert result.output == ""
