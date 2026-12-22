"""A proxy on 127.0.0.1 for the tests, for http, for https and for SOCKS."""

import contextlib
import socket
import socketserver
import threading
from urllib.parse import urlsplit

HOST = "127.0.0.1"
# The name of a server that only the proxy knows.
NAME = "film.test"
NAMES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")
VARIABLES = (*NAMES, *map(str.lower, NAMES), "SSL_CERT_FILE", "SSL_CERT_DIR")
SOCKS = b"\x05"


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
        proxy = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self) -> None:
                with socket.create_connection((HOST, server_port)) as server:
                    if self.connection.recv(1, socket.MSG_PEEK) == SOCKS:
                        self._socks()
                    else:
                        server.sendall(self._http())
                    back = threading.Thread(
                        target=_relay, args=(server, self.connection), daemon=True
                    )
                    back.start()
                    _relay(self.connection, server)
                    back.join()

            def _socks(self) -> None:
                methods = self.rfile.read(2)[1]
                self.rfile.read(methods)
                self.wfile.write(b"\x05\x00")
                length = self.rfile.read(5)[4]
                name = self.rfile.read(length).decode()
                port = int.from_bytes(self.rfile.read(2))
                proxy.targets.append(f"{name}:{port}")
                self.wfile.write(b"\x05\x00\x00\x01" + bytes(6))

            def _http(self) -> bytes:
                method, target, version = self.rfile.readline().split()
                headers = b"".join(iter(self.rfile.readline, b"\r\n"))
                proxy.targets.append(target.decode())
                if method == b"CONNECT":
                    self.wfile.write(b"HTTP/1.1 200 OK\r\n\r\n")
                    return b""
                parts = urlsplit(target.decode())
                path = f"{parts.path}?{parts.query}".encode()
                return b" ".join((method, path, version)) + b"\r\n" + headers + b"\r\n"

        self._server = socketserver.ThreadingTCPServer((HOST, 0), Handler)
        self._server.daemon_threads = True
        self.address = f"{HOST}:{self._server.server_address[1]}"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the proxy."""
        self._server.shutdown()
        self._server.server_close()
