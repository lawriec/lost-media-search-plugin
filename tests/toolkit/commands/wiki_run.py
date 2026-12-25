"""How the tests of `lmt wiki` run a command, and read its envelope."""

import json
from pathlib import Path
from typing import Any

import httpx
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import Answer, FakeWeb, json_answer
from tests.toolkit.recorded import answer

LOST = "lostmediawiki.com"
FANDOM = "lostmediaarchive.fandom.com"
SPANISH = "lostmedia.fandom.com/es"
WIKIPEDIA = "en.wikipedia.org"
WIKIDATA = "www.wikidata.org/w/api.php"
APIS = {
    LOST: (f"{LOST}/w/api.php", "site-lost-media"),
    FANDOM: (f"{FANDOM}/api.php", "site-fandom"),
    SPANISH: ("lostmedia.fandom.com/es/api.php", "site-spanish"),
    WIKIPEDIA: (f"{WIKIPEDIA}/w/api.php", "site-wikipedia"),
}


def wiki(name: str) -> httpx.Response:
    """Give a recorded answer of a wiki."""
    return answer(f"wiki/{name}")


def add(web: FakeWeb, host: str, *answers: str | Answer) -> None:
    """Give a wiki the facts of its site, and then these answers in order."""
    api, site = APIS[host]
    made = [wiki(each) if isinstance(each, str) else each for each in answers]
    web.add(api, wiki(site), *made)


def params(web: FakeWeb, number: int = -1) -> httpx.QueryParams:
    """Give the parameters of one request, the last one by default."""
    return web.requests[number].url.params


def failed(code: str) -> httpx.Response:
    """Give an error of the API, which has the status 200. The test makes it by hand."""
    return json_answer({"error": {"code": code, "info": f"The text of {code}."}})


def answer_of(*titles: str, more: str | None = None) -> httpx.Response:
    """Give the answer for these pages. With `more`, the last one has no text yet.

    The test makes it by hand, because a real one with so many pages is large.
    """
    pages: list[dict[str, object]] = [
        {
            "title": title,
            "revisions": [{"revid": 1, "slots": {"main": {"content": title}}}],
        }
        for title in titles
    ]
    data: dict[str, object] = {"query": {"pages": pages}}
    if more is not None:
        pages.append({"title": more})
        data["continue"] = {"rvcontinue": "7", "continue": "||"}
    return json_answer(data)


def run(*args: str, stdin: bytes = b"") -> tuple[int, dict[str, Any]]:
    """Run `lmt wiki` with --json, and give the exit code and the envelope."""
    result = CliRunner().invoke(main, ["wiki", *args, "--json"], input=stdin)
    return result.exit_code, json.loads(result.stdout)


def passed(*args: str) -> dict[str, Any]:
    """Run a command that must pass, and give its result."""
    code, envelope = run(*args)
    assert code == 0, envelope["error"]
    return envelope["result"]


def text_of(*args: str) -> tuple[list[str], str]:
    """Run a command that must pass, and give the lines of stdout, and stderr."""
    result = CliRunner().invoke(main, ["wiki", *args])
    assert result.exit_code == 0, result.stderr
    return result.stdout.splitlines(), result.stderr


def read(path: str) -> str:
    """Give the text of a result file."""
    return Path(path).read_text(encoding="utf-8")
