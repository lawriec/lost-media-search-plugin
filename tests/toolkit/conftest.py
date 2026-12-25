"""Shared fixtures of the toolkit tests."""

import time
from collections.abc import Iterator
from pathlib import Path

import libtorrent as lt
import pytest

from tests.toolkit import swarm
from tests.toolkit.local_proxy import VARIABLES
from tests.toolkit.swarm import Clock, SilentTracker, Tracker, local_settings


@pytest.fixture(scope="session")
def state_of_the_live_tests(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Give the one state folder of all live tests of a run.

    The time of the last request to a host is in the state folder, so one folder keeps
    the pace of each host from one live test to the next one.
    """
    return tmp_path_factory.mktemp("lmt-state")


@pytest.fixture(autouse=True)
def in_a_temporary_folder(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Run each test in a temporary folder, with its own state folder and `.env` file.

    Thus no test reads the keys of the user, or writes into the repo or into the
    state folder of the user, and two test runs at the same time do not share a lock.
    """
    state = tmp_path / "lmt-state"
    if request.node.get_closest_marker("live") is not None:
        state = request.getfixturevalue("state_of_the_live_tests")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LMT_HOME", str(state))
    monkeypatch.setenv("LMT_ENV_FILE", str(tmp_path / "keys.env"))


@pytest.fixture
def no_network_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the proxy and the certificates of the computer that runs the tests.

    A live test does not use this, because it can need them.
    """
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)


class LocalSession(lt.session):
    """A libtorrent session that stays on 127.0.0.1, with no DHT."""

    def __init__(self, settings: dict[str, object]) -> None:
        """Start the session, with the local settings over the toolkit settings."""
        super().__init__({**settings, **local_settings()})


@pytest.fixture
def local_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the torrent commands on 127.0.0.1, with no DHT.

    A test that makes its own subclass of lt.session after this fixture
    makes it from the local session, so it keeps the local settings.
    """
    monkeypatch.setattr(lt, "session", LocalSession)


@pytest.fixture
def no_swarm(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail the test when the toolkit starts a libtorrent session."""
    # Start local_network first, so that its lt.session does not replace this one.
    request.getfixturevalue("local_network")
    monkeypatch.setattr(lt, "session", swarm.no_swarm)


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    """Give the monotonic clock of the process, which the test moves forward."""
    moved = Clock()
    monkeypatch.setattr(time, "monotonic", moved)
    return moved


@pytest.fixture
def tracker() -> Iterator[Tracker]:
    """Give an HTTP tracker on 127.0.0.1."""
    server = Tracker()
    yield server
    server.close()


@pytest.fixture
def silent_tracker() -> Iterator[SilentTracker]:
    """Give a tracker on 127.0.0.1 that never answers."""
    server = SilentTracker()
    yield server
    server.close()
