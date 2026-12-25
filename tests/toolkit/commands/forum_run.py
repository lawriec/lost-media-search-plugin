"""How the tests of `lmt forum` run a command, and change a recorded answer."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import html_answer, json_answer
from tests.toolkit.recorded import answer

FORUM = "forums.lostmediawiki.com"
OLD = "/thread/9440"
RULES = "/thread/7678"
CDX = "web.archive.org/cdx/search/cdx"
PLAYBACK = "web.archive.org/web/"
ARCHIVE_WIKI = "lostmediaarchive.fandom.com"
SCROLLS = "elderscrolls.fandom.com"
SCRIPT = "/wikia.php"

type Data = dict[str, Any]


def page(name: str) -> httpx.Response:
    """Give a recorded page of the forum, or a recorded answer of its captures."""
    return answer(f"forum/{name}")


def talk(name: str) -> httpx.Response:
    """Give a recorded answer of the Discussions of Fandom."""
    return answer(f"fandom-discussions/{name}")


def changed_page(name: str, *changes: tuple[str, str]) -> httpx.Response:
    """Give a recorded page with a part of its text replaced."""
    text = page(name).text
    for old, new in changes:
        assert old in text
        text = text.replace(old, new)
    return html_answer(200, text)


def changed_talk(name: str, change: Callable[[Data], None]) -> httpx.Response:
    """Give a recorded answer of Fandom after a change of its data."""
    data = talk(name).json()
    change(data)
    return json_answer(data)


def call(*args: str) -> Result:
    """Run `lmt forum`."""
    return CliRunner().invoke(main, ["forum", *args])


def run(*args: str) -> tuple[int, Data]:
    """Run `lmt forum` with --json, and give the exit code and the envelope."""
    result = call(*args, "--json")
    return result.exit_code, json.loads(result.stdout)


def passed(*args: str) -> Data:
    """Run a command that must pass, and give its result."""
    code, envelope = run(*args)
    assert code == 0, envelope["error"]
    return envelope["result"]


def failed(*args: str) -> Data:
    """Run a command that must fail, and give its envelope."""
    code, envelope = run(*args)
    assert code != 0
    return envelope


def read(result: Data) -> str:
    """Give the text file of a thread."""
    return Path(result["path"]).read_text(encoding="utf-8")
