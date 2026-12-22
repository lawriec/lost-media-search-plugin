"""The result of a command, and the result of one check of `lmt doctor`."""

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    ToolkitError,
)

type State = Literal["ok", "fail", "refused", "down", "skip"]


@dataclass
class Result:
    """What a command gives when it did its work, also when the result is empty.

    `text` is the plain text for a person, or the heading above `items`.
    `items` holds one line of plain text for each item of the list `items_field`
    in `data`, so that a large list can go to a file.
    `subject` is the query, the URL or the file, for the name of a result file.
    """

    summary: str
    text: str = ""
    data: dict[str, Any] | None = None
    files: list[Path] = field(default_factory=list)
    items: list[str] | None = None
    items_field: str | None = None
    subject: str = ""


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


def sentence(text: str) -> str:
    """Give the text with a capital first letter, for example a remedy of a check."""
    return text[:1].upper() + text[1:]


def service_problem(
    name: str, error: ToolkitError, *, hosts: str, instead: str
) -> Check:
    """Give the check of a service that stopped with an error.

    `instead` tells what to do when the service refuses or is down, and `hosts`
    names the hosts that the network must permit.
    """
    if isinstance(error, (ServiceRefusedError, RateLimitedError)):
        return Check(name, "refused", error.message, instead)
    if not isinstance(error, ServiceFailedError):
        return Check(name, "fail", error.message, sentence(error.next_step))
    if error.code == "no_answer":
        instead += f" If this network permits only some hosts, allow access to {hosts}."
    return Check(name, "down", error.message, instead)
