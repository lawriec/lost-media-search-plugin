"""A fake of the Kagi Search API, and the runs of `lmt search` for the tests."""

import json
from pathlib import Path
from typing import Any

import httpx
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import json_of

SEARCH = "kagi.com/api/v1/search"
KEY = "s-123456789"
QUERY = "Doctor Who missing episodes"
USAGE, SETUP, SERVICE, LIMIT = 2, 3, 4, 5


def run(*args: str) -> Result:
    """Run `lmt search` with --json."""
    return CliRunner().invoke(main, ["search", *args, "--json"])


def sent(web: FakeWeb) -> dict[str, Any]:
    """Give the body of the one request."""
    [request] = web.to(SEARCH)
    return json.loads(request.content)


def sent_all(web: FakeWeb) -> list[dict[str, Any]]:
    """Give the body of each request, in their order."""
    return [json.loads(request.content) for request in web.to(SEARCH)]


def group(name: str, key: str) -> list[dict[str, Any]]:
    """Give one group of a recorded answer."""
    data = json_of(f"kagi/{name}")
    assert isinstance(data, dict)
    return data["data"][key]


def groups(**rows: list[dict[str, Any]]) -> httpx.Response:
    """Give an answer with these groups, in the form of the recorded answers."""
    return json_answer({"meta": {}, "data": rows})


def failure(status: int, *messages: str, name: str = "errors") -> httpx.Response:
    """Give an error answer, made by hand in the form of the recorded errors."""
    errors = [{"code": "general.x", "message": message} for message in messages]
    return json_answer({"meta": {}, "data": None, name: errors}, status)


def saved(envelope: dict[str, Any]) -> dict[str, Any]:
    """Give the full result in the file that the envelope names."""
    [path] = envelope["files"]
    return json.loads(Path(path).read_text(encoding="utf-8"))
