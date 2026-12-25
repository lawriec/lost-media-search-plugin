"""The number of the findings and of the dead ends that a report must name.

A wrong number is worse than no number, so a form that is not clear gives none.
"""

import re
from pathlib import Path

from lost_media_toolkit.services.entry_file import (
    HEADING,
    MARKS,
    NEW_ITEM,
    Section,
    numbered_lines,
    plain,
    section,
)

FINDING = re.compile(MARKS + r"(?:finding\s+)?F(\d+)\b", re.IGNORECASE)
MARK = re.compile(r"[-*+•\s]*(?:\d+[.)]\s+)?")
RULE = re.compile(r"[\s*_-]+")
TABLE_RULE = re.compile(r"\s*\|[\s|:-]*")
# A line such as "**Searches**" or "Blind spots:" is a heading with no mark of one.
TITLE = re.compile(r" {0,3}(?:(?:\*\*|__)([^*_]+)(?:\*\*|__):?|(\w[\w ]{1,40}):)\s*")
TITLE_LEVEL = 7
# With only labels below it, and one of these, a heading is one dead end.
METHOD = re.compile(r"[\W_]*(?:method|query|input|searched)\b[^\w:]*:", re.IGNORECASE)
LABEL = re.compile(r"[\W_]*\w[\w ]{0,20}[^\w:]*:")
BLIND_SPOT = "blind spot"
# "0 results. Blind spot: the scans" is a dead end that also names a blind spot.
IS_BLIND_SPOT = re.compile(
    r"(?:^|[:|(\u2013\u2014]| - |\b(?:is|was|stays)\b)\W*(?:an? |the )?blind spot",
    re.IGNORECASE,
)


def read(path: Path) -> tuple[set[int], int]:
    """Give the numbers of the findings, and the count of the dead ends."""
    lines = numbered_lines(path)
    findings, dead_ends = section(lines, "Findings"), section(lines, "Dead ends")
    rows = [] if findings is None else [text for _, text in findings.lines]
    starts = [row for row in rows if FINDING.match(row)]
    # Below a heading, a line can also name another finding.
    headings = [row for row in starts if HEADING.match(row)]
    found = map(FINDING.match, headings or starts)
    numbers = {int(start[1]) for start in found if start}
    return numbers, 0 if dead_ends is None else _count_dead_ends(dead_ends)


def _count_dead_ends(found: Section) -> int:
    """Count the dead ends below each heading, with no blind spot."""
    titles = [_title(text) for _, text in found.lines]
    starts = [index for index, title in enumerate(titles) if title is not None]
    count = 0
    above: dict[int, str] = {}
    for start, end in zip([-1, *starts], [*starts, len(titles)], strict=True):
        title = titles[start] if start >= 0 else None
        if title is not None:
            above = {level: text for level, text in above.items() if level < title[0]}
            above[title[0]] = title[1]
        if any(BLIND_SPOT in text for text in above.values()):
            continue
        items = _items(found, start + 1, end)
        has_text = any(text.strip() for _, text in found.lines[start + 1 : end])
        if title is not None and has_text and not items:
            return 0
        if title is not None and any(map(METHOD.match, items)):
            items = [" | ".join(items)] if all(map(LABEL.match, items)) else items
        count += sum(not IS_BLIND_SPOT.search(item) for item in items)
    return count


def _title(text: str) -> tuple[int, str] | None:
    """Give the level and the text of a heading, or None for another line."""
    if heading := HEADING.match(text):
        return len(heading[1]), heading[2].casefold()
    title = TITLE.fullmatch(text)
    return title and (TITLE_LEVEL, (title[1] or title[2]).casefold())


def _items(found: Section, start: int, end: int) -> list[str]:
    """Give the text of each list item and table row that is not inside another one."""
    items: list[tuple[int, str]] = []
    for index in range(start, end):
        text = found.lines[index][1]
        if TABLE_RULE.fullmatch(text):
            items = items[:-1]
        elif NEW_ITEM.match(text) and not RULE.fullmatch(text):
            indent = len(text) - len(text.lstrip())
            parts = found.parts(index, items=True)
            items.append((indent, MARK.sub("", " ".join(parts), count=1)))
    # The numbers " 9." and "10." have one space of difference.
    top = min((indent for indent, _ in items), default=0) + 1
    return [text for indent, text in items if indent <= top and plain(text) != "none"]
