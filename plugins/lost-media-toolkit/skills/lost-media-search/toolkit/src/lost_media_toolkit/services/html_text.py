"""The text of an HTML element in the lines that a browser shows."""

import re
from collections.abc import Iterator

from bs4 import NavigableString, Tag

NOT_TEXT = frozenset({"script", "style", "template"})
CELLS = frozenset({"td", "th"})
# Each of these elements starts a new line, and so does the text after it.
BLOCKS = re.compile(
    "address|article|aside|blockquote|br|caption|center|dd|details|dialog|dir|div|dl|dt"
    "|fieldset|figcaption|figure|footer|form|h[1-6]|header|hr|iframe|legend|li|listing"
    "|main|marquee|menu|nav|noembed|noframes|noscript|ol|optgroup|option|p|plaintext"
    "|pre|section|select|summary|table|textarea|title|tr|ul|xmp"
)
KEEP_LINES = frozenset({"listing", "plaintext", "pre", "textarea", "xmp"})
# ASCII has these two characters for this job, and the text of a page does not use them.
LINE, CELL = "\x1e", "\x1f"
EMPTY_LINES = re.compile(r"\n{3,}")


def one_line(text: str) -> str:
    """Give the words of a text with one space between two words."""
    return " ".join(text.split())


def _picture(element: Tag) -> str:
    """Give the `alt` text of a picture in brackets, when it has a word."""
    name = one_line(str(element.get("alt", ""))).strip("[]")
    return f" [{name}] " if any(map(str.isalnum, name)) else ""


def parts(soup: Tag, *, pictures: bool = True) -> Iterator[str]:
    """Give the texts of an element, with a mark at the edges of each line and cell.

    The title of a page is not one of them. With `pictures`, the `alt` text is.
    Broken HTML can be thousands of elements deep, so the function does not call itself.
    """
    title = soup.title
    left: list[tuple[object, bool]] = [(soup, False)]
    while left:
        node, keeps = left.pop()
        if isinstance(node, Tag):
            if node.name in NOT_TEXT or node is title:
                continue
            keeps = keeps or node.name in KEEP_LINES
            edge = LINE if BLOCKS.fullmatch(node.name) else ""
            if node.name in CELLS:
                edge = CELL
            left.append(("" if node.name == "br" else edge, False))
            left += [(child, keeps) for child in reversed(node.contents)]
            left.append((edge + (_picture(node) if pictures else ""), False))
        elif type(node) in {NavigableString, str}:
            yield str(node).replace("\n", LINE) if keeps else str(node)


def lines(texts: Iterator[str]) -> Iterator[str]:
    """Give the lines that a browser shows, with a tab between two cells."""
    for row in "".join(texts).split(LINE):
        yield "\t".join(filter(None, map(one_line, row.split(CELL))))


def text_of(element: Tag) -> str:
    """Give the text of an element, with at most one empty line between two lines."""
    text = "\n".join(lines(parts(element, pictures=False)))
    return EMPTY_LINES.sub("\n\n", text).strip()
