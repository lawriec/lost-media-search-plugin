"""The addresses and the file names that a game file holds, with no run of the file.

A `.swf` file is one stream of plain, zlib or LZMA data. A Shockwave file holds many
zlib streams, and a `.class` file holds its names as plain text.
"""

import lzma
import re
import zlib
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from lost_media_toolkit.client import files, terminal

# A small file can unpack to a size that fills the memory.
MOST_UNPACKED = 200_000_000
# At damaged data, the decoder loses the output of its last piece, so a piece is small.
PIECE = 4096
SWF_FORMATS = (b"FWS", b"CWS", b"ZWS")
# The first 8 bytes of a `.swf` or Shockwave file hold its mark and its size. For a
# `.swf` file, this is the size of the unpacked data, with these bytes.
HEAD = 8
SIZE = slice(4, 8)
LZMA_SETTINGS = slice(12, 17)
# With this size in its header, the decoder reads LZMA data with no end mark.
NO_SIZE = b"\xff" * 8
ZLIB_START = re.compile(rb"x[\x01\x5e\x9c\xda]")
# An address, or a name of a file that starts at the start of a run of name characters.
# The class of the first character lets the search skip other data quickly, so the
# conditions look back over this character. The last extensions are also the start or a
# part of other words, such as `ui.audio` and `java.class.path`, which are no names. In
# the list of a ZIP or `.jar` file, the mark `PK` comes directly after a name.
NAMES = re.compile(
    rb"[\w%./-](?:(?<=h)ttps?://[!-~]+|(?<![\w%./-][\w%./-])[\w%./-]*"
    rb"\.(?:swf|dcr|dxr|cct|cxt|cst|flv|f4v|mp3|mp4|xml|json|txt|php|asp|cgi|jpg|png"
    rb"|gif|dat|zip|(?:au|class|jar|mid|wav)(?=PK[\x01-\x08]|(?!\.?\w))))",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class GameFile:
    """One file, its format, and if the command read all of its data."""

    file: str
    format: str
    complete: bool


@dataclass(frozen=True)
class Name:
    """One name, its kind (`address` or `file`), and the file that holds it."""

    name: str
    kind: str
    file: str


@dataclass
class Names:
    """The files, and the names in them."""

    files: list[GameFile] = field(default_factory=list)
    names: list[Name] = field(default_factory=list)


@dataclass(frozen=True)
class _Stream:
    """The data of one packed stream, and the place of its end in the file.

    `end` is None when the stream stops before its end. `broken` is true when its start
    was good: other data that looks like a stream fails in its first piece.
    """

    data: bytes
    end: int | None
    broken: bool = False


def _pieces(data: bytes, start: int) -> Iterator[bytes]:
    for place in range(start, len(data), PIECE):
        yield data[place : place + PIECE]


def _unzip(data: bytes, start: int, most: int) -> _Stream:
    """Unpack one zlib stream, up to its end, to damaged data or to `most` bytes."""
    decoder, out, place = zlib.decompressobj(), bytearray(), start
    try:
        for piece in _pieces(data, start):
            out += decoder.decompress(piece, most - len(out))
            place += len(piece)
            if decoder.eof:
                return _Stream(bytes(out), place - len(decoder.unused_data))
            if len(out) >= most:
                break
    except zlib.error:
        pass
    return _Stream(bytes(out), None, broken=place - start >= PIECE)


def _unzip_each(data: bytes, start: int, left: int) -> Iterator[_Stream]:
    """Unpack each zlib stream after `start` in a file, to `left` bytes in all."""
    found = ZLIB_START.search(data, start)
    while found and left > 0:
        stream = _unzip(data, found.start(), left)
        left -= len(stream.data)
        yield stream
        # The two bytes can be a part of other data, and the search then goes on
        # directly after them.
        found = ZLIB_START.search(data, stream.end or found.end())


def _unpack_lzma(data: bytes, most: int) -> bytes:
    """Unpack the LZMA stream of a `.swf` file, whose header has its own form."""
    decoder, out = lzma.LZMADecompressor(lzma.FORMAT_ALONE), bytearray()
    try:
        out += decoder.decompress(data[LZMA_SETTINGS] + NO_SIZE, most)
        for piece in _pieces(data, LZMA_SETTINGS.stop):
            if len(out) >= most or decoder.eof:
                break
            out += decoder.decompress(piece, most - len(out))
    except lzma.LZMAError:
        pass
    return bytes(out)


def _told_size(data: bytes) -> int:
    """Give the number of bytes after the head that the file must have, or 0."""
    size = data[SIZE]
    if data[:3] in SWF_FORMATS:
        return max(int.from_bytes(size, "little") - HEAD, 0)
    if data.startswith(b"RIFX"):
        return int.from_bytes(size, "big")
    return int.from_bytes(size, "little") if data.startswith(b"XFIR") else 0


def _unpack(data: bytes) -> tuple[list[bytes], bool]:
    """Give the unpacked data of a file, and tell if the file is complete."""
    size = _told_size(data)
    if data.startswith(b"ZWS"):
        streams = [_Stream(_unpack_lzma(data, min(size, MOST_UNPACKED)), None)]
    elif data.startswith(b"CWS"):
        first = _unzip(data, HEAD, MOST_UNPACKED)
        left = MOST_UNPACKED - len(first.data)
        streams = [first, *_unzip_each(data, first.end or len(data), left)]
    else:
        streams = list(_unzip_each(data, 0, MOST_UNPACKED))
    parts = [stream.data for stream in streams]
    is_packed = data.startswith((b"CWS", b"ZWS"))
    there = len(parts[0]) if is_packed else len(data) - HEAD
    return parts, there >= size and not any(stream.broken for stream in streams)


def _name(found: bytes, path: Path) -> Name:
    text = found.decode("ascii")
    is_address = text.lower().startswith(("http://", "https://"))
    return Name(text, "address" if is_address else "file", str(path))


def read(paths: Sequence[Path]) -> Names:
    """Give the names in each file, each one time for a file."""
    result = Names()
    for path in paths:
        files.require_file(path, not_done="the command read no file.", or_pipe=True)
    for path in dict.fromkeys(paths):
        data = path.read_bytes()
        parts, complete = _unpack(data)
        if sum(len(part) for part in parts) >= MOST_UNPACKED:
            complete = False
            terminal.warn(
                f"{path} unpacks to more than {MOST_UNPACKED // 10**6} MB, and the "
                "command did not read the data after this limit."
            )
        elif not complete:
            terminal.warn(
                f"the data of {path} is damaged, or its end is missing, so a name can "
                "be missing."
            )
        kind = data[:3].decode("ascii") if data[:3] in SWF_FORMATS else "other"
        result.files.append(GameFile(str(path), kind, complete))
        found = {name for part in (data, *parts) for name in NAMES.findall(part)}
        result.names += [_name(name, path) for name in sorted(found)]
    return result
