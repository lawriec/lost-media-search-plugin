"""The TCP check of a host, and a free port, with real sockets."""

import errno
import itertools
import socket
from collections.abc import Iterator
from typing import ClassVar

import pytest
from lost_media_toolkit.client import ports
from lost_media_toolkit.models.errors import SetupMissingError


def test_a_port_that_listens_answers() -> None:
    """The check gives no reason when the connection opens."""
    with socket.create_server(("127.0.0.1", 0)) as server:
        port = server.getsockname()[1]

        assert ports.refusal("127.0.0.1", port) is None


def test_a_dead_port_gives_the_reason() -> None:
    """The reason of the system goes into the error message of a dead proxy."""
    reason = ports.refusal("127.0.0.1", ports.free_port())

    assert reason is not None
    assert "refused" in reason


def test_a_time_out_gives_a_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    """A time-out has no text from the system, so the check gives its own."""

    def wait(*_args: object, **_options: object) -> socket.socket:
        message = "timed out"
        raise TimeoutError(message)

    monkeypatch.setattr(socket, "create_connection", wait)

    assert ports.refusal("192.0.2.1", 1080) == "timed out"


def test_a_host_name_that_cannot_exist_gives_a_reason() -> None:
    """A variable of the user can hold such a name."""
    assert ports.refusal("a..b", 1080) == "the host name is not correct"


class GivesPorts(socket.socket):
    """A socket that gets the ports of the test when it asks the system for a port."""

    given: ClassVar[Iterator[int]] = iter(())
    reserved_for_udp: ClassVar[range] = range(0)

    def bind(self, address: object, /) -> None:
        """Bind to a port of the test in place of the port 0."""
        assert isinstance(address, tuple)
        host, port = address
        if port == 0 and self.type == socket.SOCK_STREAM:
            port = next(self.given, 0)
        if self.type == socket.SOCK_DGRAM and port in self.reserved_for_udp:
            raise PermissionError(errno.EACCES, "the system reserves this port")
        super().bind((host, port))


@pytest.fixture(params=[socket.SOCK_STREAM, socket.SOCK_DGRAM], ids=["tcp", "udp"])
def taken_port(request: pytest.FixtureRequest) -> Iterator[int]:
    """Give a port that a process uses, for TCP only or for UDP only."""
    with socket.socket(type=request.param) as other:
        other.bind(("", ports.free_port()))
        yield other.getsockname()[1]


def test_a_free_port_is_free_for_tcp_and_for_udp(
    monkeypatch: pytest.MonkeyPatch, taken_port: int
) -> None:
    """The system gives a port that is free for TCP, and does not look at UDP."""
    given = iter([taken_port])
    monkeypatch.setattr(GivesPorts, "given", given)
    monkeypatch.setattr(socket, "socket", GivesPorts)

    port = ports.free_port()

    assert next(given, None) is None
    assert port != taken_port


def test_a_reserved_block_of_ports_does_not_stop_the_search(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Windows gives the ports one after the other, and reserves blocks for UDP."""
    block = range(58850, 59050)
    monkeypatch.setattr(GivesPorts, "given", itertools.count(block.start))
    monkeypatch.setattr(GivesPorts, "reserved_for_udp", block)
    monkeypatch.setattr(socket, "socket", GivesPorts)

    assert ports.free_port() >= block.stop


def test_with_no_free_port_the_error_tells_it(
    monkeypatch: pytest.MonkeyPatch, taken_port: int
) -> None:
    """The search for a port ends."""
    monkeypatch.setattr(GivesPorts, "given", itertools.repeat(taken_port))
    monkeypatch.setattr(socket, "socket", GivesPorts)

    with pytest.raises(SetupMissingError) as caught:
        ports.free_port()

    assert caught.value.code == "no_free_port"


def test_a_free_port_can_listen() -> None:
    """A process can listen on the port that the function gives."""
    with socket.create_server(("127.0.0.1", ports.free_port())) as server:
        assert server.getsockname()[1] > 0
