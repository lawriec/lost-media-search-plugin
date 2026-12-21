"""Shared fixtures of the toolkit tests."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from lost_media_toolkit.client import bittorrent

from tests.swarm import LOCAL_SETTINGS, Tracker


@pytest.fixture(autouse=True)
def in_a_temporary_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run each test in a temporary folder, with its own state folder.

    Thus no test writes into the repo or into the state folder of the user,
    and two test runs at the same time do not share a lock.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LMT_HOME", str(tmp_path / "lmt-state"))


@pytest.fixture
def local_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the torrent commands on 127.0.0.1, with no DHT."""
    monkeypatch.setattr(bittorrent, "SETTINGS", LOCAL_SETTINGS)


@pytest.fixture
def tracker() -> Iterator[Tracker]:
    """Give an HTTP tracker on 127.0.0.1."""
    server = Tracker()
    yield server
    server.close()
