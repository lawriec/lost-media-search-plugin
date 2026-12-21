"""The next minor version of Python: its builds, and the places that name the version.

The toolkit runs on one minor version of Python, because each of its packages
must have a build for that version.
"""

import json
import re
import tempfile
import tomllib
from collections.abc import Iterable
from pathlib import Path

from harness.models.process import can_lock

RANGE = re.compile(r">=(3\.\d+),<(3\.\d+)")
PLATFORMS = (
    "sys_platform == 'linux' and platform_machine == 'x86_64'",
    "sys_platform == 'darwin' and platform_machine == 'arm64'",
    "sys_platform == 'win32' and platform_machine == 'AMD64'",
)
TRIAL = """[project]
name = "trial"
version = "0"
requires-python = "{python}"
dependencies = {packages}

[tool.uv]
no-build = true
package = false
required-environments = {platforms}
"""


def version_after(version: str) -> str:
    """Return the minor version after `version`, for example 3.14 for 3.13."""
    major, minor = version.split(".")
    return f"{major}.{int(minor) + 1}"


def _only(version: str) -> str:
    return f">={version},<{version_after(version)}"


def python_of(package: Path) -> str | None:
    """Return the one minor version that a project file requires, or None."""
    project = tomllib.loads(package.read_text(encoding="utf-8"))["project"]
    match = RANGE.fullmatch(project["requires-python"])
    return match[1] if match and _only(match[1]) == match[0] else None


def packages_with_no_build(package: Path, version: str) -> list[str]:
    """Return the packages of a project file that have no build for `version`.

    Each package, also one of an extra, gets its own trial project, because the
    lock of one large project names only the first package that stops it.
    """
    project = tomllib.loads(package.read_text(encoding="utf-8"))["project"]
    extras = project.get("optional-dependencies", {}).values()
    needed = [*project["dependencies"], *(line for extra in extras for line in extra)]
    missing = []
    for line in needed:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "pyproject.toml").write_text(
                TRIAL.format(
                    python=_only(version),
                    packages=json.dumps([line]),
                    platforms=json.dumps(PLATFORMS),
                ),
                encoding="utf-8",
            )
            if not can_lock(Path(folder)):
                missing.append(re.split(r"[^\w.-]", line)[0])
    return missing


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
                f'requires-python = "{_only(current)}"',
                f'requires-python = "{_only(following)}"',
            )
        if raised != text:
            path.write_text(raised, encoding="utf-8")
            changed.append(path)
    return changed
