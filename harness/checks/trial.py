"""A trial project: which versions uv finds for a list of packages.

A trial takes no source package, because a user may have no compiler.
"""

import json
import tempfile
import tomllib
from collections.abc import Sequence
from pathlib import Path

from harness.models.process import can_lock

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


def requirements(package: Path) -> list[str]:
    """Return each package that a project file needs, also in an extra."""
    project = tomllib.loads(package.read_text(encoding="utf-8"))["project"]
    extras = project.get("optional-dependencies", {}).values()
    return [*project["dependencies"], *(line for extra in extras for line in extra)]


def resolve(packages: Sequence[str], python: str) -> dict[str, str] | None:
    """Return the newest version of each package that goes with the others, or None.

    Each version has a build for `python` on each platform of a user.
    """
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder)
        (project / "pyproject.toml").write_text(
            TRIAL.format(
                python=python,
                packages=json.dumps(packages),
                platforms=json.dumps(PLATFORMS),
            ),
            encoding="utf-8",
        )
        if not can_lock(project):
            return None
        lock = tomllib.loads((project / "uv.lock").read_text(encoding="utf-8"))
    return {entry["name"]: entry["version"] for entry in lock.get("package", [])}
