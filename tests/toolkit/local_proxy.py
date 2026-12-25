"""A proxy on 127.0.0.1 for the tests, for http and for https."""

import contextlib
import socket
import socketserver
import threading
from typing import override
from urllib.parse import urlsplit

HOST = "127.0.0.1"
# The name of a server that only the proxy knows.
NAME = "film.test"
NAMES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")
VARIABLES = (*NAMES, *map(str.lower, NAMES), "SSL_CERT_FILE", "SSL_CERT_DIR")


def _relay(source: socket.socket, target: socket.socket) -> None:
    with contextlib.suppress(OSError):
        while data := source.recv(1 << 16):
            target.sendall(data)
        target.shutdown(socket.SHUT_WR)


class LocalProxy:
    """A proxy that sends each request to one server, and keeps the asked targets."""

    def __init__(self, server_port: int) -> None:
        """Start the proxy on a free port."""
        self.targets: list[str] = []
        self.answer = b"200 OK"
        proxy = self

        class Handler(socketserver.StreamRequestHandler):
            @override
            def handle(self) -> None:
                # The TCP check of the toolkit connects and sends nothing.
                if not self.connection.recv(1, socket.MSG_PEEK):
                    return
                with socket.create_connection((HOST, server_port)) as server:
                    server.sendall(self._head())
                    back = threading.Thread(
                        target=_relay, args=(server, self.connection), daemon=True
                    )
                    back.start()
                    _relay(self.connection, server)
                    back.join()

            def _head(self) -> bytes:
                method, target, version = self.rfile.readline().split()
                headers = b"".join(iter(self.rfile.readline, b"\r\n"))
                proxy.targets.append(target.decode())
                if method == b"CONNECT":
                    self.wfile.write(b"HTTP/1.1 " + proxy.answer + b"\r\n\r\n")
                    return b""
                parts = urlsplit(target.decode())
                path = parts._replace(scheme="", netloc="").geturl().encode()
                return b" ".join((method, path, version)) + b"\r\n" + headers + b"\r\n"

        self._server = socketserver.ThreadingTCPServer((HOST, 0), Handler)
        self._server.daemon_threads = True
        self.address = f"{HOST}:{self._server.server_address[1]}"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the proxy."""
        self._server.shutdown()
        self._server.server_close()
