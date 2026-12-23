"""The command `lmt search` with the real service. One run costs 0.012 USD."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.model_web import investigation, lines_of

pytestmark = pytest.mark.live


def test_a_search_gives_results_and_writes_its_line(tmp_path: Path) -> None:
    """The ledger has the one paid call, and the file has each result."""
    ledger = investigation(tmp_path)

    result = CliRunner().invoke(
        main, ["search", "Doctor Who missing episodes", "--json"]
    )

    assert result.exit_code == 0, result.output
    envelope = json.loads(result.stdout)
    assert envelope["result"]["results"]
    [path] = envelope["files"]
    rows = json.loads(Path(path).read_text(encoding="utf-8"))["results"]
    assert len(rows) >= len(envelope["result"]["results"])
    article = "https://en.wikipedia.org/wiki/Doctor_Who_missing_episodes"
    assert article in {row["url"] for row in rows}
    [line] = lines_of(ledger)
    assert (line["command"], line["service"], line["usd"]) == ("search", "kagi", 0.012)
