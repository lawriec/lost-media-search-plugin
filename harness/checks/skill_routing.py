"""The routing table rule of a skill: the table names each reference file one time.

The routing table is each table line of the routing section of SKILL.md.
Another table can name a reference file, but it is not the routing table.
"""

from collections import Counter
lazy from collections.abc import Collection
lazy from pathlib import Path

from harness.checks.skill_markdown import (
    REFERENCE_FOLDERS,
    REFERENCE_PATH,
    code_spans,
    markdown_files,
)
from harness.models.finding import Finding

ROUTING_HEADING = "## Where to read"


def routing_section(text: str) -> list[str] | None:
    """Return the lines from the routing heading to the next level 2 heading."""
    lines = text.splitlines()
    starts = [
        number for number, line in enumerate(lines) if line.rstrip() == ROUTING_HEADING
    ]
    if not starts:
        return None
    section: list[str] = []
    for line in lines[starts[0] + 1 :]:
        if line.startswith("## "):
            break
        section.append(line)
    return section


def routing_rows(section: list[str]) -> Counter[str]:
    """Return the number of rows of the routing table that name each reference path."""
    rows: Counter[str] = Counter()
    for line in section:
        if line.startswith("|"):
            rows.update(
                {span for span in code_spans(line) if REFERENCE_PATH.fullmatch(span)}
            )
    return rows


def check_routing(skill: Path, not_written: Collection[str]) -> list[Finding]:
    """Return a finding for each problem of the routing table of `skill`.

    `not_written` holds the reference files that are not written yet.
    """
    skill_md = skill / "SKILL.md"
    section = routing_section(skill_md.read_text(encoding="utf-8"))
    if section is None:
        return [Finding(str(skill_md), f"SKILL.md has no section '{ROUTING_HEADING}'")]
    rows = routing_rows(section)
    findings = [
        Finding(str(skill / path), f"named in {count} rows of the routing table")
        for path, count in sorted(rows.items())
        if count > 1
    ]
    findings.extend(
        Finding(str(skill / path), "in the routing table, but the file does not exist")
        for path in sorted(rows)
        if path not in not_written and not (skill / path).exists()
    )
    findings.extend(
        Finding(
            str(skill / path),
            "exists, so remove it from the list of files that are not written yet",
        )
        for path in sorted(not_written)
        if (skill / path).exists()
    )
    findings.extend(
        Finding(
            str(skill / path),
            "in the list of files that are not written yet, "
            "but not in the routing table",
        )
        for path in sorted(not_written)
        if path not in rows
    )
    references = sorted(
        path for folder in REFERENCE_FOLDERS for path in markdown_files(skill / folder)
    )
    for path in references:
        relative = path.relative_to(skill).as_posix()
        if not REFERENCE_PATH.fullmatch(relative):
            findings.append(
                Finding(
                    str(path),
                    "a reference file must be directly in its reference folder",
                )
            )
        elif relative not in rows:
            findings.append(
                Finding(
                    str(path), "a reference file that the routing table does not name"
                )
            )
    return findings
