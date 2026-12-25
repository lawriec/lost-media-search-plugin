"""The bytes of a page: the file extension, the charset and the text."""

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
    assert charset == "cp932"


def test_a_charset_that_python_does_not_know_falls_back_to_detection() -> None:
    """A wrong name in the header does not stop the command."""
    text, _charset = pages.decode(b"plain text", "x-no-such-charset")

    assert text == "plain text"


@pytest.mark.parametrize(
    ("name", "larger", "text"),
    [
        ("iso-8859-1", "windows-1252", "The show\u2019s \u201clost\u201d tape"),
        ("shift_jis", "cp932", "第①話"),
        ("x-sjis", "cp932", "第①話 アニメ"),
        ("euc-jp", "euc_jis_2004", "第①話のエピソード"),
        ("x-euc-jp", "euc_jis_2004", "㈱東映アニメ"),
        ("euc-kr", "cp949", "똠방각하"),
        ("gb2312", "gb18030", "朱镕基"),
    ],
)
def test_a_page_can_use_more_characters_than_the_charset_that_it_names(
    name: str, larger: str, text: str
) -> None:
    """A browser reads such a page in the larger charset."""
    body = f'<meta charset="{name}"><p>{text}</p>'.encode(larger)

    found, charset = pages.decode(body, None)

    assert text in found
    assert charset == larger


def test_a_page_that_names_the_wrong_charset_gets_the_right_one() -> None:
    """UTF-8 decodes almost no byte of this page."""
    body = '<meta charset="utf-8"><p>Утраченные серии мультфильмов</p>'
    text, charset = pages.decode(body.encode("windows-1251"), None)

    assert "Утраченные серии" in text
    assert charset == "windows-1251"


def test_one_damaged_character_does_not_change_the_charset() -> None:
    """A server can cut a character of a long page."""
    page = '<meta charset="utf-8"><p>Försvunna avsnitt från åttiotalet, på svenska. ö'
    text, charset = pages.decode(page.encode()[:-1], None)

    assert "Försvunna avsnitt från åttiotalet" in text
    assert charset == "utf-8"


def test_a_page_that_is_readable_as_ascii_is_not_in_utf_16() -> None:
    """A page can keep a wrong meta element after a change of its charset."""
    text, charset = pages.decode(b'<meta charset="utf-16"><p>tape</p>', None)

    assert text.endswith("<p>tape</p>")
    assert charset == "ascii"


@pytest.mark.parametrize(
    ("charset", "text"),
    [
        ("windows-1252", "Försvunna avsnitt av barnprogram från åttiotalet"),
        ("windows-1250", "Zaginione odcinki: książki, taśmy i wspomnienia widzów"),
        ("windows-1251", "Утраченные серии советских мультфильмов"),
        ("iso-8859-2", "Lista zaginionych filmów, o których mówią widzowie z książki"),
        ("iso-8859-5", "Утраченные серии советских мультфильмов"),
        ("koi8-r", "Утраченные серии советских мультфильмов"),
        ("cp932", "失われたアニメのエピソードを探しています"),
        ("iso-2022-jp", "失われたアニメのエピソードを探しています"),
        ("cp949", "잃어버린 한국 만화 영화를 찾습니다"),
        ("utf-16-le", "Lost episodes, Pokémon"),
    ],
)
def test_the_detection_reads_a_page_that_names_no_charset(
    charset: str, text: str
) -> None:
    """Many pages of the 1990s name no charset."""
    found, _charset = pages.decode(f"<p>{text}</p>".encode(charset), None)

    assert found == f"<p>{text}</p>"


@pytest.mark.parametrize("name", ["iso-8859-1", "windows-1252"])
@pytest.mark.parametrize("word", ["Télé", "Télé \u201dperdue\u201d"])
def test_a_page_in_utf_8_stays_so_when_the_server_names_another_charset(
    name: str, word: str
) -> None:
    """Some servers name one charset for each page, and it decodes each page."""
    assert pages.decode(f"<p>{word}</p>".encode(), name) == (f"<p>{word}</p>", "utf-8")


def test_a_byte_order_mark_wins_over_the_charset_of_the_server() -> None:
    """A browser reads the mark first."""
    text, charset = pages.decode("<p>Télé</p>".encode("utf-16"), "iso-8859-1")

    assert (text, charset) == ("<p>Télé</p>", "utf-16le")


def test_a_nul_character_is_no_part_of_the_text() -> None:
    """A few of them are damage, and do not make the page UTF-16."""
    text, _charset = pages.decode("<p>Les \0émissions perdues</p>".encode(), None)

    assert text == "<p>Les émissions perdues</p>"


@pytest.mark.parametrize("name", ["x-no-such-charset", "hex", "a\0b"])
def test_a_name_that_decodes_no_text_is_no_charset(name: str) -> None:
    """Python has codecs that are for other data."""
    assert not pages.is_charset(name)
    assert pages.is_charset("Shift_JIS")
    assert pages.is_charset("windows-874")


def test_the_text_of_an_html_page_has_no_script_and_no_markup() -> None:
    """The text keeps the words of the page, one block on each line."""
    body = (
        b"<html><head><title>Show</title><style>p{}</style>"
        b"<script>var a = 1;</script></head>"
        b"<body><h1>Episode 1</h1>\n\n<p>Aired   in 1987.</p><noscript>Click here"
        b"</noscript></body></html>"
    )

    page = pages.page_of(body, "text/html", None)

    assert page is not None
    assert page.text == "Show\nEpisode 1\nAired in 1987.\nClick here"


def test_the_text_of_a_plain_text_page_is_the_decoded_body() -> None:
    """A text type that is not HTML keeps its lines."""
    page = pages.page_of(b"line 1\nline 2\n", "text/plain", "utf-8")

    assert page is not None
    assert page.text == "line 1\nline 2"


def test_a_binary_body_has_no_text() -> None:
    """An image or a video gives no text."""
    assert pages.page_of(b"\xff\xd8\xff", "image/jpeg", None) is None


def test_the_mime_type_of_a_content_type_has_no_parameters() -> None:
    """The type is lower case, with no charset."""
    assert pages.mime_type("Text/HTML; charset=UTF-8") == "text/html"
    assert pages.charset('Text/HTML; charset="UTF-8"') == "UTF-8"
    assert pages.charset("text/html") is None


@pytest.mark.parametrize(
    ("name", "larger", "text"),
    [
        ("shift_jis", "cp932", "1995\uff5e1996 失われた"),
        ("gb2312", "gb18030", "丢失的节目\u2014动画片·历史"),
        ("big5", "cp950", "\u2027 遺失的節目"),
    ],
)
def test_a_text_is_the_same_with_and_with_no_character_of_the_larger_charset(
    name: str, larger: str, text: str
) -> None:
    """Python reads some usual characters differently in the smaller charset."""
    assert pages.decode(text.encode(larger), name) == (text, larger)


@pytest.mark.parametrize("bad", [b"\xa9", b"\xff"])
def test_one_damaged_byte_does_not_change_a_page_in_utf_8(bad: bytes) -> None:
    """A page can have a part of another source in another charset."""
    body = "<p>Émission perdue très rare</p>".encode() * 20 + bad

    text, charset = pages.decode(body, None)

    assert charset == "utf-8"
    assert text.startswith("<p>Émission perdue")
    assert pages.charset_after(body, "windows-1252") == "utf-8"


def test_one_damaged_byte_does_not_change_a_short_page() -> None:
    """Most of its characters outside ASCII are correct in UTF-8."""
    body = "<p>Une émission très rare, à voir</p>".encode() + b"\xa9"

    assert pages.decode(body, None)[1] == "utf-8"


def test_a_wrong_meta_charset_does_not_win_over_utf_8_with_damage() -> None:
    """The charset of the meta element decodes each body with no damage."""
    body = "<meta charset=iso-8859-1><p>Émission très rare, à voir".encode() + b"\xa9"

    text, charset = pages.decode(body, "UTF-8")

    assert charset == "utf-8"
    assert "Émission très rare" in text


@pytest.mark.parametrize("name", ["utf-16-le", "utf-16-be"])
@pytest.mark.parametrize(
    "sentence", ["失われたテレビ番組を探す。", "这个节目已经丢失了。"]
)
def test_a_long_text_in_utf_16_has_few_nul_characters(name: str, sentence: str) -> None:
    """Only its markup has them, and they are no damage."""
    text = f"<html><title>1995</title><p>{sentence * 40}</p></html>"

    assert pages.decode(text.encode(name), None) == (text, name)


@pytest.mark.parametrize("name", ["utf-16-le", "utf-16-be"])
@pytest.mark.parametrize("markup", ["", "<html><title></title><p>"])
def test_a_russian_text_in_utf_16_is_not_ascii(name: str, markup: str) -> None:
    """Each byte of such a text is below 128, also with no byte order mark."""
    text = markup + "Очень редкая передача 1995 года"

    assert pages.decode(text.encode(name), None) == (text, name)


def test_the_charset_of_a_binary_body_is_in_small_letters() -> None:
    """The header gives it, and nothing decodes the body."""
    assert pages.charset_of(b"%PDF", "application/pdf; charset=UTF-8") == "utf-8"
    assert pages.charset_of(b"%PDF", "application/pdf") is None


def test_a_binary_body_has_no_charset() -> None:
    """Its many NUL characters are no damage of a text."""
    assert pages.detect(bytes(range(256)) + b"\0" * 100) is None


@pytest.mark.parametrize(
    "text",
    ["© 1997", "La città perduta", "niños", "¡Mucha Lucha!", "1990\N{EN DASH}1995"],
)
def test_a_short_western_text_is_in_the_charset_of_windows(text: str) -> None:
    """The small charsets of ISO also decode it, with other letters."""
    assert pages.decode(text.encode("windows-1252"), None)[0] == text


def test_a_cut_page_in_utf_8_has_the_charset_of_the_full_page() -> None:
    """A page can name windows-1252 and be UTF-8, and an archive can cut a page."""
    body = '<meta charset="windows-1252"><p>Été à la mer</p><p>Télé'.encode()

    assert pages.decode(body, None)[1] == "utf-8"
    assert pages.decode(body[:-1], None)[1] == "utf-8"


def test_a_plain_text_page_gives_its_links() -> None:
    """An old server can give HTML as plain text."""
    body = b"<a href='/tape.rm'>tape</a>"

    page = pages.page_of(body, "text/plain", None, "http://example.org/")

    assert page is not None
    assert set(page.links) == {"http://example.org/tape.rm"}
