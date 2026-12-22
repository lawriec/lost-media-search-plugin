"""The proxy that the environment, or the system, names for a web address."""

import urllib.request

import httpx
import pytest
from lost_media_toolkit.client import network
from lost_media_toolkit.models.errors import SetupMissingError

URL = httpx.URL("https://example.org/a")
PROXY = "http://proxy.example:3128"

pytestmark = pytest.mark.usefixtures("no_network_variables")


@pytest.mark.parametrize("name", ["HTTPS_PROXY", "https_proxy", "ALL_PROXY"])
@pytest.mark.parametrize("value", [PROXY, "HTTP://proxy.example:3128", PROXY[7:]])
def test_each_variable_names_the_proxy(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    """An address with no scheme is the address of an HTTP proxy."""
    monkeypatch.setenv(name, value)

    proxy = network.proxy_for(URL)

    assert proxy is not None
    assert proxy.url == PROXY


def test_a_variable_with_only_spaces_is_no_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The same rule is for each variable of the toolkit."""
    monkeypatch.setenv("HTTPS_PROXY", " ")

    assert network.proxy_for(URL) is None


def test_the_variable_of_the_scheme_comes_before_all_proxy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only a scheme with no variable of its own uses ALL_PROXY."""
    monkeypatch.setenv("HTTPS_PROXY", PROXY)
    monkeypatch.setenv("ALL_PROXY", "http://second.example")

    secure = network.proxy_for(URL)
    plain = network.proxy_for(URL.copy_with(scheme="http"))

    assert secure is not None
    assert plain is not None
    assert (secure.variable, plain.variable) == ("HTTPS_PROXY", "ALL_PROXY")


@pytest.mark.parametrize(
    ("direct", "url", "is_direct"),
    [
        ("example.org", "http://example.org/a", "yes"),
        ("EXAMPLE.org", "http://www.example.org/a", "yes"),
        (".example.org", "http://www.example.org/a", "yes"),
        ("*.example.org", "http://www.example.org/a", "yes"),
        ("https://example.org", "https://example.org/a", "yes"),
        (".example.org", "http://example.org/a", "no"),
        ("example.org", "http://myexample.org/a", "no"),
        ("example.org:8080", "http://example.org:8080/a", "yes"),
        ("example.org:8080", "http://example.org/a", "no"),
        ("other.org, *", "http://example.org/a", "yes"),
        ("other.org,", "http://example.org/a", "no"),
        ("other.org,[::1]", "http://[::1]/a", "yes"),
        ("other.org", "http://127.0.0.1/a", "yes"),
    ],
)
def test_no_proxy_names_the_hosts_with_no_proxy(
    monkeypatch: pytest.MonkeyPatch, direct: str, url: str, is_direct: str
) -> None:
    """The last row is this computer, which a proxy cannot reach."""
    monkeypatch.setenv("ALL_PROXY", PROXY)
    monkeypatch.setenv("NO_PROXY", direct)

    proxy = network.proxy_for(httpx.URL(url))

    assert ("yes" if proxy is None else "no") == is_direct


@pytest.mark.parametrize(
    "value", ["http://h:99999", "http://h/path", "http://me#p@h", "http://a..b"]
)
def test_an_address_that_httpx_would_read_in_part_is_refused(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """The client itself accepts it, and fails later or uses a part of it."""
    monkeypatch.setenv("ALL_PROXY", value)

    with pytest.raises(SetupMissingError) as caught:
        network.check()

    assert caught.value.code == "bad_proxy"


def test_a_proxy_of_the_system_has_no_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    """Windows and macOS have a proxy setting, and Python reads it."""
    monkeypatch.setattr(urllib.request, "getproxies", lambda: {"https": PROXY})

    proxy = network.proxy_for(URL)

    assert proxy is not None
    assert proxy.variable == "the proxy setting of the system"
