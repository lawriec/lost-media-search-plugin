"""The packages that each code base imports, against the packages that it names.

One environment holds the packages of the harness, of the toolkit and of the tools.
A user gets only the packages of the toolkit, so an import of another package
passes each other test here and fails for the user.
"""

import ast
import re
import sys
import tomllib
from importlib.metadata import packages_distributions
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "plugins/lost-media-toolkit/skills/lost-media-search/toolkit"


def imported(folder: Path) -> set[str]:
    """Give the top-level name of each import in the Python files of a folder."""
    names: set[str] = set()
    for path in folder.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names |= {alias.name.partition(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                names.add(node.module.partition(".")[0])
    return names


def named(project: Path) -> set[str]:
    """Give the packages that a project file names, with the ones of its extras."""
    table = tomllib.loads(project.read_text(encoding="utf-8"))["project"]
    extras = table.get("optional-dependencies", {}).values()
    lines = [*table["dependencies"], *(line for extra in extras for line in extra)]
    return {re.split(r"[^\w-]", line)[0] for line in lines}


@pytest.mark.parametrize(
    ("code", "project"),
    [
        (ROOT / "harness", ROOT / "pyproject.toml"),
        (TOOLKIT / "src/lost_media_toolkit", TOOLKIT / "pyproject.toml"),
    ],
    ids=["harness", "toolkit"],
)
def test_each_import_is_of_a_package_that_the_project_names(
    code: Path, project: Path
) -> None:
    """The standard library and the code base itself need no package."""
    outside = imported(code) - set(sys.stdlib_module_names) - {code.name}
    packages = packages_distributions()
    assert outside, f"no import in {code}"

    unnamed = {
        name
        for name in outside
        if not {package.lower() for package in packages.get(name, [])} & named(project)
    }

    assert unnamed == set()
