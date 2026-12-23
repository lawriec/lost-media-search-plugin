"""The services that the skill reads with one plain request, for `lmt doctor`.

They are the search of the Internet Archive, the interface of three wikis and the
archive of Reddit. No other command of the toolkit uses them.
"""

import functools
from collections.abc import Mapping
from dataclasses import dataclass

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ServiceFailedError, ToolkitError
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem

READ_A_COPY = (
    "Read an archived copy of the page with `lmt archive get`, open the page in a "
    "browser, when the harness has one, or give the link to the user."
)


@dataclass(frozen=True)
class Service:
    """One request with one result. `result` is the name of a field that it has."""

    name: str
    url: str
    params: Mapping[str, str]
    result: str
    instead: str = READ_A_COPY


def _wiki(name: str, url: str) -> Service:
    params = {
        "action": "query",
        "list": "search",
        "srsearch": "cartoon",
        "srlimit": "1",
        "srprop": "",
        "format": "json",
        "formatversion": "2",
    }
    return Service(name, url, params, "query")


SERVICES = (
    Service(
        "Internet Archive search",
        "https://archive.org/advancedsearch.php",
        {
            "q": "identifier:DuckandC1951",
            "fl[]": "identifier",
            "rows": "1",
            "output": "json",
        },
        "response",
        'Search with `lmt search "site:archive.org <words>"` or with the web search of '
        "the harness, and try `ia` later.",
    ),
    _wiki("Wikipedia", "https://en.wikipedia.org/w/api.php"),
    _wiki("Lost Media Wiki", "https://lostmediawiki.com/w/api.php"),
    _wiki("Lost Media Archive", "https://lostmediaarchive.fandom.com/api.php"),
    Service(
        "Reddit archive",
        "https://arctic-shift.photon-reddit.com/api/posts/search",
        {
            "subreddit": "lostmedia",
            "sort": "desc",
            "limit": "1",
            "fields": "id,created_utc",
        },
        "data",
        "Give the link of the thread to the user, and ask for its text. "
        "https://status.arctic-shift.photon-reddit.com shows the state of the service.",
    ),
)


def _ask(service: Service, host: str) -> None:
    with http.Client(probe=True) as client:
        data = http.json_body(client.get(service.url, params=service.params))
    if not isinstance(data, dict) or data.get(service.result) is None:
        message = f"{host} gave an answer with no result."
        raise ServiceFailedError(
            message, not_done="the check got no data.", next_step="try again later."
        )


def check_service(service: Service) -> Check:
    """Send one request to the service, and look for a result in its answer."""
    host = httpx.URL(service.url).host
    try:
        _ask(service, host)
    except ToolkitError as error:
        return service_problem(service.name, error, hosts=host, instead=service.instead)
    return Check(service.name, "ok", f"{host} gives a result.")


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of each service for `lmt doctor`."""
    return [
        DoctorCheck((service.name,), functools.partial(check_service, service))
        for service in SERVICES
    ]
