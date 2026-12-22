"""A skill, sites and a clock for the tests of the `harness links` command."""

import json
import threading
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner, Result

from harness.commands.cli import main


@dataclass
class FakeSites:
    """Answer each request from `answers`, and move a clock in place of a wait.

    An address with no answer gets `other`, or it fails the test. Thus no test
    calls a real site.
    """

    answers: dict[str, httpx.Response | Exception] = field(default_factory=dict)
    other: httpx.Response | None = None
    requests: list[httpx.Request] = field(default_factory=list)
    waits: list[float] = field(default_factory=list)
    now: float = 1000.0
    lock: threading.Lock = field(default_factory=threading.Lock)

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Keep the request, and give its answer."""
        with self.lock:
            self.requests.append(request)
        answer = self.answers.get(str(request.url), self.other)
        assert answer is not None, f"no answer for {request.url}"
        if isinstance(answer, Exception):
            raise answer
        return answer

    def sleep(self, seconds: float) -> None:
        """Keep the wait, and move the clock."""
        with self.lock:
            self.waits.append(seconds)
            self.now += seconds

    def install(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Replace the network and the clock."""
        monkeypatch.setattr(httpx.HTTPTransport, "handle_request", self.handle)
        monkeypatch.setattr("time.sleep", self.sleep)
        monkeypatch.setattr("time.monotonic", lambda: self.now)

    @property
    def urls(self) -> list[str]:
        """The address of each request, in the order of the requests."""
        return [str(request.url) for request in self.requests]


def write(skill: Path, name: str, text: str) -> Path:
    """Write one file of the skill."""
    path = skill / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def links(*args: str | Path) -> Result:
    """Run the command."""
    return CliRunner().invoke(main, ["links", *map(str, args)])


def states(skill: Path, *args: str | Path) -> dict[str, tuple[str, str]]:
    """Run the command, and give the state and the detail of each address."""
    output = skill.parent / "links.json"
    result = links(skill, "--json", output, *args)
    assert result.exit_code in {0, 1}, result.output
    rows = json.loads(output.read_text(encoding="utf-8"))["addresses"]
    return {row["address"]: (row["state"], row["detail"]) for row in rows}


def write_addresses(skill: Path, *addresses: str) -> None:
    """Write a skill file that names each address in the text."""
    lines = "".join(f"- `{address}`\n" for address in addresses)
    write(skill, "SKILL.md", f"# Search\n\n{lines}")
