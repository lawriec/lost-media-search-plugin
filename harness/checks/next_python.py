"""The next minor version of Python: its builds, and the places that name the version.

The toolkit runs on one minor version of Python, because each of its packages
must have a build for that version.
"""

import re
import tomllib
from collections.abc import Iterable
from pathlib import Path

from harness.checks.trial import requirements, resolve

RANGE = re.compile(r">=(3\.\d+),<(3\.\d+)")


def version_after(version: str) -> str:
    """Return the minor version after `version`, for example 3.14 for 3.13."""
    major, minor = version.split(".")
    return f"{major}.{int(minor) + 1}"


def only(version: str) -> str:
    """Return the range of versions that holds one minor version."""
    return f">={version},<{version_after(version)}"


def python_of(package: Path) -> str | None:
    """Return the one minor version that a project file requires, or None."""
    project = tomllib.loads(package.read_text(encoding="utf-8"))["project"]
    match = RANGE.fullmatch(project["requires-python"])
    return match[1] if match and only(match[1]) == match[0] else None


def packages_with_no_build(package: Path, version: str) -> list[str]:
    """Return the packages of a project file that have no build for `version`.

    Each package, also one of an extra, gets its own trial project, because the
    lock of one large project names only the first package that stops it.
    """
    return [
        re.split(r"[^\w.-]", line)[0]
        for line in requirements(package)
        if resolve([line], only(version)) is None
    ]


def raise_python(paths: Iterable[Path], current: str) -> list[Path]:
    """Write the next version in each place that names `current`.

    The places are `.python-version`, `requires-python` of a project file, and
    the option `--python` of a start command. Return the files that changed.
    """
    following = version_after(current)
    option = re.compile(rf"(--python ){re.escape(current)}(?![.\d])")
    texts = {path: path.read_text(encoding="utf-8") for path in paths}
    changed = []
    for path, text in texts.items():
        if path.name == ".python-version":
            raised = text.replace(current, following)
        else:
            raised = option.sub(rf"\g<1>{following}", text).replace(
                f'requires-python = "{only(current)}"',
                f'requires-python = "{only(following)}"',
            )
        if raised != text:
            path.write_text(raised, encoding="utf-8")
            changed.append(path)
    return changed
