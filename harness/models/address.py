"""The web addresses of a skill, and what the check of each one found."""

from dataclasses import dataclass
from enum import StrEnum


class State(StrEnum):
    """What one request told about an address, in the order of the report."""

    GONE = "gone"
    ERROR = "error"
    REFUSED = "refused"
    NOT_CHECKED = "not checked"
    ANSWERS = "answers"


@dataclass(frozen=True)
class Place:
    """One line that names an address, and if a program calls the address there."""

    file: str
    line: int
    program: bool


@dataclass(frozen=True)
class Address:
    """One address as a request sends it.

    `skip` is the reason why no request can check it, or an empty text.
    """

    url: str
    skip: str = ""


@dataclass(frozen=True)
class Result:
    """The state of one address, with its reason and its places."""

    address: Address
    state: State
    detail: str
    places: tuple[Place, ...]
