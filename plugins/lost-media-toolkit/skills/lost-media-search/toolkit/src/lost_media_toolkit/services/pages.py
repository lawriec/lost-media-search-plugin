"""The bytes of an archived page: the file extension, the charset and the text.

An old page can use a charset such as windows-1252. When no charset is known, a page
is UTF-8 only if each of its bytes agrees with it.
"""

import codecs
import mimetypes
import re
from email.message import Message
from pathlib import Path
from urllib.parse import urldefrag, urljoin

from bs4 import BeautifulSoup, UnicodeDammit
from bs4.dammit import EncodingDetector

from lost_media_toolkit.client import files, terminal

BINARY = "bin"
NOT_TEXT = ("script", "style", "noscript", "template")
LINKS = (
    ("a", "href"),
    ("area", "href"),
    ("frame", "src"),
    ("iframe", "src"),
    ("embed", "src"),
    ("object", "data"),
    ("audio", "src"),
    ("video", "src"),
    ("source", "src"),
)
SCRIPT = re.compile("javascript:", re.IGNORECASE)
# These charsets decode almost each body, and a page in one of them has a mark.
WIDE = ("utf-16", "utf-32")
# ISO-8859-1 decodes each body. Such a character shows that it is the wrong charset.
C1_CONTROL = re.compile("[\x80-\x9f]")
PLAYER_PARAMETERS = frozenset({"movie", "src", "filename", "url"})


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
    return guess.removeprefix(".") if guess else BINARY


def is_text(content_type: str) -> bool:
    """Tell if a MIME type holds text that a person can read."""
    kind = mime_type(content_type)
    return kind.startswith("text/") or kind in {
        "application/xhtml+xml",
        "application/xml",
        "application/json",
    }


def decode(body: bytes, declared: str | None) -> tuple[str, str]:
    """Give the text of a body and the charset that decoded it.

    The charset of the header comes first, then a meta element, then detection.
    """
    known = [declared] if declared else []
    dammit = UnicodeDammit(body, known_definite_encodings=known, is_html=True)
    text = dammit.unicode_markup or body.decode("utf-8", errors="replace")
    return text, dammit.original_encoding or "utf-8"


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
    if _decodes(body, "utf-8") is not None:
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
    return decode(body, declared)[1] if is_text(content_type) else declared


def page_text(body: bytes, content_type: str, declared: str | None) -> str | None:
    """Give the readable text of a page, one block on each line, or None for binary."""
    if not is_text(content_type):
        return None
    text, _charset = decode(body, declared)
    if "html" in mime_type(content_type):
        soup = BeautifulSoup(text, "html.parser")
        for element in soup.find_all(NOT_TEXT):
            element.decompose()
        text = soup.get_text("\n")
    lines = (" ".join(line.split()) for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def links(body: bytes, address: str, declared: str | None) -> set[str]:
    """Give the absolute address of each link of a page, with no fragment.

    A link is an `a` or `area` element, a frame, a player, an audio or a video. An
    image, a script or a style is no link.
    """
    soup = BeautifulSoup(decode(body, declared)[0], "html.parser")
    base = soup.find("base", href=True)
    start = address if base is None else _joined(address, str(base["href"])) or address
    found = {
        str(element[name])
        for tag, name in LINKS
        for element in soup.find_all(tag, attrs={name: True})
    } | {
        str(element["value"])
        for element in soup.find_all("param", attrs={"value": True})
        if str(element.get("name")).lower() in PLAYER_PARAMETERS
    }
    joined = (_joined(start, link) for link in found)
    return {link for link in joined if link and not SCRIPT.match(link)}


def _joined(start: str, link: str) -> str | None:
    try:
        return urldefrag(urljoin(start, link.strip()))[0]
    except ValueError:
        return None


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
    text = page_text(path.read_bytes(), content_type, charset(content_type))
    if text is None:
        kind = mime_type(content_type) or "of no type"
        terminal.warn(f"the capture is {kind}, so it has no text to write.")
        return None
    text_path = (
        files.result_path(command, f"{subject} text", "txt")
        if out is None
        else text_beside(path)
    )
    text_path.write_text(f"{text}\n", encoding="utf-8")
    return text_path
