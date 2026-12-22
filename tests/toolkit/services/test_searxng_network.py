"""The processes of the local SearXNG, when the environment has a proxy."""

from pathlib import Path

import certifi
import pytest
from lost_media_toolkit.models.errors import NetworkBlockedError, SetupMissingError
from lost_media_toolkit.services import searxng_server

from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.services.test_searxng_server import ARCHIVE, PROXY, source_archive

pytestmark = pytest.mark.usefixtures("no_network_variables")


@pytest.fixture
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web that has the source of SearXNG."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())
    return web


@pytest.mark.usefixtures("web")
@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("HTTPS_PROXY", "http://127.0.0.1:1"),
        ("all_proxy", "http://127.0.0.1:1"),
        ("NO_PROXY", "example.org"),
        ("SSL_CERT_FILE", certifi.where()),
        ("SSL_CERT_DIR", "folder"),
    ],
)
def test_a_change_of_a_network_variable_starts_the_process_again(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    """A process keeps the environment of its start."""
    searxng_server.ensure("default", None)
    monkeypatch.setenv(name, value)

    searxng_server.ensure("default", None)
    searxng_server.ensure("default", None)

    starts = ["the first start", "the start after the change"]
    assert len(programs.started) == len(starts)


@pytest.mark.usefixtures("web")
def test_no_proxy_does_not_start_the_process_of_a_region_again(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The process of a region never gets the variable."""
    searxng_server.ensure("jp", PROXY)
    monkeypatch.setenv("NO_PROXY", "example.org")

    searxng_server.ensure("jp", PROXY)

    assert programs.alive == {1}


@pytest.mark.usefixtures("web")
def test_a_wrong_proxy_variable_leaves_the_process_as_it_is(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check comes before the stop of the process that runs."""
    searxng_server.ensure("default", None)
    monkeypatch.setenv("HTTPS_PROXY", "socks4://host:1")

    with pytest.raises(SetupMissingError):
        searxng_server.ensure("default", None)

    assert programs.alive == {1}


@pytest.mark.usefixtures("programs")
def test_a_dead_proxy_in_the_install_keeps_its_own_next_step(web: FakeWeb) -> None:
    """Access to github.com does not help when the proxy does not answer."""
    dead = NetworkBlockedError("x.", not_done="x.", next_step="start the proxy.")
    web.routes.clear()
    web.add(ARCHIVE, dead)

    with pytest.raises(NetworkBlockedError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.next_step == "start the proxy."
