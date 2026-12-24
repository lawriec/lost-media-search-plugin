"""The answers of the torrent indexes: one reader for each form.

Each reader gives the rows of one answer. It raises one of `BAD_FORM` when the answer
does not have the usual form.
"""

import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
from itertools import batched
from urllib.parse import parse_qs, quote, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup, Tag
from defusedxml import ElementTree

from lost_media_toolkit.client import http

BITSEARCH = "https://bitsearch.eu"
FILEMOOD = "https://filemood.com"
HASH_CHARACTERS = 40
INFO_HASH = re.compile(r"[0-9a-f]{40}")
SIZE = re.compile(r"([\d,]+(?:\.(\d+))?)\s*([KMGT]?)i?B", re.IGNORECASE)
POWERS = {"": 0, "K": 1, "M": 2, "G": 3, "T": 4}
DECIMAL, BINARY = 1000, 1024
US_DATE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
NYAA = "{https://nyaa.si/xmlns/nyaa}"
BITSEARCH_TOTAL = re.compile(r"Found\s+([\d,]+)\s+results?")
FILEMOOD_TOTAL = re.compile(r"Showing results \d+ to \d+ of about ([\d,]+)")
FILEMOOD_FILES = re.compile(r"of ([\d,]+) total files")
BAD_FORM = (
    AttributeError,
    LookupError,
    OSError,
    OverflowError,
    TypeError,
    ValueError,
    ElementTree.ParseError,
)


@dataclass(frozen=True)
class Size:
    """A size in bytes. `step` is the value of its last digit, and 1 is exact."""

    count: int
    step: float = 1


@dataclass(frozen=True)
class Row:
    """One torrent in the answer of one index. None is a value that it does not give."""

    infohash: str
    name: str
    page: str
    size: Size | None = None
    file_count: int | None = None
    seeders: int | None = None
    leechers: int | None = None
    date: str | None = None
    matched_files: list[str] = field(default_factory=list)
    torrent_url: str | None = None
    trackers: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Listing:
    """One page of an index: its torrents, and how many the index has in all."""

    rows: list[Row]
    total: int | None = None


def _size(text: str, unit: int) -> Size | None:
    """Read a size such as `284.19 MB`, whose units are powers of `unit`."""
    found = SIZE.fullmatch(text.strip())
    if found is None:
        return None
    number, decimals, letter = found.groups()
    scale = unit ** POWERS[letter.upper()]
    count = round(float(number.replace(",", "")) * scale)
    return Size(count, max(1, scale / 10 ** len(decimals or "")))


def _number(text: str) -> int:
    return int(text.replace(",", ""))


def _day(text: str) -> str:
    """Give the day of a date in the form of an e-mail."""
    return parsedate_to_datetime(text).date().isoformat()


def _us_day(text: str) -> str | None:
    """Give the day of a date in the form month, day, year, or None for other text."""
    found = US_DATE.fullmatch(text)
    if found is None:
        return None
    month, day, year = map(int, found.groups())
    return date(year, month, day).isoformat()


def piratebay(response: httpx.Response) -> Listing:
    """Read the JSON of The Pirate Bay."""
    rows = http.json_body(response)
    if not isinstance(rows, list):
        message = "the answer is not a list."
        raise TypeError(message)
    listed = [
        Row(
            infohash=row["info_hash"].lower(),
            name=row["name"],
            page=f"https://thepiratebay.org/description.php?id={row['id']}",
            size=Size(int(row["size"])),
            file_count=int(row["num_files"]) or None,
            seeders=int(row["seeders"]),
            leechers=int(row["leechers"]),
            date=datetime.fromtimestamp(int(row["added"]), UTC).date().isoformat(),
        )
        for row in rows
        # An answer with no result has one false row, with the ID 0.
        if row["id"] != "0"
    ]
    return Listing(listed)


def _feed(response: httpx.Response) -> list[dict[str, str]]:
    """Give the fields of each item of an RSS answer."""
    root = ElementTree.fromstring(response.content)
    if root.tag != "rss":
        message = "the answer is not RSS."
        raise ValueError(message)
    return [
        {child.tag: (child.text or "").strip() for child in item}
        for item in root.iter("item")
    ]


def _of_magnet(link: str) -> tuple[str, list[str]]:
    """Give the info hash and the trackers of a magnet link."""
    query = parse_qs(urlsplit(link).query)
    topics = [topic.removeprefix("urn:btih:").lower() for topic in query["xt"]]
    # A torrent of version 2 alone has a topic of another form.
    infohash = next((topic for topic in topics if INFO_HASH.fullmatch(topic)), "")
    return infohash, query.get("tr", [])


def bt4g(response: httpx.Response) -> Listing:
    """Read the RSS of BT4G, which gives a magnet link and no seeds."""
    rows = []
    for item in _feed(response):
        infohash, trackers = _of_magnet(item["link"])
        # The description has the name, the size, the kind and the hash.
        size = item["description"].split("<br>")[-3]
        rows.append(
            Row(
                infohash=infohash,
                name=item["title"],
                page=item["guid"],
                size=_size(size, BINARY),
                date=_day(item["pubDate"]),
                trackers=trackers,
            )
        )
    return Listing(rows)


def nyaa(response: httpx.Response) -> Listing:
    """Read the RSS of Nyaa."""
    rows = [
        Row(
            infohash=item[f"{NYAA}infoHash"].lower(),
            name=item["title"],
            page=item["guid"],
            size=_size(item[f"{NYAA}size"], BINARY),
            seeders=int(item[f"{NYAA}seeders"]),
            leechers=int(item[f"{NYAA}leechers"]),
            date=_day(item["pubDate"]),
            torrent_url=item["link"],
        )
        for item in _feed(response)
    ]
    return Listing(rows)


def _part(tag: Tag, selector: str) -> Tag:
    """Give a part that each result of the page has."""
    part = tag.select_one(selector)
    if part is None:
        message = f"a result has no {selector}."
        raise ValueError(message)
    return part


def _text(tag: Tag) -> str:
    return " ".join(tag.get_text().split())


def _results(
    response: httpx.Response, total: re.Pattern[str], selector: str
) -> tuple[list[Tag], int]:
    """Give the results of an HTML page, and how many its text says there are.

    A page with no such text, or with a number and no results, has another form. It
    does not show that the index has no torrent.
    """
    soup = BeautifulSoup(response.text, "html.parser")
    found = total.search(_text(soup))
    results = soup.select(selector)
    if found is None or (_number(found[1]) and not results):
        message = "the page has no list of results."
        raise ValueError(message)
    return list(results), _number(found[1])


def _file_url(path: str) -> str:
    """Give the address of a .torrent file, whose path can hold spaces and brackets."""
    return urljoin(BITSEARCH, quote(path, safe="/?=&%"))


def bitsearch(response: httpx.Response) -> Listing:
    """Read the page of Bitsearch."""
    rows = []
    cards, count = _results(response, BITSEARCH_TOTAL, ".torrent-result-card")
    for card in cards:
        title = _part(card, "h3 a")
        # Each result has two equal magnet links.
        magnet = str(_part(card, 'a[href^="magnet:"]')["href"])
        infohash, trackers = _of_magnet(magnet)
        facts = list(_part(card, ".torrent-result-meta").stripped_strings)
        sizes = [size for size in (_size(fact, BINARY) for fact in facts) if size]
        file = card.select_one('a[href^="/download/torrent/"]')
        rows.append(
            Row(
                infohash=infohash,
                name=_text(title),
                page=urljoin(BITSEARCH, str(title["href"])),
                size=next(iter(sizes), None),
                seeders=_number(_text(_part(card, "[data-swarm-field=seeders]"))),
                leechers=_number(_text(_part(card, "[data-swarm-field=leechers]"))),
                date=next(filter(None, map(_us_day, facts)), None),
                torrent_url=None if file is None else _file_url(str(file["href"])),
                trackers=trackers,
            )
        )
    return Listing(rows, count)


def filemood(response: httpx.Response) -> Listing:
    """Read the page of Filemood, which searches the files inside a torrent."""
    rows = []
    tables, count = _results(response, FILEMOOD_TOTAL, "#result-main-center table")
    # The table after the one of a torrent has the files whose names match.
    for torrent, files in batched(tables, 2, strict=True):
        title = _part(torrent, ".dn-title a")
        page = urljoin(FILEMOOD, str(title["href"]))
        seeders, leechers = _text(_part(torrent, ".dn-status")).split("/")
        total = FILEMOOD_FILES.search(_text(files))
        rows.append(
            Row(
                infohash=page.removesuffix(".html")[-HASH_CHARACTERS:].lower(),
                name=_text(title),
                page=page,
                size=_size(_text(_part(torrent, ".dn-size")), DECIMAL),
                file_count=_number(total[1]) if total else None,
                seeders=_number(seeders),
                leechers=_number(leechers),
                matched_files=[
                    _text(name).lstrip("/") for name in files.select(".subfiledir")
                ],
            )
        )
    return Listing(rows, count)
