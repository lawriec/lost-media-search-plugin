"""A fake of the programs and the ports of the local SearXNG: no real process.

`uv` makes no environment, and a long process only opens its port.
"""

import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from lost_media_toolkit.client import ports, process, state

FIRST_PORT = 40001
OWNER_ONLY = 0o600


class FakePrograms:
    """The programs that ran, the long processes, and the ports that listen."""

    def __init__(self) -> None:
        """Start with no process and no port."""
        self.commands: list[list[str]] = []
        self.started: list[dict[str, str | None]] = []
        self.settings: list[dict] = []
        self.alive: set[int] = set()
        self.dead_ports: dict[int, str] = {}
        self.fail: Exception | None = None
        self.stops_at_once = False
        self.never_listens = False
        self.waits: list[float] = []

    @classmethod
    def install(cls, monkeypatch: pytest.MonkeyPatch) -> "FakePrograms":
        """Put the fake at the boundaries: the processes and the ports."""
        fake = cls()
        monkeypatch.setattr(process, "run", fake.run)
        monkeypatch.setattr(process, "start", fake.start)
        monkeypatch.setattr(process, "is_running", fake.is_running)
        monkeypatch.setattr(process, "stop", fake.stop)
        monkeypatch.setattr(ports, "free_port", fake.free_port)
        monkeypatch.setattr(ports, "refusal", fake.refusal)
        return fake

    def run(self, args: Sequence[object], **_options: object) -> process.Completed:
        """Keep the command, and fail when the test asks for it."""
        command = [str(arg) for arg in args]
        self.commands.append(command)
        if self.fail is not None:
            raise self.fail
        if "venv" in command:
            packages = Path(command[-1]) / "Lib" / "site-packages"
            packages.mkdir(parents=True, exist_ok=True)
        return process.Completed(tuple(command), 0, "", "")

    def start(
        self,
        args: Sequence[object],
        *,
        log: Path,
        cwd: Path,
        env: Mapping[str, str | None],
    ) -> process.Running:
        """Start a fake process, which listens unless the test says no."""
        settings = Path(env["SEARXNG_SETTINGS_PATH"] or "")
        self.started.append(
            {**env, "args": " ".join(str(arg) for arg in args), "cwd": str(cwd)}
        )
        with log.open("a", encoding="utf-8") as sink:
            sink.write("the last line of the log")
        self.settings.append(json.loads(settings.read_text(encoding="utf-8")))
        port = self.settings[-1]["server"]["port"]
        running = process.Running(pid=len(self.started), started=1.0)
        if not self.stops_at_once:
            self.alive.add(running.pid)
        if self.never_listens or self.stops_at_once:
            self.dead_ports[port] = "Connection refused"
        return running

    def is_running(self, running: process.Running) -> bool:
        """Tell if the fake process runs."""
        return running.pid in self.alive

    def stop(self, running: process.Running) -> bool:
        """Stop the fake process."""
        found = running.pid in self.alive
        self.alive.discard(running.pid)
        return found

    def free_port(self) -> int:
        """Give a new port for each process."""
        return FIRST_PORT + len(self.started)

    def refusal(self, _host: str, port: int, **_options: object) -> str | None:
        """Give the reason of a port that the test closed."""
        return self.dead_ports.get(port)


def settings_of(name: str) -> dict:
    """Give the settings file of one process."""
    path = state.state_dir() / "searxng" / f"{name}.yml"
    return json.loads(path.read_text(encoding="utf-8"))


def only_the_user_reads(name: str) -> bool:
    """Tell if a file in the folder of SearXNG has mode 0600.

    Windows has no such mode, and the state folder there is private to the user.
    """
    mode = (state.state_dir() / "searxng" / name).stat().st_mode & 0o777
    return os.name != "posix" or mode == OWNER_ONLY
