"""The design history rule: a live file tells what the system is now.

So a live file names no design.
"""

import re
lazy from collections.abc import Iterable
lazy from pathlib import Path

from harness.models.finding import Finding

FIXED_NAMES = (r"\bPRD\b", r"(?i:\bpackage \d+\b)")


def history_names(history: Path) -> list[str]:
    """Return the names of the designs and of their files, read from `history`.

    The names are the top-level folders, and each Markdown file except a README.
    A file name with a hyphen in its stem also gives the stem.
    """
    names = {path.name for path in history.iterdir() if path.is_dir()}
    for path in history.rglob("*.md"):
        if path.name != "README.md":
            names.add(path.name)
            if "-" in path.stem:
                names.add(path.stem)
    return sorted(names, key=len, reverse=True)


def history_pattern(history: Path) -> re.Pattern[str]:
    """Return one pattern that finds each name of the design history.

    The path of the history, as the command gets it, is one of the names.
    """
    # A name is no match inside a longer name, for example `notes.md` in `mynotes.md`.
    names = [
        rf"(?<![\w-]){re.escape(name)}(?![\w-])" for name in history_names(history)
    ]
    return re.compile("|".join((re.escape(history.as_posix()), *FIXED_NAMES, *names)))


def check_design_history(history: Path, paths: Iterable[Path]) -> list[Finding]:
    """Return a finding for each name of the design history in the files `paths`.

    A file that is not UTF-8 text is skipped.
    """
    pattern = history_pattern(history)
    findings: list[Finding] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            findings.extend(
                Finding(f"{path}:{number}", f"names the design history: {match[0]}")
                for match in pattern.finditer(line)
            )
    return findings
