"""The `harness branch-name` command."""

import os
import subprocess
lazy from pathlib import Path

import pytest
from click.testing import CliRunner

from harness.commands.cli import main


@pytest.mark.parametrize(
    "name",
    ["main", "feat/add-wayback-script", "chore/release-2.0.0", "claude/fix-typo-toYcW"],
)
def test_a_permitted_branch_name_passes(name: str) -> None:
    """The trunk, a typed name and a Claude cloud session name are permitted."""
    result = CliRunner().invoke(main, ["branch-name", name])

    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.parametrize(
    "name",
    [
        "develop",
        "feature/search",
        "feat/Add_Script",
        "feat/",
        "fix/a/b",
        "random/topic",
    ],
)
def test_a_name_with_no_permitted_type_or_slug_fails(name: str) -> None:
    """A name must be `main` or `<type>/<slug>`, with a lower-case slug."""
    result = CliRunner().invoke(main, ["branch-name", name])

    assert result.exit_code == 1
    assert result.output == (
        f"{name}: use 'main' or '<type>/<slug>'. The types are build, chore, ci, "
        "claude, docs, feat, fix, perf, refactor, revert, style and test. "
        "A slug has lower-case letters, digits, dots and hyphens.\n"
    )


def test_with_no_name_the_command_checks_the_current_git_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pre-push hook gives no name, so the command reads the branch from git."""
    # A git hook sets GIT_DIR and other variables, which would point git at this repo.
    for variable in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(variable)
    subprocess.run(
        ["git", "init", "--quiet", "--initial-branch", "develop", str(tmp_path)],
        check=True,
    )
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(main, ["branch-name"])

    assert result.exit_code == 1
    assert result.output.startswith("develop: use 'main'")
