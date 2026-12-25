"""The errors of the toolkit.

Each error has a code, an exit code and a message in three parts.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from lost_media_toolkit.models.codes import (
    DefectCode,
    InputCode,
    LimitCode,
    NetworkCode,
    ServiceCode,
    SetupCode,
)

SAME_COMMAND = "run the same command again"


NOTHING_SENT = "the command sent no request."


@dataclass
class Partial:
    """What a command saved before it stopped: data, files and plain text.

    `note` tells that `result` has only the first items, and where all of them are.
    """

    result: dict[str, object] | None = None
    files: list[Path] = field(default_factory=list)
    text: str = ""
    note: str = ""


class ToolkitError[Code: str = str](Exception):
    """A failure, with what went wrong, what was not done, and the next step.

    The class gives the exit code, and the codes that go with it.
    The output removes each key and proxy password from the message.
    """

    exit_code = 1

    def __init__(
        self,
        message: str,
        *,
        not_done: str,
        next_step: str,
        code: Code,
        partial: Partial | None = None,
    ) -> None:
        """Keep the parts of the message, the code, and a partial result."""
        super().__init__(message)
        self.message = message
        self.not_done = not_done
        self.next_step = next_step
        self.code: Final = code
        self.partial = partial or Partial()

    def continue_with(self, command: str) -> None:
        """Name the command for the next part, and not the same command again."""
        self.next_step = self.next_step.replace(SAME_COMMAND, command)


class DefectError(ToolkitError[DefectCode]):
    """An error that the toolkit does not expect."""


class InvalidInputError(ToolkitError[InputCode]):
    """An input that the command cannot use, found after click read the options.

    A folder or a file that the command cannot write is also such an input.
    """

    exit_code = 2


class SetupMissingError(ToolkitError[SetupCode]):
    """A missing part of the set-up, such as a key, an extra, ffmpeg or a free port."""

    exit_code = 3


class ServiceFailedError(ToolkitError[ServiceCode]):
    """A service that failed after the retries, or a proxy that does not answer."""

    exit_code = 4


class ServiceRefusedError(ServiceFailedError):
    """A service that works, and that refuses this request.

    The cause is the client, the network address or the content of the request.
    """


class NetworkBlockedError(ToolkitError[NetworkCode]):
    """A dead proxy, or a certificate that is not trusted.

    It is not a `ServiceFailedError`, because the same request cannot get an answer
    later.
    """

    exit_code = 4


class RateLimitedError(ToolkitError[LimitCode]):
    """A rate limit or a daily limit. The command saved its partial result."""

    exit_code = 5


def no_usable_input(
    message: str, errors: Sequence[ToolkitError], *, not_done: str
) -> ToolkitError:
    """Give the error of a command that can use none of its inputs.

    A program or a service that failed comes first, because a new run can change it.
    Else the code is the one that all inputs have.
    """
    for error in errors:
        if isinstance(error, ServiceFailedError):
            return ServiceFailedError(
                message, not_done=not_done, next_step=error.next_step, code=error.code
            )
    codes = {error.code for error in errors if isinstance(error, InvalidInputError)}
    return InvalidInputError(
        message,
        not_done=not_done,
        next_step=errors[0].next_step,
        code=codes.pop() if len(codes) == 1 else "invalid_input",
    )
