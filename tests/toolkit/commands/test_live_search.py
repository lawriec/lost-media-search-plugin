"""The command `lmt search` with the real SearXNG, from an empty state folder."""

import json
import socketserver
import threading
from collections.abc import Iterator
from pathlib import Path

import httpx
import psutil
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import ports, process, state
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.services import searxng_server
from lost_media_toolkit.services.searxng_checks import CONTACT_ENGINES

from tests.toolkit.commands.test_start import SKILL, start, without_keys

pytestmark = pytest.mark.live

QUERY = "Doctor Who missing episodes"
FILM = "ノストラダムスの大予言 1974"


@pytest.fixture(autouse=True)
def stop_each_process() -> Iterator[None]:
    """Leave no process of SearXNG after a test."""
    yield
    searxng_server.stop()


@pytest.fixture
def closing_port() -> Iterator[int]:
    """Give a port that accepts each connection and closes it."""
    with socketserver.TCPServer(
        (ports.LOCAL, 0), socketserver.BaseRequestHandler
    ) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        yield server.server_address[1]
        server.shutdown()
        thread.join()


def lmt(*args: str, exit_code: int = 0) -> dict:
    """Run `lmt search` with --json, and give its envelope."""
    result = CliRunner().invoke(main, ["search", *args, "--json"])
    assert result.exit_code == exit_code, result.output
    return json.loads(result.stdout)


def test_a_search_installs_searxng_and_gives_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first search installs and starts SearXNG, and the next one uses it.

    The state folder can hold a user name with spaces and in each script.
    """
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "Jörg 日本" / "state"))
    assert not state.state_dir().exists()

    first = lmt(QUERY)["result"]
    region = lmt(FILM, "--region", "jp")["result"]

    assert first["results"]
    assert first["answered_engines"]
    assert region["language"] == "ja-JP"
    assert any(".jp" in row["url"] or "ja." in row["url"] for row in region["results"])
    records = list((state.state_dir() / "searxng").glob("*.json"))
    assert [path.name for path in records] == ["default.json"]
    record = json.loads(records[0].read_text(encoding="utf-8"))
    running = process.Running(record["pid"], record["started"])
    assert process.is_running(running)
    assert lmt("--stop")["result"] == {"stopped": ["default"]}
    assert not process.is_running(running)


def test_the_process_continues_after_the_start_command(tmp_path: Path) -> None:
    """The process does not end with `uvx`, and the next command uses it."""
    env = without_keys(tmp_path / "state")
    record = tmp_path / "state" / "searxng" / "default.json"

    first = start(SKILL, "search", QUERY, cwd=tmp_path, env=env)
    text = record.read_text(encoding="utf-8")
    second = start(SKILL, "search", QUERY, cwd=tmp_path, env=env)
    kept = record.read_text(encoding="utf-8")
    server = psutil.Process(json.loads(text)["pid"])
    members = [server, *server.children(recursive=True)]
    stopped = start(SKILL, "search", "--stop", cwd=tmp_path, env=env)

    assert first.returncode == second.returncode == 0, first.stderr + second.stderr
    assert kept == text
    assert stopped.stdout == "Stopped each SearXNG process: default.\n"
    assert not any(member.is_running() for member in members)


def test_a_contact_address_loads_the_engines_that_need_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The test reads the list of the engines, and it sends no query to them.

    The address is an example, so it must not go to a service.
    """
    monkeypatch.setenv("LMT_CONTACT", "contact@example.org")

    port = searxng_server.ensure(searxng_server.DEFAULT, None)

    config = httpx.get(f"http://{ports.LOCAL}:{port}/config", timeout=30).json()
    assert set(CONTACT_ENGINES) <= {engine["name"] for engine in config["engines"]}


def test_a_dead_proxy_sends_no_search(monkeypatch: pytest.MonkeyPatch) -> None:
    """The command stops before it installs or starts SearXNG."""
    monkeypatch.setenv("LMT_PROXY_JP", f"socks5://127.0.0.1:{ports.free_port()}")

    error = lmt(FILM, "--region", "jp", exit_code=ServiceFailedError.exit_code)["error"]

    assert error["code"] == "dead_proxy"
    assert error["not_done"] == "no search was sent."
    assert not (state.state_dir() / "searxng").exists()


def test_no_search_goes_around_a_proxy_that_fails(
    monkeypatch: pytest.MonkeyPatch, closing_port: int
) -> None:
    """The port accepts each connection and closes it, and NO_PROXY names each host.

    A result would show that a request went out directly.
    """
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("no_proxy", "*")
    monkeypatch.setenv("LMT_PROXY_JP", f"socks5://127.0.0.1:{closing_port}")

    failed = ServiceFailedError.exit_code
    for args in (("--category", "general"), ("--engines", "yandex,google cse")):
        error = lmt(FILM, "--region", "jp", *args, exit_code=failed)["error"]
        assert error["code"] == "proxy_failed", error
