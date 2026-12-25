"""The text and the media of a post in HTML, for the parsers of the community sites."""

import re

from bs4 import Tag

from lost_media_toolkit.models.threads import full_address

BLOCKS = ("div", "p", "li", "ul", "ol", "blockquote", "h1", "h2", "h3", "tr", "table")


def one(element: Tag, selector: str) -> Tag:
    """Give the first element of a selector, or stop when the page has none."""
    found = element.select_one(selector)
    if found is None:
        raise ValueError(selector)
    return found


def text_of(element: Tag) -> str:
    """Give the text of an element, with the line ends that a person sees."""
    for each in element.find_all("br"):
        each.replace_with("\n")
    for each in element.find_all(BLOCKS):
        each.insert_before("\n")
        each.append("\n")
    lines = (" ".join(line.split()) for line in element.get_text().splitlines())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def media_of(
    element: Tag, home: str, *, without: str | None = None
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Give the links and the pictures of a text. A video is also a link.

    `home` is the address of the site. A picture with `without` in its address is a
    part of the site, such as a smiley.
    """
    links = [str(each["href"]) for each in element.select("a[href]")]
    links += [str(each["src"]) for each in element.select("iframe[src]")]
    images = [str(each["src"]) for each in element.select("img[src]")]
    pictures = [each for each in images if without is None or without not in each]
    return _full(home, links), _full(home, pictures)


def _full(home: str, addresses: list[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(full_address(home, each) for each in addresses))
