"""The proxy and the certificates that the environment names for each request.

httpx reads the same variables itself. This module checks them first, gives the
proxy to a library that does not read them, and explains a failure that they cause.
"""

import os
import ssl
import urllib.request
from dataclasses import dataclass

import httpx

from lost_media_toolkit.client import ports
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)

PROXIES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")
PROXY_VARIABLES = (*PROXIES, *map(str.lower, PROXIES))
CA_FILE_VARIABLE = "SSL_CERT_FILE"
DEFAULT_PORTS = {"http": 80, "https": 443, "socks5": 1080, "socks5h": 1080}
LAST_PORT = 65535
NOT_DONE = "the command got no data from this request."


@dataclass(frozen=True)
class Proxy:
    """The proxy of the environment, with the variable that names it."""

    variable: str
    url: httpx.URL

    @property
    def port(self) -> int:
        """Give the port, also when the address has none."""
        return self.url.port or DEFAULT_PORTS[self.url.scheme]

    @property
    def address(self) -> str:
        """Give the address with its password and with its port."""
        user = self.url.userinfo.decode()
        host = self.url.netloc.decode().removesuffix(f":{self.port}")
        return f"{self.url.scheme}://{user}{'@' if user else ''}{host}:{self.port}"


def _proxy(scheme: str, value: str) -> Proxy:
    names = (f"{scheme.upper()}_PROXY", f"{scheme}_proxy")
    # Windows and macOS can also give a proxy with no variable.
    variable = next(
        (name for name in names if os.environ.get(name) == value),
        "the proxy setting of the system",
    )
    try:
        url = httpx.URL(value if "://" in value else f"http://{value}")
    except httpx.InvalidURL:
        url = httpx.URL()
    # A character such as `#` in the password moves a part of it out of the host.
    if (
        url.scheme not in DEFAULT_PORTS
        or not url.host
        or (url.port or 0) > LAST_PORT
        or url.raw_path != b"/"
        or url.fragment
    ):
        message = f"{variable} is not the address of a proxy."
        raise SetupMissingError(
            message,
            not_done="the command sent no request.",
            next_step=f"set {variable} to an address such as http://host:3128 or "
            "socks5h://user:password@host:1080, with a special character of the "
            "password in its percent form.",
            code="bad_proxy",
        )
    return Proxy(variable, url)


def _is_direct(url: httpx.URL) -> bool:
    """Tell if NO_PROXY names the host, with the rules of httpx."""
    hosts = (url.host, url.netloc.decode())
    names = urllib.request.getproxies().get("no", "").lower().split(",")
    for name in filter(None, map(str.strip, names)):
        domain = name if name.startswith(".") else f".{name}"
        if name in ("*", *hosts) or any(host.endswith(domain) for host in hosts):
            return True
    return url.host == ports.LOCAL


def _proxies() -> dict[str, Proxy]:
    found = urllib.request.getproxies()
    schemes = [scheme for scheme in ("http", "https", "all") if found.get(scheme)]
    return {scheme: _proxy(scheme, found[scheme]) for scheme in schemes}


def proxy_for(address: str) -> Proxy | None:
    """Give the proxy for a web address, or None when the request goes directly."""
    try:
        url = httpx.URL(address)
    except httpx.InvalidURL as error:
        message = f"{address} is not a web address: {error}."
        raise InvalidInputError(
            message,
            not_done="the command sent no request.",
            next_step="correct the address, then run the command again.",
        ) from error
    proxies = _proxies()
    proxy = proxies.get(url.scheme) or proxies.get("all")
    return None if _is_direct(url) else proxy


def ca_file() -> str | None:
    """Give the file of SSL_CERT_FILE, or None, and stop when it has no certificate."""
    path = config.variable(CA_FILE_VARIABLE)
    if path is None:
        return None
    try:
        ssl.create_default_context(cafile=path)
    except OSError as error:
        message = (
            f"{CA_FILE_VARIABLE} names a file that gives no certificates: "
            f"{path}: {error.strerror or error}."
        )
        raise SetupMissingError(
            message,
            not_done="the command sent no request.",
            next_step=f"set {CA_FILE_VARIABLE} to a PEM file with the certificates, "
            "or remove the variable.",
            code="bad_certificate_file",
        ) from error
    return path


def check() -> None:
    """Stop when a variable of the environment has a value that httpx cannot use."""
    _proxies()
    ca_file()


def dead_proxy(address: str) -> ServiceFailedError | None:
    """Give the error when the proxy for a web address accepts no connection."""
    proxy = proxy_for(address)
    if proxy is None:
        return None
    reason = ports.refusal(proxy.url.host, proxy.port)
    if reason is None:
        return None
    message = (
        f"the proxy of {proxy.variable} ({config.mask(proxy.address)}) "
        f"does not answer: {reason}."
    )
    return ServiceFailedError(
        message,
        not_done=NOT_DONE,
        next_step=f"start the proxy, or correct {proxy.variable}.",
        code="dead_proxy",
    )


def _certificate_reason(error: BaseException) -> str | None:
    cause: BaseException | None = error
    while cause is not None:
        if isinstance(cause, ssl.SSLCertVerificationError):
            return cause.verify_message
        cause = cause.__cause__ or cause.__context__
    return None


def final_failure(error: httpx.TransportError) -> ServiceFailedError | None:
    """Give the error for a failed connection that a retry cannot help, or None."""
    if not isinstance(error, httpx.ConnectError | httpx.ConnectTimeout):
        return None
    url = error.request.url
    reason = _certificate_reason(error)
    if reason is None:
        return dead_proxy(str(url))
    message = f"the certificate of {url.host} is not trusted: {reason}."
    return ServiceFailedError(
        message,
        not_done=NOT_DONE,
        next_step="when a proxy or a sandbox decrypts the https connections, set "
        f"{CA_FILE_VARIABLE} to a PEM file with its certificate and the public "
        "certificates. If not, the site has a wrong certificate: use another source.",
        code="certificate_not_trusted",
    )
