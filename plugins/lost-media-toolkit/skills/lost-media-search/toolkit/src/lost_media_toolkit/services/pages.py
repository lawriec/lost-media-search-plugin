"""The bytes of a page: the file extension, the charset and the text.

An old page can use a charset such as windows-1252. When no charset is known, a page
is UTF-8 if almost all its bytes agree with it.
"""

import codecs
import mimetypes
import re
from collections.abc import Iterator
from dataclasses import replace
from email.message import Message
from pathlib import Path

import chardet
from bs4.dammit import EncodingDetector
from chardet import EncodingEra

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.services import html_page

BINARY = "bin"
WITH_ISO = EncodingEra.MODERN_WEB | EncodingEra.LEGACY_ISO
# Many old pages of Central Europe and Russia are in one of these charsets. The other
# ones of ISO fit a short text in windows-1252 too easily.
OLD_ISO = ("iso8859-2", "iso8859-5")
# These charsets decode almost each body, and a page in one of them has a mark.
WIDE = ("utf-16", "utf-32")
# ISO-8859-1 decodes each body. Such a character shows that it is the wrong charset.
C1_CONTROL = re.compile("[\x80-\x9f]")
WESTERN = "windows-1252"
# Many old pages name the smaller charset, and use characters that only the larger one
# has. A key is the name in Python, or a name that Python does not have.
LARGER = {
    "ascii": WESTERN,
    "big5": "cp950",
    "euc_jp": "euc_jis_2004",
    "euc_kr": "cp949",
    "gb2312": "gb18030",
    "iso8859-1": WESTERN,
    "iso8859-9": "windows-1254",
    "shift_jis": "cp932",
    "tis-620": "cp874",
    "windows-874": "cp874",
    "x-euc-jp": "euc_jis_2004",
    "x-sjis": "cp932",
}
# With a larger share of damaged characters, a text is in another charset.
MOST_DAMAGED = 0.1
# Text in another charset almost never has a correct character of UTF-8, so UTF-8 with
# three correct characters for each damaged one is still UTF-8.
MOST_DAMAGED_UTF_8 = 0.25


def mime_type(content_type: str) -> str:
    """Give the MIME type of a Content-Type value, in lower case, with no charset."""
    return content_type.split(";", 1)[0].strip().lower()


def charset(content_type: str) -> str | None:
    """Give the charset parameter of a Content-Type value, or None."""
    message = Message()
    message["Content-Type"] = content_type
    value = message.get_param("charset")
    return value if isinstance(value, str) else None


def extension(content_type: str) -> str:
    """Give the file extension for a MIME type, or 'bin' when there is none."""
    guess = mimetypes.guess_extension(mime_type(content_type), strict=False)
    return BINARY if guess is None else guess.removeprefix(".")


def is_text(content_type: str) -> bool:
    """Tell if a MIME type holds text that a person can read."""
    kind = mime_type(content_type)
    return kind.startswith("text/") or kind in {
        "application/xhtml+xml",
        "application/xml",
        "application/json",
    }


def _codec(name: str) -> str | None:
    """Give the name that Python has for a charset, or None when it has none."""
    try:
        b"    ".decode(name, errors="replace")
        return codecs.lookup(name).name
    except (LookupError, ValueError):
        return None


def _used(name: str) -> str | None:
    """Give the charset to use for a name: the larger one that holds it, when known.

    Python reads some usual characters, such as a dash, differently in the two. So the
    page never uses the smaller one, or two captures of one text could be different.
    """
    known = _codec(name)
    return LARGER.get(known or name.lower(), known and name.lower())


def is_charset(name: str) -> bool:
    """Tell if the toolkit can decode a charset with this name."""
    return _used(name) is not None


def _clean(body: bytes, name: str) -> str:
    """Decode a body, with no byte order mark and no NUL character."""
    text = body.decode(name, errors="replace").replace("\0", "")
    return text.removeprefix("\N{ZERO WIDTH NO-BREAK SPACE}")


def damaged(text: str) -> float:
    """Give the share of the characters outside ASCII that are in no text."""
    bad = text.count("\N{REPLACEMENT CHARACTER}") + len(C1_CONTROL.findall(text))
    return bad and bad / sum(not char.isascii() for char in text)


def decode_as(body: bytes, name: str) -> tuple[str, str]:
    """Give the text of a body in this charset, or in the larger one that holds it."""
    used = _used(name) or name
    return _clean(body, used), used


def _declared(body: bytes, header: str | None) -> Iterator[str]:
    mark = EncodingDetector.strip_byte_order_mark(body)[1]
    in_page = EncodingDetector.find_declared_encoding(body, is_html=True)
    if in_page is not None and (_codec(in_page) or "").startswith(WIDE):
        # Its name is readable as ASCII, so the page is not in this charset.
        in_page = None
    return (
        name
        for name in (mark, header, in_page)
        if name is not None and is_charset(name)
    )


def _is_utf_8(body: bytes) -> bool:
    """Tell if a body is UTF-8. A few damaged bytes in a long page do not change it."""
    text = body.decode("utf-8", errors="replace")
    return text.isascii() or damaged(text) <= MOST_DAMAGED_UTF_8


def detect(body: bytes) -> str | None:
    """Give the charset of a body that declares none, or None for a binary body."""
    if b"\0" in body:
        # Each byte of a Russian text in UTF-16 can be ASCII, and a long text in
        # Japanese has only some NUL characters.
        wide = chardet.detect(body)["encoding"]
        if wide is not None and wide.lower().startswith(WIDE):
            return wide.lower()
    if body.count(0) < len(body) * MOST_DAMAGED:
        # A few NUL characters are damage of a text.
        body = body.replace(b"\0", b"")
    # ISO-2022-JP has only ASCII bytes, with escape characters.
    if b"\x1b" not in body and _is_utf_8(body):
        return "ascii" if body.isascii() else "utf-8"
    old = _detected(body, WITH_ISO)
    if (
        old is not None
        and _codec(old) in OLD_ISO
        and not C1_CONTROL.search(_clean(body, old))
    ):
        return old
    return _detected(body, EncodingEra.MODERN_WEB)


def _detected(body: bytes, era: EncodingEra) -> str | None:
    found = chardet.detect(body, encoding_era=era, prefer_superset=True)["encoding"]
    return found and found.lower()


def binary_type(body: bytes) -> str | None:
    """Give the MIME type of a body that is not text, or None for a text."""
    kind = chardet.detect(body)["mime_type"] or ""
    return None if kind.startswith("text/") else kind


def decode(body: bytes, declared: str | None) -> tuple[str, str]:
    """Give the text of a body and the charset that decoded it.

    A byte order mark comes first, then the charset of the header, then a meta
    element, then UTF-8, then detection. A declared charset is wrong when it gives
    many damaged characters. A few of them are damage of the page itself. UTF-8 with a
    few of them wins, because another charset can decode each body. For the same
    reason, a page that declares windows-1252 and is good UTF-8 is UTF-8.
    """
    readings = [decode_as(body, name) for name in _declared(body, declared)]
    for most in (0, MOST_DAMAGED):
        for text, name in readings:
            limit = MOST_DAMAGED_UTF_8 if _codec(name) == "utf-8" else most
            if damaged(text) <= limit:
                if name == WESTERN and not body.isascii() and _is_utf_8(body):
                    return _clean(body, "utf-8"), "utf-8"
                return text, name
    found = detect(body) or "utf-8"
    return _clean(body, found), found


def declares_charset(body: bytes, content_type: str) -> bool:
    """Tell if the header, a byte order mark or the page itself names a charset."""
    _body, mark = EncodingDetector.strip_byte_order_mark(body)
    in_page = EncodingDetector.find_declared_encoding(body, is_html=True)
    return bool(charset(content_type) or mark or in_page)


def charset_after(body: bytes, before: str | None) -> str | None:
    """Give UTF-8 or the charset `before`, whichever first decodes the body, or None.

    Use it for a body that declares no charset. Detection can give two answers for two
    captures of one text. Text in another charset almost never decodes as UTF-8, so
    UTF-8 comes first.
    """
    if _is_utf_8(body):
        return "utf-8"
    if before is None or before.startswith(WIDE):
        return None
    text = _decodes(body, before)
    return None if text is None or C1_CONTROL.search(text) else before


def _decodes(body: bytes, name: str) -> str | None:
    try:
        return body.decode(name)
    except UnicodeDecodeError:
        return None


def with_no_cut_character(body: bytes) -> bytes:
    """Remove the first bytes of a UTF-8 character at the end of a truncated body."""
    decoder = codecs.getincrementaldecoder("utf-8")()
    try:
        decoder.decode(body)
    except UnicodeDecodeError:
        return body
    rest, _flag = decoder.getstate()
    return body.removesuffix(rest)


def charset_of(body: bytes, content_type: str) -> str | None:
    """Give the charset that decodes a text body, or else the declared one."""
    declared = charset(content_type)
    if is_text(content_type):
        return decode(body, declared)[1]
    return declared and declared.lower()


def plain_text(text: str) -> str:
    """Give each line that is not empty, with one space between two words."""
    return "\n".join(filter(None, map(html_page.one_line, text.splitlines())))


def page_of(
    body: bytes, content_type: str, declared: str | None, address: str = ""
) -> html_page.Page | None:
    """Give the text and the links of a page, or None for a binary body.

    The title is the first line of the text. With no `address` of the page, a relative
    link stays so.
    """
    if not is_text(content_type):
        return None
    text, _charset = decode(body, declared)
    if "html" not in mime_type(content_type):
        # An old server can give HTML as plain text, so its links also count.
        links = html_page.read(text, address).links
        return html_page.Page("", plain_text(text), links, [])
    page = html_page.read(text, address)
    return replace(page, text="\n".join(filter(None, (page.title, page.text))))


def text_beside(path: Path) -> Path:
    """Give the path of the text for a capture in a file that the user named."""
    return path.with_name(f"{path.name}.txt")


def write_text(
    command: str, subject: str, path: Path, content_type: str, *, out: Path | None
) -> Path | None:
    """Write the text of the capture in `path` to a file, and give its path.

    The text file goes next to a file that the user named, or else to the files
    of the investigation. A capture with no text gives a warning and no file.
    """
    page = page_of(path.read_bytes(), content_type, charset(content_type))
    if page is None:
        kind = mime_type(content_type) or "of no type"
        terminal.warn(f"the capture is {kind}, so it has no text to write.")
        return None
    text_path = (
        files.result_path(command, f"{subject} text", "txt")
        if out is None
        else text_beside(path)
    )
    text_path.write_bytes(file_text(f"{page.text}\n"))
    return text_path
