"""How the tests read and write the search log of an investigation."""

import json
from pathlib import Path
from typing import Any

from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

FILE = "search-log.jsonl"


def case(tmp_path: Path, name: str = "case") -> Path:
    """Make an investigation with the toolkit, and give its folder."""
    result = CliRunner().invoke(main, ["init", name, "--in", str(tmp_path)])
    assert result.exit_code == 0, result.output
    return tmp_path / name


def lines_of(folder: Path) -> list[dict[str, Any]]:
    """Give each line of the log, in the order of the file."""
    text = (folder / FILE).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.split("\n") if line]


def line(time: str = "2026-12-24T10:00:00Z", **fields: object) -> dict[str, Any]:
    """Give one line of the log, with these fields in place of the usual ones."""
    return {
        "time": time,
        "command": "search",
        "input": "clockman",
        "results": 3,
        "error": None,
        "files": [],
        "note": None,
        "by": "lmt",
        **fields,
    }


def write(folder: Path, *lines: dict[str, Any] | str) -> None:
    """Write the log with these lines. A text goes into the file as it is."""
    texts = [each if isinstance(each, str) else json.dumps(each) for each in lines]
    (folder / FILE).write_text("".join(f"{each}\n" for each in texts), encoding="utf-8")


def run(*args: str) -> Result:
    """Run a command of the toolkit."""
    return CliRunner().invoke(main, list(args))


def envelope(*args: str) -> dict[str, Any]:
    """Run a command with --json, and give its envelope."""
    return json.loads(run(*args, "--json").stdout)
