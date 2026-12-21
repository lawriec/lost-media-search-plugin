"""The local SearXNG: its install, its settings and its processes.

The process `default` serves each search with no proxy, and a region with a proxy
has its own process. All processes use one source folder and one environment.
"""

import hashlib
import json
import os
import secrets
import shutil
import sys
import tarfile
import tempfile
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lost_media_toolkit.client import http, ports, process, state, terminal
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    SetupMissingError,
)

DEFAULT = "default"
COMMIT = "7338ddb4683a620c534c4803b7c29dc091949131"
ARCHIVE_URL = "https://github.com/searxng/searxng/archive"
# The requirements of SearXNG lock only its direct packages. This date keeps the
# packages below them at the versions of the commit.
PACKAGES_UNTIL = "2026-12-21T00:00:00Z"
PYTHON = "3.13"
INSTALL_WAIT = 600.0
START_WAIT = 120.0
POLL = 0.1
NOT_DONE = "no search was sent."
INSTALL_REMEDY = "allow access to github.com and pypi.org, then run the command again."
# The first list has engines for words and money, which are no web search.
# The answers of Bing have no relation to the query.
# Radio Browser looks up a host name at the start, around the proxy of a region.
# Yahoo is a second index next to Google, and it gives suggestions.
ENGINES = [
    *(
        {"name": name, "disabled": True}
        for name in ("currency", "dictzone", "lingva", "mymemory translated")
    ),
    {"name": "bing", "disabled": True},
    {"name": "radio browser", "inactive": True},
    {"name": "yahoo", "disabled": False},
]


@dataclass(frozen=True)
class Server:
    """A process of SearXNG: its port, and a hash of the setup that it started with."""

    running: process.Running
    port: int
    setup: str


def _folder() -> Path:
    return state.ensure("searxng")


def _get_source(source: Path) -> None:
    shutil.rmtree(source.parent, ignore_errors=True)
    source.parent.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=source.parent) as name:
        temporary = Path(name)
        packed = temporary / "source.tar.gz"
        with http.Client() as client:
            client.download(f"{ARCHIVE_URL}/{COMMIT}.tar.gz", packed)
        with tarfile.open(packed) as archive:
            archive.extractall(temporary, filter="data")
        (temporary / f"searxng-{COMMIT}").rename(source)


def _install(folder: Path) -> Path:
    """Get the source and the packages if they are not there, and give the source."""
    source, environment = folder / "src" / COMMIT, folder / "venv"
    # The marker is in the environment, so a new environment removes it.
    marker = environment / "searxng-commit"
    if state.read_json(marker) == COMMIT:
        return source
    terminal.progress(
        "SearXNG is not installed: the download and the install take about one "
        "minute and 150 MB."
    )
    # A process cannot run while its environment changes.
    _stop_all(folder)
    python = environment / "bin" / "python"
    try:
        if not source.is_dir():
            _get_source(source)
        process.run(
            ["uv", "venv", "--clear", "--python", PYTHON, environment],
            timeout=INSTALL_WAIT,
            cwd=folder,
        )
        process.run(
            [
                *("uv", "pip", "install", "--python", python),
                *("--exclude-newer", PACKAGES_UNTIL),
                *("--requirements", source / "requirements.txt"),
            ],
            timeout=INSTALL_WAIT,
            cwd=folder,
        )
    except (ServiceFailedError, RateLimitedError, tarfile.TarError, OSError) as error:
        detail = str(error).removesuffix(".")
        message = f"the install of SearXNG failed: {detail}."
        raise SetupMissingError(
            message,
            not_done=NOT_DONE,
            next_step=INSTALL_REMEDY,
            code="searxng_not_installed",
        ) from error
    state.write_json(marker, COMMIT)
    return source


def _settings(port: int, proxy: str | None) -> dict[str, Any]:
    settings: dict[str, Any] = {
        "use_default_settings": True,
        "server": {
            "bind_address": ports.LOCAL,
            "port": port,
            "secret_key": secrets.token_hex(),
            "limiter": False,
        },
        "search": {"formats": ["html", "json"]},
        "valkey": {"url": False},
        "engines": ENGINES,
    }
    if proxy is not None:
        # A proxy for each engine lets a category search go out directly.
        settings["outgoing"] = {"proxies": {"all://": [proxy]}}
    return settings


def _setup(proxy: str | None) -> str:
    """Give a hash of all that a process reads one time, at its start."""
    text = json.dumps([COMMIT, ENGINES, proxy])
    return hashlib.sha256(text.encode()).hexdigest()


def _environment(
    folder: Path, name: str, proxy: str | None
) -> Mapping[str, str | None]:
    # Another user can own the cache of SearXNG in the shared temporary folder.
    temporary = str(state.ensure("searxng", f"{name}.tmp"))
    # A variable of SearXNG replaces a value of the settings, such as the port.
    own = [variable for variable in os.environ if variable.startswith("SEARXNG_")]
    hidden = dict.fromkeys([*config.secret_variables(), *own])
    if proxy is not None:
        # The network library obeys NO_PROXY, and then sends a request around the
        # proxy of the settings.
        hidden |= dict.fromkeys(("NO_PROXY", "no_proxy"))
    return {
        **hidden,
        "SEARXNG_SETTINGS_PATH": str(folder / f"{name}.yml"),
        **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), temporary),
    }


def _record(path: Path) -> Server | None:
    match state.read_json(path):
        case {
            "pid": int(pid),
            "started": float(started),
            "port": int(port),
            "setup": str(setup),
        }:
            return Server(process.Running(pid, started), port, setup)
        case _:
            return None


def _wait(running: process.Running, port: int, log: Path) -> None:
    """Wait until the process listens, which it does only when it is ready."""
    end = time.monotonic() + START_WAIT
    while ports.refusal(ports.LOCAL, port) is not None:
        if not process.is_running(running):
            reason = "stopped at once"
        elif time.monotonic() > end:
            process.stop(running)
            reason = f"did not answer in {START_WAIT:g} s"
        else:
            time.sleep(POLL)
            continue
        message = f"the local SearXNG {reason}: {process.log_tail(log)}"
        raise ServiceFailedError(
            message,
            not_done=NOT_DONE,
            next_step=f"read the log {log}, then run the command again.",
            code="searxng_not_started",
        )


def _start(folder: Path, source: Path, name: str, proxy: str | None) -> Server:
    port = ports.free_port()
    # JSON is also YAML, so the toolkit needs no YAML package.
    state.write_json(folder / f"{name}.yml", _settings(port, proxy))
    log = folder / f"{name}.log"
    log.unlink(missing_ok=True)
    running = process.start(
        [folder / "venv" / "bin" / "python", "-m", "searx.webapp"],
        log=log,
        cwd=source,
        env=_environment(folder, name, proxy),
    )
    server = Server(running, port, _setup(proxy))
    state.write_json(
        folder / f"{name}.json",
        {
            "pid": running.pid,
            "started": running.started,
            "port": port,
            "setup": server.setup,
        },
    )
    _wait(running, port, log)
    return server


def ensure(name: str, proxy: str | None) -> int:
    """Give the port of the process, and install and start SearXNG if necessary.

    A process with another commit, other settings or another proxy starts again.
    """
    if sys.platform == "win32":
        message = "SearXNG does not run on Windows."
        raise SetupMissingError(
            message,
            not_done=NOT_DONE,
            next_step="use the built-in web search, or run the command in WSL.",
            code="searxng_not_on_windows",
        )
    with state.held("searxng"):
        folder = _folder()
        source = _install(folder)
        server = _record(folder / f"{name}.json")
        if server is not None:
            if (
                server.setup == _setup(proxy)
                and process.is_running(server.running)
                and ports.refusal(ports.LOCAL, server.port) is None
            ):
                return server.port
            process.stop(server.running)
        return _start(folder, source, name, proxy).port


def _stop_all(folder: Path) -> list[str]:
    stopped = []
    for path in sorted(folder.glob("*.json")):
        server = _record(path)
        if server is not None and process.stop(server.running):
            stopped.append(path.stem)
        path.with_suffix(".yml").unlink(missing_ok=True)
        path.unlink()
    return stopped


def stop() -> list[str]:
    """Stop each process that the toolkit started, and give the names."""
    with state.held("searxng"):
        return _stop_all(_folder())
