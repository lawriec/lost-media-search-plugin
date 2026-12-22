"""The result of a command, and the result of one check of `lmt doctor`."""

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    SetupMissingError,
    ToolkitError,
)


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
    """The result of one check of `lmt doctor`."""

    name: str
    state: Literal["ok", "fail", "skip"]
    detail: str
    remedy: str = ""

    def as_dict(self) -> dict[str, str]:
        """Give the fields of the check for the JSON result."""
        return asdict(self)


def remedy(error: ToolkitError, other: str) -> str:
    """Give the next step of an error in the set-up, or else another remedy."""
    if isinstance(error, SetupMissingError | NetworkBlockedError):
        return sentence(error.next_step)
    return other


def sentence(text: str) -> str:
    """Give the text with a capital first letter, for example a remedy of a check."""
    return text[:1].upper() + text[1:]
