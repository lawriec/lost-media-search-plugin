"""The variable rule of a skill: it uses no variable that only one harness sets."""

import re
lazy from pathlib import Path

from harness.checks.skill_markdown import markdown_files
from harness.models.finding import Finding

# `!` and a backtick is the shell injection of Claude Code skills.
HARNESS_VARIABLE = re.compile(
    r"\$\{CLAUDE_\w*\}?|\$CLAUDE_\w*|\$ARGUMENTS|\$\{user_config\.[\w.-]*\}?|!`"
)


def check_variables(skill: Path) -> list[Finding]:
    """Return a finding for each variable of one harness in the Markdown of `skill`.

    The rule applies to all the text, also in a code block.
    """
    findings: list[Finding] = []
    for path in markdown_files(skill):
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), start=1):
            findings.extend(
                Finding(f"{path}:{number}", f"a variable of one harness: {match[0]}")
                for match in HARNESS_VARIABLE.finditer(line)
            )
    return findings
