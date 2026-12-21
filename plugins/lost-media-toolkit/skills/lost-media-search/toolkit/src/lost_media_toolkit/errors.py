"""The errors of the toolkit.

Each error has a code, an exit code and a message in three parts.
"""

from dataclasses import dataclass, field
from pathlib import Path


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


class NotBuiltError(ToolkitError):
    """A command that has its options, but not its body yet."""

    code = "not_built"

    def __init__(self, *, command: str) -> None:
        """Name the command that is not built."""
        super().__init__(
            f"the command 'lmt {command}' is not built yet "
            "in this version of the toolkit.",
            not_done="the command did nothing.",
            next_step="do this step with other tools.",
        )


class InvalidInputError(ToolkitError):
    """An input that the command cannot use, found after click read the options."""

    exit_code = 2
    code = "invalid_input"


class SetupMissingError(ToolkitError):
    """A missing part of the set-up: a key, an extra, uv, ffmpeg or the state folder."""

    exit_code = 3
    code = "setup_missing"


class ServiceFailedError(ToolkitError):
    """A service that failed after the retries, or a proxy that does not answer."""

    exit_code = 4
    code = "service_failed"


class RateLimitedError(ToolkitError):
    """A rate limit or a daily limit. The command saved its partial result."""

    exit_code = 5
    code = "rate_limited"
