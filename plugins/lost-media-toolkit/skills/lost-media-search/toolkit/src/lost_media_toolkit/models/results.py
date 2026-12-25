"""The result of a command, and the result of one check of `lmt doctor`."""

from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)

STOP = "Send this service no more requests for some hours."

type State = Literal["ok", "fail", "refused", "down", "skip"]


@dataclass
class Shown:
    """What stdout gives of a result whose full form always goes to a file.

    `lines` takes the place of `items`, and `data` takes the place of `data`.
    `note` is the text before the path of the file in the first line, when a count of
    the items does not tell what is missing.
    """

    lines: list[str]
    data: dict[str, Any]
    note: str = ""


@dataclass
class Result:
    """What a command gives when it did its work, also when the result is empty.

    `text` is the plain text for a person, or the heading above `items`.
    `items` holds one line of plain text for each item of the list `items_field`
    in `data`, so that a large list can go to a file.
    `subject` is the query, the URL or the file, for the name of a result file.
    With `shown`, stdout gives only that part, and a file gets the full result.
    `more` holds the lines that come after `items` in this file.
    `last_line` ends the plain text on stdout, also when the items go to a file.
    `folder` is the investigation folder of the command, or None for the nearest one.
    With `whole`, the plain text stays on stdout, also when it is large.
    `count` is the number of results for the search log, when it is not the number of
    items: 0 for a command that found nothing, and None for the number of items.
    `problem` is the code of a service that failed when another one answered, so the log
    does not show a search that nobody did as a search with no result.
    """

    summary: str
    text: str = ""
    data: dict[str, Any] | None = None
    files: list[Path] = field(default_factory=list)
    items: list[str] | None = None
    items_field: str | None = None
    shown: Shown | None = None
    more: list[str] = field(default_factory=list)
    last_line: str | None = None
    subject: str = ""
    folder: Path | None = None
    whole: bool = False
    count: int | None = None
    problem: str | None = None


@dataclass(frozen=True)
class Check:
    """The result of one check of `lmt doctor`.

    `fail` is a defect that the user can correct on this computer. `refused` and
    `down` are states of a service, and then `remedy` gives what to do in its place.
    """

    name: str
    state: State
    detail: str
    remedy: str = ""

    def as_dict(self) -> dict[str, str]:
        """Give the fields of the check for the JSON result."""
        return asdict(self)


@dataclass(frozen=True)
class DoctorCheck:
    """One call of `lmt doctor`, with the name of each check that it gives.

    `local` marks a call that sends no request to a service.
    """

    names: tuple[str, ...]
    run: Callable[[], Check | list[Check]]
    local: bool = False


def sentence(text: str) -> str:
    """Give the text with a capital first letter, for example a remedy of a check."""
    return text[:1].upper() + text[1:]


# The author of a post when the site gives none.
NO_NAME = "no name"


def count_text(number: int, noun: str) -> str:
    """Give a count with its noun, for example "1 page" or "3 entries"."""
    if number == 1:
        return f"1 {noun}"
    if noun.endswith("y"):
        return f"{number} {noun[:-1]}ies"
    return f"{number} {noun}{'es' if noun.endswith('s') else 's'}"


def closed_network(hosts: str) -> str:
    """Give the remedy for a network that can be the cause of no answer."""
    return f"If this network permits only some hosts, allow access to {hosts}."


def service_problem(
    name: str, error: ToolkitError, *, hosts: str, instead: str, later: str = ""
) -> Check:
    """Give the check of a service that stopped with an error.

    `instead` tells what to do when the service refuses or is down. `later` is the
    advice for a service that is down, and `hosts` names the hosts that the network
    must permit.
    """
    if isinstance(error, (ServiceRefusedError, RateLimitedError)):
        return Check(name, "refused", error.message, f"{instead} {STOP}")
    # The cause can be the site or a proxy that decrypts, so it is no sure defect of
    # the set-up.
    if (
        isinstance(error, NetworkBlockedError)
        and error.code == "certificate_not_trusted"
    ):
        remedy = f"{instead} {sentence(error.next_step)}"
        return Check(name, "down", error.message, remedy)
    if not isinstance(error, ServiceFailedError):
        return Check(name, "fail", error.message, sentence(error.next_step))
    remedy = f"{instead} {later}".strip()
    if error.code == "no_answer":
        remedy += f" {closed_network(hosts)}"
    return Check(name, "down", error.message, remedy)
