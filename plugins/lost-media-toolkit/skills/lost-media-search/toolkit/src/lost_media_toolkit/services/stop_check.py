"""The reader of INVESTIGATION.md that names what does not agree with a stop.

The agent writes the file freely, so the reader permits another form where the meaning
is clear. It names each part that it cannot read, and it does not guess.
"""

import codecs
import itertools
import re
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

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
FORM = "`A<n> | priority | state`"
REASON_LINE = "Reason of the stop"
TOTAL_LINE = "Total of the downloads"
MAX_QUOTE = 160

COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
HEADING = re.compile(r" {0,3}(#{2,6})\s+(.+)")
# The marks of a list, a table, a heading or a checkbox can stand before a name.
MARKS = r"[\W_]*(?:x\][\W_]*)?(?:\d+[.)|\s]\s*)?[\W_]*"
AVENUE = re.compile(MARKS + r"(?:avenue\s+)?(A\d+[a-z]?)\b[^\w|]*(\|)?", re.IGNORECASE)
ENTRY_START = re.compile(
    MARKS + r"(?:possible breakthrough\W*)?(U\d+)\b", re.IGNORECASE
)
ENTRY = re.compile(r"\bU\d+\b")
FIELD_END = re.compile(r"(?<!\\)\|")
NEW_ITEM = re.compile(r"\s*(?:[-*+•#|]|\d+[.)]\s)")
LABEL = re.compile(r"\s*[\w ()]{1,40}:(?:\s|$)")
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
APPROVED = re.compile(
    r"^\W*(?:approved\b.*\d{4}|depth\W*:\s*\S)", re.IGNORECASE | re.MULTILINE
)
INTAKE = re.compile(r"intake\b(?!.*\b(?:working|stopped|complete|done)\b)")
POWERS = "kmgt"


@dataclass(frozen=True)
class Note:
    """A text about one line of the file, or about a part that is not there."""

    line: int | None
    text: str

    def __str__(self) -> str:
        """Give the text with its line, as the plain text of the command shows it."""
        return self.text if self.line is None else f"line {self.line}: {self.text}"


@dataclass
class StopCheck:
    """What the file says about a stop.

    `brief` is false when the file has no approved depth. `points` do not agree with a
    stop, and `not_read` are the parts that the reader could not read.
    """

    brief: bool = True
    points: list[Note] = field(default_factory=list)
    not_read: list[Note] = field(default_factory=list)


@dataclass(frozen=True)
class _Section:
    """The lines of a section with their numbers, after its heading."""

    line: int
    lines: list[tuple[int, str]]

    def text(self) -> str:
        """Give the text with no heading and no empty line."""
        return "\n".join(
            text for _, text in self.lines if text.strip() and not HEADING.match(text)
        )

    def own_text(self) -> str:
        """Give the text before the first heading in the section."""
        texts = [text for _, text in self.lines]
        return "\n".join(
            itertools.takewhile(lambda text: not HEADING.match(text), texts)
        )

    def parts(self, index: int, *, items: bool) -> list[str]:
        """Give a line and the lines that continue it.

        With `items`, the list items below it that are further to the right also
        belong to it. Without them, a line that starts with a label ends it.
        """
        first = self.lines[index][1]
        parts = [first.strip()]
        for _, text in self.lines[index + 1 :]:
            is_item = bool(NEW_ITEM.match(text) or AVENUE.match(text))
            is_below = items and _indent(text) > _indent(first)
            is_label = not items and LABEL.match(text) is not None
            if not text.strip() or is_label or (is_item and not is_below):
                break
            parts.append(text.strip().lstrip("-*+ "))
        return parts

    def value(self, label: str) -> tuple[int, list[str]] | None:
        """Give the number and the parts of the value of a line, or None."""
        words = label.replace(" of ", " (?:of|for) ")
        form = re.compile(
            rf"[\W_]*{words}[^\w:|]*(?:\([^)]*\)[^\w:|]*)?[:|][\s*_`]*", re.IGNORECASE
        )
        for index, (number, text) in enumerate(self.lines):
            if form.match(text):
                first = form.sub("", text.strip(), count=1).rstrip("| ")
                rest = self.parts(index, items=not first)[1:]
                return number, [first, *rest] if first else rest
        return None


def read(path: Path) -> StopCheck:
    """Read the entry file, and name what does not agree with a stop."""
    data = path.read_bytes()
    is_utf_16 = data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    text = data.decode("utf-16" if is_utf_16 else "utf-8-sig", errors="replace")
    shown = COMMENT.sub(lambda note: "\n" * note[0].count("\n"), text)
    lines = list(enumerate(shown.splitlines(), 1))
    check = StopCheck()
    state = _section(lines, "State")
    if not _has_brief(lines, state, check):
        return StopCheck(brief=False)
    if state is None:
        check.not_read.append(_no_section("## State"))
    else:
        _check_reason(state, check)
        _check_downloads(state, check)
    _check_avenues(lines, check)
    return check


def _indent(text: str) -> int:
    return len(text) - len(text.lstrip())


def _plain(text: str) -> str:
    """Give a text for a comparison: small letters, with no marks around it."""
    return " ".join(text.split()).strip(" .|*_`\"'“”").casefold()


def _quote(text: str) -> str:
    return textwrap.shorten(text, MAX_QUOTE, placeholder=" ...")


def _no_section(heading: str) -> Note:
    return Note(None, f"The file has no section `{heading}`.")


def _section(lines: list[tuple[int, str]], title: str) -> _Section | None:
    """Give the section with this title, up to the next heading of its level."""
    start, level = None, 0
    for index, (_, text) in enumerate(lines):
        heading = HEADING.match(text)
        if heading is None:
            continue
        if start is not None and len(heading[1]) <= level:
            return _Section(lines[start][0], lines[start + 1 : index])
        if start is None and _plain(heading[2].strip("#: ")) == title.casefold():
            start, level = index, len(heading[1])
    return None if start is None else _Section(lines[start][0], lines[start + 1 :])


def _has_brief(
    lines: list[tuple[int, str]], state: _Section | None, check: StopCheck
) -> bool:
    """Tell if the file has a brief with a depth that the user approved."""
    kept = None if state is None else state.value("State of the investigation")
    if kept is not None and INTAKE.match(_plain(" ".join(kept[1]))):
        return False
    depth, brief = _section(lines, "Depth"), _section(lines, "Brief")
    if depth is not None and depth.text():
        return True
    if depth is None:
        check.not_read.append(_no_section("### Depth"))
        return brief is not None and bool(brief.text())
    check.not_read.append(Note(depth.line, "The section `### Depth` is empty."))
    return brief is not None and APPROVED.search(brief.own_text()) is not None


def _check_reason(state: _Section, check: StopCheck) -> None:
    found = state.value(REASON_LINE)
    if found is None:
        text = f"The state has no line `{REASON_LINE}`."
        check.points.append(Note(state.line, text))
        return
    number, parts = found
    # A line below a correct reason can be a remark with no mark of its own.
    starts = [_plain(" ".join(parts[:end])) for end in range(1, len(parts) + 1)]
    if not any(starts):
        check.points.append(Note(number, f"The line `{REASON_LINE}` is empty."))
    elif not set(starts) & set(REASONS):
        text = f"The reason of the stop is `{_quote(' '.join(parts))}`, "
        text += f"which is not one of the four reasons: {'; '.join(REASONS)}."
        check.points.append(Note(number, text))


def _check_downloads(state: _Section, check: StopCheck) -> None:
    found = state.value(TOTAL_LINE)
    if found is None:
        text = f"The state has no line `{TOTAL_LINE}`."
        check.points.append(Note(state.line, text))
        return
    number, value = found[0], " ".join(found[1])
    sizes = list(SIZE.finditer(value))
    limit = _limit(sizes, value)
    totals = [size for size in sizes if size is not limit]
    if "no limit yet" in value.casefold():
        text = (
            f"The line `{TOTAL_LINE}` is `{_quote(value)}`: write the measured total "
        )
        check.points.append(Note(number, text + "and the limit of the brief."))
    elif not totals:
        text = f"The line `{TOTAL_LINE}` gives no total with its unit, "
        check.points.append(Note(number, text + "such as `640 MB of 2 GB`."))
    elif len(totals) > 1 or (limit is None and "no limit" not in value.casefold()):
        text = f"The line `{TOTAL_LINE}` is not in the form `640 MB of 2 GB`, "
        text += "so the command did not compare the total with the limit."
        check.not_read.append(Note(number, text))
    elif limit is not None and _bytes(totals[0]) > _bytes(limit):
        text = f"The total of the downloads is above its limit: `{_quote(value)}`."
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
    avenues = _section(lines, "Avenues")
    entries = _entries(lines, check)
    if avenues is None:
        check.not_read.append(_no_section("## Avenues"))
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
    section = _section(lines, "For the user")
    if section is None:
        check.not_read.append(_no_section("## For the user"))
    else:
        starts += [text for _, text in section.lines]
    found = {entry[1] for text in starts if (entry := ENTRY_START.match(text))}
    return None if section is None and not found else found


def _point(name: str, fields: list[str], entries: set[str] | None) -> str:
    """Give what does not agree with a stop in the line of one avenue, or no text."""
    who = f"{name} ({_plain(fields[0])})"
    state, rest = _plain(fields[1]), " | ".join(fields[2:])
    if not state:
        point = "has no state."
    elif state not in STATES:
        point = f"has the state `{_quote(fields[1])}`, which is not one of the five "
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
