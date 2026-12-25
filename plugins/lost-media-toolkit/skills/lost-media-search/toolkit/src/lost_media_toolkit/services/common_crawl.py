"""Common Crawl: the choice of the crawls for a question, and one record."""

from typing import Any

import httpx

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.captures import Answer, Capture, Collector, Question
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem
from lost_media_toolkit.models.timestamps import LATEST, distance, iso
from lost_media_toolkit.services import records
from lost_media_toolkit.services.crawl_index import CrawlIndex
from lost_media_toolkit.services.crawl_reader import Reader
from lost_media_toolkit.services.crawls import (
    FIRST_WITH_LANGUAGES,
    Crawl,
    by_year,
    every_crawl,
    named,
)

DATA_URL = "https://data.commoncrawl.org/"
CRAWLS_IN_A_CALL = 12
REVISIT = "warc/revisit"
FULL_TIMESTAMP = 14
WITH_NO_TYPES = frozenset({"CC-MAIN-2015-06", "CC-MAIN-2015-11"})
HOSTS = "index.commoncrawl.org and data.commoncrawl.org"
INSTEAD = "Use `lmt archive` with `--in wayback`."
LATER = "Try `lmt archive` again after some minutes."


def _candidates(reader: Reader, every: list[Crawl]) -> tuple[list[Crawl], int]:
    """Give the crawls of a new question in the order of the choice.

    The number is how many of them a call reads when the user gives no number.
    """
    question = reader.question
    since, until = question.since, question.until
    if question.crawls:
        found = named(every, question.crawls)
    else:
        found = [crawl for crawl in every if crawl.overlaps(since, until)]
    if not found:
        _warn_no_crawl(
            f"from {'the start' if since is None else iso(since)} "
            f"to {'now' if until is None else iso(until)}"
        )
    if question.language is not None:
        old = [crawl for crawl in found if not crawl.has_languages]
        found = [crawl for crawl in found if crawl.has_languages]
        reader.leave(old, "no_language")
        if old:
            terminal.warn(
                f"the crawls before {FIRST_WITH_LANGUAGES} have no field for the "
                f"language, so the command did not read {len(old)} of them."
            )
    ordered, years = by_year(found)
    is_whole = since is None and until is None and not question.crawls
    return ordered, years if is_whole else CRAWLS_IN_A_CALL


def _warn_no_crawl(period: str) -> None:
    terminal.warn(f"Common Crawl has no crawl {period}.")


def ask(
    question: Question,
    collector: Collector,
    place: dict[str, Any] | None,
    max_crawls: int | None,
) -> Answer:
    """Read the crawls of one part of a question, in the order of time.

    `place` is where the part before stopped. The crawl that a limit cut is the
    first one of the next part.
    """
    with http.Client() as client:
        reader = Reader(client, question, collector)
        every = every_crawl(client)
        if place is None:
            ordered, usual = _candidates(reader, every)
        else:
            ids = tuple(place["crawls"])
            by_id = {crawl.id: crawl for crawl in named(every, ids)}
            ordered = [by_id[crawl_id] for crawl_id in ids]
            usual = CRAWLS_IN_A_CALL
        most = max_crawls or usual
        is_cut = place is not None and (place["at"]["file"] or place["at"]["any_order"])
        cut = 1 if is_cut else 0
        chosen = sorted(ordered[cut:most], key=lambda crawl: crawl.first)
        left = reader.read(
            [*ordered[:cut], *chosen], None if place is None else place["at"]
        )
        if question.status is not None or question.mime is not None:
            _warn_no_types(reader.read_crawls)
        return reader.conclude(left, ordered[most:])


def _warn_no_types(read: list[dict[str, Any]]) -> None:
    named_ids = [crawl["id"] for crawl in read if crawl["id"] in WITH_NO_TYPES]
    if named_ids:
        terminal.warn(
            f"{' and '.join(named_ids)} give no status and no type, so the filters for "
            "them keep each of their rows."
        )


def _crawls_near(every: list[Crawl], requested: str) -> list[Crawl]:
    """Give the crawls that can hold the capture of a time, or the newest ones."""
    if requested == LATEST:
        return every[::-1]
    year = requested if len(requested) == FULL_TIMESTAMP else requested[:4]
    return [crawl for crawl in every if crawl.overlaps(year, year)]


def nearest(
    url: str, requested: str, ids: tuple[str, ...]
) -> tuple[Capture | None, Answer]:
    """Give the capture of an address that is nearest to a time, or the newest one.

    A `warc/revisit` line has no body, so it does not count.
    """
    rows: list[Capture] = []
    question = Question(url, crawls=ids)
    with http.Client() as client:
        reader = Reader(client, question, Collector(question, rows.append, None))
        every = every_crawl(client)
        crawls = named(every, ids) if ids else _crawls_near(every, requested)
        if not crawls:
            _warn_no_crawl(f"of {iso(requested)}")
        if requested != LATEST:
            left = reader.read(crawls)
            later = []
        else:
            crawls = sorted(crawls, key=lambda crawl: crawl.first, reverse=True)
            later = crawls[CRAWLS_IN_A_CALL:]
            left = reader.read(
                crawls[:CRAWLS_IN_A_CALL],
                stop=lambda: any(row.mime != REVISIT for row in rows),
            )
    with_body = [row for row in rows if row.mime != REVISIT]
    if with_body and requested == LATEST and reader.error is None:
        left, later = [], []
    answer = reader.conclude(left, later)

    # A redirect to https or to www has the same URL key as its target, and it has no
    # page.
    def is_page(row: Capture) -> bool:
        return row.status in {httpx.codes.OK, None}

    if requested == LATEST:
        newest = max(
            with_body, key=lambda row: (is_page(row), row.timestamp), default=None
        )
        return newest, answer
    found = min(
        with_body,
        key=lambda row: (
            distance(row.timestamp, requested),
            not is_page(row),
            row.timestamp,
        ),
        default=None,
    )
    return found, answer


def fetch(client: http.Client, row: Capture) -> records.Record:
    """Get one record with a Range request to data.commoncrawl.org.

    Anonymous S3 gives 403, so the request goes to the HTTPS host.
    A record of 2008 to 2012 is ARC, and a record of a later crawl is WARC.
    """
    first, size = row.extra["offset"], row.record_size or 0
    response = client.get_part(
        f"{DATA_URL}{row.extra['filename']}", first, first + size - 1
    )
    return records.parse(http.check_ok(response).content)


def body(row: Capture) -> records.Record:
    """Get the record of one capture."""
    with http.Client() as client:
        return fetch(client, row)


def check_common_crawl() -> Check:
    """Read the list of crawls, and the start of the index of the newest crawl."""
    try:
        with http.Client(probe=True) as client:
            newest = every_crawl(client)[-1]
            CrawlIndex(client, newest.id).check()
    except ToolkitError as error:
        return service_problem(
            "Common Crawl", error, hosts=HOSTS, instead=INSTEAD, later=LATER
        )
    detail = f"the index of {newest.id} answers. The check reads no saved page."
    return Check("Common Crawl", "ok", detail)


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of Common Crawl for `lmt doctor`."""
    return [DoctorCheck(("Common Crawl",), check_common_crawl)]
