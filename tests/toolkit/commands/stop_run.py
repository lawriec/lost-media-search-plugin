"""The files of an investigation, and the run of `lmt check-stop` on them."""

import json
from pathlib import Path
from typing import Any

from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

DEPTH = "<!-- One of: plan only, plan and leads, all avenues. -->"
REASON = "- Reason of the stop:"
TOTAL = "- Total of the downloads: 0 MB, with no limit yet"
STATE = "- State of the investigation: intake"
DONE = "- A1 | high | done | the web archives | none | no copy in them"
ENTRY = "### U1: Send the letter\n\n- For: A2\n- State: open on 2026-12-24"


def new_file(tmp_path: Path) -> Path:
    """Make a new investigation, and give its entry file."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])
    return tmp_path / "case" / "INVESTIGATION.md"


def long_run(
    tmp_path: Path,
    *avenues: str,
    reason: str = "the depth is done",
    total: str = "640 MB of 2 GB",
    entries: str = ENTRY,
) -> Path:
    """Write a file with an approved brief, from the template of the toolkit."""
    path = new_file(tmp_path)
    text = path.read_text(encoding="utf-8")
    lines = "\n".join(avenues or (DONE,))
    for old, new in (
        (STATE, STATE.replace("intake", "stopped")),
        (DEPTH, "all avenues"),
        (REASON, f"{REASON} {reason}"),
        (TOTAL, f"- Total of the downloads: {total}"),
        ("## Avenues\n", f"## Avenues\n\n{lines}\n"),
        ("## For the user\n", f"## For the user\n\n{entries}\n"),
    ):
        assert text.count(old) == 1
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    return path


def change(path: Path, old: str, new: str) -> Path:
    """Replace a text of the file that is there one time."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path


def check(path: Path) -> dict[str, Any]:
    """Run the command on the folder of the file, and give its result."""
    before = sorted(path.parent.rglob("*")), path.read_bytes()
    args = ["check-stop", "--investigation", str(path.parent), "--json"]
    result = CliRunner().invoke(main, args)
    assert result.exit_code == 0, result.output
    assert (sorted(path.parent.rglob("*")), path.read_bytes()) == before
    return json.loads(result.stdout)["result"]


def told(path: Path) -> list[str]:
    """Give the text of each point of the result."""
    return [point["text"] for point in check(path)["points"]]


def note_of(path: Path, section: str) -> str:
    """Give the comment of a section of the template."""
    text = path.read_text(encoding="utf-8")
    return (
        text.partition(f"\n## {section}\n")[2].partition("<!--")[2].partition("-->")[0]
    )
