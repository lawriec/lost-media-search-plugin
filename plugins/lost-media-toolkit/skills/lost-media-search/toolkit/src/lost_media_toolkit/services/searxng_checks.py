"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import functools
import re
from collections.abc import Callable

from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, State, sentence
from lost_media_toolkit.services import searxng, searxng_google

# Each one has its own index of the full web. A search asks many more engines, and the
# agent runs the checks at the start of each session.
INDEXES = ("google cse", "yahoo", "yandex")
OTHERS = "A search also asks other engines, which the check does not."
INSTEAD = (
    "Use the web search of the harness also, because `lmt search` then has only its "
    "other engines, which the check does not ask."
)
# The reasons that SearXNG gives for an engine that refuses it.
REFUSED = re.compile(r"access denied|CAPTCHA|too many requests")
# These engines do not load with no contact address.
CONTACT_ENGINES = ("wikipedia", "wikidata", "openstreetmap")


def check_searxng() -> Check:
    """Start the default process, and send one query to a few large indexes."""
    query = searxng.Query(searxng_google.CONTROL_QUERY, engines=INDEXES)
    try:
        found = searxng.search(query, probe=True)
    except ToolkitError as error:
        if error.code == searxng.NO_ENGINE:
            state: State = "refused" if REFUSED.search(error.message) else "down"
            return Check("SearXNG", state, error.message, INSTEAD)
        local = error.code == "no_answer"
        remedy = searxng.RESTART if local else error.next_step
        return Check("SearXNG", "fail", error.message, sentence(remedy))
    detail = f"answers from {', '.join(found.answered)}"
    if found.failed:
        detail += f"; no answer from {searxng.reasons(found.failed)}"
    for engine in searxng_google.ended(found.failed):
        detail += f". {searxng_google.CAUSE}, so {engine} can stop for good"
    return Check("SearXNG", "ok", f"{detail}. {OTHERS}")


def check_proxy(region: str) -> Check:
    """Check that the proxy of one region accepts a connection."""
    variable = f"{config.PROXY_PREFIX}{region.upper()}"
    if region not in config.REGIONS:
        detail = f"'{region}' is not a region code."
        remedy = f"Remove {variable}, or give it a code of `lmt search --help`."
        return Check(variable, "fail", detail, remedy)
    try:
        searxng.checked_proxy(region)
    except ToolkitError as error:
        return Check(variable, "fail", error.message, sentence(error.next_step))
    detail = "the proxy accepts a connection. The check sends no search through it."
    return Check(variable, "ok", detail)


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
