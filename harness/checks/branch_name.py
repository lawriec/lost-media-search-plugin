"""The branch name rule: `main`, or `<type>/<slug>` with a Conventional Commits type."""

import re

from harness.models.finding import Finding

COMMIT_TYPES = (
    "build",
    "chore",
    "ci",
    "docs",
    "feat",
    "fix",
    "perf",
    "refactor",
    "revert",
    "style",
    "test",
)

# Claude Code cloud sessions make names such as `claude/fix-typo-toYcW`,
# with capital letters.
PATTERN = re.compile(
    rf"main|(?:{'|'.join(COMMIT_TYPES)})/[a-z0-9]+(?:[.-][a-z0-9]+)*|claude/[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"
)

RULE = (
    "use 'main' or '<type>/<slug>'. The types are "
    f"{', '.join(sorted((*COMMIT_TYPES[:-1], 'claude')))} and {COMMIT_TYPES[-1]}. "
    "A slug has lower-case letters, digits, dots and hyphens."
)


def check_branch_name(name: str) -> list[Finding]:
    """Return a finding if branch `name` is not permitted."""
    return [] if PATTERN.fullmatch(name) else [Finding(name, RULE)]
