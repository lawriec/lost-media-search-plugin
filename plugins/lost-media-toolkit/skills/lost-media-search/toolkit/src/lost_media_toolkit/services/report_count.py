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
RULE = re.compile(r"[\s*_-]+")
TABLE_RULE = re.compile(r"\s*\|[\s|:-]*")
# With only such lines below it, a heading is one dead end.
PART = re.compile(
    r"[\W_]*(?:method|query|input|tool|source|date|results?|kind|reason|state|notes?)"
    r"\b[^\w:]*:",
    re.IGNORECASE,
)
BLIND_SPOT = "blind spot"
# "0 results. Blind spot: the scans" is a dead end that also names a blind spot.
IS_BLIND_SPOT = re.compile(r"(?:^|[:|(])\W*(?:an? |the )?blind spot", re.IGNORECASE)


def read(path: Path) -> tuple[set[int], int]:
    """Give the numbers of the findings, and the count of the dead ends."""
    lines = numbered_lines(path)
    findings, dead_ends = section(lines, "Findings"), section(lines, "Dead ends")
    starts = (
        [] if findings is None else [FINDING.match(row) for _, row in findings.lines]
    )
    numbers = {int(start[1]) for start in starts if start}
    return numbers, 0 if dead_ends is None else _count_dead_ends(dead_ends)


def _count_dead_ends(found: Section) -> int:
    """Count the dead ends below each heading, with no blind spot."""
    texts = [text for _, text in found.lines]
    starts = [index for index, text in enumerate(texts) if HEADING.match(text)]
    count, above = 0, {}
    for start, end in zip([-1, *starts], [*starts, len(texts)], strict=True):
        heading = HEADING.match(texts[start]) if start >= 0 else None
        if heading is not None:
            level = len(heading[1])
            above = {each: text for each, text in above.items() if each < level}
            above[level] = heading[2].casefold()
        if not any(BLIND_SPOT in text for text in above.values()):
            items = _items(found, start + 1, end)
            is_one = heading is not None and all(map(PART.match, items))
            items = [" | ".join(items)] if is_one and items else items
            count += sum(not IS_BLIND_SPOT.search(item) for item in items)
    return count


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
            items.append((indent, " ".join(parts).lstrip("-*+• ")))
    # The numbers " 9." and "10." have one space of difference.
    top = min((indent for indent, _ in items), default=0) + 1
    return [text for indent, text in items if indent <= top and plain(text) != "none"]
