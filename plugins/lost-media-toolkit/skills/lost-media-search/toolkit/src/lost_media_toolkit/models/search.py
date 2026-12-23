"""A web search: the query, one row of a result, and what a search service found."""

import re
from dataclasses import dataclass, field

WEB, IMAGES, VIDEOS, PODCASTS, NEWS = "web", "images", "videos", "podcasts", "news"
KINDS = (WEB, IMAGES, VIDEOS, PODCASTS, NEWS)
# The kind of a row that is a channel or a show, and not one video or episode.
CHANNEL = "channel"

COMMON = ("title", "url", "snippet", "date", "language")
FIELDS = {
    WEB: COMMON,
    NEWS: COMMON,
    IMAGES: ("title", "url", "date", "language", "image"),
    VIDEOS: (*COMMON, "duration", "channel", "views"),
    PODCASTS: (*COMMON, "duration"),
    CHANNEL: ("title", "url", "date"),
}

PHRASE = re.compile(r'"[^"]*"')
REMOVED_PHRASE = re.compile(r'(?<!\S)-"[^"]*"')
REMOVED_GROUP = re.compile(r"(?<!\S)-\([^)]*\)")
OPERATOR = re.compile(
    r"(?<![\w-])(site|before|after|inurl|intitle):(?=\S)", re.IGNORECASE
)


@dataclass(frozen=True)
class Query:
    """One search. `sites` holds the hosts of a set of sites."""

    text: str
    kind: str = WEB
    region: str | None = None
    page: int = 1
    sites: tuple[str, ...] = ()

    @property
    def has_phrase(self) -> bool:
        """Tell if the query has an exact phrase in quotation marks."""
        kept = REMOVED_PHRASE.sub("", REMOVED_GROUP.sub("", self.text))
        return any(match.strip('" ') for match in PHRASE.findall(kept))

    @property
    def operators(self) -> set[str]:
        """Give each operator with a value, apart from the ones that remove pages."""
        words = REMOVED_GROUP.sub("", PHRASE.sub('""', self.text))
        return {name.lower() for name in OPERATOR.findall(words)}


@dataclass(frozen=True)
class Row:
    """One page that a search found. `kind` tells which of `FIELDS` it has.

    `facts` holds the fields that only some kinds or some pages have.
    """

    kind: str
    title: str
    url: str
    snippet: str | None = None
    date: str | None = None
    facts: dict[str, object] = field(default_factory=dict)

    def as_dict(self) -> dict[str, object]:
        """Give the fields of this kind of row for the JSON result."""
        known = {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "date": self.date,
            **self.facts,
        }
        return {name: known.get(name) for name in FIELDS[self.kind]}


@dataclass(frozen=True)
class Found:
    """What a service found: the main list, and the other groups of the answer."""

    service: str
    results: list[Row] = field(default_factory=list)
    videos: list[Row] = field(default_factory=list)
    archived: list[Row] = field(default_factory=list)
    channels: list[Row] = field(default_factory=list)
