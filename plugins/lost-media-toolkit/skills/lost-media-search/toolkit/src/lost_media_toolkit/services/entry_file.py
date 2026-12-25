"""The sections and the lines of INVESTIGATION.md, for a reader that is tolerant.

The agent writes the file freely, so a line can have the marks of a list, a table, a
heading or a checkbox, and it can continue on the next line.
"""

import codecs
import itertools
import re
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import override

MAX_QUOTE = 160

COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
HEADING = re.compile(r" {0,3}(#{2,6})\s+(.+)")
# The marks of a list, a table, a heading or a checkbox can stand before a name.
# A long row of marks starts no item, and it must not cost much time.
MARKS = r"[\W_]{0,60}(?:x\][\W_]{0,20})?(?:\d{1,9}[.)|\s]\s{0,20})?[\W_]{0,20}"
AVENUE = re.compile(MARKS + r"(?:avenue\s+)?(A\d+[a-z]?)\b[^\w|]*(\|)?", re.IGNORECASE)
ENTRY_START = re.compile(
    MARKS + r"(?:possible breakthrough\W*)?(U\d+)\b", re.IGNORECASE
)
ENTRY_NAME = re.compile(r"\bU\d+\b")
FIELD_END = re.compile(r"(?<!\\)\|")
NEW_ITEM = re.compile(r"\s*(?:[-*+•#|]|\d+[.)]\s)")
LABEL = re.compile(r"\s*[\w ()]{1,40}:(?:\s|$)")


@dataclass(frozen=True)
class Note:
    """A text about one line of the file, or about a part that is not there."""

    line: int | None
    text: str

    @override
    def __str__(self) -> str:
        """Give the text with its line, as the plain text of the command shows it."""
        return self.text if self.line is None else f"line {self.line}: {self.text}"


@dataclass(frozen=True)
class Section:
    """The lines of a section with their numbers, after its heading."""

    line: int
    lines: list[tuple[int, str]]

    def text(self, *, headings: bool = False) -> str:
        """Give the text with no empty line, and with no heading by default."""
        return "\n".join(
            text
            for _, text in self.lines
            if text.strip() and (headings or not HEADING.match(text))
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


@dataclass(frozen=True)
class Item:
    """One open lead or entry: its line, its name, its fields and its full text.

    `seems_closed` tells that a word calls it closed in a form that is not clear.
    """

    line: int
    name: str
    fields: list[str]
    text: str
    seems_closed: bool = False

    def shown(self) -> Note:
        """Give the start of the item and its last field, which is the next action."""
        *kept, last = self.fields
        shown = [quote(" | ".join(kept)), quote(last)]
        text = " | ".join([self.name, *(each for each in shown if each)])
        return Note(self.line, text)


def _indent(text: str) -> int:
    return len(text) - len(text.lstrip())


def plain(text: str) -> str:
    """Give a text for a comparison: small letters, with no marks around it."""
    return " ".join(text.split()).strip(" .|*_`\"'“”").casefold()


def quote(text: str) -> str:
    """Give the start of a long text, for a line of the result."""
    return textwrap.shorten(text, MAX_QUOTE, placeholder=" ...")


def no_section(heading: str) -> Note:
    """Give the note for a section that is not in the file."""
    return Note(None, f"The file has no section `{heading}`.")


def numbered_lines(path: Path) -> list[tuple[int, str]]:
    """Give the lines of the file with their numbers, and with no comment."""
    data = path.read_bytes()
    is_utf_16 = data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    text = data.decode("utf-16" if is_utf_16 else "utf-8-sig", errors="replace")
    shown = COMMENT.sub(lambda note: "\n" * note[0].count("\n"), text)
    # Other characters, such as a form feed, end no line in an editor.
    return list(enumerate(re.split(r"\r\n|\r|\n", shown), 1))


def section(lines: list[tuple[int, str]], title: str) -> Section | None:
    """Give the section with this title, up to the next heading of its level."""
    start, level = None, 0
    for index, (_, text) in enumerate(lines):
        heading = HEADING.match(text)
        if heading is None:
            continue
        if start is not None and len(heading[1]) <= level:
            return Section(lines[start][0], lines[start + 1 : index])
        if start is None and plain(heading[2].strip("#: ")) == title.casefold():
            start, level = index, len(heading[1])
    return None if start is None else Section(lines[start][0], lines[start + 1 :])
