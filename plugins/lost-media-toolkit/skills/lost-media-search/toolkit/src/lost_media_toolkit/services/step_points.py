"""The points of `lmt check-stop` on the leads and the entries for the user.

A point tells the agent that it forgot a step, so it comes only when the text shows
this. For an unclear text, the list of the open steps is sufficient.
"""

import re

from lost_media_toolkit.services.entry_file import (
    ENTRY_NAME,
    Item,
    Note,
    Section,
    plain,
)

PLAN_ONLY, PLAN_AND_LEADS = "plan only", "plan and leads"
PRIORITY = re.compile(
    r"\W*(high|medium|low)\b(?:\s+priority\b)?(?!\s+\w)", re.IGNORECASE
)
PRIORITY_LINE = re.compile(r"\bpriority\b\W*(high|medium|low)\b", re.IGNORECASE)
LEAD_RANGE = re.compile(r"\bL(\d+)(?: ?[^\w\s,;/&+.] ?| to )L(\d+)\b", re.IGNORECASE)

PART_END = re.compile(r"\n|(?<!\\)\|")
TRIED = re.compile(r"[\W_]*(?:(?!not\b)\w+ ){0,2}tried\b[^:]{0,60}:.*", re.IGNORECASE)
OTHER_LINE = re.compile(
    r"[\W_]*(?:for|ready|links?|address|url|notes?|next|give back|state|status"
    r"|not (?:yet )?tried)\b[^\w:]*:",
    re.IGNORECASE,
)
NO_ROUTE = re.compile(
    r"[^:]*:[\W_]*(?:$|(?:none|n/a|not applicable)\b(?! of\b))", re.IGNORECASE
)
BROWSER = re.compile(r"browser|playwright|chrom(?:e|ium)\b|firefox", re.IGNORECASE)
# These words name a browser that opened no page.
NO_BROWSER = re.compile(
    r"\bno (?:\w+ )?browser|\bwithout (?:an? |the )?browser"
    r"|\bnot (?:yet )?(?:tried|opened|used|read)\b[^;:,.\n]{0,30}browser"
    r"|\bnot tried: (?:an? |the )?(?:\w+ )?browser"
    r"|browser`?\W{0,3}(?:was |is )?(?:not|never) (?:yet )?(?:tried|used)"
    r"|browser\W+user[- ]agent",
    re.IGNORECASE,
)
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
    r"captcha|\bturnstile\b|\bcloudflare (?:check|challenge)"
    r"|\b(?:human|robot|person|browser) (?:check|test|proof|verification)"
    r"|\b(?:check|proof|test|verification)s? (?:for|of|that)\b[^.|\n]{0,30}"
    r"\b(?:person|people|human|robot)s?\b"
    r"|\bverify\b[^.|\n]{0,15}\bhuman\b"
    r"|\bsign(?:ed|ing|s)?[\s-]?(?:in|up)\b(?!\s+\d)"
    r"|\blog(?:ged|ging)?[\s-]?in\b(?!\s+(?:the|an?)\b)"
    r"|\b(?:needs?|requires?|your|free|paid|an)\s+(?!no\b)"
    r"(?:\w+\s+){0,2}accounts?\b(?! of\b)"
    r"|\bpassword\b|\bpaywall|\bsubscri(?:ption|ber)|\bdiscord\b"
    r"|\bmembers only\b|\bonly (?:for )?members\b|\b(?:private|closed) group\b"
    r"|\bjoin\s+(?:the|a|its|this)\b[^.|\n]{0,30}\b(?:group|server)\b",
    re.IGNORECASE,
)
# Only a person searches with a picture on these sites.
PICTURE_SEARCH = re.compile(
    r"\bgoogle lens\b|\btineye\b|\byandex images\b"
    r"|\b(?:reverse|by) (?:image|picture)\b",
    re.IGNORECASE,
)
# The words before such a step that tell that it is not necessary.
NOT_NECESSARY = re.compile(
    r"\bno (?:\w+ (?:or|and) )?(?:an? )?(?:\w+ )?$"
    r"|(?:\bnot|n't) (?:(?:need|require|ask for)\b[^.;,|\n]{0,25})?$"
    r"|\b(?:opens|works|shows|gives|loads|reads)\b[^.;,|\n]{0,20}\bwithout (?:an? )?$",
    re.IGNORECASE,
)
BEFORE = 60
START = r"\W*(?:possible breakthrough\W*)?(?:please\s+)?"
PAGE_STEP = re.compile(
    START + r"(?:open|read|search|look|browse|check|copy|paste|find|see|go to|get)\b",
    re.IGNORECASE,
)
PAGE = re.compile(
    r"https?://|\b(?:page|site|website|catalogue|database|search|thread|forum)s?\b",
    re.IGNORECASE,
)
ADDRESS = re.compile(r"https?://|\bwww\.", re.IGNORECASE)
OTHER_STEP = re.compile(
    START + r"(?:write|send|e-?mail|mail|phone|call|message|contact|reply|answer|ask"
    r"|post|approve|permit|decide|give|raise|confirm|visit|buy|order|pay|fill|submit"
    r"|listen|watch|play|join|make)\b",
    re.IGNORECASE,
)


def unopened_pages(entries: list[Item]) -> list[Note]:
    """Name each entry for a page that nobody opened in a browser."""
    points = []
    for entry in entries:
        heading = entry.fields[0]
        tried, rest = _tried(entry.text)
        # A step such as "Read the tapes" is for a page only when it gives the address.
        is_step = PAGE_STEP.match(heading) and ADDRESS.search(rest)
        is_page = is_step or PAGE.search(heading)
        if (
            entry.seems_closed
            or not is_page
            or OTHER_STEP.match(heading)
            or (PICTURE_SEARCH.search(heading) and not ADDRESS.search(heading))
            or _needs_person(entry.text)
        ):
            continue
        if not tried or NO_ROUTE.match(tried):
            is_refused = PROGRAM_REFUSED.search(entry.text) is not None
            is_forgotten = is_refused and not OPENED.search(entry.text)
            reason = "it has no line `Tried` with a route"
        else:
            is_forgotten = not BROWSER.search(NO_BROWSER.sub(" ", tried))
            reason = "its line `Tried` names no browser"
        if is_forgotten:
            text = (
                f"{entry.name} gives a page to the user, and {reason}. Open the page "
            )
            text += "in the browser of the harness, or with `lmt browser`, before the "
            points.append(Note(entry.line, f"{text}stop."))
    return points


def _needs_person(text: str) -> bool:
    """Tell if the text names a step that only a person does, such as a sign-in."""
    return any(
        not NOT_NECESSARY.search(text[max(0, found.start() - BEFORE) : found.start()])
        for found in PERSON_ONLY.finditer(text)
    )


def _tried(text: str) -> tuple[str, str]:
    """Give the line `Tried` with the lines that continue it, and the other text."""
    kept: list[str] = []
    others: list[str] = []
    is_tried = False
    for part in PART_END.split(text):
        if TRIED.match(part):
            is_tried = True
        elif OTHER_LINE.match(part):
            is_tried = False
        (kept if is_tried else others).append(part.strip())
    return "\n".join(kept), "\n".join(others)


def forgotten_leads(
    leads: list[Item], for_the_user: Section | None, depth: str
) -> list[Note]:
    """Name each lead of the depth that has no entry for the user."""
    if depth == PLAN_ONLY:
        return []
    entries = "" if for_the_user is None else for_the_user.text(headings=True)
    owned = {
        name.casefold() for name in re.findall(r"\bL\d+\b", entries, re.IGNORECASE)
    }
    for first, last in LEAD_RANGE.findall(entries):
        owned |= {
            lead.name.casefold()
            for lead in leads
            if int(first) <= int(lead.name[1:]) <= int(last)
        }
    points = []
    for lead in leads:
        priority = _priority(lead)
        in_depth = depth != PLAN_AND_LEADS or priority in {"high", "medium"}
        has_entry = ENTRY_NAME.search(lead.text) or lead.name.casefold() in owned
        if in_depth and not has_entry and not lead.seems_closed:
            who = f"{lead.name} ({priority})" if priority else lead.name
            text = f"{who} is open, and its line names no entry `U<n>`. "
            text += "Do its next action, or write the entry for the user."
            points.append(Note(lead.line, text))
    return points


def _priority(lead: Item) -> str:
    """Give the priority of a lead, or no text."""
    named = PRIORITY.match(lead.fields[0]) or PRIORITY_LINE.search(lead.text)
    if named:
        return named[1].casefold()
    fields = map(plain, lead.fields)
    return next((each for each in fields if each in {"high", "medium", "low"}), "")
