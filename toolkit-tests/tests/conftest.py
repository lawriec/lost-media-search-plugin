"""Shared fixtures of the toolkit tests."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def in_a_temporary_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run each test in a temporary folder, so that no test writes into the repo."""
    monkeypatch.chdir(tmp_path)
