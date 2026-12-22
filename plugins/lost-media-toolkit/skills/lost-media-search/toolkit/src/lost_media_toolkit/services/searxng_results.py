"""The results of one search: their form, the joined pages and the order."""

from typing import Any
from urllib.parse import urlsplit

from lost_media_toolkit.client import terminal
from lost_media_toolkit.services.searxng_settings import WEIGHTS

# Only one of the rows of a page can have one of these fields.
OPTIONAL_FIELDS = ("content", "publishedDate", "magnetlink")


def _with_host(rows: list[Any]) -> list[dict[str, Any]]:
    good = [row for row in rows if urlsplit(row["url"]).netloc]
    broken = [row for row in rows if row not in good]
    if broken:
        names = sorted({name for row in broken for name in row["engines"]})
        terminal.warn(
            "The list leaves out each result that has no host in its address: "
            f"{len(broken)} from {', '.join(names)}."
        )
    return good


def _key(address: str) -> str:
    """Give the part of an address that is the same in each of its usual forms."""
    return address.partition("://")[2].removeprefix("www.").rstrip("/")


def _score(page: dict[str, Any]) -> float:
    """Give the score of a page: one more engine never makes it lower.

    The score of SearXNG multiplies the weights of all engines, so there an engine
    with a low weight pulls down a page that a good engine also found.
    """
    weight = max(WEIGHTS.get(name, 1) for name in page["engines"])
    places = page["positions"]
    return weight * len(places) * sum(1 / place for place in places)


def ordered(rows: list[Any]) -> list[dict[str, Any]]:
    """Give one result for each page, with the best score first.

    SearXNG puts the results of one kind together, and it keeps two rows for a page
    when one engine gives the address with `www.` or with a last `/`.
    """
    pages: dict[str, dict[str, Any]] = {}
    for row in _with_host(rows):
        page = pages.setdefault(
            _key(row["url"]), {**row, "engines": [], "positions": []}
        )
        page["engines"] = sorted({*page["engines"], *row["engines"]})
        page["positions"] = [*page["positions"], *row["positions"]]
        page |= {name: page.get(name) or row.get(name) for name in OPTIONAL_FIELDS}
    return [
        {
            "title": page["title"],
            "url": page["url"],
            "content": page["content"] or "",
            "engines": page["engines"],
            "published": page["publishedDate"],
            "magnet": page["magnetlink"] or None,
        }
        for page in sorted(pages.values(), key=_score, reverse=True)
    ]
