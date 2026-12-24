"""The open leads and the open entries for the user in INVESTIGATION.md.

They are a list that the agent reads before a stop. The reader also shows a lead or an
entry whose state it does not know, because a missing line
costs more than a line too many.
"""

import re

from lost_media_toolkit.services.entry_file import (
    ENTRY_START,
    FIELD_END,
    HEADING,
    MARKS,
    Note,
    Section,
    no_section,
    quote,
    section,
)

LEAD_START = re.compile(MARKS + r"(?:lead\s+)?(L\d+)\b", re.IGNORECASE)
# "Closed captions" and "done in part" call nothing closed.
CLOSED = re.compile(
    r"\W*(?:closed|done|finished|resolved|refused|withdrawn|dropped|dead end)"
    r"[\s*_`]*(?:$|[^\w\s]|(?:on|by|because|with)\b)",
    re.IGNORECASE,
)
CHECKED = re.compile(r"\s*[-*+]\s*\[x\]", re.IGNORECASE)
STATE = re.compile(r"[\W_]*state\W*:(.*)", re.IGNORECASE)


def leads(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Note]:
    """Give each lead that no word calls closed, with its next action."""
    found = section(lines, "Leads")
    if found is None:
        not_read.append(no_section("## Leads"))
        return []
    return _open_items(found, "## Leads", LEAD_START, not_read)


def entries(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Note]:
    """Give each entry for the user that no word calls done, refused or closed."""
    found = section(lines, "For the user")
    if found is None:
        return []
    return _open_items(found, "## For the user", ENTRY_START, not_read)


def _open_items(
    found: Section, title: str, start: re.Pattern[str], not_read: list[Note]
) -> list[Note]:
    starts = [
        (index, name[1])
        for index, (_, text) in enumerate(found.lines)
        if (name := start.match(text))
    ]
    if not starts and found.text():
        letter = "L" if start is LEAD_START else "U"
        text = f"The section `{title}` has no line that starts with `{letter}<n>`."
        not_read.append(Note(found.line, text))
    # Below a heading, a line can also start with the name of another item.
    named = {name for index, name in starts if HEADING.match(found.lines[index][1])}
    starts = [
        (index, name)
        for index, name in starts
        if name not in named or HEADING.match(found.lines[index][1])
    ]
    ends = [*(index for index, _ in starts[1:]), len(found.lines)]
    items = []
    for (index, name), end in zip(starts, ends, strict=False):
        full = " ".join(found.parts(index, items=False))
        items.append(_open_item(found, index, end, name, start.sub("", full, 1)))
    return [item for item in items if item is not None]


def _open_item(
    found: Section, index: int, end: int, name: str, rest: str
) -> Note | None:
    """Give an item with its first and its last fields, or None when it is closed."""
    number, first = found.lines[index]
    fields = [each.strip(" :*") for each in FIELD_END.split(rest)]
    below = [STATE.match(text) for _, text in found.lines[index + 1 : end]]
    states = [*fields, *(state[1].strip() for state in below if state)]
    if CHECKED.match(first) or any(CLOSED.match(state) for state in states):
        return None
    *kept, last = [each for each in fields if each] or [""]
    shown = [quote(" | ".join(kept)), quote(last)]
    return Note(number, " | ".join([name, *(text for text in shown if text)]))
