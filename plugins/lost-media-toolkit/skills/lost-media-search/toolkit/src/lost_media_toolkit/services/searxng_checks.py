"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import functools
import re
from collections.abc import Callable

from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, State, sentence
from lost_media_toolkit.services import searxng

CHECK_QUERY = "lost media"
INSTEAD = "Use the web search of the harness, and try `lmt search` again later."
# The reasons that SearXNG gives for an engine that refuses it.
REFUSED = re.compile(r"access denied|CAPTCHA|too many requests")
# These engines do not load with no contact address.
CONTACT_ENGINES = ("wikipedia", "wikidata", "openstreetmap")


def _check(name: str, query: searxng.Query) -> Check:
    try:
        found = searxng.search(query, probe=True)
    except ToolkitError as error:
        if error.code == searxng.NO_ENGINE:
            state: State = "refused" if REFUSED.search(error.message) else "down"
            return Check(name, state, error.message, INSTEAD)
        local = error.code == "no_answer"
        remedy = searxng.RESTART if local else error.next_step
        return Check(name, "fail", error.message, sentence(remedy))
    silent = ""
    if found.failed:
        silent = f" No answer from {searxng.reasons(found.failed)}."
    return Check(name, "ok", f"answers from {', '.join(found.answered)}.{silent}")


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
