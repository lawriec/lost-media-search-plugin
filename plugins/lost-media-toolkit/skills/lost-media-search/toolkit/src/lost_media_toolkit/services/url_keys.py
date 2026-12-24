"""The URL key: the form of an address that sorts the lines of a crawl index.

The address `http://www.Example.com/B/?z=1&a=2` has the key
`com,example)/b?a=2&z=1`.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import quote_from_bytes, unquote_to_bytes, urlsplit

from lost_media_toolkit.models.errors import InvalidInputError

SCHEME = re.compile(r"[a-z][a-z0-9+.-]*://", re.IGNORECASE)
WWW = re.compile(r"^www\d*\.")
DEFAULT_PORTS = {"http": 80, "https": 443}
# The index keeps each printable ASCII character, apart from these two.
KEPT = "".join(chr(code) for code in range(0x21, 0x7F) if chr(code) not in "#%")
SESSION = re.compile(
    r"(?:.*(?:jsessionid|phpsessid|sid)=[0-9a-z]{32}|.*aspsessionid[a-z]{8}=[a-z]{24})",
    re.IGNORECASE,
)
SESSION_FOLDER = re.compile(r"/(?:\((?:[a-z]\([0-9a-z]{24}\))+\)|\([0-9a-z]{24}\))/")
ASPX = ".aspx"
# Python gives each byte that is not UTF-8 as one of these characters.
NOT_UTF_8 = re.compile("[\udc80-\udcff]")
AFTER_SPACE = "!"


@dataclass(frozen=True)
class KeyRange:
    """The keys from `start`, up to `end` and without it."""

    start: str
    end: str


def _bad_address(url: str) -> InvalidInputError:
    return InvalidInputError(
        f"'{url}' is not the address of a page.",
        not_done="the command sent no request.",
        next_step="give an address such as example.com/page.",
        code="not_a_page",
    )


def _decoded(text: str) -> bytes:
    data = text.encode()
    while (once := unquote_to_bytes(data)) != data:
        data = once
    return data


def _clean(data: bytes, *, escapes: bool = False) -> str:
    """Give the bytes of a path or a query in the form of the index.

    With `escapes`, a byte that is not UTF-8 stays an escape, and the index then
    escapes its percent sign: `%C0` becomes `%25c0`.
    """
    if escapes:
        text = data.decode("utf-8", "surrogateescape")
        data = NOT_UTF_8.sub(
            lambda byte: f"%{ord(byte[0]) - 0xDC00:02x}", text
        ).encode()
    return quote_from_bytes(data, safe=KEPT).lower()


def _host(name: str) -> str:
    text = _decoded(name).decode("utf-8", "replace").lower().strip(".")
    try:
        text = text.encode("ascii").decode()
    except UnicodeEncodeError:
        text = text.encode("idna").decode()
    return ",".join(reversed(WWW.sub("", text, count=1).split(".")))


def _path(path: str, *, folder: bool, escapes: bool) -> str:
    kept: list[bytes] = []
    parts = _decoded(path).split(b"/")
    for part in parts:
        if part == b"..":
            kept = kept[:-1]
        elif part not in {b"", b"."}:
            kept.append(part)
    clean = _clean(b"/" + b"/".join(kept), escapes=escapes)
    if clean.endswith(ASPX) or f"{ASPX}/" in clean:
        clean = SESSION_FOLDER.sub("/", clean, count=1)
    is_folder = parts[-1] in {b"", b".", b".."} and clean != "/"
    return f"{clean}/" if folder and is_folder else clean


def _session(part: str) -> bool:
    return SESSION.fullmatch(part) is not None


def _query(query: str, *, escapes: bool) -> str:
    parts = _clean(_decoded(query), escapes=escapes).split("&")
    kept = [part for part in parts if not _session(part)]
    # The index keeps the separator before a session parameter at the end.
    if kept and _session(parts[-1]):
        kept.append("")
    return "&".join(sorted(kept, key=lambda part: part.split("=", 1)))


def url_key(url: str, *, folder: bool = False, escapes: bool = False) -> str:
    """Give the key of an address. With `folder`, a slash at the end stays.

    `escapes` gives the form of the later crawls for a byte that is not UTF-8.
    """
    text = url.strip()
    full = text if SCHEME.match(text) else f"http://{text}"
    try:
        parts = urlsplit(full)
        host, port = _host(parts.hostname or ""), parts.port
    except ValueError as error:
        raise _bad_address(url) from error
    if not host:
        raise _bad_address(url)
    if port is not None and port != DEFAULT_PORTS.get(parts.scheme.lower()):
        host = f"{host}:{port}"
    query = _query(parts.query, escapes=escapes)
    path = _path(parts.path, folder=folder, escapes=escapes)
    return f"{host}){path}" + (f"?{query}" if query else "")


def _after(text: str) -> str:
    return text[:-1] + chr(ord(text[-1]) + 1)


def key_ranges(url: str, match: str) -> list[KeyRange]:
    """Give the ranges that can hold the lines of a question, the first one first.

    An old Russian or Japanese address can have a byte that is not UTF-8, and it has
    one form in the early crawls and another one in the later crawls.
    """
    first, second = (key_range(url, match, escapes=form) for form in (False, True))
    return [first] if first == second else [first, second]


def key_range(url: str, match: str, *, escapes: bool = False) -> KeyRange:
    """Give the range of the index lines that a question asks for.

    Trap: a host with a port, such as `com,example:8080)/`, is outside the
    ranges of `host` and `domain`.
    """
    if match == "exact":
        key = url_key(url, escapes=escapes)
        return KeyRange(f"{key} ", f"{key}{AFTER_SPACE}")
    if match == "prefix":
        key = url_key(url, folder=True, escapes=escapes)
        return KeyRange(key, _after(key))
    host = url_key(url).partition(")")[0]
    return KeyRange(f"{host})", f"{host}*" if match == "host" else f"{host}-")


def path_range(url: str) -> KeyRange | None:
    """Give the range of an address with each other query, or None with no query."""
    path, mark, _query_text = url_key(url).partition("?")
    return KeyRange(f"{path}?", _after(f"{path}?")) if mark else None


def _parameters(url: str) -> list[str]:
    query = url.partition("?")[2].partition("#")[0]
    return sorted(_clean(_decoded(part)) for part in query.split("&") if part)


def same_parameters(url: str) -> Callable[[str], bool]:
    """Give the test for an address with the parameters of `url` in any order."""
    wanted = _parameters(url)
    return lambda other: _parameters(other) == wanted
