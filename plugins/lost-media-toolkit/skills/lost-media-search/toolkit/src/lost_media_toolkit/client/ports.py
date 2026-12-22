"""The ports: a check that a host accepts a connection, and a free local port."""

import contextlib
import socket

from lost_media_toolkit.models.errors import SetupMissingError

LOCAL = "127.0.0.1"
CONNECT_WAIT = 5.0
# Windows gives the TCP ports one after the other, and it can reserve hundreds of
# adjacent ports for UDP. So the search can try all the 16384 ports that Windows
# gives by default.
PORT_TRIES = 16384


def refusal(host: str, port: int, *, timeout: float = CONNECT_WAIT) -> str | None:
    """Give the reason why the host does not accept a connection, or None."""
    try:
        socket.create_connection((host, port), timeout=timeout).close()
    except OSError as error:
        return error.strerror or str(error)
    except UnicodeError:
        return "the host name is not correct"
    return None


def free_port() -> int:
    """Give a port of this computer that no process uses now, for TCP and for UDP."""
    for _ in range(PORT_TRIES):
        with socket.socket() as tcp, socket.socket(type=socket.SOCK_DGRAM) as udp:
            try:
                tcp.bind(("", 0))
            except OSError:
                # The system has no TCP port, and on Linux each try is then slow.
                break
            port = tcp.getsockname()[1]
            # The system gives a port that is free for TCP, and does not look at UDP.
            with contextlib.suppress(OSError):
                udp.bind(("", port))
                return port
    message = "this computer has no port that is free for TCP and for UDP."
    raise SetupMissingError(
        message,
        not_done="the command started nothing.",
        next_step="close programs that use the network, then run the command again.",
        code="no_free_port",
    )
