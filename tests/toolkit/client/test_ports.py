"""The TCP check of a host, and a free port, with real sockets on 127.0.0.1."""

import socket

import pytest
from lost_media_toolkit.client import ports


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


def test_a_free_port_can_listen() -> None:
    """A process can listen on the port that the function gives."""
    with socket.create_server(("127.0.0.1", ports.free_port())) as server:
        assert server.getsockname()[1] > 0
