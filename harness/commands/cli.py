"""The `harness` command line."""

from pathlib import Path
from typing import TextIO

import click

from harness.checks.branch_name import check_branch_name
from harness.checks.copies import check_copies
from harness.checks.design_history import check_design_history
from harness.checks.file_length import check_file_length
from harness.checks.limits import check_limits, raise_limits
from harness.checks.line_end_comments import check_line_end_comments
from harness.checks.next_python import (
    packages_with_no_build,
    python_of,
    raise_python,
    range_of,
    version_after,
)
from harness.checks.plugin_contents import check_plugin_contents
from harness.checks.pr_body import check_pr_body
from harness.checks.sentence_length import check_sentence_length
from harness.checks.skill import check_skill
from harness.checks.suppressions import check_suppressions
from harness.checks.versions import check_versions
from harness.checks.word_count import check_word_count
from harness.commands.links import links
from harness.models.finding import Finding
from harness.models.process import current_branch, python_releases


def report(findings: list[Finding]) -> None:
    """Print each finding, and stop with exit code 1 if there is one or more."""
    for finding in findings:
        click.echo(f"{finding.where}: {finding.message}")
    if findings:
        raise SystemExit(1)


@click.group()
def main() -> None:
    """Run the checks of this repo that no linter has."""


main.add_command(links)


@main.command("file-length")
@click.option(
    "--max-lines", type=int, required=True, help="The most lines that a file can have."
)
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def file_length(max_lines: int, files: tuple[Path, ...]) -> None:
    """Fail when one of FILES has more lines than the limit."""
    report(check_file_length(files, max_lines))


@main.command("word-count")
@click.option(
    "--max-words", type=int, required=True, help="The most words that a file can have."
)
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def word_count(max_words: int, files: tuple[Path, ...]) -> None:
    """Fail when one of FILES has more words than the limit."""
    report(check_word_count(files, max_words))


@main.command("sentence-length")
@click.option(
    "--max-words",
    type=int,
    required=True,
    help="The most words that a sentence can have.",
)
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def sentence_length(max_words: int, files: tuple[Path, ...]) -> None:
    """Fail when a sentence in one of the Markdown FILES has more words than the limit.

    A code span counts as one word, and so does a text in parentheses.
    The frontmatter, a code block and a heading have no sentence.
    """
    report(check_sentence_length(files, max_words))


@main.command("plugin-contents")
@click.option(
    "--allow",
    "allowed",
    multiple=True,
    help="A permitted top-level entry of the plugin.",
)
@click.argument("plugin", type=click.Path(exists=True, file_okay=False, path_type=Path))
def plugin_contents(allowed: tuple[str, ...], plugin: Path) -> None:
    """Fail when the PLUGIN folder holds something that must not ship."""
    report(check_plugin_contents(plugin, allowed))


@main.command("branch-name")
@click.argument("name", required=False)
def branch_name(name: str | None) -> None:
    """Fail when NAME is not a permitted branch name.

    With no NAME, check the current git branch.
    """
    report(check_branch_name(name or current_branch()))


@main.command("pr-body")
@click.argument("body", type=click.File(encoding="utf-8"))
def pr_body(body: TextIO) -> None:
    """Fail when a section of the pull request template in BODY has no text.

    Use - as BODY to read stdin.
    """
    report(check_pr_body(body.read()))


@main.command("copies")
@click.argument("source", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument(
    "copies",
    nargs=-1,
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def copies(source: Path, copies: tuple[Path, ...]) -> None:
    """Fail when one of COPIES is not equal to SOURCE."""
    report(check_copies(source, copies))


@main.command("versions")
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def versions(files: tuple[Path, ...]) -> None:
    """Fail when FILES do not all have the version of the first file.

    A JSON file gives its version, or the version of each entry of its plugins list.
    A TOML file gives the version of its project table.
    """
    report(check_versions(files))


@main.command("design-history")
@click.option(
    "--history",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    required=True,
    help="The folder of the design history.",
)
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def design_history(history: Path, files: tuple[Path, ...]) -> None:
    """Fail when one of FILES names the design history.

    The names come from the folders and the Markdown files of the history.
    """
    report(check_design_history(history, files))


@main.command("skill")
@click.option(
    "--not-written",
    multiple=True,
    metavar="PATH",
    help="A reference file that is not written yet, relative to the skill folder.",
)
@click.argument(
    "skill_dir", type=click.Path(exists=True, file_okay=False, path_type=Path)
)
def skill(not_written: tuple[str, ...], skill_dir: Path) -> None:
    """Fail when the skill in SKILL_DIR breaks a rule.

    The rules are for the frontmatter, the routing table, the paths in code spans
    and the variables of one harness.
    """
    report(check_skill(skill_dir, not_written))


@main.command("suppressions")
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def suppressions(files: tuple[Path, ...]) -> None:
    """Fail when one of FILES has a comment that turns off a check of a tool.

    An exception to a rule is a line in the settings of the tool, with its reason.
    """
    report(check_suppressions(files))


@main.command("line-end-comments")
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def line_end_comments(files: tuple[Path, ...]) -> None:
    """Fail when one of the Python FILES has a comment at the end of a line of code."""
    report(check_line_end_comments(files))


def one_python(package: Path) -> str:
    """Return the minor version of Python that PACKAGE requires, or stop."""
    version = python_of(package)
    if version is None:
        message = f"{package} does not require one minor version of Python."
        raise click.UsageError(message)
    return version


@main.command("limits")
@click.argument("package", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def limits(package: Path) -> None:
    """Fail when a package that the project file PACKAGE needs has no two limits.

    The rule also applies to the packages of an extra.
    """
    report(check_limits(package))


@main.command("raise-limits")
@click.argument("package", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def raise_limits_command(package: Path) -> None:
    """Raise the limits in the project file PACKAGE to the newest versions.

    The newest versions are the ones that go together and have a build.
    """
    report(check_limits(package))
    changed = raise_limits(package, range_of(one_python(package)))
    if changed is None:
        message = "uv finds no versions that go together."
        raise click.ClickException(message)
    for line in changed:
        click.echo(line)


@main.command("next-python")
@click.argument("package", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument(
    "files", nargs=-1, type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def next_python(package: Path, files: tuple[Path, ...]) -> None:
    """Raise the Python version in FILES to the next minor version.

    FILES change only when that version has a stable release and each package that
    the project file PACKAGE names, also in an extra, has a build for it.
    """
    current = one_python(package)
    following = version_after(current)
    if any(release.startswith(f"{following}.") for release in python_releases()):
        reasons = [
            f"uv finds no build of {name} for Python {following}, "
            "or of a package that it needs."
            for name in packages_with_no_build(package, following)
        ]
    else:
        reasons = [f"Python {following} has no stable release."]
    for reason in reasons:
        click.echo(reason)
    if reasons:
        click.echo(f"The version stays {current}.")
        return
    for path in raise_python(files, current):
        click.echo(f"{path}: Python {following}")
