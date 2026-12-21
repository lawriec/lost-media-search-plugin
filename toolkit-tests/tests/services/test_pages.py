"""The bytes of an archived page: the file extension, the charset and the text."""

import pytest
from lost_media_toolkit.services import pages


@pytest.mark.parametrize(
    ("mime", "extension"),
    [
        ("text/html", "html"),
        ("text/html; charset=utf-8", "html"),
        ("TEXT/HTML", "html"),
        ("text/plain", "txt"),
        ("image/jpeg", "jpg"),
        ("application/x-shockwave-flash", "swf"),
        ("warc/revisit", "bin"),
        ("", "bin"),
        ("-", "bin"),
    ],
)
def test_the_extension_comes_from_the_mime_type(mime: str, extension: str) -> None:
    """A type with no known extension gives a binary file."""
    assert pages.extension(mime) == extension


def test_the_charset_of_the_header_decodes_the_body() -> None:
    """An old page in windows-1252 is not decoded as UTF-8."""
    text, charset = pages.decode(b"r\xe9sum\xe9 \x93quoted\x94", "windows-1252")

    assert text == "résumé “quoted”"
    assert charset == "windows-1252"


def test_with_no_charset_a_body_that_is_not_utf8_still_decodes() -> None:
    """A page with no charset and bytes that are not UTF-8 does not stop the command."""
    text, charset = pages.decode(b"<p>r\xe9sum\xe9</p>", None)

    assert text.startswith("<p>r")
    assert charset is not None
    assert charset.lower() != "utf-8"


def test_a_utf8_body_with_no_charset_decodes_as_utf8() -> None:
    """The detection finds UTF-8 when the bytes are UTF-8."""
    text, charset = pages.decode("<p>日本語</p>".encode(), None)

    assert text == "<p>日本語</p>"
    assert charset == "utf-8"


def test_a_meta_charset_in_the_page_decodes_the_body() -> None:
    """With no charset in the header, the charset of a meta element applies."""
    body = b'<meta charset="shift_jis"><p>\x93\xfa\x96\x7b</p>'

    text, charset = pages.decode(body, None)

    assert "日本" in text
    assert charset == "shift_jis"


def test_a_charset_that_python_does_not_know_falls_back_to_detection() -> None:
    """A wrong name in the header does not stop the command."""
    text, _charset = pages.decode(b"plain text", "x-no-such-charset")

    assert text == "plain text"


def test_the_text_of_an_html_page_has_no_script_and_no_markup() -> None:
    """The text keeps the words of the page, one block on each line."""
    body = (
        b"<html><head><title>Show</title><style>p{}</style>"
        b"<script>var a = 1;</script></head>"
        b"<body><h1>Episode 1</h1>\n\n<p>Aired   in 1987.</p><noscript>x</noscript>"
        b"</body></html>"
    )

    text = pages.page_text(body, "text/html", None)

    assert text == "Show\nEpisode 1\nAired in 1987."


def test_the_text_of_a_plain_text_page_is_the_decoded_body() -> None:
    """A text type that is not HTML keeps its lines."""
    assert pages.page_text(b"line 1\nline 2\n", "text/plain", "utf-8") == (
        "line 1\nline 2"
    )


def test_a_binary_body_has_no_text() -> None:
    """An image or a video gives no text."""
    assert pages.page_text(b"\xff\xd8\xff", "image/jpeg", None) is None


def test_the_mime_type_of_a_content_type_has_no_parameters() -> None:
    """The type is lower case, with no charset."""
    assert pages.mime_type("Text/HTML; charset=UTF-8") == "text/html"
    assert pages.charset('Text/HTML; charset="UTF-8"') == "UTF-8"
    assert pages.charset("text/html") is None
