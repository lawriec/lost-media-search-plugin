"""A web server on 127.0.0.1, with http or with a certificate that nobody knows."""

import contextlib
import ipaddress
import ssl
import threading
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import override

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID

from tests.toolkit.local_proxy import HOST, NAME

AUTHORITY = "Test authority"
DAY = timedelta(days=1)
OTHER_USES = (
    "digital_signature",
    "content_commitment",
    "key_encipherment",
    "data_encipherment",
    "key_agreement",
    "encipher_only",
    "decipher_only",
)


def _name(text: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, text)])


def _builder(subject: str, key: ec.EllipticCurvePrivateKey) -> x509.CertificateBuilder:
    own = x509.SubjectKeyIdentifier.from_public_key(key.public_key())
    return (
        x509.CertificateBuilder()
        .subject_name(_name(subject))
        .issuer_name(_name(AUTHORITY))
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - DAY)
        .not_valid_after(datetime.now(UTC) + DAY)
        .add_extension(own, critical=False)
    )


def write_certificates(authority_path: Path, server_path: Path) -> None:
    """Write the certificate of a new authority, and the key and the one of a server.

    macOS does not trust a server whose certificate is its own authority.
    """
    authority_key = ec.generate_private_key(ec.SECP256R1())
    signs = x509.KeyUsage(
        key_cert_sign=True,
        crl_sign=True,
        **dict.fromkeys(OTHER_USES, False),
    )
    authority = (
        _builder(AUTHORITY, authority_key)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(signs, critical=True)
        .sign(authority_key, hashes.SHA256())
    )
    key = ec.generate_private_key(ec.SECP256R1())
    # Python refuses a certificate that does not name the key of its authority.
    issuer = x509.AuthorityKeyIdentifier.from_issuer_public_key(
        authority_key.public_key()
    )
    names = [x509.IPAddress(ipaddress.ip_address(HOST)), x509.DNSName(NAME)]
    purpose = x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH])
    server = (
        _builder(HOST, key)
        .add_extension(x509.SubjectAlternativeName(names), critical=False)
        .add_extension(purpose, critical=False)
        .add_extension(issuer, critical=False)
        .sign(authority_key, hashes.SHA256())
    )
    authority_path.write_bytes(authority.public_bytes(serialization.Encoding.PEM))
    server_path.write_bytes(
        server.public_bytes(serialization.Encoding.PEM)
        + key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )


class MediaServer:
    """A server that gives the film, or a part of it from the byte in `Range`.

    It keeps the name of the client of each request.
    With a `refusal`, it gives only this status, and with a `redirect`, only the
    other address. With no `ranges`, it always gives the full film. With a `cut`, it
    sends only this number of bytes of each answer.
    """

    def __init__(self, film: Path, certificate: Path | None = None) -> None:
        """Start the server on a free port, with https when it gets a path.

        The path then holds the certificate of the authority.
        """
        self.film = film
        self.agents: list[str | None] = []
        self.refusal: HTTPStatus | None = None
        self.redirect: str | None = None
        self.ranges = True
        self.cut: int | None = None
        server = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                server.agents.append(self.headers["User-Agent"])
                if server.refusal is not None:
                    self.send_error(server.refusal)
                    return
                if server.redirect is not None:
                    self.send_response(HTTPStatus.FOUND)
                    self.send_header("Location", server.redirect)
                    self.end_headers()
                    return
                if not self.path.startswith("/The%20Film.mkv?key=1"):
                    other = server.film.with_name(self.path.strip("/"))
                    if not other.is_file():
                        self.send_error(HTTPStatus.NOT_FOUND)
                        return
                    data = other.read_bytes()
                else:
                    data = server.film.read_bytes()
                asked = self.headers["Range"]
                start = int(asked.removeprefix("bytes=").partition("-")[0])
                if server.ranges:
                    self.send_response(HTTPStatus.PARTIAL_CONTENT)
                    place = f"bytes {start}-{len(data) - 1}/{len(data)}"
                    self.send_header("Content-Range", place)
                else:
                    start = 0
                    self.send_response(HTTPStatus.OK)
                self.send_header("Content-Length", str(len(data) - start))
                self.end_headers()
                # The toolkit closes the connection when it needs a different part.
                with contextlib.suppress(OSError):
                    self.wfile.write(data[start:][: server.cut])

            @override
            def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
                """Keep the test output clean. An error still shows."""

        self._http = ThreadingHTTPServer((HOST, 0), Handler)
        self.port = self._http.server_port
        address = f"{HOST}:{self.port}/The%20Film.mkv?key=1"
        self.url = f"http://{address}"
        if certificate is not None:
            own = certificate.with_suffix(".server.pem")
            write_certificates(certificate, own)
            context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
            context.load_cert_chain(own)
            self._http.socket = context.wrap_socket(self._http.socket, server_side=True)
            self.url = f"https://{address}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the server."""
        self._http.shutdown()
        self._http.server_close()
