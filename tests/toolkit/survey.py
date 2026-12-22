"""The task `uv run task survey`: ask the search engines of SearXNG one time each.

    uv run task survey               write survey-search-engines-<date>.md
    uv run task survey -- <file>     write another file

An engine refuses some addresses and not others, so the answers are true for the
address of this computer on this day. The survey takes about 10 minutes. It installs
SearXNG in a temporary folder, so it does not change the SearXNG of the user.
"""

import os
import re
import sys
import tempfile
import time
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import click
import httpx
import yaml
from lost_media_toolkit.client import http, ports, state
from lost_media_toolkit.commands.search import CATEGORIES
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.services import searxng_server
from lost_media_toolkit.services.searxng_settings import (
    CHALLENGE_ENGINES,
    REGION_ENGINES,
    SETTINGS,
)

# One engine gets this time, which is longer than the time of a normal search, so
# that the table shows how long a slow engine needs.
TIME_LIMIT = 20.0
POLICY = http.HostPolicy(connect=10, read=3 * TIME_LIMIT)
SUBJECT = "Doctor Who"
QUERIES = {"general": "Doctor Who missing episodes"}
# Some engines give the title of the series only in their own language.
TITLES = re.compile(
    r"doctor\W*who|dr\W*who|神秘博士|ドクター|닥터|доктор кто", re.IGNORECASE
)
# `lmt search --category` has no name for these, and they can help with lost media.
MORE_CATEGORIES = ("movies", "shopping", "social media")
MORE_ENGINES = ("fyyd", "goodreads", "podchaser", "steam")
# These engines are in a category of the search, but they do not search the web.
NOT_SEARCHES = frozenset({"currency", "icons", "translate"})
# These engines need a server of the user.
OWN_SERVER = ("elasticsearch", "torznab eztv")
KEY = re.compile(r"""["']require_api_key["']:\s*True""")
REFUSALS = ("access denied", "CAPTCHA", "too many requests")
TITLE_LENGTH = 60
HEADINGS = (
    "Engine",
    "Category",
    "On in `lmt search`",
    "Answer",
    "Results",
    "With the title",
    "Seconds",
    "First result",
)


@dataclass(frozen=True)
class Row:
    """What one engine did."""

    engine: str
    category: str
    on: str
    answer: str
    results: int
    with_title: int
    seconds: float
    first: str

    def line(self) -> str:
        """Give the row of the Markdown table."""
        cells = (
            self.engine,
            self.category,
            self.on,
            self.answer,
            self.results,
            self.with_title,
            f"{self.seconds:.1f}",
            self.first,
        )
        return f"| {' | '.join(str(cell) for cell in cells)} |"


def _body(response: httpx.Response) -> dict[str, Any]:
    body = http.json_body(response)
    assert isinstance(body, dict)
    return body


def _engines(url: str, client: http.Client) -> list[dict[str, Any]]:
    return _body(client.get(f"{url}/config"))["engines"]


def _needs_key(engine: dict[str, Any], source: Path) -> bool:
    if engine.get("about", {}).get("require_api_key"):
        return True
    module = source / "searx" / "engines" / f"{engine['engine']}.py"
    return module.is_file() and bool(KEY.search(module.read_text(encoding="utf-8")))


def _settings(source: Path) -> dict[str, Any]:
    """Give the settings that load each engine with no key and no captcha."""
    text = (source / "searx" / "settings.yml").read_text(encoding="utf-8")
    off = (*CHALLENGE_ENGINES, *OWN_SERVER)
    chosen = {engine["name"]: engine for engine in SETTINGS["engines"]}
    engines = [
        {
            **chosen.get(engine["name"], {}),
            "name": engine["name"],
            "inactive": engine["name"].lower() in off or _needs_key(engine, source),
            "timeout": TIME_LIMIT,
        }
        for engine in yaml.safe_load(text)["engines"]
    ]
    limits = dict.fromkeys(("request_timeout", "max_request_timeout"), TIME_LIMIT)
    return {**SETTINGS, "outgoing": limits, "engines": engines}


def _category(engine: dict[str, Any]) -> str | None:
    """Give the category of the survey for one engine, or None for no request."""
    names = engine["categories"]
    if NOT_SEARCHES.intersection(names):
        return None
    if engine["name"] in MORE_ENGINES:
        return "other"
    found = [name for name in (*CATEGORIES, *MORE_CATEGORIES) if name in names]
    return found[0] if found else None


def _on(engine: dict[str, Any]) -> str:
    """Tell when `lmt search` asks the engine: always, for some regions, or never."""
    if engine["enabled"] and not set(CATEGORIES).isdisjoint(engine["categories"]):
        return "yes"
    name = engine["name"]
    regions = [code for code, names in REGION_ENGINES.items() if name in names]
    return ", ".join(regions) or "no"


def _answer(name: str, body: dict[str, Any], timing: str) -> str:
    failed = dict(body["unresponsive_engines"])
    if name in failed:
        reason = failed[name]
        refused = any(reason.endswith(text) for text in REFUSALS)
        return f"{'refuses' if refused else 'error'}: {reason}"
    return "answers" if f"_{name};" in timing else "not asked"


def _failed(name: str, category: str, on: str, error: ToolkitError) -> Row:
    answer = f"error: {error.message}".replace("|", "/")
    return Row(name, category, on, answer, 0, 0, 0.0, "")


def _ask(client: http.Client, url: str, name: str, category: str, on: str) -> Row:
    params = {
        "q": QUERIES.get(category, SUBJECT),
        "format": "json",
        "language": "all",
        "engines": name,
    }
    start = time.monotonic()
    try:
        response = client.get(f"{url}/search", params=params, policy=POLICY)
        body = _body(response)
    except ToolkitError as error:
        return _failed(name, category, on, error)
    seconds = time.monotonic() - start
    rows = body["results"]
    texts = [f"{row['title']} {row.get('content')} {row['url']}" for row in rows]
    return Row(
        engine=name,
        category=category,
        on=on,
        answer=_answer(name, body, response.headers.get("server-timing", "")),
        results=len(rows),
        with_title=sum(bool(TITLES.search(text)) for text in texts),
        seconds=seconds,
        first=" ".join(rows[0]["title"].replace("|", "/").split())[:TITLE_LENGTH]
        if rows
        else "",
    )


def _rows() -> Iterable[Row]:
    """Ask each engine, one after the other, and give what it did."""
    port = searxng_server.ensure(searxng_server.DEFAULT, None)
    source = state.state_dir() / "searxng" / "src" / searxng_server.COMMIT
    with http.Client() as client:
        usual = _engines(f"http://{ports.LOCAL}:{port}", client)
        on = {engine["name"]: _on(engine) for engine in usual}
        port = searxng_server.ensure("survey", None, _settings(source))
        url = f"http://{ports.LOCAL}:{port}"
        for engine in _engines(url, client):
            name, category = engine["name"], _category(engine)
            if category is not None:
                yield _ask(client, url, name, category, on.get(name, "no"))


def _table(rows: Sequence[Row], today: date) -> str:
    order = [*CATEGORIES, *MORE_CATEGORIES, "other"]
    general = QUERIES["general"]
    lines = [
        f"# Survey of the search engines, {today.isoformat()}",
        "",
        f"SearXNG is at the commit `{searxng_server.COMMIT}`.",
        f"Each engine got one query: `{general}` for `general`, or `{SUBJECT}`.",
        f"An engine had {TIME_LIMIT:g} seconds.",
        "",
        f"| {' | '.join(HEADINGS)} |",
        f"|{' --- |' * len(HEADINGS)}",
        *(row.line() for name in order for row in rows if row.category == name),
    ]
    return "\n".join(lines) + "\n"


def main(args: Sequence[str], *, today: date) -> None:
    """Ask each engine, and write the table to the file."""
    path = Path(args[0] if args else f"survey-search-engines-{today.isoformat()}.md")
    rows = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        os.environ["LMT_HOME"] = home
        try:
            for row in _rows():
                click.echo(f"{row.engine}: {row.answer}, {row.results} results")
                rows.append(row)
        finally:
            searxng_server.stop()
    path.write_text(_table(rows, today), encoding="utf-8")
    click.echo(f"The table is in {path}.")


if __name__ == "__main__":
    main(sys.argv[1:], today=datetime.now(UTC).date())
