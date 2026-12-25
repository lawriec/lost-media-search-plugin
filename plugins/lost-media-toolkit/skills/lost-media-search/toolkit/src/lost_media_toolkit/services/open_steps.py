"""The open leads and the open entries for the user in INVESTIGATION.md.

They are a list that the agent reads before a stop. The reader also shows a lead or an
entry whose state it does not know, because a missing line costs more than a line too
many.
"""

import re
from dataclasses import dataclass

from lost_media_toolkit.services.entry_file import (
    ENTRY_START,
    FIELD_END,
    HEADING,
    MARKS,
    Item,
    Note,
    Section,
    no_section,
    plain,
    section,
)

CLOSED = r"closed|done|finished|resolved|withdrawn|dropped|dead end"
# The full field, because "Closed in 1983" can tell what the lead is.
CLOSED_FIELD = re.compile(rf"(?:{CLOSED})(?: on)?(?: \d{{4}}-\d\d-\d\d)?")
# "Closed captions" and "done in part" call nothing closed.
AFTER_CLOSED = r"[\s*_`]*(?:$|[^\w\s(]|\d{4}-\d|(?:on|because)\b)"
# These forms are not so clear, so the list has the item, and no point is about it.
SEEMS_CLOSED = re.compile(
    rf"\W*(?:{CLOSED})\b(?!\W*(?:in part|part(?:ly|ially))\b)"
    r"\W*(?:$|[(\[]|\d{4}|(?:on|because|by)\b)"
    rf"|.*\((?:{CLOSED})\)\W*$",
    re.IGNORECASE,
)
CLOSED_GROUP = re.compile(rf"(?:{CLOSED})(?: leads| entries)?")
CHECKED = re.compile(r"\s*[-*+]\s*\[x\]", re.IGNORECASE)
STATE = re.compile(r"[\W_]*state\W*:(.*)", re.IGNORECASE)


@dataclass(frozen=True)
class Kind:
    """One kind of item: its section, its letter, its start and its closed states."""

    title: str
    letter: str
    start: re.Pattern[str]
    closed: re.Pattern[str]


LEAD = Kind(
    "Leads",
    "L",
    re.compile(MARKS + r"(?:lead\s+)?(L\d+)\b", re.IGNORECASE),
    re.compile(rf"\W*(?:{CLOSED}){AFTER_CLOSED}", re.IGNORECASE),
)
# In a lead, "refused" can tell what a site did. Only the user refuses an entry.
ENTRY = Kind(
    "For the user",
    "U",
    ENTRY_START,
    re.compile(rf"\W*(?:{CLOSED}|refused){AFTER_CLOSED}", re.IGNORECASE),
)


def leads(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Item]:
    """Give each lead that no word calls closed, with its next action."""
    found = section(lines, LEAD.title)
    if found is None:
        not_read.append(no_section(f"## {LEAD.title}"))
        return []
    return _open_items(found, LEAD, not_read)


def entries(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Item]:
    """Give each entry for the user that no word calls done, refused or closed."""
    found = section(lines, ENTRY.title)
    return [] if found is None else _open_items(found, ENTRY, not_read)


def _open_items(found: Section, kind: Kind, not_read: list[Note]) -> list[Item]:
    starts = [
        (index, name[1])
        for index, (_, text) in enumerate(found.lines)
        if (name := kind.start.match(text))
    ]
    if not starts and found.text():
        text = f"The section `## {kind.title}` has no line that starts with "
        text += f"`{kind.letter}<n>`."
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
        rest = kind.start.sub("", full, 1)
        texts = [each.strip(" :*") for each in FIELD_END.split(rest)]
        fields = [each for each in texts if each] or [""]
        lines = found.lines[index:end]
        if not _is_closed(lines, fields, kind):
            text = "\n".join(each for _, each in lines)
            states = [*_states(lines), fields[0], fields[-1]]
            above = plain(_heading_above(found.lines[:index]))
            closed = bool(CLOSED_GROUP.fullmatch(above))
            closed = closed or any(map(SEEMS_CLOSED.match, states))
            items.append(Item(lines[0][0], name, fields, text, closed))
    return items


def _states(lines: list[tuple[int, str]]) -> list[str]:
    """Give the text of each line `State` of an item."""
    below = [STATE.match(text) for _, text in lines[1:]]
    return [state[1].strip() for state in below if state]


def _heading_above(lines: list[tuple[int, str]]) -> str:
    headings = (HEADING.match(text) for _, text in reversed(lines))
    return next((heading[2] for heading in headings if heading), "")


def _is_closed(lines: list[tuple[int, str]], fields: list[str], kind: Kind) -> bool:
    states = _states(lines)
    if not HEADING.match(lines[0][1]):
        # The fields between them tell what the lead is, such as "Closed in 1983".
        states += [fields[0], fields[-1]]
    is_checked = CHECKED.match(lines[0][1]) is not None
    is_closed = any(CLOSED_FIELD.fullmatch(plain(each)) for each in fields)
    return is_checked or is_closed or any(map(kind.closed.match, states))
