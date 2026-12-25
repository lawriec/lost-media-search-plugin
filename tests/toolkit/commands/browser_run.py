"""What the test files of `lmt browser` share: the run of the command."""

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import process
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_browser import FakeBrowser

URL = "https://example.org/a"


def with_chromium(monkeypatch: pytest.MonkeyPatch, folder: Path) -> FakeBrowser:
    """Give a false Playwright with a Chromium on this computer."""
    made = FakeBrowser.install(monkeypatch, folder)
    made.put_chromium()
    monkeypatch.setattr(process, "run", made.run)
    return made


def invoke(*args: str) -> Result:
    """Run `lmt browser`."""
    return CliRunner().invoke(main, ["browser", *args])


def envelope_of(*args: str) -> dict[str, Any]:
    """Run `lmt browser` with --json, and give the envelope."""
    return json.loads(invoke(*args, "--json").stdout)
