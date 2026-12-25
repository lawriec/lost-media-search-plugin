"""The way of each request to the network: directly, or through a proxy.

The environment names the proxy and the certificates. `Network` reads them for each
request, also after a redirect, and names the variable when one of them is the cause
of a failure.
"""

import ipaddress
import ssl
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import override

import certifi
import httpx

from lost_media_toolkit.client import ports
from lost_media_toolkit.models import config
from lost_media_toolkit.models.config import CA_FILE_VARIABLE, CA_FOLDER_VARIABLE
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    NetworkBlockedError,
    SetupMissingError,
)

USER_AGENT = f"lost-media-toolkit/{config.VERSION}"
SYSTEM_SETTING = "the proxy setting of the system"
DEFAULT_PORTS = {"http": 80, "https": 443}
SCHEMES = (*DEFAULT_PORTS, "socks5", "socks5h")
LAST_PORT = 65535
NO_DATA = "the command got no data from this request."


@dataclass(frozen=True)
class Proxy:
    """The proxy of the environment, with the variable that names it."""

    variable: str
    url: httpx.URL


def _proxy(scheme: str, value: str) -> Proxy:
    names = (f"{scheme.upper()}_PROXY", f"{scheme}_proxy")
    # Windows and macOS can also give a proxy with no variable.
    variable = next(
        (name for name in names if config.variable(name) == value), SYSTEM_SETTING
    )
    try:
        url = httpx.URL(value if "://" in value else f"http://{value}")
        url.host.encode("idna")
    except (httpx.InvalidURL, UnicodeError):
        url = httpx.URL()
    # A character such as `#` in the password moves a part of it out of the host.
    if (
        url.scheme not in SCHEMES
        or not url.host
        or (url.port or 0) > LAST_PORT
        or url.raw_path != b"/"
        or url.fragment
    ):
        message = f"{variable} is not the address of a proxy."
        raise SetupMissingError(
            message,
            not_done=NOTHING_SENT,
            next_step=f"set {variable} to an address such as "
            "http://user:password@host:3128, with a special character of the "
            "password in its percent form.",
            code="bad_proxy",
        )
    return Proxy(variable, url)


def _proxies() -> dict[str, Proxy]:
    found = urllib.request.getproxies()
    values = {name: found.get(name, "").strip() for name in ("http", "https", "all")}
    return {name: _proxy(name, value) for name, value in values.items() if value}


def _no_proxy() -> list[str]:
    """Give each entry of NO_PROXY, with no scheme."""
    names = urllib.request.getproxies().get("no", "").lower().split(",")
    entries = filter(None, map(str.strip, names))
    return [entry.rpartition("://")[2].strip("[]") for entry in entries]


def _is_ipv6(name: str) -> bool:
    try:
        ipaddress.IPv6Address(name)
    except ValueError:
        return False
    return True


def direct_hosts() -> list[str]:
    """Give the hosts of NO_PROXY in the form of Chromium.

    There, a name is only for one host, and a name with a dot before it is for its
    subdomains. An IPv6 address has brackets.
    """
    hosts: list[str] = []
    for name in _no_proxy():
        if _is_ipv6(name):
            hosts.append(f"[{name}]")
        elif name.startswith((".", "*")) or name[-1:].isdigit() or "/" in name:
            hosts.append(name)
        else:
            hosts += [name, f".{name}"]
    return hosts


def _is_direct(url: httpx.URL) -> bool:
    """Tell if NO_PROXY names the host, or if the host is this computer."""
    hosts = (url.host, url.netloc.decode())
    for name in _no_proxy():
        domain = f".{name.removeprefix('*').removeprefix('.')}"
        if name in ("*", *hosts) or any(host.endswith(domain) for host in hosts):
            return True
    return url.host == ports.LOCAL


def proxy_for(url: httpx.URL) -> Proxy | None:
    """Give the proxy for a web address, or None when the request goes directly."""
    proxies = _proxies()
    proxy = proxies.get(url.scheme) or proxies.get("all")
    return None if _is_direct(url) else proxy


def _certificates() -> ssl.SSLContext:
    file = config.variable(CA_FILE_VARIABLE)
    folder = config.variable(CA_FOLDER_VARIABLE)
    if file is None and folder is not None:
        return ssl.create_default_context(capath=folder)
    try:
        return ssl.create_default_context(cafile=file or certifi.where())
    except OSError as error:
        message = (
            f"{CA_FILE_VARIABLE} names a file that gives no certificates: "
            f"{file}: {error.strerror or error}."
        )
        raise SetupMissingError(
            message,
            not_done=NOTHING_SENT,
            next_step=f"set {CA_FILE_VARIABLE} to a PEM file with the certificates, "
            "or remove the variable.",
            code="bad_certificate_file",
        ) from error


def check() -> None:
    """Stop when a variable for a proxy or for certificates has a wrong value."""
    _proxies()
    _certificates()


def _not_supported(proxy: Proxy) -> SetupMissingError:
    message = (
        f"the toolkit cannot use the proxy of {proxy.variable}, because its address "
        f"starts with {proxy.url.scheme}://."
    )
    return SetupMissingError(
        message,
        not_done=NOTHING_SENT,
        next_step="set HTTP_PROXY and HTTPS_PROXY to the address of a proxy that "
        "starts with http:// or https://.",
        code="proxy_not_supported",
    )


def _dead_proxy(proxy: Proxy) -> NetworkBlockedError | None:
    port = proxy.url.port or DEFAULT_PORTS[proxy.url.scheme]
    reason = ports.refusal(proxy.url.host, port)
    if reason is None:
        return None
    message = (
        f"the proxy of {proxy.variable} ({config.mask(str(proxy.url))}) "
        f"does not answer: {reason}."
    )
    return NetworkBlockedError(
        message,
        not_done=NO_DATA,
        next_step=f"start the proxy, or correct {proxy.variable}.",
        code="dead_proxy",
    )


def _wrong_password(proxy: Proxy) -> NetworkBlockedError:
    message = (
        f"the proxy of {proxy.variable} ({config.mask(str(proxy.url))}) "
        "does not accept the user name and the password."
    )
    return NetworkBlockedError(
        message,
        not_done=NO_DATA,
        next_step=f"correct the user name and the password in {proxy.variable}.",
        code="proxy_password",
    )


def _certificate_reason(error: BaseException) -> str | None:
    cause: BaseException | None = error
    while cause is not None:
        if isinstance(cause, ssl.SSLCertVerificationError):
            return cause.verify_message
        cause = cause.__cause__ or cause.__context__
    return None


def _blocked(
    error: httpx.TransportError, host: str, proxy: Proxy | None
) -> NetworkBlockedError | None:
    """Give the error for a failed connection that a retry cannot help, or None."""
    reason = _certificate_reason(error)
    if reason is None:
        return None if proxy is None else _dead_proxy(proxy)
    if proxy is not None and proxy.url.scheme == "https":
        host = f"{host}, or of the proxy of {proxy.variable},"
    message = f"the certificate of {host} is not trusted: {reason}."
    return NetworkBlockedError(
        message,
        not_done=NO_DATA,
        next_step="when a proxy or a sandbox decrypts the https connections, set "
        f"{CA_FILE_VARIABLE} to a PEM file with its certificate and the public "
        "certificates. If not, the site has a wrong certificate: use another source.",
        code="certificate_not_trusted",
    )


class Network(httpx.BaseTransport):
    """Sends each request directly or through its proxy."""

    def __init__(self) -> None:
        """Read the certificates, and check the variables of the proxies."""
        _proxies()
        self._certificates = _certificates()
        self._ways: dict[httpx.URL | None, httpx.HTTPTransport] = {}

    @override
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        """Send one request, and stop at a failure that a retry cannot help."""
        proxy = proxy_for(request.url)
        if proxy is not None and proxy.url.scheme not in DEFAULT_PORTS:
            raise _not_supported(proxy)
        address = proxy.url if proxy is not None else None
        if address not in self._ways:
            self._ways[address] = self._way(address)
        try:
            return self._ways[address].handle_request(request)
        except httpx.ProxyError as error:
            if proxy is None or not str(error).startswith("407"):
                raise
            raise _wrong_password(proxy) from error
        except (httpx.ConnectError, httpx.ConnectTimeout) as error:
            blocked = _blocked(error, request.url.host, proxy)
            if blocked is None:
                raise
            raise blocked from error

    @override
    def close(self) -> None:
        """Close the connections."""
        for way in self._ways.values():
            way.close()

    def _way(self, address: httpx.URL | None) -> httpx.HTTPTransport:
        context = self._certificates
        proxy = None
        if address is not None:
            secure = address.scheme == "https"
            proxy = httpx.Proxy(address, ssl_context=context if secure else None)
        return httpx.HTTPTransport(verify=context, proxy=proxy, trust_env=False)


def session(
    transport: httpx.BaseTransport | None = None,
    *checks: Callable[[httpx.Request], None],
) -> httpx.Client:
    """Give the httpx client of the toolkit. A test gives its own transport.

    Each check sees each request before it goes out, also after a redirect.
    """
    return httpx.Client(
        transport=transport or Network(),
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
        trust_env=False,
        event_hooks={"request": list(checks)},
    )
