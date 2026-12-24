"""The reader of INVESTIGATION.md that names what does not agree with a stop.

The agent writes the file freely, so the reader permits another form where the meaning
is clear. It names each part that it cannot read, and it does not guess.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

from lost_media_toolkit.services import open_steps
from lost_media_toolkit.services.entry_file import (
    AVENUE,
    ENTRY_START,
    FIELD_END,
    HEADING,
    MARKS,
    NEW_ITEM,
    Note,
    Section,
    no_section,
    numbered_lines,
    plain,
    quote,
    section,
)

OPEN_STATES = ("open", "working")
DONE = "done"
FOR_THE_USER = "needs the user"
STATES = (*OPEN_STATES, DONE, FOR_THE_USER, "left out")
REASONS = (
    "the full target is found and the find passed its checks",
    "the depth is done",
    "each open step of the depth needs the user",
    "only the user can confirm a probable find of the full target",
)
# With a find of the full target, open steps agree with the stop.
FINDS = frozenset({REASONS[0], REASONS[3]})
DEPTH = re.compile(r"plan only|plan and leads|all avenues", re.IGNORECASE)
FORM = "`A<n> | priority | state`"
REASON_LINE = "Reason of the stop"
TOTAL_LINE = "Total of the downloads"

ENTRY = re.compile(r"\bU\d+\b")
# "They do not read letters" tells what other people do, and not an open part.
OPEN_PART = re.compile(
    r"(?<!\bdo )(?<!\bdoes )\bnot (?:yet |fully )?"
    r"(?:started|opened|read|viewed|watched|listened to|downloaded|measured|compared"
    r"|examined|searched|checked|tried|in the count)\b"
    r"|\bunread\b|\btry (?:\w+ )?(?:again|later)\b(?! \w)",
    re.IGNORECASE,
)
SIZE = re.compile(
    r"(?<![\d.,-])(\d{1,3}(?:[ ,]\d{3})+(?:\.\d+)?|\d+(?:[.,]\d+)?)"
    r"\s*(bytes?|[kmgt]i?b)\b",
    re.IGNORECASE,
)
LIMIT_BEFORE = re.compile(r"\blimit(?: is| of)?:?\s*$", re.IGNORECASE)
LIMIT_AFTER = re.compile(r"\s*limit\b(?!:?\s*\d)", re.IGNORECASE)
OF_BEFORE = re.compile(
    SIZE.pattern + r"\s*(?:/|of(?: the| at most)?)\s*$", re.IGNORECASE
)
# Such a word after the limit can add to the total, or give another limit.
MORE_SIZES = re.compile(r"\+|\b(?:and|plus|correct\w*|not|limit)\b", re.IGNORECASE)
APPROVED = re.compile(
    r"^\W*(?:approved\b.*\d{4}|depth\W*:\s*\S)", re.IGNORECASE | re.MULTILINE
)
INTAKE = re.compile(r"intake\b(?!.*\b(?:working|stopped|complete|done)\b)")
POWERS = "kmgt"
FINDING = re.compile(MARKS + r"(?:finding\s+)?F(\d+)\b", re.IGNORECASE)
METHOD = re.compile(r"[\W_]*method\b[^\w:]*:", re.IGNORECASE)
TABLE_LINE = re.compile(r"\s*\|?(?:\s*:?-+:?\s*\|)+(?:\s*:?-+:?)?\s*")
BLIND_SPOT = "blind spot"


@dataclass
class StopCheck:
    """What the file says about a stop.

    `brief` is false when the file has no approved depth. `points` do not agree with a
    stop, and `not_read` are the parts that the reader could not read. `open_leads` and
    `open_entries` are a list to read, and no point.
    """

    brief: bool = True
    points: list[Note] = field(default_factory=list)
    not_read: list[Note] = field(default_factory=list)
    open_leads: list[Note] = field(default_factory=list)
    open_entries: list[Note] = field(default_factory=list)


def read(path: Path) -> StopCheck:
    """Read the entry file, and name what does not agree with a stop."""
    lines = numbered_lines(path)
    check = StopCheck()
    state = section(lines, "State")
    if not _has_brief(lines, state, check):
        return StopCheck(brief=False)
    is_find = False
    if state is None:
        check.not_read.append(no_section("## State"))
    else:
        is_find = _check_reason(state, check)
        _check_downloads(state, check)
    _check_avenues(lines, check)
    leads = open_steps.leads(lines, check.not_read)
    entries = open_steps.entries(lines, check.not_read)
    if not is_find:
        check.points += open_steps.unopened_pages(entries)
        check.points += open_steps.forgotten_leads(leads, entries, _depth(lines))
    check.open_leads = [each.shown() for each in leads]
    check.open_entries = [each.shown() for each in entries]
    return check


def report_counts(path: Path) -> tuple[set[int], int]:
    """Give the numbers of the findings, and the count of the dead ends."""
    lines = numbered_lines(path)
    findings, dead_ends = section(lines, "Findings"), section(lines, "Dead ends")
    starts = (
        [] if findings is None else [FINDING.match(row) for _, row in findings.lines]
    )
    numbers = {int(start[1]) for start in starts if start}
    return numbers, 0 if dead_ends is None else _count_dead_ends(dead_ends)


def _count_dead_ends(found: Section) -> int:
    """Count the items of the section that are no blind spot."""
    texts = [text for _, text in found.lines]
    # Below a heading for each dead end, the list items are its parts.
    by_heading = any(map(METHOD.match, texts)) and any(map(HEADING.match, texts))
    rows = []
    heading = ""
    for index, text in enumerate(texts):
        is_heading = HEADING.match(text) is not None
        if is_heading:
            heading = text
        is_line = TABLE_LINE.fullmatch(text) is not None
        if is_line and rows:
            rows.pop()
        elif not is_line and NEW_ITEM.match(text) and is_heading == by_heading:
            full = " ".join([heading, *found.parts(index, items=True)])
            rows.append((len(text) - len(text.lstrip()), full.casefold()))
    top = min((indent for indent, _ in rows), default=0)
    return sum(
        indent == top and BLIND_SPOT not in text and plain(text).strip("-+ ") != "none"
        for indent, text in rows
    )


def _depth(lines: list[tuple[int, str]]) -> str:
    """Give the depth of the approved brief, or the default when no word names it."""
    texts = [
        found.own_text()
        for title in ("Depth", "Brief")
        if (found := section(lines, title)) is not None
    ]
    named = DEPTH.search("\n".join(texts))
    return open_steps.PLAN_AND_LEADS if named is None else named[0].casefold()


def _has_brief(
    lines: list[tuple[int, str]], state: Section | None, check: StopCheck
) -> bool:
    """Tell if the file has a brief with a depth that the user approved."""
    kept = None if state is None else state.value("State of the investigation")
    if kept is not None and INTAKE.match(plain(" ".join(kept[1]))):
        return False
    depth, brief = section(lines, "Depth"), section(lines, "Brief")
    if depth is not None and depth.text():
        return True
    if depth is None:
        check.not_read.append(no_section("### Depth"))
        return brief is not None and bool(brief.text())
    check.not_read.append(Note(depth.line, "The section `### Depth` is empty."))
    return brief is not None and APPROVED.search(brief.own_text()) is not None


def _check_reason(state: Section, check: StopCheck) -> bool:
    """Check the reason, and tell if it is a find of the full target."""
    found = state.value(REASON_LINE)
    if found is None:
        text = f"The state has no line `{REASON_LINE}`."
        check.points.append(Note(state.line, text))
        return False
    number, parts = found
    # A line below a correct reason can be a remark with no mark of its own.
    starts = [plain(" ".join(parts[:end])) for end in range(1, len(parts) + 1)]
    if not any(starts):
        check.points.append(Note(number, f"The line `{REASON_LINE}` is empty."))
    elif not set(starts) & set(REASONS):
        text = f"The reason of the stop is `{quote(' '.join(parts))}`, "
        text += f"which is not one of the four reasons: {'; '.join(REASONS)}."
        check.points.append(Note(number, text))
    return bool(set(starts) & FINDS)


def _check_downloads(state: Section, check: StopCheck) -> None:
    found = state.value(TOTAL_LINE)
    if found is None:
        text = f"The state has no line `{TOTAL_LINE}`."
        check.points.append(Note(state.line, text))
        return
    number, value = found[0], " ".join(found[1])
    sizes = list(SIZE.finditer(value))
    is_pair = len(sizes) > 1 and OF_BEFORE.search(value[: sizes[1].start()])
    if is_pair and not MORE_SIZES.search(value[sizes[1].end() :]):
        sizes = sizes[:2]
    limit = _limit(sizes, value)
    totals = [size for size in sizes if size is not limit]
    if "no limit yet" in value.casefold():
        text = f"The line `{TOTAL_LINE}` is `{quote(value)}`: write the measured total "
        check.points.append(Note(number, text + "and the limit of the brief."))
    elif not totals:
        text = f"The line `{TOTAL_LINE}` gives no total with its unit, "
        check.points.append(Note(number, text + "such as `640 MB of 2 GB`."))
    elif len(totals) > 1 or (limit is None and "no limit" not in value.casefold()):
        text = f"The line `{TOTAL_LINE}` is not in the form `640 MB of 2 GB`, "
        text += "so the command did not compare the total with the limit. "
        text += "Add each part to the total first, and write a note after the limit."
        check.not_read.append(Note(number, text))
    elif limit is not None and _bytes(totals[0]) > _bytes(limit):
        text = f"The total of the downloads is above its limit: `{quote(value)}`. "
        text += "Keep the true total, and write an entry for the user about it."
        check.points.append(Note(number, text))


def _limit(sizes: list[re.Match[str]], value: str) -> re.Match[str] | None:
    """Give the size that the words around it call the limit, or None."""
    named = [
        size
        for size in sizes
        if LIMIT_BEFORE.search(value[: size.start()])
        or LIMIT_AFTER.match(value[size.end() :])
    ]
    after_of = [size for size in sizes if OF_BEFORE.search(value[: size.start()])]
    if named:
        return named[0]
    return after_of[-1] if after_of else None


def _bytes(found: re.Match[str]) -> float:
    """Give the bytes of a size, for example of "1,900 MB" or "1,9 GB"."""
    number, unit = found[1], found[2].casefold()
    is_thousands = re.fullmatch(r"\d{1,3}([ ,]\d{3})+(\.\d+)?", number)
    amount = float(re.sub("[ ,]", "" if is_thousands else ".", number))
    power = POWERS.find(unit[0]) + 1
    return amount * (1024 if "i" in unit else 1000) ** power


def _check_avenues(lines: list[tuple[int, str]], check: StopCheck) -> None:
    avenues = section(lines, "Avenues")
    entries = _entries(lines, check)
    if avenues is None:
        check.not_read.append(no_section("## Avenues"))
        return
    unread, names = [], set()
    for index, (number, text) in enumerate(avenues.lines):
        start = AVENUE.match(text)
        if start is None:
            continue
        name, full = start[1], " ".join(avenues.parts(index, items=True))
        after = AVENUE.sub("", full, count=1)
        fields = [each.strip() for each in FIELD_END.split(after)]
        if start[2] is None or len(fields) < len(("priority", "state")):
            unread.append((name, number))
            continue
        names.add(name)
        if point := _point(name, fields, entries):
            check.points.append(Note(number, point))
    check.not_read += [
        Note(number, f"The line of {name} is not in the form {FORM}.")
        for name, number in unread
        if name not in names
    ]
    if not names and not unread:
        text = f"The section `## Avenues` has no line in the form {FORM}."
        check.not_read.append(Note(avenues.line, text))


def _entries(lines: list[tuple[int, str]], check: StopCheck) -> set[str] | None:
    """Give the entries for the user, or None when the file has no place for them."""
    starts = [text for _, text in lines if HEADING.match(text)]
    for_the_user = section(lines, "For the user")
    if for_the_user is None:
        check.not_read.append(no_section("## For the user"))
    else:
        starts += [text for _, text in for_the_user.lines]
    found = {entry[1] for text in starts if (entry := ENTRY_START.match(text))}
    return None if for_the_user is None and not found else found


def _point(name: str, fields: list[str], entries: set[str] | None) -> str:
    """Give what does not agree with a stop in the line of one avenue, or no text."""
    who = f"{name} ({plain(fields[0])})"
    state, rest = plain(fields[1]), " | ".join(fields[2:])
    if not state:
        point = "has no state."
    elif state not in STATES:
        point = f"has the state `{quote(fields[1])}`, which is not one of the five "
        point += f"states: {', '.join(STATES)}."
    elif state in OPEN_STATES:
        point = f"is `{state}`, so the work on it is not complete."
    elif state == DONE:
        point = _open_part(rest)
    elif state == FOR_THE_USER:
        point = _missing_entry(rest, entries)
    else:
        point = ""
    return point and f"{who} {point}"


def _open_part(rest: str) -> str:
    part = OPEN_PART.search(rest)
    if part is None:
        return ""
    return (
        f'is `done`, and its line has the words "{part[0]}". An avenue with an open '
        "part is not `done`, but a blind spot in `## Dead ends` is no open part."
    )


def _missing_entry(rest: str, entries: set[str] | None) -> str:
    named = set(ENTRY.findall(rest))
    if not named:
        return (
            "is `needs the user`, and its line names no entry `U<n>` "
            "of `## For the user`."
        )
    missing = named - (named if entries is None else entries)
    if not missing:
        return ""
    names = ", ".join(f"`{each}`" for each in sorted(missing))
    return f"names {names}, and `## For the user` has no such entry."
