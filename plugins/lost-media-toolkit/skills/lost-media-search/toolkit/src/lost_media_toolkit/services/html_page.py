"""The text and the links of an HTML page, in the lines that a browser shows."""

import re
import warnings
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import islice
from urllib.parse import urldefrag, urljoin

from bs4 import (
    BeautifulSoup,
    MarkupResemblesLocatorWarning,
    NavigableString,
    Tag,
    XMLParsedAsHTMLWarning,
)

NOT_TEXT = frozenset({"script", "style", "template"})
# The parser of some versions of Python gives the content of these elements as one text
# with its markup.
RAW = ("iframe", "noembed", "noframes")
FRAMES = ("frame", "iframe")
MOST_TITLE = 500
# A title with no end tag holds the rest of the page.
OPEN_TITLE = re.compile(
    r"<title\b[^<>]*>(?!(?:(?!<title\b).)*?</title)", re.IGNORECASE | re.DOTALL
)
# A terminal reads a control character as a command. The others turn the direction of
# the text around them.
UNSAFE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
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
LINKS = {
    "a": "href",
    "area": "href",
    "frame": "src",
    "iframe": "src",
    "embed": "src",
    "object": "data",
    "audio": "src",
    "video": "src",
    "source": "src",
    "param": "value",
    "meta": "content",
}
# A page with only this element sends the reader to another page.
REFRESH = re.compile(r"[\s\d.]*[;,\s]\s*url\s*=\s*['\"]?([^'\"]+)", re.IGNORECASE)
# A link with no end tag holds the rest of the page.
NAME_PARTS = 50
MOST_NAME = 200
SCRIPT = re.compile("javascript:", re.IGNORECASE)
PLAYER_PARAMETERS = frozenset({"movie", "src", "filename", "url"})


@dataclass(frozen=True)
class Page:
    """What a reader needs of an HTML page.

    `text` is the text with no title. `links` has the text of each link by its address,
    and `frames` has the address of each frame.
    """

    title: str
    text: str
    links: dict[str, str]
    frames: list[str]


def _parsed(markup: str) -> BeautifulSoup:
    with warnings.catch_warnings():
        # The input is a page of another person, and the advice is for a programmer.
        warnings.simplefilter("ignore", MarkupResemblesLocatorWarning)
        warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
        return BeautifulSoup(markup, "html.parser")


def _soup(text: str) -> BeautifulSoup:
    soup = _parsed(OPEN_TITLE.sub("", text))
    for element in soup.find_all(RAW):
        for markup in element.find_all(string=True, recursive=False):
            markup.replace_with(*list(_parsed(markup).contents))
    return soup


def one_line(text: str) -> str:
    """Give the words of a text with one space between two words."""
    return " ".join(text.split())


def _picture(element: Tag) -> str:
    """Give the `alt` text of a picture in brackets, when it has a word."""
    name = one_line(str(element.get("alt", ""))).strip("[]")
    return f" [{name}] " if any(map(str.isalnum, name)) else ""


def _parts(soup: BeautifulSoup) -> Iterator[str]:
    """Give the texts of a page, with a mark at the edges of each line and cell.

    The title is not one of them.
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
            left.append((edge, False))
            left += [(child, keeps) for child in reversed(node.contents)]
            left.append((edge + _picture(node), False))
        elif type(node) in {NavigableString, str}:
            yield str(node).replace("\n", LINE) if keeps else str(node)


def _lines(soup: BeautifulSoup) -> str:
    """Give the text in the lines that a browser shows, with a tab between two cells."""
    rows = (
        filter(None, map(one_line, row.split(CELL)))
        for row in "".join(_parts(soup)).split(LINE)
    )
    return "\n".join(filter(None, map("\t".join, rows)))


def _links(soup: BeautifulSoup, address: str) -> tuple[dict[str, str], list[str]]:
    """Give the text of each link by its address, and the address of each frame.

    A link is an `a` or `area` element, a frame, a player, an audio, a video, or the
    page of a refresh. An image, a script or a style is no link.
    """
    base = soup.find("base", href=True)
    start = address if base is None else _joined(address, str(base["href"])) or address
    named: dict[str, str] = {}
    frames: list[str] = []
    for element in soup.find_all(list(LINKS)):
        value = _address(element)
        link = None if value is None else _joined(start, value)
        if not link or SCRIPT.match(link):
            continue
        named[link] = named.get(link) or _name(element)
        if element.name in FRAMES and link not in frames:
            frames.append(link)
    return named, frames


def _address(element: Tag) -> str | None:
    value = element.get(LINKS[element.name])
    if element.name == "param":
        is_media = str(element.get("name")).lower() in PLAYER_PARAMETERS
        value = value if is_media else None
    elif element.name == "meta":
        is_refresh = str(element.get("http-equiv")).lower() == "refresh"
        found = REFRESH.match(str(value)) if is_refresh else None
        value = found and found[1]
    return None if value is None else str(value)


def _name(link: Tag) -> str:
    """Give the text of a link, or of its pictures, or else the name that it has."""
    texts, pictures = [], []
    # The library finds the end of a link before it gives the first part of it. For many
    # links with no end tag, this needs minutes, so the loop follows the parts itself.
    inside = {id(link)}
    for part in islice(link.next_elements, NAME_PARTS):
        if id(part.parent) not in inside or getattr(part, "name", None) == "a":
            break
        inside.add(id(part))
        if isinstance(part, Tag):
            pictures.append(str(part.get("alt", "")))
        elif type(part) is NavigableString:
            texts.append(part)
    own = ("title", "alt", "name") if link.name in FRAMES else ("title", "alt")
    names = ("".join(texts), " ".join(pictures), *(str(link.get(n, "")) for n in own))
    return next(filter(None, map(one_line, names)), "")[:MOST_NAME]


def _joined(start: str, link: str) -> str | None:
    try:
        return urldefrag(urljoin(start, link.strip()))[0]
    except ValueError:
        return None


def read(text: str, address: str = "") -> Page:
    """Read an HTML page. With no `address` of the page, a relative link stays so."""
    # An old page of a Macintosh has only CR at the end of a line.
    soup = _soup(text.replace("\r\n", "\n").replace("\r", "\n"))
    title = (
        ""
        if soup.title is None
        else one_line(UNSAFE.sub(" ", soup.title.get_text()))[:MOST_TITLE]
    )
    named, frames = _links(soup, address)
    return Page(title, _lines(soup), named, frames)
