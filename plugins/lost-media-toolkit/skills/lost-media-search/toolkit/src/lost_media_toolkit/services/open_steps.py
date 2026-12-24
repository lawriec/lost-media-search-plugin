"""The open leads and the open entries for the user in INVESTIGATION.md.

They are a list that the agent reads before a stop. The reader also shows a lead or an
entry whose state it does not know, because a missing line costs more than a line too
many. A point is stricter: it comes only when the text shows that a step was forgotten.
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
    plain,
    quote,
    section,
)

CLOSED = r"closed|done|finished|resolved|withdrawn|dropped|dead end"
# "Closed captions" and "done in part" call nothing closed.
AFTER_CLOSED = r"[\s*_`]*(?:$|[^\w\s(]|\d{4}-\d|(?:on|because)\b)"
CHECKED = re.compile(r"\s*[-*+]\s*\[x\]", re.IGNORECASE)
STATE = re.compile(r"[\W_]*state\W*:(.*)", re.IGNORECASE)

PLAN_ONLY, PLAN_AND_LEADS = "plan only", "plan and leads"
ENTRY_NAME = re.compile(r"\bU\d+\b")
PRIORITY = re.compile(
    r"\W*(high|medium|low)\b(?:\s+priority\b)?(?!\s+\w)", re.IGNORECASE
)
PRIORITY_LINE = re.compile(r"\bpriority\b\W*(high|medium|low)\b", re.IGNORECASE)
# The value of the line `Tried`, up to the next line of the form of an entry.
TRIED = re.compile(
    r"(?:^|\|)[\W_]*(?:\w+ ){0,2}tried\b([^|\n:]{0,60}:.*?)"
    r"(?=(?:^|\|)[\W_]*(?:for|ready|give back|state)\b[^\w:|\n]*:|\Z)",
    re.IGNORECASE | re.MULTILINE | re.DOTALL,
)
NOTHING = frozenset({"", "none", "n/a", "not applicable"})
BROWSER = re.compile(r"browser|playwright|chrom(?:e|ium)\b|firefox", re.IGNORECASE)
# "Open it in your browser" tells what the user does, and not what the agent tried.
OPENED = re.compile(r"lmt browser|harness|playwright|chromium", re.IGNORECASE)
# In this domain, a script is also a part of a film or a writing system.
PROGRAM_REFUSED = re.compile(
    r"\b(?:refus\w+|blocks?|blocked|needs?|requires?)\s+(?:\w+\s+){0,2}scripts?\b"
    r"|\bjavascript\b"
    r"|\b(?:page|site|website|server|catalogue|request|curl)s?\b[^.|\n]{0,40}\brefuse"
    r"|\brefused\s+(?:by|at)\s+(?:the\s+)?(?:page|site|website|server|catalogue)\b"
    r"|\b(?:http|status|error|code|gives?|gave|answers?|answered|returns?|returned)"
    r"\W{0,3}403\b|\b403\W{0,2}(?:error|forbidden)\b",
    re.IGNORECASE,
)
# The agent never does these steps, also not in a browser.
PERSON_ONLY = re.compile(
    r"(?<!\bno )(?<!\bwithout )(?:captcha"
    r"|\b(?:human|robot|person) (?:check|test|proof|verification)"
    r"|\b(?:check|proof|test|verification)s? (?:for|of|that)\b[^.|\n]{0,30}"
    r"\b(?:person|people|human|robot)s?\b"
    r"|\bsign(?:ed|ing|s)?[\s-]?(?:in|up)\b(?!\s+\d)|\blog(?:ged|ging)?[\s-]?in\b"
    r"|\b(?:needs?|requires?|without|your|free|paid)\s+(?!no\b)(?:\w+\s+){0,2}accounts?\b"
    r"|\bpassword\b|\bpaywall|\bsubscri(?:ption|ber)|\bdiscord\b"
    r"|\bjoin\s+(?:the|a|its|this)\b[^.|\n]{0,30}\b(?:group|server)\b)",
    re.IGNORECASE,
)
MESSAGE = re.compile(
    r"\W*(?:possible breakthrough\W*)?(?:write|send|e-?mail|mail|phone|call|message"
    r"|contact|reply|answer|ask|post|approve|permit|decide)\b",
    re.IGNORECASE,
)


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


@dataclass(frozen=True)
class Item:
    """One open lead or entry: its line, its name, its fields and its full text."""

    line: int
    name: str
    fields: list[str]
    text: str

    def shown(self) -> Note:
        """Give the start of the item and its last field, which is the next action."""
        *kept, last = self.fields
        shown = [quote(" | ".join(kept)), quote(last)]
        text = " | ".join([self.name, *(each for each in shown if each)])
        return Note(self.line, text)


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
        if not _is_closed(found.lines[index:end], fields, kind):
            text = "\n".join(each for _, each in found.lines[index:end])
            items.append(Item(found.lines[index][0], name, fields, text))
    return items


def _is_closed(lines: list[tuple[int, str]], fields: list[str], kind: Kind) -> bool:
    below = [STATE.match(text) for _, text in lines[1:]]
    states = [state[1].strip() for state in below if state]
    if not HEADING.match(lines[0][1]):
        # The fields between them tell what the lead is, such as "Closed in 1983".
        states += [fields[0], fields[-1]]
    is_checked = CHECKED.match(lines[0][1]) is not None
    return is_checked or any(kind.closed.match(state) for state in states)


def unopened_pages(entries: list[Item]) -> list[Note]:
    """Name each entry for a page that nobody opened in a browser."""
    points = []
    for entry in entries:
        if MESSAGE.match(entry.fields[0]) or PERSON_ONLY.search(entry.text):
            continue
        tried = " ".join(TRIED.findall(entry.text))
        if plain(tried.strip(": ")) in NOTHING:
            if PROGRAM_REFUSED.search(entry.text) and not OPENED.search(entry.text):
                points.append(_page_point(entry, "it has no line `Tried`"))
        elif not BROWSER.search(tried):
            points.append(_page_point(entry, "its line `Tried` names no browser"))
    return points


def _page_point(entry: Item, reason: str) -> Note:
    text = f"{entry.name} gives a page to the user, and {reason}. Open the page in the "
    text += "browser of the harness, or with `lmt browser`, before the stop."
    return Note(entry.line, text)


def forgotten_leads(leads: list[Item], entries: list[Item], depth: str) -> list[Note]:
    """Name each lead of the depth that has no entry for the user."""
    if depth == PLAN_ONLY:
        return []
    points = []
    for lead in leads:
        named = PRIORITY.match(lead.fields[0]) or PRIORITY_LINE.search(lead.text)
        priority = named[1].casefold() if named else ""
        in_depth = depth != PLAN_AND_LEADS or priority in {"high", "medium"}
        own_name = re.compile(rf"\b{lead.name}\b", re.IGNORECASE)
        has_entry = ENTRY_NAME.search(lead.text) or any(
            own_name.search(entry.text) for entry in entries
        )
        if in_depth and not has_entry:
            who = f"{lead.name} ({priority})" if priority else lead.name
            text = f"{who} is open, and its line names no entry `U<n>`. "
            text += "Do its next action, or write the entry for the user."
            points.append(Note(lead.line, text))
    return points
