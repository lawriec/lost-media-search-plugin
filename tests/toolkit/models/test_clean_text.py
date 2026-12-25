"""The text of a command line with no key, no password and no sign-in."""

import time

import pytest
from lost_media_toolkit.models.clean_text import clean, file_text

SHORT_TIME = 2.0


@pytest.mark.parametrize(
    ("text", "cleaned"),
    [
        ("https://ann:pass@a.org/b", "https://a.org/b"),
        ("https://ann@a.org", "https://a.org"),
        ("https://ann:pa@ss@a.org/b", "https://a.org/b"),
        ("https://ann:pa#s/s@a.org/b", "https://a.org/b"),
        ("ann:pass@a.org/b", "a.org/b"),
        ("ann@24-7.com:pass@a.org", "a.org"),
        ("ann@1-2-3.tv:pass@a.org:8080", "a.org:8080"),
        ("ann@10-20:pass@a.org", "a.org"),
        (
            "web.archive.org/web/2005/http://ann:pass@a.org/",
            "web.archive.org/web/2005/http://a.org/",
        ),
        (
            "https://a.org/x?API_KEY=1;b=2&password=3",
            "https://a.org/x?API_KEY=***;b=2&password=***",
        ),
        ("ann:pass@a.org text", "a.org text"),
        ("https://a.org/?password=ab%26cd?e'f&g=1", "https://a.org/?password=***&g=1"),
        ("https://DOM%2Fann:pass@a.org/b", "https://a.org/b"),
        ("https://ann:123%2Fabc@a.org/b", "https://a.org/b"),
        (f"https://{'t' * 400}@a.org/b", "https://a.org/b"),
        ("https://a.org/?X-Amz-Signature=1", "https://a.org/?X-Amz-Signature=***"),
        ("https://a.org/?access_key=1", "https://a.org/?access_key=***"),
        ("ann%40x.org:pw@a.org/b", "a.org/b"),
        ("ann@x.org:pw@a.org/b", "a.org/b"),
        ("https://a.org/?u=ann:pw@b.org", "https://a.org/?u=b.org"),
        ("//ann:pass@a.org/b", "//a.org/b"),
        ("http:/ann:pass@a.org/b", "http:/a.org/b"),
        ("https://ann:p/a@ss@a.org/b", "https://a.org/b"),
        ("web.archive.org/web/2005/ann:pass@a.org", "web.archive.org/web/2005/a.org"),
        ("https%3A%2F%2Fann%3Apass%40a.org%2Fb", "https%3A%2F%2Fa.org%2Fb"),
        (
            "magnet:?dn=a&tr=http%3a%2f%2fann%3apw%40a.org%2f%3fpasskey%3d5%26b%3d2",
            "magnet:?dn=a&tr=http%3a%2f%2fa.org%2f%3fpasskey%3d***%26b%3d2",
        ),
        ("https://a.org/#access_token=1&b=2", "https://a.org/#access_token=***&b=2"),
        (
            "https://a.org/watch?key=abc&token=1",
            "https://a.org/watch?key=***&token=***",
        ),
        ('found "api_key=abc" there', 'found "api_key=***" there'),
        (
            "http://a.org/0123456789abcdef0123/announce",
            "http://a.org/***/announce",
        ),
        ("https://a.org/0123456789abcdef0123/scrape", "https://a.org/***/scrape"),
        (
            "https://a.org/announce/0123456789abcdef0123",
            "https://a.org/announce/***",
        ),
        (
            "magnet:?tr=https%3A%2F%2Fa.org%2Fannounce%2F0123456789abcdef0123&dn=b",
            "magnet:?tr=https%3A%2F%2Fa.org%2Fannounce%2F***&dn=b",
        ),
        (
            "https://a.org/oembed?url=https%3A%2F%2Fann%3Apw%40b.org%2F%40one.two",
            "https://a.org/oembed?url=https%3A%2F%2Fb.org%2F%40one.two",
        ),
    ],
)
def test_a_cleaned_text_has_no_sign_in(text: str, cleaned: str) -> None:
    """A file that goes to another person can hold the text."""
    assert clean(text) == cleaned


@pytest.mark.parametrize(
    "text",
    [
        "https://medium.com/@user/a",
        "https://a.org:8080/@user",
        "https://a.org:8080?u=@user",
        "a.org:8080/@user",
        "www.flickr.com:80/photos/49503@N02/",
        "site:youtube.com/@user",
        '"clock man" (author:joe@a.org OR -from:joe@a.org)',
        "mailto:joe@a.org",
        "File:Show@Home.jpg",
        "found on Twitter:@user, aired 8:30@CBS",
        "page User:Joe@Home",
        "allintext:joe@a.org uploader:joe@a.org",
        "udp://opentorrenttracker/announce",
        r"see C:\Users\me@home.org\x.mp4",
        "https://a.org,https://www.youtube.com/@user",
        '{"a":"https://a.org","b":"https://b.org/@user"}',
        "https://[::1]:80/@user",
        "https://a.org/cartoonnetworkpress/announcements/2003",
        "the music is in key=C",
        "https://a.org/watch?v=abc#t=1",
        "magnet:?xt=urn:btih:abc&dn=Show@Home",
        "write to ann@a.org",
        "one.wav@0:00.2-0:00.9,two.wav@1.5-2.5",
        "a.mp4@0:10-1:05,b.mp4@0.5-10",
        "a.mp4@1:00:10-1:01:05,me@home.mp4@0:05-0:10",
        "a.mp4@10-1:05,me@home.mp4@0:05-0:10",
        "Batman:Year.mp4@10.5-20.5",
        "a.mp4@0:5-0:9,me@home.mp4@0:1-0:2",
        '"exact words" site:a.org',
        "https://a.org/oembed?url=https%3A%2F%2Fb.org%2F%40scout.2015%2Fvideo%2F67",
        "https://a.org/find?q=uploader%3Ajoe%40mail.com&fl=identifier",
        "https://a.org/announce/newsletter2024",
    ],
)
def test_a_cleaned_text_keeps_each_other_word(text: str) -> None:
    """The log must have the exact input."""
    assert clean(text) == text


def test_a_cleaned_text_has_no_key_in_percent_encoding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An address inside another address has this form."""
    monkeypatch.setenv("GEMINI_API_KEY", "ab+cd/ef")

    for encoded in ("ab%2Bcd%2Fef", "ab%2bcd%2fef"):
        assert clean(f"https://a.org/{encoded}/b") == "https://a.org/***/b"


@pytest.mark.parametrize("part", ["://a:x", "a:x", "%3A%2F%2Fa%3Ax", "?key=", "/a1"])
def test_a_long_text_is_cleaned_in_a_short_time(part: str) -> None:
    """Each command cleans its input."""
    text = part * (100_000 // len(part))
    start = time.process_time()

    clean(text)

    assert time.process_time() - start < SHORT_TIME


def test_the_text_of_a_file_has_its_lines_and_no_control_character() -> None:
    """UTF-8 cannot write half of a character, so the file has its code."""
    assert file_text("one\n\ttwo\x1b[1m \x9b \ud83d") == b"one\n\ttwo[1m  \\ud83d"
