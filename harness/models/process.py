"""Facts that the harness reads from git and from uv."""

import json
import subprocess
from pathlib import Path

NO_SOLUTION = 1


def current_branch() -> str:
    """Return the name of the branch that is checked out."""
    result = subprocess.run(
        ["git", "symbolic-ref", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def python_releases() -> list[str]:
    """Return the version of each stable Python release that uv can install."""
    result = subprocess.run(
        ["uv", "python", "list", "--only-downloads", "--output-format", "json"],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    versions = [release["version"] for release in json.loads(result.stdout)]
    return [version for version in versions if version.replace(".", "").isdecimal()]


def can_lock(folder: Path) -> bool:
    """Tell if uv finds a build of each package for the project in `folder`.

    The message of uv goes to stderr, and it gives the reason.
    """
    result = subprocess.run(["uv", "lock", "--quiet"], cwd=folder, check=False)
    if result.returncode not in {0, NO_SOLUTION}:
        result.check_returncode()
    return result.returncode == 0
