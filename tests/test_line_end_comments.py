"""The `harness line-end-comments` command."""

lazy from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main


def run(*files: Path) -> tuple[int, str]:
    """Run the command on `files`, and return the exit code and the output."""
    result = CliRunner().invoke(main, ["line-end-comments", *map(str, files)])
    return result.exit_code, result.output


def write(folder: Path, text: str) -> Path:
    """Write `text` to a Python file in `folder`, and return its path."""
    path = folder / "module.py"
    path.write_text(text, "utf-8")
    return path


def test_comments_on_their_own_lines_pass(tmp_path: Path) -> None:
    """A block comment, a docstring and a string with a hash pass."""
    path = write(
        tmp_path,
        '"""A module # with a hash."""\n'
        "\n"
        "# The reason for the next line.\n"
        "x = '# not a comment'\n"
        "if x:\n"
        "    # An indented comment.\n"
        "    y = 1\n",
    )

    assert run(path) == (0, "")


def test_a_comment_after_code_fails(tmp_path: Path) -> None:
    """A comment after code on the same line fails, with its line."""
    path = write(tmp_path, "x = 1  # one\ny = [\n    2,  # two\n]\n")

    assert run(path) == (
        1,
        (
            f"{path}:1: a comment at the end of a line of code: # one\n"
            f"{path}:3: a comment at the end of a line of code: # two\n"
        ),
    )


def test_a_comment_after_the_end_of_a_long_string_fails(tmp_path: Path) -> None:
    """A string on several lines is code up to its last line."""
    path = write(tmp_path, 'x = """a\nb"""  # end\n')

    assert run(path) == (
        1,
        f"{path}:2: a comment at the end of a line of code: # end\n",
    )


def test_a_file_that_does_not_tokenize_is_skipped(tmp_path: Path) -> None:
    """A syntax error is the work of ruff, so this check does not report it."""
    path = write(tmp_path, "x = (\n")

    assert run(path) == (0, "")


def test_a_file_with_an_indentation_error_is_skipped(tmp_path: Path) -> None:
    """An indentation error is also the work of ruff."""
    path = write(tmp_path, "if x:\n    a = 1\n  b = 2  # c\n")

    assert run(path) == (0, "")
