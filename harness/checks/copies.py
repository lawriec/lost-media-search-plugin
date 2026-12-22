"""The copies rule: a file that must be in two places has one text."""

from collections.abc import Iterable
from pathlib import Path

from harness.models.finding import Finding


def check_copies(source: Path, copies: Iterable[Path]) -> list[Finding]:
    """Return a finding for each file of `copies` that is not equal to `source`."""
    content = source.read_bytes()
    return [
        Finding(str(copy), f"not equal to {source}")
        for copy in copies
        if copy.read_bytes() != content
    ]
