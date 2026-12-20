"""The file length rule: a long file must be divided."""

lazy from collections.abc import Iterable
lazy from pathlib import Path

from harness.models.finding import Finding


def check_file_length(paths: Iterable[Path], max_lines: int) -> list[Finding]:
    """Return a finding for each file that has more than `max_lines` lines."""
    findings: list[Finding] = []
    for path in paths:
        count = len(path.read_text(encoding="utf-8").splitlines())
        if count > max_lines:
            findings.append(
                Finding(str(path), f"{count} lines, the limit is {max_lines}")
            )
    return findings
