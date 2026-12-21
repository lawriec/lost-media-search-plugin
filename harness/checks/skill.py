"""The skill rule: one skill folder is complete and works in each harness."""

lazy from collections.abc import Collection
lazy from pathlib import Path

from harness.checks.skill_frontmatter import check_frontmatter
from harness.checks.skill_paths import check_paths
from harness.checks.skill_routing import check_routing
from harness.checks.skill_variables import check_variables
from harness.models.finding import Finding


def check_skill(skill: Path, not_written: Collection[str]) -> list[Finding]:
    """Return the findings of each rule for the skill folder `skill`.

    `not_written` holds the reference files that the routing table names,
    but that are not written yet.
    """
    if not (skill / "SKILL.md").is_file():
        return [Finding(str(skill / "SKILL.md"), "the skill has no SKILL.md")]
    return [
        *check_frontmatter(skill),
        *check_routing(skill, not_written),
        *check_paths(skill, not_written),
        *check_variables(skill),
    ]
