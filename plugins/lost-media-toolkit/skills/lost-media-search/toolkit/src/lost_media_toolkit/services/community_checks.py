"""The checks of the community sites for `lmt doctor`: one request for each route."""

import functools
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, DoctorCheck, service_problem
from lost_media_toolkit.services import fandom_discussions, proboards, reddit_captures


@dataclass(frozen=True)
class Route:
    """One route to a site. `read` sends its request, and raises when it fails."""

    name: str
    host: str
    read: Callable[[http.Client], object]
    good: str
    instead: str


ROUTES = (
    Route(
        "LMW forum",
        proboards.HOST,
        proboards.check,
        "the forum gives a thread.",
        "Search with `lmt forum search <words> --site forum`, and `lmt forum thread` "
        "reads a capture when the forum does not answer.",
    ),
    Route(
        "Fandom Discussions",
        fandom_discussions.ARCHIVE,
        lambda client: fandom_discussions.board(
            client, httpx.URL(f"https://{fandom_discussions.ARCHIVE}/f"), 1, size=2
        ),
        "the wiki gives its newest threads.",
        "Search with `lmt forum search <words> --site fandom`, and give the link of a "
        "thread to the user.",
    ),
    Route(
        "Reddit captures",
        "web.archive.org",
        reddit_captures.check,
        "the Wayback Machine gives a thread of Reddit.",
        "Search with `lmt forum search <words> --site reddit`, give the link of the "
        "thread to the user, and ask for its text.",
    ),
)


def check_route(route: Route) -> Check:
    """Send the one request of a route, and read its answer."""
    try:
        with http.Client(probe=True) as client:
            route.read(client)
    except ToolkitError as error:
        if error.code == "not_found":
            # Somebody can delete the thread, and the set-up is then still good.
            return Check(route.name, "down", error.message, route.instead)
        return service_problem(
            route.name, error, hosts=route.host, instead=route.instead
        )
    return Check(route.name, "ok", route.good)


def doctor_checks() -> list[DoctorCheck]:
    """Give the check of each community site for `lmt doctor`."""
    return [
        DoctorCheck((route.name,), functools.partial(check_route, route))
        for route in ROUTES
    ]
