"""The list of Common Crawl crawls, and the choice and the order of the crawls."""

import json
from dataclasses import dataclass
from datetime import datetime
from importlib import resources

from lost_media_toolkit.client import http, state, terminal
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
)

COLLINFO_URL = "https://index.commoncrawl.org/collinfo.json"
INDEX_HOST = "index.commoncrawl.org"
CACHE_NAME = "collinfo.json"
CACHE_AGE = 7 * 24 * 3600
FIRST_WITH_LANGUAGES = "CC-MAIN-2018-34"
DIGITS = 14


@dataclass(frozen=True)
class Crawl:
    """One crawl: its ID, and the timestamps of its first and its last capture."""

    id: str
    first: str
    last: str

    @property
    def has_languages(self) -> bool:
        """Tell if the index of the crawl has the field for the languages."""
        return self.id >= FIRST_WITH_LANGUAGES

    def overlaps(self, since: str | None, until: str | None) -> bool:
        """Tell if the crawl has a part in the period of two timestamps."""
        return (since is None or self.last >= since.ljust(DIGITS, "0")) and (
            until is None or self.first <= until.ljust(DIGITS, "9")
        )


def _bad_list(detail: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"{INDEX_HOST} gave an answer that the command cannot read: {detail}.",
        not_done="the command got no list of crawls from this request.",
        next_step="try again later.",
        code="bad_answer",
    )


def _crawl(entry: object) -> Crawl:
    if not isinstance(entry, dict):
        detail = "a crawl is not an object"
        raise _bad_list(detail)
    crawl_id, *times = (entry.get(key) for key in ("id", "from", "to"))
    try:
        first, last = (
            datetime.fromisoformat(str(time)).strftime("%Y%m%d%H%M%S") for time in times
        )
    except ValueError as error:
        detail = "a crawl has no dates"
        raise _bad_list(detail) from error
    if not isinstance(crawl_id, str):
        detail = "a crawl has no ID"
        raise _bad_list(detail)
    return Crawl(crawl_id, first, last)


def parse(content: bytes) -> list[Crawl]:
    """Read the content of `collinfo.json`, and give each crawl, the oldest first."""
    try:
        data = json.loads(content)
    except ValueError as error:
        detail = "the list of crawls is not JSON"
        raise _bad_list(detail) from error
    if not isinstance(data, list) or not data:
        detail = "the list of crawls is empty"
        raise _bad_list(detail)
    return sorted((_crawl(entry) for entry in data), key=lambda crawl: crawl.first)


def every_crawl(client: http.Client) -> list[Crawl]:
    """Give each crawl, the oldest first.

    The sources, in order, are a cached file of less than 7 days, the server, an
    older cached file, and the copy in the toolkit. A warning names the last two.
    """
    cached = _cached(CACHE_AGE)
    if cached is not None:
        return cached
    try:
        response = http.check_ok(client.get(COLLINFO_URL))
        found = parse(response.content)
    except (NetworkBlockedError, RateLimitedError, ServiceFailedError) as error:
        old = _cached(float("inf"))
        found = parse(_copy()) if old is None else old
        terminal.warn(
            f"the list of crawls comes from "
            f"{'the copy in the toolkit' if old is None else 'an old cached file'}, "
            f"and its newest crawl is {found[-1].id} of {day(found[-1].last)}: "
            f"{error.message}"
        )
        return found
    state.write_cache(CACHE_NAME, response.content)
    return found


def _cached(max_age: float) -> list[Crawl] | None:
    """Read the cached file, or give None when it is missing, too old or damaged."""
    content = state.read_cache(CACHE_NAME, max_age)
    if content is None:
        return None
    try:
        return parse(content)
    except ServiceFailedError:
        return None


def _copy() -> bytes:
    package = resources.files("lost_media_toolkit")
    return package.joinpath("data", "collinfo.json").read_bytes()


def day(timestamp: str) -> str:
    """Give the day of a timestamp as YYYY-MM-DD."""
    return f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"


def named(every: list[Crawl], ids: tuple[str, ...]) -> list[Crawl]:
    """Give the crawls that the user named, or stop at an ID that does not exist."""
    known = {crawl.id: crawl for crawl in every}
    unknown = [crawl_id for crawl_id in ids if crawl_id not in known]
    if unknown:
        year = unknown[0].removeprefix("CC-MAIN-")[:4]
        near = [crawl.id for crawl in every if crawl.first[:4] == year]
        hint = (
            f"the crawls of {year} are {', '.join(near)}."
            if near
            else f"the crawls are from {every[0].id} to {every[-1].id}."
        )
        message = f"Common Crawl has no crawl {', '.join(unknown)}."
        raise InvalidInputError(
            message,
            not_done="the command read no index.",
            next_step=f"{hint} `lmt archive crawls` gives each ID.",
        )
    return [crawl for crawl in every if crawl.id in ids]


def by_year(crawls: list[Crawl]) -> tuple[list[Crawl], int]:
    """Put the first crawl of each year in front, and tell how many these are.

    The others follow, the oldest first.
    """
    first_of_year: dict[str, Crawl] = {}
    for crawl in crawls:
        first_of_year.setdefault(crawl.first[:4], crawl)
    first = list(first_of_year.values())
    return [*first, *(crawl for crawl in crawls if crawl not in first)], len(first)
