"""Request each web address of a skill, and give its state."""

from collections import defaultdict
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus

from harness.models.address import Address, Place, Result, State
from harness.models.web import Answer, NoAnswerError, NoHostError, Web

HOSTS_AT_THE_SAME_TIME = 32
REFUSED = frozenset(
    {HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN, HTTPStatus.TOO_MANY_REQUESTS}
)
GONE = frozenset({HTTPStatus.NOT_FOUND, HTTPStatus.GONE})


def host_of(url: str) -> str:
    """Return the host in `url`, in lower case and without `www.`."""
    return url.split("/")[2].lower().removeprefix("www.")


def state_of(answer: Answer) -> State:
    """Return the state that the answer of a site gives."""
    if answer.challenge or answer.status in REFUSED:
        return State.REFUSED
    if answer.status in GONE:
        return State.GONE
    if HTTPStatus.OK <= answer.status < HTTPStatus.MULTIPLE_CHOICES:
        return State.ANSWERS
    return State.ERROR


def detail_of(url: str, answer: Answer) -> str:
    """Return the status, a challenge, and the new host after a redirect."""
    detail = str(answer.status)
    if answer.challenge:
        detail += ", a challenge"
    if host_of(answer.url) != host_of(url):
        detail += f", at {host_of(answer.url)}"
    return detail


def check(web: Web, address: Address) -> tuple[State, str]:
    """Send one request to the address, and return its state and the reason."""
    if address.skip:
        return State.NOT_CHECKED, address.skip
    try:
        answer = web.get(address.url)
    except NoHostError:
        return State.GONE, "no such host"
    except NoAnswerError as error:
        return State.ERROR, str(error)
    return state_of(answer), detail_of(address.url, answer)


def check_links(
    addresses: Mapping[Address, tuple[Place, ...]], wait: float
) -> list[Result]:
    """Return the state of each address, with the states in the order of `State`.

    One thread sends all requests to one host, so a slow host uses only one thread.
    """
    hosts: dict[str, list[Address]] = defaultdict(list)
    for address in addresses:
        hosts[host_of(address.url)].append(address)
    with Web(wait) as web, ThreadPoolExecutor(HOSTS_AT_THE_SAME_TIME) as pool:
        found = dict(
            pair
            for pairs in pool.map(
                lambda group: [(address, check(web, address)) for address in group],
                hosts.values(),
            )
            for pair in pairs
        )
    results = [
        Result(address, *found[address], places)
        for address, places in addresses.items()
    ]
    return sorted(results, key=lambda result: list(State).index(result.state))
