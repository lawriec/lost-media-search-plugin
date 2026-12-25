"""The torrent indexes: one question to each index, and the join by info hash.

The module sends nothing to a swarm, and it does not need libtorrent.
"""

from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from itertools import zip_longest
from typing import Any
from urllib.parse import quote, quote_plus

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    InvalidInputError,
    NetworkBlockedError,
    Partial,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem
from lost_media_toolkit.services import torrent_rows
from lost_media_toolkit.services.torrent_rows import (
    BAD_FORM,
    BITSEARCH,
    FILEMOOD,
    INFO_HASH,
    Listing,
    Row,
)

REFUSALS = (ServiceRefusedError, RateLimitedError)
CHECK_WORDS = "sintel"
# Bitsearch and Filemood give this number of torrents on a full page.
PAGE_ROWS = 20
MOST_PAGES = 10
INSTEAD = (
    "Search with `lmt search`, or open the search pages that `lmt torrent search` "
    "names in a browser."
)


@dataclass(frozen=True)
class Index:
    """One index: its request, the reader of its answer, and its search page.

    `turn` gives the parameters of page 2 and later. It is None for an index that gives
    the same rows again.
    """

    name: str
    url: str
    params: Mapping[str, str]
    read: Callable[[httpx.Response], Listing]
    page: str
    turn: Callable[[int], Mapping[str, str]] | None = None


@dataclass(frozen=True)
class Answer:
    """What one index gave: its rows, or the error that stopped it.

    `total` is the number of torrents that the index says it has, and `pages` is how
    many of its pages the command read. `stopped` is the error of page 2 or later.
    """

    index: str
    link: str
    rows: list[Row] = field(default_factory=list)
    error: ToolkitError | None = None
    total: int | None = None
    pages: int = 0
    stopped: ToolkitError | None = None

    @property
    def more(self) -> bool | None:
        """Tell if the index has pages that the command did not read."""
        return None if self.total is None else self.pages * PAGE_ROWS < self.total

    @property
    def state(self) -> str:
        """Give `ok`, `empty`, `refused` or `failed`."""
        if self.error is None:
            return "ok" if self.rows else "empty"
        return "refused" if isinstance(self.error, REFUSALS) else "failed"

    def as_dict(self) -> dict[str, Any]:
        """Give the fields of the index for the result of the command."""
        problem = self.error or self.stopped
        return {
            "name": self.index,
            "state": self.state,
            "count": len(self.rows),
            "total": self.total,
            "more": self.more,
            "reason": None if problem is None else problem.message,
            "search_url": self.link,
        }


INDEXES = {
    index.name: index
    for index in (
        Index(
            "piratebay",
            "https://apibay.org/q.php",
            {"cat": "0"},
            torrent_rows.piratebay,
            "https://thepiratebay.org/search.php?q=",
        ),
        Index(
            "bt4g",
            "https://bt4gprx.com/search",
            {"page": "rss"},
            torrent_rows.bt4g,
            "https://bt4gprx.com/search?q=",
        ),
        Index(
            "bitsearch",
            f"{BITSEARCH}/search",
            {},
            torrent_rows.bitsearch,
            f"{BITSEARCH}/search?q=",
            lambda number: {"page": str(number)},
        ),
        Index(
            "nyaa",
            "https://nyaa.si/",
            {"page": "rss"},
            torrent_rows.nyaa,
            "https://nyaa.si/?q=",
        ),
        Index(
            "filemood",
            f"{FILEMOOD}/result",
            {},
            torrent_rows.filemood,
            f"{FILEMOOD}/result?q=",
            lambda number: {"f": str(PAGE_ROWS * (number - 1))},
        ),
    )
}


def _read(index: Index, response: httpx.Response) -> Listing:
    """Give one page of an index, or stop when it does not have the usual form."""
    http.check_ok(response)
    try:
        found = index.read(response)
    except BAD_FORM as error:
        raise _bad_form(index, f"{type(error).__name__}: {error}") from error
    rows = [row for row in found.rows if INFO_HASH.fullmatch(row.infohash)]
    if found.rows and not rows:
        raise _bad_form(index, "no row has an info hash.")
    return replace(found, rows=rows)


def _bad_form(index: Index, detail: str) -> ServiceFailedError:
    message = f"{index.name} gave an answer that the toolkit cannot read: {detail}"
    return ServiceFailedError(
        message,
        not_done="the command got no torrents from this index.",
        next_step="open its search page.",
        code="bad_answer",
    )


def _same_page(index: Index, number: int) -> ServiceFailedError:
    return ServiceFailedError(
        f"page {number} of {index.name} has only torrents of the pages before it.",
        not_done="the command read no more pages of this index.",
        next_step="open its search page.",
        code="bad_answer",
    )


def _ask(index: Index, words: str, most: int, *, probe: bool) -> Answer:
    """Ask one index for its pages, up to `most` of them or to its last one."""
    answer = Answer(index.name, f"{index.page}{quote_plus(words)}")
    with http.Client(probe=probe) as client:
        for number in range(1, most + 1 if index.turn else 2):
            turn = index.turn(number) if index.turn and number > 1 else {}
            try:
                response = client.get(
                    index.url, params={**index.params, "q": words, **turn}
                )
                page = _read(index, response)
                if number > 1 and not page.rows:
                    raise _bad_form(index, "a later page has no torrents.")
            except (ServiceFailedError, RateLimitedError, NetworkBlockedError) as error:
                return _failed(answer, error)
            # A list that changes between two requests can give one torrent again.
            rows = {row.infohash: row for row in [*answer.rows, *page.rows]}
            if number > 1 and len(rows) == len(answer.rows):
                return _failed(answer, _same_page(index, number))
            answer = replace(
                answer, rows=list(rows.values()), total=page.total, pages=number
            )
            if answer.more is not True:
                break
    return answer


def _failed(answer: Answer, error: ToolkitError) -> Answer:
    """Add an error to an answer, so that it does not stop another index."""
    if answer.pages:
        return replace(answer, stopped=error)
    # One site can have a wrong certificate. A dead proxy stops each index.
    if (
        isinstance(error, NetworkBlockedError)
        and error.code != "certificate_not_trusted"
    ):
        raise error
    return replace(answer, error=error)


def _ask_all(
    indexes: Iterable[Index], words: str, most: int = 1, *, probe: bool = False
) -> list[Answer]:
    """Ask the indexes at the same time."""
    chosen = list(indexes)
    with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
        return list(
            pool.map(lambda index: _ask(index, words, most, probe=probe), chosen)
        )


def search(words: str, names: Iterable[str], most: int) -> list[Answer]:
    """Ask each index in `names`, or each one of the table, for at most `most` pages."""
    chosen = tuple(dict.fromkeys(names)) or tuple(INDEXES)
    unknown = [name for name in chosen if name not in INDEXES]
    if unknown:
        message = f"there is no torrent index '{unknown[0]}'."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step=f"use one of these names: {', '.join(INDEXES)}.",
            code="unknown_index",
        )
    return _ask_all((INDEXES[name] for name in chosen), words, most)


def no_answer(answers: list[Answer], partial: Partial) -> ToolkitError:
    """Give the error for a search that no index answered."""
    blocked = [
        answer.error
        for answer in answers
        if isinstance(answer.error, NetworkBlockedError)
    ]
    if len(blocked) == len(answers):
        # The cause is then in the network of the user, and this error has the remedy.
        blocked[0].partial = partial
        return blocked[0]
    return ServiceFailedError(
        "no torrent index answered.",
        not_done="the command got no torrents.",
        next_step="open the search page of each index in a browser, or try later.",
        code="indexes_failed",
        partial=partial,
    )


def join(answers: list[Answer]) -> list[dict[str, Any]]:
    """Give one row for each info hash.

    The first row of each index comes first, then the second ones, so that one index
    does not hide the others.
    """
    same: dict[str, list[tuple[str, Row]]] = {}
    for answer in answers:
        for row in answer.rows:
            same.setdefault(row.infohash, []).append((answer.index, row))
    ranks = zip_longest(*(answer.rows for answer in answers))
    order = dict.fromkeys(row.infohash for rank in ranks for row in rank if row)
    return [_joined(infohash, same[infohash]) for infohash in order]


def _joined(infohash: str, found: list[tuple[str, Row]]) -> dict[str, Any]:
    rows = [row for _, row in found]
    sizes = [row.size for row in rows if row.size is not None]
    trackers = dict.fromkeys(url for row in rows for url in row.trackers)
    parts = [("dn", rows[0].name), *(("tr", url) for url in trackers)]
    more = "".join(f"&{key}={quote(value, safe='')}" for key, value in parts)
    exact = min(sizes, key=lambda size: size.step, default=None)
    return {
        "infohash": infohash,
        "name": rows[0].name,
        "size": None if exact is None else exact.count,
        "file_count": _first(row.file_count for row in rows),
        "seeders": _highest(row.seeders for row in rows),
        "leechers": _highest(row.leechers for row in rows),
        "date": min(filter(None, (row.date for row in rows)), default=None),
        "indexes": list(dict.fromkeys(name for name, _ in found)),
        "matched_files": next((r.matched_files for r in rows if r.matched_files), []),
        "torrent_url": _first(row.torrent_url for row in rows),
        "pages": list(dict.fromkeys(row.page for row in rows)),
        "magnet": f"magnet:?xt=urn:btih:{infohash}{more}",
    }


def _first[T](values: Iterable[T | None]) -> T | None:
    return next((value for value in values if value is not None), None)


def _highest(values: Iterable[int | None]) -> int | None:
    return max((value for value in values if value is not None), default=None)


def _problem(answer: Answer) -> ToolkitError | None:
    """Give the error of an index in the check. Each index has the film of the check."""
    if answer.error is not None or answer.rows:
        return answer.error
    message = f"{answer.index} found nothing for '{CHECK_WORDS}'."
    return ServiceFailedError(
        message,
        not_done="the check got no data.",
        next_step="open its search page.",
        code="bad_answer",
    )


def check_torrent_indexes() -> Check:
    """Ask each index but Filemood, which can refuse a second request."""
    asked = [index for index in INDEXES.values() if index.name != "filemood"]
    answers = _ask_all(asked, CHECK_WORDS, probe=True)
    good = [answer.index for answer in answers if answer.state == "ok"]
    errors = [error for error in map(_problem, answers) if error is not None]
    problems = " ".join(error.message for error in errors)
    if good:
        detail = f"{', '.join(good)} answered. {problems}".strip()
        return Check("torrent indexes", "ok", detail)
    first = next((each for each in errors if isinstance(each, REFUSALS)), errors[0])
    hosts = ", ".join(httpx.URL(index.url).host for index in asked)
    check = service_problem("torrent indexes", first, hosts=hosts, instead=INSTEAD)
    return replace(check, detail=problems)


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of the indexes for `lmt doctor`."""
    return [DoctorCheck(("torrent indexes",), check_torrent_indexes)]
