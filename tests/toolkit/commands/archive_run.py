"""How the tests of `lmt archive` run a command, and read its envelope."""

import json
from pathlib import Path
from typing import Any

import httpx
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.recorded import answer

CDX = "web.archive.org/cdx/search/cdx"
AVAILABLE = "archive.org/wayback/available"
PLAYBACK = "web.archive.org/web/"


def wayback(name: str) -> httpx.Response:
    """Give a recorded answer of the Wayback Machine."""
    return answer(f"wayback-machine/{name}")


def run(*args: str) -> tuple[int, dict[str, Any]]:
    """Run `lmt archive` with --json, and give the exit code and the envelope."""
    result = CliRunner().invoke(main, ["archive", *args, "--json"])
    return result.exit_code, json.loads(result.stdout)


def passed(*args: str) -> dict[str, Any]:
    """Run a command that must pass, and give its result with each row.

    A long list is in a file, and the envelope has only its first rows.
    """
    code, envelope = run(*args)
    assert code == 0, envelope["error"]
    if args[0] == "list" and envelope["files"]:
        return json.loads(Path(envelope["files"][0]).read_text(encoding="utf-8"))
    return envelope["result"]


def text_of(*args: str) -> tuple[list[str], str]:
    """Run a command that must pass, and give the lines of stdout, and stderr."""
    result = CliRunner().invoke(main, ["archive", *args])
    assert result.exit_code == 0, result.stderr
    return result.stdout.splitlines(), result.stderr


def times(result: dict[str, Any]) -> list[str]:
    """Give the timestamp of each capture of a list."""
    return [row["timestamp"] for row in result["captures"]]


def reasons(result: dict[str, Any]) -> dict[str, str]:
    """Give the reason of each crawl that a command did not read, by its ID."""
    not_read = result["archives"]["commoncrawl"]["crawls_not_read"]
    return {crawl["id"]: crawl["reason"] for crawl in not_read}


def read(result: dict[str, Any]) -> list[str]:
    """Give the ID of each crawl that a command read."""
    crawls = result["archives"]["commoncrawl"]["crawls_read"]
    return [crawl["id"] for crawl in crawls]
