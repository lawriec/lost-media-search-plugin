"""The proxy that the environment, or the system, names for a web address."""

import urllib.request

import pytest
from lost_media_toolkit.client import network
from lost_media_toolkit.models.errors import InvalidInputError, SetupMissingError

from tests.toolkit.local_proxy import VARIABLES

URL = "https://example.org/a"


@pytest.fixture(autouse=True)
def no_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the proxy of the computer that runs the tests."""
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)


@pytest.mark.parametrize(
    ("value", "address"),
    [
        ("proxy.example", "http://proxy.example:80"),
        ("https://proxy.example/", "https://proxy.example:443"),
        ("socks5h://proxy.example", "socks5h://proxy.example:1080"),
        ("http://me:p%23w@[::1]:3128", "http://me:p%23w@[::1]:3128"),
    ],
)
def test_the_address_of_a_proxy_always_has_its_port(
    monkeypatch: pytest.MonkeyPatch, value: str, address: str
) -> None:
    """The TCP check and PyAV need a port."""
    monkeypatch.setenv("ALL_PROXY", value)

    proxy = network.proxy_for(URL)

    assert proxy is not None
    assert proxy.address == address


def test_the_variable_of_the_scheme_comes_before_all_proxy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only a scheme with no variable of its own uses ALL_PROXY."""
    monkeypatch.setenv("HTTPS_PROXY", "http://first.example")
    monkeypatch.setenv("ALL_PROXY", "http://second.example")

    secure, plain = map(network.proxy_for, (URL, "http://example.org/a"))

    assert secure is not None
    assert plain is not None
    assert (secure.variable, plain.variable) == ("HTTPS_PROXY", "ALL_PROXY")


@pytest.mark.parametrize("value", ["http://h:99999", "http://h/path", "http://me#p@h"])
def test_an_address_that_the_client_would_read_in_part_is_refused(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """The client itself accepts such an address, and then uses a wrong host."""
    monkeypatch.setenv("ALL_PROXY", value)

    with pytest.raises(SetupMissingError) as caught:
        network.check()

    assert caught.value.code == "bad_proxy"


def test_a_proxy_of_the_system_has_no_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    """Windows and macOS have a proxy setting, and Python reads it."""
    monkeypatch.setattr(
        urllib.request, "getproxies", lambda: {"https": "http://proxy.example"}
    )

    proxy = network.proxy_for(URL)

    assert proxy is not None
    assert proxy.variable == "the proxy setting of the system"


def test_a_url_that_does_not_parse_is_an_incorrect_input() -> None:
    """The toolkit cannot find the proxy for it."""
    with pytest.raises(InvalidInputError):
        network.proxy_for("http://example.org:port/")
