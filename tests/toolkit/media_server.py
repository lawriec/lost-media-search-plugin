"""A web server on 127.0.0.1, with http or with a certificate that nobody knows."""

import contextlib
import ipaddress
import ssl
import threading
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID

HOST = "127.0.0.1"
DAY = timedelta(days=1)


def write_certificate(path: Path, key_path: Path) -> None:
    """Write a new certificate for 127.0.0.1, and its key.

    macOS accepts a server only with the purpose `serverAuth` in its certificate.
    """
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, HOST)])
    address = x509.IPAddress(ipaddress.ip_address(HOST))
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - DAY)
        .not_valid_after(datetime.now(UTC) + DAY)
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(x509.SubjectAlternativeName([address]), critical=False)
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False
        )
        .sign(key, hashes.SHA256())
    )
    path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    key_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )


class MediaServer:
    """A server that gives the film, or a part of it from the byte in `Range`.

    It keeps the name of the client of each request.
    With a `refusal`, it gives only this status.
    """

    def __init__(self, film: Path, certificate: Path | None = None) -> None:
        """Start the server on a free port, with https when it gets a certificate."""
        self.film = film
        self.agents: list[str | None] = []
        self.refusal: HTTPStatus | None = None
        server = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                server.agents.append(self.headers["User-Agent"])
                if server.refusal is not None:
                    self.send_error(server.refusal)
                    return
                if not self.path.startswith("/The%20Film.mkv?key=1"):
                    self.send_error(HTTPStatus.NOT_FOUND)
                    return
                data = server.film.read_bytes()
                asked = self.headers["Range"]
                start = int(asked.removeprefix("bytes=").partition("-")[0])
                self.send_response(HTTPStatus.PARTIAL_CONTENT)
                self.send_header("Content-Length", str(len(data) - start))
                place = f"bytes {start}-{len(data) - 1}/{len(data)}"
                self.send_header("Content-Range", place)
                self.end_headers()
                # ffmpeg closes the connection when it needs a different part.
                with contextlib.suppress(OSError):
                    self.wfile.write(data[start:])

            def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
                """Keep the test output clean. An error still shows."""

        self._http = ThreadingHTTPServer((HOST, 0), Handler)
        address = f"{HOST}:{self._http.server_port}/The%20Film.mkv?key=1"
        self.url = f"http://{address}"
        if certificate is not None:
            key = certificate.with_suffix(".key")
            write_certificate(certificate, key)
            context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
            context.load_cert_chain(certificate, key)
            self._http.socket = context.wrap_socket(self._http.socket, server_side=True)
            self.url = f"https://{address}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the server."""
        self._http.shutdown()
        self._http.server_close()
