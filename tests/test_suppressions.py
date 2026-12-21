"""The `harness suppressions` command."""

lazy from pathlib import Path

import pytest
from click.testing import CliRunner

from harness.commands.cli import main

# Coverage reads its comment anywhere in a line of this file too, so the tests build it.
PRAGMA = "pragma"

PYTHON_COMMENTS = [
    ("ruff", "import os  # noqa"),
    ("ruff", "import os  #NOQA: F401"),
    ("ruff", "import os  # text # noqa: F401"),
    ("ruff", "# ruff: noqa"),
    ("ruff", "# flake8: noqa: E501"),
    ("ruff", "import os  # ruff: ignore[F401]"),
    ("ruff", "# ruff: file-ignore[F401]"),
    ("ruff", "# ruff: disable[F401]"),
    ("ruff", "import os  # isort: skip"),
    ("ruff", "# isort: skip_file"),
    ("ruff", "# isort: off"),
    ("ruff", "# fmt: off"),
    ("ruff", "x = [1,2]  # fmt: skip"),
    ("ruff", "# yapf: disable"),
    ("ty", "x: int = ''  # ty: ignore[invalid-assignment]"),
    ("ty", "x: int = ''  # type: ignore"),
    ("ty", "x: int = ''  #type:ignore[assignment]"),
    ("coverage", f"x = 1  # {PRAGMA}: no cover"),
    ("coverage", f"if x:  # {PRAGMA}: no branch"),
    ("coverage", f"x = 1  # {PRAGMA.upper()} NO COVER"),
]

MARKDOWN_COMMENTS = [
    ("rumdl", "<!-- rumdl-disable MD013 -->"),
    ("rumdl", "Text <!-- rumdl-disable-line -->"),
    ("rumdl", "<!--rumdl-disable-next-line-->"),
    ("rumdl", "<!-- rumdl-disable-file -->"),
    ("rumdl", '<!-- rumdl-configure-file { "MD013": false } -->'),
    ("rumdl", "<!-- markdownlint-disable -->"),
    ("rumdl", "<!-- prettier-ignore -->"),
    ("ruff", "<!-- fmt: off -->"),
    ("ruff", "<!-- blacken-docs:off -->"),
]

# Gitleaks reads its comment anywhere, also in this file, so the tests build it.
GITLEAKS = "gitleaks"
GITLEAKS_ALLOW = f"{GITLEAKS}:allow"

YAML_COMMENTS = [
    ("yamllint", "# yamllint disable rule:line-length"),
    ("yamllint", "key: value  # yamllint disable-line"),
    ("yamllint", "# yamllint disable-file"),
    ("zizmor", "uses: actions/checkout@v4  # zizmor: ignore[unpinned-uses]"),
    ("shellcheck", "  # shellcheck disable=SC2086"),
    ("shellcheck", "  #shellcheck source=x.sh disable=all"),
]


def run(*files: Path) -> tuple[int, str]:
    """Run the command on `files`, and return the exit code and the output."""
    result = CliRunner().invoke(main, ["suppressions", *map(str, files)])
    return result.exit_code, result.output


def write(folder: Path, name: str, text: str) -> Path:
    """Write `text` to the file `name` in `folder`, and return its path."""
    path = folder / name
    path.write_text(text, "utf-8")
    return path


def test_code_that_only_tells_about_suppression_comments_passes(
    tmp_path: Path,
) -> None:
    """A string, a docstring or a normal comment that names a form is no suppression."""
    path = write(
        tmp_path,
        "check.py",
        '"""Find # noqa and # type: ignore in a comment."""\n'
        "\n"
        "FORMS = ['# noqa', '# ty: ignore', '# fmt: off']\n"
        "# The check fails for noqa and for fmt off.\n",
    )

    assert run(path) == (0, "")


@pytest.mark.parametrize(("tool", "line"), PYTHON_COMMENTS)
def test_a_suppression_comment_in_python_fails(
    tmp_path: Path, tool: str, line: str
) -> None:
    """Each comment that turns off a check of ruff, ty or coverage fails."""
    path = write(tmp_path, "module.py", f'"""A module."""\n\n{line}\n')

    code, output = run(path)

    assert code == 1
    assert output.startswith(f"{path}:3: a suppression comment of {tool}: ")


def test_a_python_file_that_does_not_tokenize_is_read_by_line(tmp_path: Path) -> None:
    """A file with a syntax error is still checked."""
    path = write(tmp_path, "broken.py", "x = (\ny = 1  # noqa\n")

    assert run(path) == (1, f"{path}:2: a suppression comment of ruff: # noqa\n")


@pytest.mark.parametrize(("tool", "line"), MARKDOWN_COMMENTS)
def test_a_suppression_comment_in_markdown_fails(
    tmp_path: Path, tool: str, line: str
) -> None:
    """Each HTML comment that turns off a check of rumdl or of the formatter fails."""
    path = write(tmp_path, "page.md", f"# Page\n\n{line}\n")

    code, output = run(path)

    assert code == 1
    assert output.startswith(f"{path}:3: a suppression comment of {tool}: ")


def test_markdown_that_shows_a_form_as_code_passes(tmp_path: Path) -> None:
    """A form in a code span or in a fenced code block is text, not a comment."""
    path = write(
        tmp_path,
        "page.md",
        "# Page\n"
        "\n"
        "The forms `<!-- rumdl-disable -->` and `# noqa` are not permitted.\n"
        "\n"
        "```markdown\n"
        "<!-- markdownlint-disable -->\n"
        "```\n",
    )

    assert run(path) == (0, "")


@pytest.mark.parametrize(("tool", "line"), YAML_COMMENTS)
def test_a_suppression_comment_in_yaml_fails(
    tmp_path: Path, tool: str, line: str
) -> None:
    """Each comment that turns off yamllint, zizmor or shellcheck fails."""
    path = write(tmp_path, "workflow.yml", f"name: CI\nrun: |\n{line}\n")

    code, output = run(path)

    assert code == 1
    assert output.startswith(f"{path}:3: a suppression comment of {tool}: ")


def test_the_gitleaks_comment_fails_in_any_text_file(tmp_path: Path) -> None:
    """Gitleaks reads its comment anywhere in a line, in each kind of file."""
    path = write(tmp_path, "settings.toml", f'token = "x"  # {GITLEAKS_ALLOW}\n')

    assert run(path) == (
        1,
        f"{path}:1: a suppression comment of gitleaks: {GITLEAKS_ALLOW}\n",
    )


def test_a_file_that_is_not_utf8_is_skipped(tmp_path: Path) -> None:
    """A binary file has no comments."""
    path = tmp_path / "image.py"
    path.write_bytes(b"\xff\xfe# noqa\n")

    assert run(path) == (0, "")


def test_the_findings_of_each_file_are_in_line_order(tmp_path: Path) -> None:
    """The findings of a file come in the order of its lines, file after file."""
    first = write(tmp_path, "first.py", f"x = 1  # noqa\ny = 2  # {GITLEAKS_ALLOW}\n")
    second = write(tmp_path, "second.py", "z = 3  # type: ignore\n")

    assert run(first, second) == (
        1,
        (
            f"{first}:1: a suppression comment of ruff: # noqa\n"
            f"{first}:2: a suppression comment of gitleaks: {GITLEAKS_ALLOW}\n"
            f"{second}:1: a suppression comment of ty: # type: ignore\n"
        ),
    )


def test_the_coverage_comment_fails_in_a_python_string(tmp_path: Path) -> None:
    """Coverage reads its comment anywhere in a line of Python, also in a string."""
    form = f"# {PRAGMA}: no cover"
    path = write(tmp_path, "module.py", f'if x == "{form}":\n    y = 1\n')

    assert run(path) == (1, f"{path}:1: a suppression comment of coverage: {form}\n")


def test_a_markdown_comment_on_more_than_one_line_fails(tmp_path: Path) -> None:
    """A comment that starts on one line and ends on a later line fails."""
    path = write(tmp_path, "page.md", "# Page\n\n<!--\nrumdl-disable MD013\n-->\n")

    assert run(path) == (
        1,
        f"{path}:3: a suppression comment of rumdl: <!-- rumdl-disable\n",
    )
