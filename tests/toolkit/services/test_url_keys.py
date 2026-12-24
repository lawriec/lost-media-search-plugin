"""The URL key of an address, and the range of the keys of a question."""

import json
from pathlib import Path

import pytest
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.services import url_keys

# Real pairs of a key and an address, from the index files of five crawls of 2008 to
# 2024. A new crawl can add a rule, so each group has a lowest share and not a full one.
PAIRS = Path(__file__).with_name("url_keys.json")
LOWEST_SHARE = 0.99


@pytest.mark.parametrize("group", ["path", "query", "not_utf_8"])
def test_the_key_agrees_with_the_real_index(group: str) -> None:
    """One of the exact ranges of an address starts with the key of the index."""
    pairs = json.loads(PAIRS.read_text(encoding="utf-8"))[group]

    correct = [
        any(keys.start == f"{key} " for keys in url_keys.key_ranges(address, "exact"))
        for key, address in pairs
    ]

    assert sum(correct) >= LOWEST_SHARE * len(pairs)


@pytest.mark.parametrize(
    ("address", "key"),
    [
        ("example.com", "com,example)/"),
        ("HTTP://www.Example.com:80/B//c/", "com,example)/b/c"),
        ("https://www2.example.com:443/", "com,example)/"),
        ("https://example.com:80/", "com,example:80)/"),
        ("http://example.com:8080/a", "com,example:8080)/a"),
        ("example.com./a/./b/../c", "com,example)/a/c"),
        ("example.com/../a", "com,example)/a"),
        ("example.com/a?z=1&b=2&b=1&c", "com,example)/a?b=1&b=2&c&z=1"),
        ("example.com/a?", "com,example)/a"),
        ("foo.www.example.com/", "com,example,www,foo)/"),
        ("ewww.example.com/", "com,example,ewww)/"),
        (" example.com/my file.swf\n", "com,example)/my%20file.swf"),
        ("example.com/a%2520b?q=%26", "com,example)/a%20b?&q="),
        ("example.com/%C3%89a", "com,example)/%c3%89a"),
        ("example.com/a#part", "com,example)/a"),
        ("bücher.de/a", "de,xn--bcher-kva)/a"),
        (
            "example.com/a?b=1&PHPSESSID=0123456789abcdef0123456789abcdef",
            "com,example)/a?&b=1",
        ),
        (
            "example.com/(S(abcdefghijklmnopqrstuvwx))/page.aspx",
            "com,example)/page.aspx",
        ),
    ],
)
def test_the_rules_of_the_key(address: str, key: str) -> None:
    """The host is in reverse order, and the letters are small.

    The test makes the addresses by hand, because the saved pairs have few of these
    cases.
    """
    assert url_keys.url_key(address) == key


@pytest.mark.parametrize("address", ["", "http://", "http://[half", "http://a:b/"])
def test_a_text_that_is_not_an_address_is_an_input_error(address: str) -> None:
    """The command sends no request for it."""
    with pytest.raises(InvalidInputError, match="is not the address of a page"):
        url_keys.url_key(address)


@pytest.mark.parametrize(
    ("match", "inside", "outside"),
    [
        (
            "exact",
            ["com,example)/a 2008"],
            ["com,example)/a?b 2008", "com,example)/a/b 2008", "com,example)/ab 2008"],
        ),
        (
            "prefix",
            ["com,example)/a 2008", "com,example)/ab 2008", "com,example)/a?b 2008"],
            ["com,example)/ 2008", "com,example)/b 2008"],
        ),
        (
            "host",
            ["com,example)/ 2008", "com,example)/z 2008"],
            ["com,example,sub)/ 2008", "com,example:8080)/ 2008"],
        ),
        (
            "domain",
            ["com,example)/z 2008", "com,example,sub)/ 2008"],
            ["com,example-two)/ 2008", "com,example:8080)/ 2008", "com,exampl)/ 2008"],
        ),
    ],
)
def test_the_range_of_each_match_type(
    match: str, inside: list[str], outside: list[str]
) -> None:
    """Trap: a host with a port is outside the ranges of `host` and `domain`."""
    [keys] = url_keys.key_ranges("example.com/a", match)

    assert all(keys.start <= key < keys.end for key in inside)
    assert not any(keys.start <= key < keys.end for key in outside)


def test_a_prefix_keeps_the_slash_at_its_end() -> None:
    """The folder `/a/` does not hold the page `/ab`."""
    [keys] = url_keys.key_ranges("example.com/a/", "prefix")

    assert keys.start == "com,example)/a/"


def test_the_parameters_agree_in_any_order() -> None:
    """The escape sequences and the capitals do not count."""
    is_same = url_keys.same_parameters("example.com/a?b=X%20y&c=1")

    assert is_same("http://example.com/a?c=1&b=x+y") is False
    assert is_same("http://example.com/a?c=1&b=x%20Y#top") is True
    assert is_same("http://example.com/a?c=1") is False


def test_the_range_of_a_path_is_only_for_an_address_with_a_query() -> None:
    """It holds each query of the path, and not the path itself."""
    keys = url_keys.path_range("example.com/a?b=1")

    assert keys == url_keys.KeyRange("com,example)/a?", "com,example)/a@")
    assert url_keys.path_range("example.com/a") is None
