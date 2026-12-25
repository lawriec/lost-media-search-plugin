"""The parts and the media of a post in HTML, for the parsers of the community sites."""

from bs4 import Tag

from lost_media_toolkit.models.threads import full_address


def one(element: Tag, selector: str) -> Tag:
    """Give the first element of a selector, or stop when the page has none."""
    found = element.select_one(selector)
    if found is None:
        raise ValueError(selector)
    return found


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
