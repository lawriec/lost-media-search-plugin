"""The reader of INVESTIGATION.md that names what does not agree with a stop.

The agent writes the file freely, so the reader permits another form where the meaning
is clear. It names each part that it cannot read, and it does not guess.
"""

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
AVENUE = re.compile(r"[\s|>*+_`-]*(?:\d+[.)]\s+)?[*_`]*(A\d+[a-z]?)\b[*_`]*\s*(\|)?")
FIELD_END = re.compile(r"(?<!\\)\|")
ENTRY = re.compile(r"\bU\d+\b")
ENTRY_START = re.compile(r"[\W_]*(U\d+)\b")
# "They do not read letters" tells what other people do, and not an open part.
OPEN_PART = re.compile(
    r"(?<!\bdo )(?<!\bdoes )\bnot (?:yet )?"
    r"(?:started|opened|read|measured|compared|checked|tried|in the count)\b"
    r"|\btry (?:\w+ )?again\b",
    re.IGNORECASE,
)
SIZE = (
    r"(?<![\d.,])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:[.,]\d+)?)\s*(bytes?|[kmgt]i?b)\b"
)
TOTAL = re.compile(SIZE, re.IGNORECASE)
LIMIT = re.compile(
    r"(?:/|\bof (?:the |at most |a limit of |the limit of )?|\blimit\b\D{0,12}?)\s*"
    + SIZE,
    re.IGNORECASE,
)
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

    def full(self, index: int) -> str:
        """Give a line, joined with the lines below it that are further to the right."""
        first = self.lines[index][1]
        parts = [first.strip()]
        for _, text in self.lines[index + 1 :]:
            if not text.strip() or _indent(text) <= _indent(first):
                break
            parts.append(text.strip().lstrip("-*+ "))
        return " ".join(parts)

    def value(self, label: str) -> tuple[int, str] | None:
        """Give the number and the value of a line of the state, or None."""
        words = label.replace(" of ", " (?:of|for) ")
        form = re.compile(rf"[\W_]*{words}[^\w:]*:[\s*_`]*", re.IGNORECASE)
        for index, (number, text) in enumerate(self.lines):
            if form.match(text):
                return number, form.sub("", self.full(index), count=1)
        return None


def read(path: Path) -> StopCheck:
    """Read the entry file, and name what does not agree with a stop."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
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
    return " ".join(text.split()).strip(" .*_`\"'").casefold()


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
    if kept is not None and _plain(kept[1]).startswith("intake"):
        return False
    depth = _section(lines, "Depth")
    if depth is not None:
        return bool(depth.text())
    check.not_read.append(_no_section("### Depth"))
    brief = _section(lines, "Brief")
    return brief is not None and bool(brief.text())


def _check_reason(state: _Section, check: StopCheck) -> None:
    found = state.value(REASON_LINE)
    if found is None:
        text = f"The state has no line `{REASON_LINE}`."
        check.points.append(Note(state.line, text))
        return
    number, reason = found
    if not _plain(reason):
        check.points.append(Note(number, f"The line `{REASON_LINE}` is empty."))
    elif _plain(reason) not in REASONS:
        text = f"The reason of the stop is `{_quote(reason)}`, "
        text += f"which is not one of the four reasons: {'; '.join(REASONS)}."
        check.points.append(Note(number, text))


def _check_downloads(state: _Section, check: StopCheck) -> None:
    found = state.value(TOTAL_LINE)
    if found is None:
        text = f"The state has no line `{TOTAL_LINE}`."
        check.points.append(Note(state.line, text))
        return
    number, value = found
    limit = LIMIT.search(value)
    total = TOTAL.search(LIMIT.sub(" ", value, count=1))
    if total is None:
        text = f"The line `{TOTAL_LINE}` gives no total with its unit, "
        text += "such as `640 MB of 2 GB`."
        check.points.append(Note(number, text))
    elif limit is None:
        if _size(total) > 0 and "no limit" not in value.casefold():
            text = f"The line `{TOTAL_LINE}` gives no limit, "
            text += "so the command did not compare the two."
            check.not_read.append(Note(number, text))
    elif _size(total) > _size(limit):
        text = f"The total of the downloads is above its limit: `{_quote(value)}`."
        check.points.append(Note(number, text))


def _size(found: re.Match[str]) -> float:
    """Give the bytes of a size, for example of "1,900 MB" or "1,9 GB"."""
    number, unit = found[1], found[2].casefold()
    is_thousands = re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", number)
    amount = float(number.replace(",", "" if is_thousands else "."))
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
        name, full = start[1], avenues.full(index)
        fields = [each.strip() for each in FIELD_END.split(full.lstrip("| "))]
        if start[2] is None or len(fields) < len(FORM.split("|")):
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
    who = f"{name} ({_plain(fields[1])})"
    state, rest = _plain(fields[2]), " | ".join(fields[3:])
    if not state:
        point = "has no state."
    elif state not in STATES:
        point = f"has the state `{_quote(fields[2])}`, which is not one of the five "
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
