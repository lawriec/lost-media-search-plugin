"""The search through the Kagi Search API, and the check of its key.

Only this module knows the names, the traps and the errors of Kagi.
"""

import html
import re
from collections.abc import Callable, Mapping
from typing import Any

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, sentence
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
from lost_media_toolkit.services.ledger import Ledger

SERVICE = "kagi"
URL = "https://kagi.com/api/v1/search"
NO_RESULTS = "the search gave no results."
INSTEAD = "use the web search of the harness"
ADDS = "The key adds `lmt search`"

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
IMAGE_FACTS = ("url", "width", "height")
TAG = re.compile(r"</?[a-zA-Z][^<>]*>")


def search(query: Query, ledger: Ledger) -> Found:
    """Send one paid search, and give what it found.

    The cost limit stops the search before the request, and the ledger gets the
    line as soon as the answer arrives.
    """
    key = config.require_kagi_key()
    charge = prices.kagi()
    ledger.check(charge.usd)
    told: list[str] = []
    try:
        with http.Client() as client:
            response = client.post(
                URL,
                body=request_body(query),
                headers={"Authorization": f"Bearer {key}"},
                refused=lambda response: told.append(_message(response)),
            )
        if response.is_success:
            ledger.add(charge)
        _check(response)
        answer = http.json_body(response)
    except RateLimitedError as error:
        raise _limit(error, told[-1]) from error
    except ServiceFailedError as error:
        if error.code != "address_refused":
            error.next_step = f"{INSTEAD} for this query, and try again later."
        raise
    groups = answer.get("data") if isinstance(answer, dict) else None
    return _found(query.kind, groups or {})


def request_body(query: Query) -> dict[str, object]:
    """Give the JSON body of the request for a query."""
    # The default of the service also hides pages that are not adult pages.
    filters: dict[str, object] = {"safe_search": False}
    if query.region is not None:
        filters["region"] = query.region
    body: dict[str, object] = {
        "query": query.text,
        "workflow": WORKFLOWS.get(query.kind, query.kind),
        "filters": filters,
    }
    if query.page > 1:
        body["page"] = query.page
    if query.sites:
        body["lens"] = {"sites_included": list(query.sites)}
    return body


def _check(response: httpx.Response) -> None:
    """Stop with the error of a status that has its own next step."""
    make = _ERRORS.get(response.status_code)
    if make is not None and not http.is_challenge(response):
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
        str(each["message"])
        for each in (listed if isinstance(listed, list) else [])
        if isinstance(each, dict) and each.get("message")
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


def _limit(error: RateLimitedError, told: str) -> ToolkitError:
    return RateLimitedError(
        f"{error.message} The service says: {told} The cause is its rate limit or the "
        "spending cap of the account.",
        not_done=NO_RESULTS,
        next_step=f"wait some minutes, or {INSTEAD}. When the message comes again, "
        "the user can raise the spending cap at https://kagi.com/api/billing.",
        code="kagi_limit",
    )


def _found(kind: str, groups: Mapping[str, Any]) -> Found:
    def rows(name: str | None, kind: str) -> list[Row]:
        return [_row(each, kind) for each in groups.get(name or "") or []]

    web = kind == WEB
    return Found(
        service=SERVICE,
        results=rows(MAIN[kind], kind),
        videos=rows("video", VIDEOS) if web else [],
        archived=rows("web_archive", WEB) if web else [],
        channels=rows(CHANNELS.get(kind), CHANNEL),
    )


def _plain(text: str | None) -> str | None:
    """Give the text with no HTML tag and with each entity as its character."""
    return html.unescape(TAG.sub("", text)).strip() if text else None


def _row(data: Mapping[str, Any], kind: str) -> Row:
    known, image = data.get("props") or {}, data.get("image")
    facts = {name: known.get(theirs) for name, theirs in FACTS.items()}
    if image:
        facts["image"] = {name: image.get(name) for name in IMAGE_FACTS}
    return Row(
        kind=kind,
        title=_plain(data.get("title")) or data["url"],
        url=data["url"],
        snippet=_plain(data.get("snippet")),
        date=data.get("time"),
        facts=facts,
    )


def check_key() -> Check:
    """Tell if KAGI_API_KEY is set, with no request, because a search costs money."""
    if config.kagi_key() is None:
        detail = (
            f"{config.KAGI_KEY_VARIABLE} is not set. {ADDS}: searches with operators, "
            "a region, dates, a set of sites and the full list of addresses."
        )
        return Check("Kagi key", "skip", detail, sentence(config.KAGI_REMEDY))
    detail = (
        f"{config.KAGI_KEY_VARIABLE} is set. {ADDS}. The check does not test the key, "
        "because a search costs money."
    )
    return Check("Kagi key", "ok", detail)


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the check of the key for `lmt doctor`."""
    return [check_key]
