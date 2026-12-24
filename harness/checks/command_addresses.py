"""Read the web addresses that a command line calls, with the data of `curl`."""

import argparse
import re
import shlex
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import groupby
from urllib.parse import quote

from harness.checks.address_text import (
    NO_VALUE,
    address,
    addresses_in,
    has_placeholder,
    named_addresses,
)
from harness.models.address import Address

CURL = re.compile(r"\bcurl\s")
OPERATORS = ";|&"
ARCHIVE_COMMAND = re.compile(r"\blmt archive (?:list|summary|changes|get)\s")

NOT_READ = "the check cannot read the line"
SENDS_DATA = "the line sends data, and the check sends none"
ARCHIVED = "a command reads it from an archive"


@dataclass(frozen=True)
class Data:
    """One part of the data of a line: as it is, and as curl sends it."""

    shown: str
    sent: str
    from_file: bool = False


def encoded(data: str) -> Data:
    """Read the value of `--data-urlencode`."""
    name, equals, value = data.partition("=")
    if not equals:
        return Data(data, quote(data, safe=""), from_file="@" in data)
    if not name:
        return Data(value, quote(value, safe=""))
    return Data(data, f"{name}={quote(value, safe='')}")


def unchanged(data: str) -> Data:
    """Read the value of `--data`, which curl sends as it is."""
    return Data(data, data, from_file=data.startswith("@"))


def raw(data: str) -> Data:
    """Read the value of `--data-raw`, which never names a file."""
    return Data(data, data)


def curl_options() -> argparse.ArgumentParser:
    """Make the parser of the options that change the request or take a value."""
    parser = argparse.ArgumentParser(
        add_help=False, allow_abbrev=False, exit_on_error=False
    )
    parser.add_argument("-G", "--get", action="store_true")
    parser.add_argument("-X", "--request", default="GET")
    parser.add_argument("--url", action="append", default=[])
    parser.add_argument(
        "--data-urlencode", dest="data", type=encoded, action="append", default=[]
    )
    parser.add_argument("-d", "--data", dest="data", type=unchanged, action="append")
    parser.add_argument("--data-raw", dest="data", type=raw, action="append")
    for names in (
        ("-F", "--form"),
        ("-T", "--upload-file"),
        ("--data-binary", "--json"),
    ):
        parser.add_argument(*names, dest="body")
    for names in (("-H", "--header"), ("-u", "--user"), ("-b", "--cookie")):
        parser.add_argument(*names, dest="account", action="append", default=[])
    for names in (
        ("-A", "--user-agent"),
        ("-C", "--continue-at"),
        ("-e", "--referer"),
        ("-m", "--max-time"),
        ("-o", "--output"),
        ("-w", "--write-out"),
        ("-x", "--proxy"),
    ):
        parser.add_argument(*names)
    for flag in "fgiIkLOsSv":
        parser.add_argument(f"-{flag}", action="store_true")
    return parser


def curl_addresses(args: list[str]) -> list[Address]:
    """Return the addresses that `curl` calls, with the query that `-G` makes."""
    try:
        options, others = curl_options().parse_known_args(args)
    except argparse.ArgumentError:
        return addresses_in(" ".join(args), NOT_READ)
    if any(word.startswith("--url-query") for word in others):
        return addresses_in(" ".join(args), NOT_READ)
    sends_data = (
        options.request not in {"GET", "HEAD"}
        or options.body is not None
        or any(part.from_file for part in options.data)
        or (options.data and not options.get)
    )
    if any(map(has_placeholder, options.account)):
        skip = NO_VALUE
    else:
        skip = SENDS_DATA if sends_data else ""
    found: list[Address] = []
    for word in (*others, *options.url):
        for named in named_addresses(word):
            if skip or named.skip or not options.data:
                found.append(address(named.url, named.skip or skip))
                continue
            url = named.url.partition("#")[0]
            start = f"{url}{'&' if '?' in url else '?'}"
            shown = start + "&".join(part.shown for part in options.data)
            sent = start + "&".join(part.sent for part in options.data)
            found.append(address(shown if has_placeholder(shown) else sent))
    return found


def commands(line: str) -> Iterator[list[str]]:
    """Yield the words of each command in a shell line."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace_split = True
    lexer.commenters = ""
    for is_operator, words in groupby(lexer, lambda word: not word.strip(OPERATORS)):
        if not is_operator:
            yield list(words)


def command_addresses(line: str) -> list[Address]:
    """Return each address in a line of a program."""
    if not CURL.search(line):
        return addresses_in(line, ARCHIVED if ARCHIVE_COMMAND.search(line) else "")
    try:
        parts = list(commands(line))
    except ValueError:
        return addresses_in(line, NOT_READ)
    if not any("curl" in words for words in parts):
        return addresses_in(line, NOT_READ)
    found: list[Address] = []
    for words in parts:
        if "curl" in words:
            found += curl_addresses(words[words.index("curl") + 1 :])
        else:
            found += addresses_in(" ".join(words))
    return found
