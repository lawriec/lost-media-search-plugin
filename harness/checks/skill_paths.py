"""The path rule of a skill: each path in a code span exists.

The Markdown link check does not see a path in a code span.
"""

lazy from collections.abc import Collection
lazy from pathlib import Path

from harness.checks.skill_markdown import (
    REFERENCE_FOLDERS,
    code_spans,
    markdown_files,
    prose_lines,
)
from harness.models.finding import Finding

PATH_FOLDERS = frozenset({*REFERENCE_FOLDERS, "toolkit"})


def is_skill_path(text: str) -> bool:
    """Return true if `text` is a path in one of the folders of the skill."""
    return (
        "/" in text
        and " " not in text
        and "<" not in text
        and text.split("/", 1)[0] in PATH_FOLDERS
    )


def path_exists(skill: Path, text: str) -> bool:
    """Return true if the path `text` exists in `skill`.

    A path that ends with `/` must be a folder.
    """
    path = skill / text
    return path.is_dir() if text.endswith("/") else path.exists()


def check_paths(skill: Path, not_written: Collection[str]) -> list[Finding]:
    """Return a finding for each path in a code span that does not exist.

    A path in `not_written` is permitted. A code block is not checked.
    """
    findings: list[Finding] = []
    for path in markdown_files(skill):
        for number, line in prose_lines(path.read_text(encoding="utf-8")):
            findings.extend(
                Finding(f"{path}:{number}", f"names `{text}`, which does not exist")
                for text in code_spans(line)
                if is_skill_path(text)
                and text not in not_written
                and not path_exists(skill, text)
            )
    return findings
