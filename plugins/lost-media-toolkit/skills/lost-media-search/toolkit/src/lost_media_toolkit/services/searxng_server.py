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

from lost_media_toolkit.client import http, network, ports, process, state, terminal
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
# A search needs only these parts of the archive. Windows refuses some names of others.
PARTS = frozenset({"searx", "requirements.txt"})
# Python on Windows has no module `pwd`. SearXNG imports it for one message about the
# database Valkey, which the settings turn off.
WINDOWS_PACKAGES = Path("Lib/site-packages")
STAND_IN = (
    '"""A stand-in with no content, because SearXNG only imports this module."""\n'
)
INSTALL_REMEDY = "allow access to github.com and pypi.org, then run the command again."
CA_VARIABLES = ("SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE")
# A process reads these variables only at its start.
NETWORK_VARIABLES = (*network.PROXY_VARIABLES, *CA_VARIABLES, "SSL_CERT_DIR")
# A variable of Python can hide the source, or put other packages first.
PYTHON_VARIABLES = ("PYTHONPATH", "PYTHONHOME", "PYTHONSAFEPATH", "PYTHONUTF8")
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
    # By default, these engines give a box for a web page, and nothing in the results.
    *({"name": name, "display_type": ["list"]} for name in ("wikipedia", "wikidata")),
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
    # Windows keeps the folder of an old source while another program uses it.
    source.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=source.parent) as name:
        temporary = Path(name)
        packed = temporary / "source.tar.gz"
        with http.Client() as client:
            client.download(f"{ARCHIVE_URL}/{COMMIT}.tar.gz", packed)
        with tarfile.open(packed) as archive:
            wanted = [
                member
                for member in archive
                if PARTS.intersection(member.name.split("/")[1:2])
            ]
            archive.extractall(temporary, wanted, filter="data")
        state.replace(temporary / f"searxng-{COMMIT}", source)


def _python(environment: Path) -> Path:
    if sys.platform == "win32":
        return environment / "Scripts" / "python.exe"
    return environment / "bin" / "python"


def _write_stand_in(environment: Path) -> None:
    path = environment / WINDOWS_PACKAGES / "pwd.py"
    path.write_text(STAND_IN, encoding="utf-8")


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
                *("uv", "pip", "install", "--python", _python(environment)),
                *("--exclude-newer", PACKAGES_UNTIL),
                *("--requirements", source / "requirements.txt"),
            ],
            timeout=INSTALL_WAIT,
            cwd=folder,
        )
        if sys.platform == "win32":
            _write_stand_in(environment)
    except (ServiceFailedError, RateLimitedError, tarfile.TarError, OSError) as error:
        detail = str(error).removesuffix(".")
        message = f"the install of SearXNG failed: {detail}."
        raise SetupMissingError(
            message,
            not_done=NOT_DONE,
            next_step=(
                f"close each program that uses the folder {folder}, look at the free "
                "space of the disk, then run the command again."
                if isinstance(error, OSError)
                else INSTALL_REMEDY
            ),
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
    contact = config.contact()
    if contact is not None:
        settings["general"] = {"contact_url": contact}
    if proxy is not None:
        # A proxy for each engine lets a category search go out directly.
        settings["outgoing"] = {"proxies": {"all://": [proxy]}}
    return settings


def _setup(proxy: str | None) -> str:
    """Give a hash of all that a process reads one time, at its start."""
    environment = [config.variable(name) for name in NETWORK_VARIABLES]
    text = json.dumps([COMMIT, ENGINES, config.contact(), proxy, environment])
    return hashlib.sha256(text.encode()).hexdigest()


def _ca_file(folder: Path) -> Mapping[str, str]:
    """Give the CA file of the environment by a path with no user name, on Windows.

    The network library there cannot open a path with a character that the code page
    of the system does not have. The process starts in the folder of the source.
    """
    if sys.platform != "win32" or any(map(config.variable, CA_VARIABLES)):
        return {}
    path = folder / "venv" / WINDOWS_PACKAGES / "certifi" / "cacert.pem"
    return {"SSL_CERT_FILE": os.path.relpath(path, folder / "src" / COMMIT)}


def _environment(
    folder: Path, name: str, proxy: str | None
) -> Mapping[str, str | None]:
    # Another user can own the cache of SearXNG in the shared temporary folder.
    temporary = str(state.ensure("searxng", f"{name}.tmp"))
    # A variable of SearXNG replaces a value of the settings, such as the port.
    own = [variable for variable in os.environ if variable.startswith("SEARXNG_")]
    hidden = dict.fromkeys([*config.secret_variables(), *PYTHON_VARIABLES, *own])
    if proxy is not None:
        # The network library obeys NO_PROXY, and then sends a request around the
        # proxy of the settings.
        hidden |= dict.fromkeys(("NO_PROXY", "no_proxy"))
    return {
        **hidden,
        **_ca_file(folder),
        # The log can hold a query in each script.
        "PYTHONIOENCODING": "utf-8",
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
        [_python(folder / "venv"), "-m", "searx.webapp"],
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

    A process with another commit, other settings, or another proxy or certificate
    file starts again.
    """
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
