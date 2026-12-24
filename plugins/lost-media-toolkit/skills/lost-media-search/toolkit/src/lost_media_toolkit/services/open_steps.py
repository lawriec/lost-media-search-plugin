"""The open leads and the open entries for the user in INVESTIGATION.md.

They are a list that the agent reads before a stop. The reader also shows a lead or an
entry whose state it does not know, because a missing
line costs more than a line too many.
"""

import re
from dataclasses import dataclass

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

CLOSED = r"closed|done|finished|resolved|withdrawn|dropped|dead end"
# "Closed captions" and "done in part" call nothing closed.
AFTER_CLOSED = r"[\s*_`]*(?:$|[^\w\s(]|\d{4}-\d|(?:on|because)\b)"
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


def leads(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Note]:
    """Give each lead that no word calls closed, with its next action."""
    found = section(lines, LEAD.title)
    if found is None:
        not_read.append(no_section(f"## {LEAD.title}"))
        return []
    return _open_items(found, LEAD, not_read)


def entries(lines: list[tuple[int, str]], not_read: list[Note]) -> list[Note]:
    """Give each entry for the user that no word calls done, refused or closed."""
    found = section(lines, ENTRY.title)
    return [] if found is None else _open_items(found, ENTRY, not_read)


def _open_items(found: Section, kind: Kind, not_read: list[Note]) -> list[Note]:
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
        if not _is_closed(found.lines[index:end], fields, kind):
            items.append(_shown(found.lines[index][0], name, fields))
    return items


def _is_closed(lines: list[tuple[int, str]], fields: list[str], kind: Kind) -> bool:
    below = [STATE.match(text) for _, text in lines[1:]]
    states = [state[1].strip() for state in below if state]
    if not HEADING.match(lines[0][1]):
        # The fields between them tell what the lead is, such as "Closed in 1983".
        states += [fields[0], fields[-1]]
    is_checked = CHECKED.match(lines[0][1]) is not None
    return is_checked or any(kind.closed.match(state) for state in states)


def _shown(number: int, name: str, fields: list[str]) -> Note:
    """Give the start of the item and its last field, which is the next action."""
    *kept, last = fields
    shown = [quote(" | ".join(kept)), quote(last)]
    return Note(number, " | ".join([name, *(text for text in shown if text)]))
