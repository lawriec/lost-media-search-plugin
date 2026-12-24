"""The rules of the client for each host: time limits, pacing, tries and rate limits."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import httpx

RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
DEFAULT_TRIES = 5
DEFAULT_FIRST_WAIT = 2.0
# The headers of a check for a browser: Cloudflare, and the firewall of Amazon.
CHALLENGES = ("cf-mitigated", "x-amzn-waf-action")


def _no_problem(_: httpx.Response) -> str | None:
    """Find no temporary error in the body of an answer."""


@dataclass(frozen=True)
class HostPolicy:
    """The time limits of one host, and the minimum interval between its requests.

    `least_wait` is the shortest wait after a `Retry-After` of the host.
    `tries` is the most times that a request goes out, and `first_wait` is the
    wait before the second time.
    `limits` holds the statuses that mean a rate limit. One that is not a retry
    status stops the command at once.
    `temporary` reads an answer whose status is good, and gives the temporary error
    that its body holds, or None. The client sends such a request again.
    """

    connect: float = 10.0
    read: float = 30.0
    interval: float = 0.0
    tries: int = DEFAULT_TRIES
    first_wait: float = DEFAULT_FIRST_WAIT
    least_wait: float = 0.0
    limits: frozenset[int] = frozenset({httpx.codes.TOO_MANY_REQUESTS})
    temporary: Callable[[httpx.Response], str | None] = _no_problem


ARCHIVE_ORG = HostPolicy(connect=10, read=70, interval=2.5)
# After a 429, Filemood gave no answer for some seconds, also with "Retry-After: 0".
TORRENT_INDEX = HostPolicy(
    connect=10, read=30, interval=5, tries=2, first_wait=7, least_wait=7
)
# The terms of the forum do not permit a program, so the pace is slow.
COMMUNITY_FORUM = HostPolicy(connect=10, read=45, interval=10, tries=3, first_wait=10)
POLICIES: Mapping[str, HostPolicy] = {
    "web.archive.org": ARCHIVE_ORG,
    "archive.org": ARCHIVE_ORG,
    "index.commoncrawl.org": HostPolicy(connect=10, read=30, interval=1),
    # The rule of Common Crawl: after a 503, wait 10 s or more. A 403 is a rate limit
    # of its network, and a retry does not repair it.
    "data.commoncrawl.org": HostPolicy(
        connect=10,
        read=60,
        interval=0.5,
        tries=3,
        first_wait=10,
        least_wait=10,
        limits=frozenset({403, 429, 503}),
    ),
    "kagi.com": HostPolicy(connect=10, read=30, interval=0.6),
    "apibay.org": TORRENT_INDEX,
    "bt4gprx.com": TORRENT_INDEX,
    "bitsearch.eu": TORRENT_INDEX,
    "nyaa.si": TORRENT_INDEX,
    "filemood.com": TORRENT_INDEX,
    "forums.lostmediawiki.com": COMMUNITY_FORUM,
}
DEFAULT_POLICY = HostPolicy()


def policy_of(url: str) -> HostPolicy:
    """Give the rules for the host of a URL."""
    return POLICIES.get(httpx.URL(url).host, DEFAULT_POLICY)
