"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import functools
from collections.abc import Callable

from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, sentence
from lost_media_toolkit.services import searxng, searxng_google

CHECK_QUERY = "lost media"
# These engines do not load with no contact address.
CONTACT_ENGINES = ("wikipedia", "wikidata", "openstreetmap")


def _check(name: str, query: searxng.Query) -> Check:
    try:
        found = searxng.search(query)
    except ToolkitError as error:
        return Check(name, "fail", error.message, sentence(error.next_step))
    detail = f"answers from {', '.join(found.answered)}"
    if found.failed:
        detail += f"; no answer from {searxng.reasons(found.failed)}"
    for engine in searxng_google.ended(found.failed):
        detail += f". {searxng_google.CAUSE}, so {engine} can stop for good"
    return Check(name, "ok", f"{detail}.")


def check_searxng() -> Check:
    """Start the default process, and send one query."""
    return _check("SearXNG", searxng.Query(CHECK_QUERY))


def check_proxy(region: str) -> Check:
    """Check the proxy of one region with TCP, then send one query through it."""
    variable = f"{config.PROXY_PREFIX}{region.upper()}"
    if region not in config.REGIONS:
        detail = f"'{region}' is not a region code."
        remedy = f"Remove {variable}, or give it a code of `lmt search --help`."
        return Check(variable, "fail", detail, remedy)
    return _check(variable, searxng.Query(CHECK_QUERY, region=region))


def check_contact() -> Check:
    """Tell if the engines that need a contact address are on."""
    names = ", ".join(CONTACT_ENGINES)
    if config.contact() is not None:
        detail = f"{config.CONTACT_VARIABLE} is set for the engines {names}."
        return Check("contact address", "ok", detail)
    return Check(
        "contact address",
        "skip",
        f"these engines of lmt search are off: {names}.",
        f"To turn them on, set {config.CONTACT_VARIABLE} to an e-mail address or a "
        "web page of the user. SearXNG then sends it to Wikipedia, Wikidata, "
        "Keenable, Mwmbl and Reader Funded with each plain search, and to some other "
        "engines when --engines names them.",
    )


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of SearXNG, of each region proxy and of the contact address."""
    return [
        check_searxng,
        *(functools.partial(check_proxy, region) for region in config.proxies()),
        check_contact,
    ]
