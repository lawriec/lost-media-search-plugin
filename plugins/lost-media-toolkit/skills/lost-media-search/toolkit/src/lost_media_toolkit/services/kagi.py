"""The search through the Kagi Search API, and the check of its key.

Only this module knows the names, the traps and the errors of Kagi.
"""

import contextlib
import html
import re
from collections.abc import Callable, Mapping
from datetime import date, timedelta
from typing import Any

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.prices import Charge
from lost_media_toolkit.models.results import Check, DoctorCheck, sentence
from lost_media_toolkit.models.search import (
    CHANNEL,
    IMAGES,
    NEWS,
    PODCASTS,
    VIDEOS,
    WEB,
    Found,
    Query,
    Row,
)
from lost_media_toolkit.models.timestamps import seconds_of
from lost_media_toolkit.services.ledger import Ledger

SERVICE = "kagi"
URL = "https://kagi.com/api/v1/search"
NO_RESULTS = "the search gave no results."
INSTEAD = "use the web search of the harness"
ADDS = "The key adds `lmt search` and `lmt forum search`"

# The name of each kind in a request, and the group of the answer that holds it.
WORKFLOWS = {WEB: "search"}
MAIN = {
    WEB: "search",
    IMAGES: "image",
    VIDEOS: "video",
    PODCASTS: "podcast",
    NEWS: "news",
}
CHANNELS = {VIDEOS: "video_creator", PODCASTS: "podcast_creator"}
# The name of each fact in `props`.
FACTS = {
    "language": "language",
    "duration": "duration",
    "channel": "creator_name",
    "views": "view_count",
}
IMAGE_FACTS = {"url": "url", "width": "width", "height": "height"}
TOO_MANY = 429
ONE_DAY = timedelta(days=1)
DAY_CHARACTERS = len("2026-12-21")
MIDNIGHT = "T00:00:00Z"
TAG = re.compile(r"</?[a-zA-Z][^<>]*>")


def search(query: Query, ledger: Ledger, paid: list[Found] | None = None) -> Found:
    """Send one paid search, and give what it found.

    The cost limit stops the search before the request, and the ledger gets the
    line as soon as the answer arrives. A failure there still gives the paid answer,
    in the error and in `paid`.
    """
    key = config.require_kagi_key()
    charge = prices.kagi()
    ledger.check(charge.usd)
    later = f"{INSTEAD} for this query, and try again later."
    refusals: list[httpx.Response] = []
    try:
        with http.Client() as client:
            response = client.post(
                URL,
                body=request_body(query),
                headers={"Authorization": f"Bearer {key}"},
                refused=refusals.append,
            )
        if response.is_success:
            _count(ledger, charge, query, response, [] if paid is None else paid)
        _check(response)
        return _found(query, _groups(response))
    except RateLimitedError as error:
        if refusals[-1].status_code == TOO_MANY:
            raise _limit(error, _message(refusals[-1])) from error
        error.next_step = later
        raise
    except ServiceFailedError as error:
        if error.code != "address_refused":
            error.next_step = later
        raise


def _count(
    ledger: Ledger,
    charge: Charge,
    query: Query,
    response: httpx.Response,
    paid: list[Found],
) -> None:
    """Put the search into the ledger, or stop with the paid answer in the error."""
    try:
        ledger.add(charge)
    except ToolkitError as error:
        with contextlib.suppress(ServiceFailedError):
            found = _found(query, _groups(response))
            paid.append(found)
            rows = [*found.results, *found.videos, *found.archived, *found.channels]
            error.partial = Partial(
                result={"results": [row.as_dict() for row in rows]},
                text="\n".join(f"{row.title} | {row.url}" for row in rows),
            )
        raise


def _groups(response: httpx.Response) -> dict[str, Any]:
    """Give the groups of a good answer, or stop when it has none to read."""
    answer = http.json_body(response)
    known = answer if isinstance(answer, dict) else {}
    groups = known.get("data")
    if isinstance(groups, dict) and (groups or not known.get("errors")):
        return groups
    message = f"the search service gave no list of results: {_message(response)}"
    raise ServiceFailedError(
        message, not_done=NO_RESULTS, next_step=INSTEAD, code="bad_answer"
    )


def request_body(query: Query) -> dict[str, object]:
    """Give the JSON body of the request for a query."""
    # The default of the service also hides pages that are not adult pages.
    filters: dict[str, object] = {"safe_search": False}
    if query.region is not None:
        filters["region"] = query.region
    # The service leaves out the day of each date field: it counts from midnight, and
    # a page with only a day has the time of midnight.
    if query.first_day is not None:
        filters["after"] = _day_before(query.first_day).isoformat()
    if query.last_day is not None:
        filters["before"] = _day_after(query.last_day).isoformat()
    lens = {
        "sites_included": list(query.sites),
        "sites_excluded": list(query.not_sites),
        "file_type": query.file_type or "",
    }
    body: dict[str, object] = {
        "query": query.text,
        "workflow": WORKFLOWS.get(query.kind, query.kind),
        "filters": filters,
    }
    if query.page > 1:
        body["page"] = query.page
    if any(lens.values()):
        body["lens"] = {name: value for name, value in lens.items() if value}
    return body


def _day_before(day: date) -> date:
    return day - ONE_DAY if day > date.min else day


def _day_after(day: date) -> date:
    return day + ONE_DAY if day < date.max else day


def _added(row: Row, query: Query) -> bool:
    """Tell if a row is of the day before the period.

    The request asks for that day, so that the first day of the period is complete.
    A row of another day stays: the service can know a second date of its page.
    """
    first = query.first_day
    try:
        day = date.fromisoformat((row.date or "")[:DAY_CHARACTERS])
    except ValueError:
        return False
    return first is not None and _day_before(first) <= day < first


def _check(response: httpx.Response) -> None:
    """Stop with the error of a status that has its own next step."""
    if response.is_success or http.is_challenge(response):
        return
    make = _ERRORS.get(response.status_code, _other)
    raise make(_message(response))


def _message(response: httpx.Response) -> str:
    """Give the words of the service, or the status when there are none."""
    try:
        body = response.json()
    except ValueError:
        body = None
    # The document of the service calls the list `error`, and its answers `errors`.
    listed = body.get("errors") or body.get("error") if isinstance(body, dict) else None
    told = [
        text
        for each in (listed if isinstance(listed, list) else [])
        if isinstance(each, dict) and (text := _text(each.get("message")) or "")
    ]
    words = " ".join(told) or f"{response.status_code} {response.reason_phrase}"
    return f"{words.rstrip('.')}."


def _bad_query(told: str) -> ToolkitError:
    return InvalidInputError(
        f"the search service cannot use this query: {told}",
        not_done=NO_RESULTS,
        next_step="change the query or its options as the message says.",
        code="bad_query",
    )


def _bad_key(told: str) -> ToolkitError:
    return SetupMissingError(
        f"the search service does not accept {config.KAGI_KEY_VARIABLE}: {told}",
        not_done=NO_RESULTS,
        next_step=f"{INSTEAD} for this query. The user can copy the key again from "
        "https://kagi.com/api/keys, and then start the session again.",
        code="bad_key",
    )


def _address_refused(told: str) -> ToolkitError:
    return ServiceRefusedError(
        f"the search service refuses this computer: {told}",
        not_done=NO_RESULTS,
        next_step=f"{INSTEAD}. The key does not permit this IP address, and the user "
        "can change that at https://kagi.com/api/keys.",
        code="address_refused",
    )


_ERRORS: Mapping[int, Callable[[str], ToolkitError]] = {
    400: _bad_query,
    401: _bad_key,
    403: _address_refused,
}


def _other(told: str) -> ToolkitError:
    return ServiceFailedError(
        f"the search service gave an error: {told}",
        not_done=NO_RESULTS,
        next_step=INSTEAD,
        code="http_status",
    )


def _limit(error: RateLimitedError, told: str) -> ToolkitError:
    return RateLimitedError(
        f"{error.message} The service says: {told} The cause is its rate limit or the "
        "spending cap of the account.",
        not_done=NO_RESULTS,
        next_step=f"wait some minutes, or {INSTEAD}. When the message comes again, "
        "the user can raise the spending cap at https://kagi.com/api/billing.",
        code="kagi_limit",
    )


def _found(query: Query, groups: Mapping[str, Any]) -> Found:
    def rows(name: str | None, kind: str) -> list[Row]:
        listed = groups.get(name or "")
        # One odd row must not lose the rest of a paid answer.
        return [
            _row(each, url, kind)
            for each in (listed if isinstance(listed, list) else [])
            if isinstance(each, dict) and (url := _text(each.get("url")) or "")
        ]

    kind = query.kind
    web = kind == WEB
    return Found(
        service=SERVICE,
        results=[row for row in rows(MAIN[kind], kind) if not _added(row, query)],
        videos=rows("video", VIDEOS) if web else [],
        archived=rows("web_archive", WEB) if web else [],
        channels=rows(CHANNELS.get(kind), CHANNEL),
    )


def _text(value: object) -> str | None:
    """Give a text that each output can write, or None for another value."""
    # A text that the service cut can end with half of a character.
    return value.encode(errors="replace").decode() if isinstance(value, str) else None


def _plain(value: object) -> str | None:
    """Give the text with no HTML tag and with each entity as its character."""
    return html.unescape(TAG.sub("", _text(value) or "")).strip() or None


def _facts(data: object, names: Mapping[str, str]) -> dict[str, object]:
    """Give each fact that is a text or a number, and None for each other one."""
    known = data if isinstance(data, dict) else {}
    values = {name: known.get(theirs) for name, theirs in names.items()}
    return {
        name: value if isinstance(value, int | float) else _text(value)
        for name, value in values.items()
    }


def _row(data: Mapping[str, Any], url: str, kind: str) -> Row:
    facts = _facts(data.get("props"), FACTS)
    length = facts["duration"]
    facts["duration"] = seconds_of(length) if isinstance(length, str) else None
    if isinstance(data.get("image"), dict):
        facts["image"] = _facts(data["image"], IMAGE_FACTS)
    return Row(
        kind=kind,
        title=_plain(data.get("title")) or url,
        url=url,
        snippet=_plain(data.get("snippet")),
        # The service gives a day with no known time as its midnight.
        date=(_text(data.get("time")) or "").removesuffix(MIDNIGHT) or None,
        facts=facts,
    )


def check_key() -> Check:
    """Tell if KAGI_API_KEY is set, with no request, because a search costs money."""
    if config.kagi_key() is None:
        detail = (
            f"{config.KAGI_KEY_VARIABLE} is not set. {ADDS}: searches with operators, "
            "a region, dates, a set of sites and the full list of addresses."
        )
        return Check("Kagi key", "skip", detail, sentence(config.kagi_remedy()))
    try:
        config.require_kagi_key()
    except SetupMissingError as error:
        return Check("Kagi key", "fail", sentence(error.message), error.next_step)
    name = config.KAGI_KEY_VARIABLE
    detail = (
        f"{name} is set, from {config.source(name)}. {ADDS}. The check does not "
        "test the key, because a search costs money."
    )
    return Check("Kagi key", "ok", detail)


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of the key for `lmt doctor`."""
    return [DoctorCheck(("Kagi key",), check_key, local=True)]
