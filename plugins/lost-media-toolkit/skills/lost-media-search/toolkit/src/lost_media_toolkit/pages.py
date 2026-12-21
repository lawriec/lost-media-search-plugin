"""The bytes of an archived page: the file extension, the charset and the text.

An old page can use a charset such as windows-1252, so the module decodes no
body as UTF-8 before it knows the charset.
"""

import mimetypes
from email.message import Message
from pathlib import Path

from bs4 import BeautifulSoup, UnicodeDammit

from lost_media_toolkit import output

BINARY = "bin"
NOT_TEXT = ("script", "style", "noscript", "template")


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
        output.warn(f"the capture is {kind}, so it has no text to write.")
        return None
    text_path = (
        output.result_path(command, f"{subject} text", "txt")
        if out is None
        else path.with_name(f"{path.name}.txt")
    )
    text_path.write_text(f"{text}\n", encoding="utf-8")
    return text_path


def saved(path: Path, text_path: Path | None) -> tuple[list[str], list[Path]]:
    """Give the plain-text lines and the files of a capture and its text."""
    if text_path is None:
        return [str(path)], [path]
    return [str(path), "Its text is in:", str(text_path)], [path, text_path]
