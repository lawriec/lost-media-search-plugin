"""Facts that the harness reads from git."""

import subprocess


def current_branch() -> str:
    """Return the name of the branch that is checked out."""
    result = subprocess.run(
        ["git", "symbolic-ref", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()
