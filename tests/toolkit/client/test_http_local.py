"""The HTTP client with real servers and a real proxy on this computer."""

import threading
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import pytest
from lost_media_toolkit.client import http, ports
from lost_media_toolkit.client.policies import DEFAULT_POLICY
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    ServiceFailedError,
    SetupMissingError,
)

from tests.toolkit.local_proxy import NAME, LocalProxy
from tests.toolkit.media_server import MediaServer

URL = f"http://{NAME}/"
SECURE_URL = "https://film.test/"

pytestmark = pytest.mark.usefixtures("no_network_variables")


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


@pytest.fixture
def proxy(address: str) -> Iterator[LocalProxy]:
    """Give a proxy that sends each request to the HTTP server."""
    port = urlsplit(address).port
    assert port is not None
    running = LocalProxy(port)
    yield running
    running.close()


@pytest.fixture
def secure_server(tmp_path: Path) -> Iterator[MediaServer]:
    """Give a server whose authority is only in the file `authority.pem`."""
    film = tmp_path / "film.mkv"
    film.write_bytes(b"film")
    running = MediaServer(film, tmp_path / "authority.pem")
    yield running
    running.close()


@pytest.fixture
def waits() -> list[float]:
    """Give the list of the waits before the retries."""
    return []


@pytest.fixture
def get(waits: list[float]) -> Callable[[str], httpx.Response]:
    """Give a function that sends a request with the real client, with no real wait."""

    def send(url: str) -> httpx.Response:
        with http.Client(sleep=waits.append) as session:
            return session.get(url, headers={"Range": "bytes=0-"})

    return send


type Get = Callable[[str], httpx.Response]


def test_a_local_request_does_not_use_the_proxy_of_the_environment(
    monkeypatch: pytest.MonkeyPatch, address: str
) -> None:
    """A proxy of the network cannot reach a process on this computer."""
    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, f"http://127.0.0.1:{ports.free_port()}")

    with http.Client(sleep=lambda _seconds: None) as session:
        response = session.get(address)

    assert response.text == "local"


def test_a_request_goes_through_the_proxy(
    monkeypatch: pytest.MonkeyPatch, proxy: LocalProxy, get: Get
) -> None:
    """The proxy gets the name of the host, which only the proxy knows."""
    monkeypatch.setenv("ALL_PROXY", f"http://{proxy.address}")

    assert get(URL).text == "local"
    assert proxy.targets == [URL]


@pytest.mark.parametrize("scheme", ["socks5", "socks5h"])
def test_a_socks_proxy_stops_the_command(
    monkeypatch: pytest.MonkeyPatch, proxy: LocalProxy, get: Get, scheme: str
) -> None:
    """Only the variable of the request counts, so another one can have SOCKS."""
    monkeypatch.setenv("ALL_PROXY", f"{scheme}://me:s3cret@{proxy.address}")

    with pytest.raises(SetupMissingError) as caught:
        get(URL)

    assert caught.value.code == "proxy_not_supported"
    assert "ALL_PROXY" in caught.value.message
    assert "s3cret" not in str(caught.value)

    monkeypatch.setenv("HTTP_PROXY", f"http://{proxy.address}")
    assert get(URL).text == "local"


@pytest.mark.parametrize("name", ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"])
@pytest.mark.parametrize(
    "value", ["socks4://host:1", "http://me:pa#s3cret@host:1", "http://", "http://h:x"]
)
def test_a_variable_that_is_not_the_address_of_a_proxy_is_named(
    monkeypatch: pytest.MonkeyPatch, get: Get, name: str, value: str
) -> None:
    """The set-up is wrong, and not the toolkit. The value can hold a password."""
    monkeypatch.setenv(name, value)

    with pytest.raises(SetupMissingError) as caught:
        get(URL)

    assert caught.value.code == "bad_proxy"
    assert caught.value.message == f"{name} is not the address of a proxy."
    assert name in caught.value.next_step
    assert "s3cret" not in caught.value.next_step


def test_a_proxy_that_does_not_answer_stops_at_once(
    monkeypatch: pytest.MonkeyPatch, get: Get, waits: list[float]
) -> None:
    """A retry cannot help. The message does not show the password."""
    address = f"127.0.0.1:{ports.free_port()}"
    monkeypatch.setenv("HTTP_PROXY", f"http://me:s3cret@{address}")

    with pytest.raises(NetworkBlockedError) as caught:
        get(URL)

    assert waits == []
    assert caught.value.code == "dead_proxy"
    assert caught.value.message.startswith(
        f"the proxy of HTTP_PROXY (http://me:***@{address}) does not answer: "
    )


def test_a_proxy_that_does_not_accept_the_password_is_named(
    monkeypatch: pytest.MonkeyPatch, proxy: LocalProxy, get: Get
) -> None:
    """The proxy never asked the host, so the host is not the cause."""
    proxy.answer = b"407 Proxy Authentication Required"
    monkeypatch.setenv("HTTPS_PROXY", f"http://me:s3cret@{proxy.address}")

    with pytest.raises(NetworkBlockedError) as caught:
        get(SECURE_URL)

    assert caught.value.code == "proxy_password"
    assert caught.value.message == (
        f"the proxy of HTTPS_PROXY (http://me:***@{proxy.address}) does not accept "
        "the user name and the password."
    )
    assert "HTTPS_PROXY" in caught.value.next_step


def test_another_refusal_of_the_proxy_names_the_host(
    monkeypatch: pytest.MonkeyPatch, proxy: LocalProxy, get: Get
) -> None:
    """A closed sandbox permits only some hosts, and its proxy answers with 403."""
    proxy.answer = b"403 Forbidden"
    monkeypatch.setenv("HTTPS_PROXY", f"http://{proxy.address}")

    with pytest.raises(ServiceFailedError) as caught:
        get(SECURE_URL)

    assert "403 Forbidden" in caught.value.message


def test_a_connection_that_fails_behind_the_proxy_is_sent_again(
    monkeypatch: pytest.MonkeyPatch, proxy: LocalProxy, get: Get, waits: list[float]
) -> None:
    """The server has no https, but the proxy answers, so a retry can help."""
    monkeypatch.setenv("HTTPS_PROXY", f"http://{proxy.address}")

    with pytest.raises(ServiceFailedError) as caught:
        get(f"https://{NAME}/")

    assert caught.value.code == "no_answer"
    assert len(waits) == DEFAULT_POLICY.tries - 1


def test_a_certificate_that_is_not_trusted_stops_at_once(
    secure_server: MediaServer, get: Get, waits: list[float]
) -> None:
    """The next step names the variable, for a network that decrypts https."""
    with pytest.raises(NetworkBlockedError) as caught:
        get(secure_server.url)

    assert waits == []
    assert caught.value.code == "certificate_not_trusted"
    assert "the certificate of 127.0.0.1 is not trusted" in caught.value.message
    assert "SSL_CERT_FILE" in caught.value.next_step


def test_the_authority_of_the_user_makes_https_work(
    monkeypatch: pytest.MonkeyPatch,
    secure_server: MediaServer,
    tmp_path: Path,
    get: Get,
) -> None:
    """The variable names the file with the certificate of the company."""
    monkeypatch.setenv("SSL_CERT_FILE", str(tmp_path / "authority.pem"))

    assert get(secure_server.url).content == b"film"


def test_a_folder_with_no_certificates_trusts_no_host(
    monkeypatch: pytest.MonkeyPatch,
    secure_server: MediaServer,
    tmp_path: Path,
    get: Get,
) -> None:
    """SSL_CERT_DIR is in use only with no SSL_CERT_FILE."""
    monkeypatch.setenv("SSL_CERT_DIR", str(tmp_path))
    with pytest.raises(NetworkBlockedError):
        get(secure_server.url)

    monkeypatch.setenv("SSL_CERT_FILE", f"{tmp_path / 'authority.pem'} ")
    assert get(secure_server.url).content == b"film"


def test_an_https_proxy_can_have_the_certificate_that_is_not_trusted(
    monkeypatch: pytest.MonkeyPatch, secure_server: MediaServer, get: Get
) -> None:
    """The address of the request has no certificate here."""
    monkeypatch.setenv("HTTP_PROXY", f"https://127.0.0.1:{secure_server.port}")

    with pytest.raises(NetworkBlockedError) as caught:
        get(URL)

    assert f"{NAME}, or of the proxy of HTTP_PROXY, is not" in caught.value.message


@pytest.mark.parametrize("name", ["film.mkv", "missing.pem"])
@pytest.mark.usefixtures("secure_server")
def test_a_certificate_file_that_cannot_be_read_is_named(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, get: Get, name: str
) -> None:
    """The first file has no certificate, and the second one does not exist."""
    monkeypatch.setenv("SSL_CERT_FILE", str(tmp_path / name))

    with pytest.raises(SetupMissingError) as caught:
        get(URL)

    assert caught.value.code == "bad_certificate_file"
    assert caught.value.message.startswith("SSL_CERT_FILE names a file ")
