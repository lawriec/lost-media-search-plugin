"""The TCP ports: a check that a host accepts a connection, and a free local port."""

import socket

LOCAL = "127.0.0.1"
CONNECT_WAIT = 5.0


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
    """Give a port of this computer that no process uses now."""
    with socket.create_server((LOCAL, 0)) as server:
        return server.getsockname()[1]
