"""The ledger of an investigation: each paid call, the total and the cost limit.

A command that costs money gets its ledger with `of_investigation`. It calls `check`
before anything goes to the service, and `add` as soon as the answer arrives.
"""

import json
import math
from collections.abc import Generator
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from lost_media_toolkit.client import files, state, terminal
from lost_media_toolkit.models import prices
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    SetupMissingError,
)
from lost_media_toolkit.models.prices import DEFAULT_LIMIT, DIGITS, Charge, Tokens
from lost_media_toolkit.models.timestamps import iso_time

FILE = "ledger.jsonl"
CALL, LIMIT = "call", "limit"
NOTHING_SENT = "nothing went to the service."
MANY_CALLS = (10, 20, 30)
READABLE = "make this file a file that you can read and write."


@dataclass(frozen=True)
class _Sums:
    total: float
    limit: float


class _UnreadableError(Exception):
    """The system does not give the content of the ledger."""


@dataclass(frozen=True)
class Ledger:
    """The ledger in the folder of one investigation, for one command."""

    folder: Path
    command: str

    @property
    def path(self) -> Path:
        """Give the path of the ledger, which can be missing before the first line."""
        return self.folder / FILE

    def total(self) -> float:
        """Give the cost of all paid calls in USD."""
        with self._held(not_done="the command gives no total."):
            return self._read().total

    def set_limit(self, usd: float) -> None:
        """Put a new cost limit in force."""
        with self._held(not_done="the limit did not change."):
            self._read()
            self._append({"type": LIMIT, "usd": usd})

    def check(self, usd: float, *, not_done: str = NOTHING_SENT) -> None:
        """Stop when a call that costs about `usd` goes above the cost limit.

        This also stops when the ledger cannot get the line of the call.
        """
        with self._held(not_done=not_done):
            sums = self._read()
            with self.path.open("ab"):
                pass
        if round(sums.total + usd, DIGITS) > sums.limit:
            message = (
                "the cost limit of this investigation stops this call: the paid calls "
                f"cost {dollars(sums.total)}, the limit is {dollars(sums.limit)}, "
                f"and this call costs about {dollars(usd)}."
            )
            raise RateLimitedError(
                message,
                not_done=not_done,
                next_step="ask the user for a higher limit, then run "
                "`lmt cost limit <USD>`. When the user is away, put the question into "
                f'"## For the user" of {files.ENTRY_FILE}, and continue with the work '
                "that costs nothing.",
                code="cost_limit",
            )

    def add(self, charge: Charge) -> None:
        """Write the line of one paid call.

        A warning comes when many paid calls ran with no change of the entry file.
        """
        line = {
            "type": CALL,
            "command": self.command,
            "service": charge.service,
            **charge.facts,
            "usd": charge.usd,
        }
        with self._held(
            not_done="the service answered, but the ledger does not have the line of "
            "this paid call."
        ):
            self._append(line)
            count = self._calls_with_no_record()
        # Each call adds one, so each of these numbers comes one time.
        if count in MANY_CALLS:
            # The answer is paid, so a closed stderr must not stop the command.
            with suppress(OSError):
                terminal.warn(
                    f"{files.ENTRY_FILE} did not change in the last {count} paid "
                    "calls. Write the findings, the leads and the dead ends now, "
                    "because a later session reads only the files."
                )

    def _calls_with_no_record(self) -> int:
        """Count the paid calls after the last change of the entry file.

        The call is paid, so a file that cannot be read gives 0 and no error.
        """
        try:
            changed = files.changed(self.folder / files.ENTRY_FILE)
            lines = self.path.read_text(encoding="utf-8").splitlines()
        except (OSError, ValueError):
            return 0
        return sum(_is_later_call(line, changed) for line in lines)

    @contextmanager
    def _held(self, *, not_done: str) -> Generator[None]:
        """Keep the lock of this ledger, and give each failure of the file its error."""
        try:
            with state.held(files.lock_name("ledger", self.path)):
                yield from self._guarded(not_done)
        except (InvalidInputError, SetupMissingError) as error:
            # The lock can stay busy, also after the service answered.
            error.not_done = not_done
            raise

    def _guarded(self, not_done: str) -> Generator[None]:
        try:
            yield
        except OSError as error:
            message = f"the ledger {self.path} cannot be written: {error.strerror}."
            raise InvalidInputError(
                message,
                not_done=not_done,
                next_step=READABLE,
                code="not_writable",
            ) from error
        except _UnreadableError as error:
            message = f"the ledger {self.path} cannot be read: {error}."
            raise _bad(message, not_done, READABLE) from error
        except ValueError as error:
            message = f"the ledger {self.path} is damaged: {error}."
            next_step = "correct this line. Each line is one JSON object."
            raise _bad(message, not_done, next_step) from error

    def _read(self) -> _Sums:
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            lines = []
        except OSError as error:
            raise _UnreadableError(error.strerror) from error
        costs, limit = [], DEFAULT_LIMIT
        for number, text in enumerate(lines, 1):
            if not text.strip():
                continue
            kind, usd = _parsed(text, number)
            if kind == LIMIT:
                limit = usd
            else:
                costs.append(usd)
        return _Sums(round(math.fsum(costs), DIGITS), limit)

    def _append(self, line: dict[str, object]) -> None:
        time = iso_time(datetime.now(UTC))
        files.append_line(self.path, json.dumps({"time": time, **line}).encode())


def of_investigation(command: str, folder: Path | None) -> Ledger:
    """Give the ledger of the investigation in `folder`, or of the current one."""
    return Ledger(files.require_investigation(folder, not_done=NOTHING_SENT), command)


def dollars(usd: float) -> str:
    """Give an amount with two decimals, or two digits when it is below 10 cents."""
    digits = 1 - math.floor(math.log10(usd)) if usd > 0 else 2
    return f"{usd:.{max(2, digits)}f} USD"


def _parsed(text: str, number: int) -> tuple[str, float]:
    """Give the type and the amount of a line, or raise ValueError."""
    message = f"line {number} is not a call or a limit with its USD"
    try:
        line = json.loads(text)
        kind, usd = line["type"], line["usd"]
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError(message) from error
    # A value that is not a number, or not finite, would turn the limit off.
    number_given = isinstance(usd, int | float) and not isinstance(usd, bool)
    if kind not in {CALL, LIMIT} or not number_given or not 0 <= usd < math.inf:
        raise ValueError(message)
    return kind, usd


def _is_later_call(text: str, moment: datetime) -> bool:
    try:
        line = json.loads(text)
        return line["type"] == CALL and datetime.fromisoformat(line["time"]) > moment
    except (ValueError, KeyError, TypeError):
        return False


def _bad(message: str, not_done: str, next_step: str) -> SetupMissingError:
    return SetupMissingError(
        message, not_done=not_done, next_step=next_step, code="bad_ledger"
    )


def price(model: str, used: Tokens, expected: Tokens) -> Charge:
    """Give the price of an answer, or of the estimate when it has no token count."""
    if used.input:
        return prices.gemini(model, used)
    terminal.warn(
        "the model service gave no count of the tokens, so the ledger has the "
        "estimated cost of this call."
    )
    return prices.gemini(model, expected)
