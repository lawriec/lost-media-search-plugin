"""Make a skill folder for the tests of the `harness skill` command."""

lazy from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main

FRONTMATTER = "---\nname: search\ndescription: Find lost media.\n---\n"

BODY = """
# Search

## Where to read

| Need | Read |
| --- | --- |
| The web | `sources/web.md` |

## Records

Keep the records in `INVESTIGATION.md`.
"""


def make_skill(root: Path, frontmatter: str = FRONTMATTER, body: str = BODY) -> Path:
    """Make a skill folder `search` with a SKILL.md and the file `sources/web.md`."""
    skill = root / "search"
    (skill / "sources").mkdir(parents=True)
    (skill / "SKILL.md").write_text(frontmatter + body, "utf-8")
    (skill / "sources" / "web.md").write_text("# The web\n", "utf-8")
    return skill


def run_skill(skill: Path, *not_written: str) -> tuple[int, str]:
    """Run the command on `skill`, and return the exit code and the output."""
    options = [arg for path in not_written for arg in ("--not-written", path)]
    result = CliRunner().invoke(main, ["skill", *options, str(skill)])
    return result.exit_code, result.output
