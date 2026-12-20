"""A problem that a check found."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """One problem, and where it is: a path, a branch name or a section."""

    where: str
    message: str
