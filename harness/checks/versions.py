"""The versions rule: the plugin and its packages have one version.

The files are the plugin manifest, the marketplace file and the packages.
Claude Code gives a user new files only when the version changes,
and the release updates all of these files together.
"""

import json
import tomllib
lazy from collections.abc import Iterable
lazy from pathlib import Path

from harness.models.finding import Finding


def read_versions(path: Path) -> list[tuple[str, str | None]]:
    """Return each version that `path` gives, with where it is.

    A marketplace file gives the version of each plugin entry.
    A version that is missing is `None`.
    """
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".toml":
        version = tomllib.loads(text).get("project", {}).get("version")
    elif path.suffix == ".json":
        data = json.loads(text)
        if isinstance(data.get("plugins"), list):
            return [
                (f"{path} ({entry.get('name')})", entry.get("version"))
                for entry in data["plugins"]
            ] or [(str(path), None)]
        version = data.get("version")
    else:
        version = None
    return [(str(path), version if isinstance(version, str) else None)]


def check_versions(paths: Iterable[Path]) -> list[Finding]:
    """Return a finding for each file with no version, and for each other version.

    The first version found is the reference for all the others.
    """
    versions = [found for path in paths for found in read_versions(path)]
    first_where, first = next(
        ((where, v) for where, v in versions if v is not None), ("", None)
    )
    findings: list[Finding] = []
    for where, version in versions:
        if version is None:
            findings.append(Finding(where, "no version"))
        elif version != first:
            findings.append(
                Finding(where, f"version {version}, but {first_where} has {first}")
            )
    return findings
