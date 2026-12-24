"""The errors of the toolkit.

Each error has a code, an exit code and a message in three parts.
"""

from dataclasses import dataclass, field
from pathlib import Path

SAME_COMMAND = "run the same command again"


@dataclass
class Partial:
    """What a command saved before it stopped: data, files and plain text."""

    result: dict[str, object] | None = None
    files: list[Path] = field(default_factory=list)
    text: str = ""


class ToolkitError(Exception):
    """A failure, with what went wrong, what was not done, and the next step.

    The class gives the exit code and the default code.
    The output removes each key and proxy password from the message.
    """

    exit_code = 1
    code = "defect"

    def __init__(
        self,
        message: str,
        *,
        not_done: str,
        next_step: str,
        code: str | None = None,
        partial: Partial | None = None,
    ) -> None:
        """Keep the parts of the message, a more exact code, and a partial result."""
        super().__init__(message)
        self.message = message
        self.not_done = not_done
        self.next_step = next_step
        if code is not None:
            self.code = code
        self.partial = partial or Partial()

    def continue_with(self, command: str) -> None:
        """Name the command for the next part, and not the same command again."""
        self.next_step = self.next_step.replace(SAME_COMMAND, command)


class InvalidInputError(ToolkitError):
    """An input that the command cannot use, found after click read the options."""

    exit_code = 2
    code = "invalid_input"


class SetupMissingError(ToolkitError):
    """A missing part of the set-up, such as a key, an extra, ffmpeg or a free port."""

    exit_code = 3
    code = "setup_missing"


class ServiceFailedError(ToolkitError):
    """A service that failed after the retries, or a proxy that does not answer."""

    exit_code = 4
    code = "service_failed"


class ServiceRefusedError(ServiceFailedError):
    """A service that works, and that refuses this request.

    The cause is the client, the network address or the content of the request.
    """


class NetworkBlockedError(ToolkitError):
    """A dead proxy, or a certificate that is not trusted.

    It is not a `ServiceFailedError`, because the same request cannot get an answer
    later.
    """

    exit_code = 4
    code = "network_blocked"


class RateLimitedError(ToolkitError):
    """A rate limit or a daily limit. The command saved its partial result."""

    exit_code = 5
    code = "rate_limited"
