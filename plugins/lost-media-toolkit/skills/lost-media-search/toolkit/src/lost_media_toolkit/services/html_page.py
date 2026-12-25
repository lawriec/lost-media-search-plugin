"""The text and the links of an HTML page, in the lines that a browser shows."""

import re
import warnings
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

from lost_media_toolkit.models.clean_text import UNSAFE
from lost_media_toolkit.services.html_text import lines, one_line, parts

# The parser of some versions of Python gives the content of these elements as one text
# with its markup.
RAW = ("iframe", "noembed", "noframes")
FRAMES = ("frame", "iframe")
MOST_TITLE = 500
# A title with no end tag holds the rest of the page.
OPEN_TITLE = re.compile(
    r"<title\b[^<>]*>(?!(?:(?!<title\b).)*?</title)", re.IGNORECASE | re.DOTALL
)
WRONG_BREAK = re.compile(r"</br\s*>", re.IGNORECASE)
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
# An address that is no other page: a script, an empty page or the data itself.
NO_PAGE = re.compile("javascript:|about:|data:", re.IGNORECASE)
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
    # The parser drops an end tag with no start, and a browser reads this one as `<br>`.
    soup = _parsed(WRONG_BREAK.sub("<br>", OPEN_TITLE.sub("", text)))
    left = soup.find_all(RAW)
    while left:
        for markup in left.pop().find_all(string=True, recursive=False):
            inside = _parsed(markup)
            left += inside.find_all(RAW)
            markup.replace_with(*list(inside.contents))
    return soup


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
        link = "" if value is None else _joined(start, value) or ""
        if not link or NO_PAGE.match(link):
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
        # Many spaces would need much time.
        text = one_line(str(value))
        found = REFRESH.match(text) if is_refresh else None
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
    text = "\n".join(filter(None, lines(parts(soup))))
    return Page(title, text, named, frames)
