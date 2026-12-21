"""The HTTP client and a service on this computer, when a proxy variable is set."""

import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx
import pytest
from lost_media_toolkit.client import http, ports


class Hello(BaseHTTPRequestHandler):
    """Answers each GET request with a text."""

    def do_GET(self) -> None:
        """Give the text."""
        self.send_response(httpx.codes.OK)
        self.end_headers()
        self.wfile.write(b"local")


@pytest.fixture
def address() -> Iterator[str]:
    """Give the address of a real HTTP server on 127.0.0.1."""
    server = HTTPServer(("127.0.0.1", 0), Hello)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()
    thread.join()
    server.server_close()


def test_a_local_request_does_not_use_the_proxy_of_the_environment(
    monkeypatch: pytest.MonkeyPatch, address: str
) -> None:
    """A proxy of the network cannot reach a process on this computer."""
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.delenv(name, raising=False)
    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, f"http://127.0.0.1:{ports.free_port()}")

    with http.Client(sleep=lambda _seconds: None) as session:
        response = session.get(address)

    assert response.text == "local"
