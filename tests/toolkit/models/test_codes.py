"""The list of the error codes, the table of the docs and the code agree."""

import re
from collections import Counter
from pathlib import Path
from typing import TypeAliasType, get_args

import lost_media_toolkit
import pytest
from lost_media_toolkit.models import codes
from lost_media_toolkit.models.errors import (
    DefectError,
    InvalidInputError,
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)

TABLE = Path(__file__).parents[3] / "docs" / "forms.md"
ROW = re.compile(r"^\| `(\w+)` \| ([1-5]) \| .*\S \|$", re.MULTILINE)
PACKAGE = Path(lost_media_toolkit.__file__).parent
CODES: dict[TypeAliasType, type[ToolkitError]] = {
    codes.DefectCode: DefectError,
    codes.InputCode: InvalidInputError,
    codes.SetupCode: SetupMissingError,
    codes.ServiceCode: ServiceFailedError,
    codes.NetworkCode: NetworkBlockedError,
    codes.LimitCode: RateLimitedError,
}
LISTED = [
    (code, error.exit_code)
    for codes_of_class, error in CODES.items()
    for code in get_args(codes_of_class.__value__)
]


def test_the_table_of_the_docs_has_each_code_with_its_exit_code() -> None:
    """A code that is in only one of the two fails, and also another exit code."""
    table = [
        (code, int(exit_code))
        for code, exit_code in ROW.findall(TABLE.read_text(encoding="utf-8"))
    ]

    assert sorted(table) == sorted(LISTED)


def test_a_code_has_one_exit_code() -> None:
    """A code is one time in the lists of all error classes."""
    counts = Counter(code for code, _ in LISTED)

    assert [code for code, count in counts.items() if count > 1] == []


@pytest.mark.parametrize("code", [code for code, _ in LISTED])
def test_a_module_uses_the_code(code: str) -> None:
    """A code that no command can give goes out of the list."""
    modules = [path for path in PACKAGE.rglob("*.py") if path.name != "codes.py"]

    assert any(f'"{code}"' in path.read_text(encoding="utf-8") for path in modules)
