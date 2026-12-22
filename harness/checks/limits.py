"""The limits rule: each package that a user gets has a lower and an upper limit.

A user gets the newest version that the limits permit, with no lock file.
The upper limit is the lower one, cut after the number that shows a break and
with that number raised: `>=19.1.0,<20`, or `>=0.29.0,<0.30`.
"""

import re
from pathlib import Path
from typing import NamedTuple, Self

from harness.checks.trial import requirements, resolve
from harness.models.finding import Finding

FORM = re.compile(
    r"([\w.-]+)(\[[\w,.-]+\])?>=(\d+(?:\.\d+)*(?:\.post\d+)?),<(\d+(?:\.\d+)*)(\s*;.*)?"
)


def _numbers(version: str, parts: int) -> list[int]:
    numbers = [int(number) for number in re.findall(r"\d+", version)]
    return [*numbers, *[0] * parts][:parts]


class Limited(NamedTuple):
    """One requirement with its two limits."""

    name: str
    extras: str
    lower: str
    upper: str
    marker: str

    @classmethod
    def read(cls, line: str) -> Self | None:
        """Read a requirement, or return None when it does not have the form."""
        match = FORM.fullmatch(line)
        if match is None:
            return None
        found = cls(*(group or "" for group in match.groups()))
        parts = found.upper.count(".") + 1
        lower, upper = _numbers(found.lower, parts), _numbers(found.upper, parts)
        return found if lower[:-1] == upper[:-1] and lower < upper else None

    def with_no_upper(self) -> str:
        """Return the requirement with only its lower limit."""
        return f"{self.name}{self.extras}>={self.lower}{self.marker}"

    def raised(self, newest: str) -> str:
        """Return the limits for the version `newest`.

        The upper limit keeps its number of parts, and its distance.
        """
        parts = self.upper.count(".") + 1
        distance = _numbers(self.upper, parts)[-1] - _numbers(self.lower, parts)[-1]
        *start, last = _numbers(newest, parts)
        return f">={newest},<{'.'.join(map(str, [*start, last + distance]))}"


def check_limits(package: Path) -> list[Finding]:
    """Return a finding for each requirement whose limits do not have the form."""
    return [
        Finding(
            str(package),
            f"'{line}' needs limits in the form 'name>=1.2.0,<2' or 'name>=1.2.0,<1.3'",
        )
        for line in requirements(package)
        if Limited.read(line) is None
    ]


def raise_limits(package: Path, python: str) -> list[str] | None:
    """Write the limits of the newest versions, and return the lines that changed.

    Return None when uv finds no versions that go together, and change nothing.
    """
    read = [Limited.read(line) for line in requirements(package)]
    found = [limited for limited in read if limited is not None]
    newest = resolve([old.with_no_upper() for old in found], python)
    if newest is None:
        return None
    text = package.read_text(encoding="utf-8")
    changed = []
    for old in found:
        limits = old.raised(newest[re.sub(r"[-_.]+", "-", old.name).lower()])
        before = f">={old.lower},<{old.upper}"
        if limits != before:
            start = f"{old.name}{old.extras}"
            place = rf"(?<![\w.-]){re.escape(start + before)}"
            text = re.sub(place, start + limits, text)
            changed.append(f"{old.name}: {limits}")
    package.write_text(text, encoding="utf-8")
    return changed
