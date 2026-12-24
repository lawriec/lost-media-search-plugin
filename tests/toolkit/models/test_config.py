"""The configuration: the environment variables, the keys, the model and the secrets."""

import time

import pytest
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import SetupMissingError

SHORT_TIME = 2.0


@pytest.fixture(autouse=True)
def clean(monkeypatch: pytest.MonkeyPatch) -> None:
    """Start each test with no variable of the toolkit."""
    for name in (*config.KEY_VARIABLES, "LMT_GEMINI_MODEL", *config.PROXY_VARIABLES):
        monkeypatch.delenv(name, raising=False)


def test_the_key_comes_from_gemini_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """GEMINI_API_KEY is the key of the model service."""
    monkeypatch.setenv("GEMINI_API_KEY", " k-123 ")

    assert config.gemini_key() == "k-123"
    assert config.require_gemini_key() == "k-123"


@pytest.mark.parametrize("value", [None, "", "   "])
def test_with_no_key_the_command_stops_with_the_remedy(
    monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    """A missing or empty key gives exit code 3 and tells how to get a key."""
    if value is not None:
        monkeypatch.setenv("GEMINI_API_KEY", value)

    with pytest.raises(SetupMissingError) as caught:
        config.require_gemini_key()

    assert caught.value.code == "no_key"
    assert "https://aistudio.google.com/apikey" in caught.value.next_step
    assert "Do not give the key in the conversation" in caught.value.next_step
    assert "`GEMINI_API_KEY=<key>` to the file " in caught.value.next_step


def test_the_kagi_key_comes_from_its_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    """With no key, the error names the search of the harness, and not the key."""
    with pytest.raises(SetupMissingError) as caught:
        config.require_kagi_key()
    monkeypatch.setenv("KAGI_API_KEY", " s-1 ")

    assert config.require_kagi_key() == "s-1"
    assert caught.value.code == "no_key"
    assert "web search of the harness" in caught.value.next_step


def test_google_api_key_is_only_seen(monkeypatch: pytest.MonkeyPatch) -> None:
    """The toolkit does not read GOOGLE_API_KEY as its key."""
    monkeypatch.setenv("GOOGLE_API_KEY", "g-1")

    assert config.google_key_is_set()
    assert config.gemini_key() is None


def test_the_model_is_the_default_or_lmt_gemini_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """LMT_GEMINI_MODEL selects another model."""
    assert config.model() == config.DEFAULT_MODEL
    monkeypatch.setenv("LMT_GEMINI_MODEL", "gemini-other")

    assert config.model() == "gemini-other"


@pytest.mark.parametrize(
    ("url", "masked"),
    [
        ("socks5h://user:pass@host:1080", "socks5h://user:***@host:1080"),
        ("http://user:p%40ss@host", "http://user:***@host"),
        ("http://host:3128", "http://host:3128"),
        ("http://user@host:3128", "http://user@host:3128"),
        ("socks5h://user:12#pass@host:1080", "socks5h://user:***@host:1080"),
        ("socks5h://user:pa@ss@[::1:1080", "socks5h://user:***@[::1:1080"),
    ],
)
def test_mask_hides_the_password_of_a_proxy(url: str, masked: str) -> None:
    """An error message shows the password as ***."""
    assert config.mask(url) == masked


def test_redact_hides_each_key_and_proxy_password(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The text shows none of these values, also not in its decoded form."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-123")
    monkeypatch.setenv("GOOGLE_API_KEY", "g-456")
    monkeypatch.setenv("KAGI_API_KEY", "s-000")
    monkeypatch.setenv("ALL_PROXY", "http://user:p%40ss@host:1080")
    monkeypatch.setenv("HTTP_PROXY", "http://host:3128")
    monkeypatch.setenv("https_proxy", "user:p-789@host:3128")

    text = config.redact("k-123 g-456 s-000 p%40ss p@ss p-789 user host")

    assert text == "*** *** *** *** *** *** user host"


def test_redact_hides_the_longest_value_first(monkeypatch: pytest.MonkeyPatch) -> None:
    """A value inside another one would leave the rest of the longer value."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-123")
    monkeypatch.setenv("GOOGLE_API_KEY", "k-123-456")

    assert config.redact("k-123-456 k-123") == "*** ***"


def test_redact_hides_a_value_whose_line_break_shows_as_two_characters(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The message of a library can hold the value in this form."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-1\nk-2")

    assert config.redact(f"wrong value {'k-1\nk-2'!r}") == ("wrong value '***'")


@pytest.mark.parametrize(
    "url", ["socks5://user:12#pass@host:1080", "socks5://user:12#pass@[::1:1080"]
)
def test_redact_hides_the_password_of_a_damaged_address(
    monkeypatch: pytest.MonkeyPatch, url: str
) -> None:
    """A password can have a character that ends the host in a URL."""
    monkeypatch.setenv("ALL_PROXY", url)

    assert config.redact(f"{url} user") == f"{url.replace('12#pass', '***')} user"


@pytest.mark.parametrize(
    ("text", "cleaned"),
    [
        ("https://ann:pass@a.org/b", "https://a.org/b"),
        ("https://ann@a.org", "https://a.org"),
        ("https://ann:pa@ss@a.org/b", "https://a.org/b"),
        ("https://ann:pa#s/s@a.org/b", "https://a.org/b"),
        ("ann:pass@a.org/b", "a.org/b"),
        (
            "web.archive.org/web/2005/http://ann:pass@a.org/",
            "web.archive.org/web/2005/http://a.org/",
        ),
        (
            "https://a.org/x?API_KEY=1;b=2&password=3",
            "https://a.org/x?API_KEY=***;b=2&password=***",
        ),
        ("ann:pass@a.org text", "a.org text"),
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
    ],
)
def test_a_cleaned_text_has_no_sign_in(text: str, cleaned: str) -> None:
    """A file that goes to another person can hold the text."""
    assert config.clean(text) == cleaned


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
        "the music is in key=C",
        "https://a.org/watch?v=abc#t=1",
        "magnet:?xt=urn:btih:abc&dn=Show@Home",
        "write to ann@a.org",
        '"exact words" site:a.org',
    ],
)
def test_a_cleaned_text_keeps_each_other_word(text: str) -> None:
    """The log must have the exact input."""
    assert config.clean(text) == text


def test_a_cleaned_text_has_no_key_in_percent_encoding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An address inside another address has this form."""
    monkeypatch.setenv("GEMINI_API_KEY", "ab+cd/ef")

    assert config.clean("https://a.org/ab%2Bcd%2Fef/b") == "https://a.org/***/b"


@pytest.mark.parametrize("part", ["://a:x", "a:x", "%3A%2F%2Fa%3Ax", "?key=", "/a1"])
def test_a_long_text_is_cleaned_in_a_short_time(part: str) -> None:
    """Each command cleans its input."""
    text = part * (100_000 // len(part))
    start = time.process_time()

    config.clean(text)

    assert time.process_time() - start < SHORT_TIME
