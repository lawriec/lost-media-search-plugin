"""The list of Common Crawl crawls, and the choice of crawls by ID or by year."""

import json
from dataclasses import dataclass

from lost_media_toolkit.client import http, state
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError

COLLINFO_URL = "https://index.commoncrawl.org/collinfo.json"
INDEX_HOST = "index.commoncrawl.org"
CACHE_NAME = "collinfo.json"
CACHE_AGE = 7 * 24 * 3600


@dataclass(frozen=True)
class Crawl:
    """One crawl: its ID, the URL of its index, and its first and last year."""

    id: str
    api: str
    first: str
    last: str

    def overlaps(self, since: int | None, until: int | None) -> bool:
        """Tell if the crawl has a capture date in the range of years."""
        return (since is None or int(self.last[:4]) >= since) and (
            until is None or int(self.first[:4]) <= until
        )


def _bad_answer(host: str, detail: str) -> ServiceFailedError:
    return ServiceFailedError(
        f"{host} gave an answer that the command cannot read: {detail}.",
        not_done="the command got no data from this request.",
        next_step="try again later.",
        code="bad_answer",
    )


def _crawl(entry: object) -> Crawl:
    if not isinstance(entry, dict):
        detail = "a crawl is not an object"
        raise _bad_answer(INDEX_HOST, detail)
    values = [entry.get(key) for key in ("id", "cdx-api", "from", "to")]
    if not all(isinstance(value, str) for value in values):
        detail = "a crawl has no ID or dates"
        raise _bad_answer(INDEX_HOST, detail)
    return Crawl(*(str(value) for value in values))


def crawls(client: http.Client) -> list[Crawl]:
    """Give each crawl, the oldest first.

    The list comes from a cache that is read again after 7 days.
    """
    cached = state.read_cache(CACHE_NAME, CACHE_AGE)
    response = None
    if cached is None:
        response = client.get(COLLINFO_URL)
        data = http.json_body(response)
    else:
        data = json.loads(cached)
    if not isinstance(data, list) or not data:
        detail = "the list of crawls is empty"
        raise _bad_answer(INDEX_HOST, detail)
    every = sorted((_crawl(entry) for entry in data), key=lambda crawl: crawl.first)
    if response is not None:
        state.write_cache(CACHE_NAME, response.content)
    return every


def _usage(message: str, next_step: str) -> InvalidInputError:
    return InvalidInputError(
        message, not_done="the command sent no index query.", next_step=next_step
    )


def select(
    every: list[Crawl], ids: tuple[str, ...], since: int | None, until: int | None
) -> list[Crawl]:
    """Give the crawls that the user named, or else the crawls in the range of years."""
    if ids:
        known = {crawl.id for crawl in every}
        unknown = [crawl_id for crawl_id in ids if crawl_id not in known]
        if unknown:
            message = f"Common Crawl has no crawl {', '.join(unknown)}."
            hint = f"give an ID from {COLLINFO_URL}, for example {every[0].id}."
            raise _usage(message, hint)
        return [crawl for crawl in every if crawl.id in ids]
    chosen = [crawl for crawl in every if crawl.overlaps(since, until)]
    if not chosen:
        first, last = since or "the start", until or "now"
        message = f"Common Crawl has no crawl from {first} to {last}."
        hint = f"the crawls are from {every[0].first[:4]} to {every[-1].last[:4]}."
        raise _usage(message, hint)
    return chosen
