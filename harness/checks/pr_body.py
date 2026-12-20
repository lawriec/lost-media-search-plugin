"""The pull request rule: each section of the template has text."""

import re

from harness.models.finding import Finding

SECTIONS = ("Summary", "Changes", "Testing", "Living docs", "Glossary", "Review")

HEADING = re.compile(r"^## +(.+?) *$", re.MULTILINE)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)


def check_pr_body(body: str) -> list[Finding]:
    """Return a finding for each template section that is missing or has no text."""
    parts = HEADING.split(body)
    text_by_heading = dict(zip(parts[1::2], parts[2::2], strict=True))
    return [
        Finding(section, "this section of the pull request has no text")
        for section in SECTIONS
        if not COMMENT.sub("", text_by_heading.get(section, "")).strip()
    ]
