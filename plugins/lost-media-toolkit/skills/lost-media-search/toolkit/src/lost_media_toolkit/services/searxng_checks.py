"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import functools
import re
from collections.abc import Callable

from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Check, closed_network, sentence
from lost_media_toolkit.services import searxng, searxng_google

# The three use three different indexes: Google, Bing and Yandex. A plain search asks
# many more engines, so the check asks only these.
INDEXES = ("google cse", "yahoo", "yandex")
HOSTS = "www.google.com, cse.google.com, search.yahoo.com and yandex.com"
OTHERS = "A search also asks other engines, which the check does not."
INSTEAD = (
    "Use the web search of the harness also, because `lmt search` then has only its "
    "other engines, which the check does not ask."
)
# The reasons that SearXNG gives for an engine that refuses it, and for a network that
# can be closed.
REFUSED = re.compile(r"access denied|CAPTCHA|too many requests")
NO_CONNECTION = re.compile(r"connection error|network error|timeout")
EMPTY = "an empty answer"
# These come from the local process, because an error of the install has its own code.
LOCAL_CODES = (
    *("no_answer", "bad_answer", "http_status", "not_json"),
    *("rate_limited", "unknown_engine"),
)
# These engines do not load with no contact address.
CONTACT_ENGINES = ("wikipedia", "wikidata", "openstreetmap")


def _failures() -> dict[str, str]:
    """Send the query, and give the reason of each engine that gave no result."""
    query = searxng.Query(searxng_google.CONTROL_QUERY, engines=INDEXES)
    try:
        found = searxng.search(query, probe=True)
    except searxng.EnginesFailedError as error:
        return dict(error.failed)
    with_results = {name for page in found.results for name in page["engines"]}
    empty = {name: EMPTY for name in found.answered if name not in with_results}
    return {**found.failed, **empty}


def _all_match(sign: re.Pattern[str], failed: dict[str, str]) -> bool:
    return all(sign.search(reason) for reason in failed.values())


def check_searxng() -> Check:
    """Start the default process, and send one query to a few large indexes."""
    try:
        failed = _failures()
    except ToolkitError as error:
        local = error.code in LOCAL_CODES
        remedy = searxng.RESTART if local else error.next_step
        return Check("SearXNG", "fail", error.message, sentence(remedy))
    parts = []
    working = [name for name in INDEXES if name not in failed]
    if working:
        parts.append(f"answers from {', '.join(working)}")
    if failed:
        parts.append(f"no result from {searxng.reasons(failed)}")
    detail = f"{'; '.join(parts)}."
    for engine in searxng_google.ended(failed):
        detail += f" {searxng_google.CAUSE}, so {engine} can stop for good."
    if working:
        return Check("SearXNG", "ok", f"{detail} {OTHERS}")
    if _all_match(REFUSED, failed):
        return Check("SearXNG", "refused", detail, INSTEAD)
    closed = _all_match(NO_CONNECTION, failed)
    remedy = f"{INSTEAD} {closed_network(HOSTS)}" if closed else INSTEAD
    return Check("SearXNG", "down", detail, remedy)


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
