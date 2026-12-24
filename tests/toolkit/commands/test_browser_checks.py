"""The checks for a person that `lmt browser` finds on a page."""

from pathlib import Path

import pytest

from tests.toolkit.commands.browser_run import URL, envelope_of, with_chromium
from tests.toolkit.fake_browser import HTML, FakeBrowser

CHALLENGE = {**HTML, "cf-mitigated": "challenge"}


@pytest.fixture
def fake(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_network_variables: None
) -> FakeBrowser:
    """Give a Playwright with a Chromium on this computer."""
    del no_network_variables
    return with_chromium(monkeypatch, tmp_path)


@pytest.mark.parametrize(
    ("answers", "title", "text"),
    [
        ([(403, CHALLENGE)], "Un momento...", "Verifica"),
        ([(403, HTML)], "Just a moment...", "Performing a check"),
        ([(202, HTML)], "", "Let's confirm you are human"),
        ([(200, HTML)], "Reddit - Prove your humanity", "Prove your humanity"),
        (
            [(200, HTML)],
            "Client Challenge",
            "Enter the characters seen in the image below:",
        ),
        ([(200, HTML)], "Making sure you're not a bot!", "Calculating..."),
        ([(200, HTML)], "Verifying your browser", "Complete the check below"),
        ([(200, HTML)], "Verifying connection", "One moment while we verify"),
        ([(200, HTML)], "etreedb.org", "Please Verify to Continue"),
        (
            [(200, HTML)],
            "Verification",
            "Protect the collection from AUTOMATED TRAFFIC",
        ),
        ([(403, HTML)], "Öryggisathugun", "Security check"),
        ([(403, HTML)], "百度安全验证", "请完成下方验证后继续操作"),
        ([(200, HTML)], "", "Please enter the 4 digits displayed in the image."),
    ],
    ids=[
        "header",
        "Cloudflare",
        "Amazon",
        "Reddit",
        "Fastly",
        "Anubis",
        "MirrorWeb",
        "connection",
        "Turnstile",
        "capital letters",
        "Iceland",
        "Baidu",
        "digits",
    ],
)
def test_a_check_that_stays_is_a_refusal_with_its_files(
    fake: FakeBrowser, answers: list[tuple[int, dict[str, str]]], title: str, text: str
) -> None:
    """The command does nothing with the check, and the page goes to the user."""
    fake.answers = answers
    fake.shown |= {"title": title, "text": text}

    envelope = envelope_of(URL, "--screenshot")

    error, result = envelope["error"], envelope["result"]
    assert (error["code"], error["exit"]) == ("page_refused", 4)
    assert "the user" in error["next"]
    assert result["check_seen"] is True
    assert envelope["files"] == [result["path"], result["screenshot_path"]]
    assert text in Path(result["path"]).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "frame",
    [
        "https://geo.captcha-delivery.com/interstitial/?cid=1",
        "https://a.test/_Incapsula_Resource?SWUDNSAI=31",
    ],
    ids=["DataDome", "Imperva"],
)
def test_a_check_in_a_frame_is_a_refusal(fake: FakeBrowser, frame: str) -> None:
    """The text of a frame is not in the page, so the page has no words."""
    fake.shown |= {"title": "", "text": "", "links": [[frame, ""]]}

    envelope = envelope_of(URL)

    assert envelope["error"]["code"] == "page_refused"
    assert envelope["result"]["check_seen"] is True


def test_a_check_that_passes_with_no_action_gives_the_page(fake: FakeBrowser) -> None:
    """The status is the one of the first answer, so it is no proof."""
    fake.answers = [(403, CHALLENGE), (200, HTML)]

    result = envelope_of(URL)["result"]

    assert (result["status"], result["check_seen"]) == (403, False)


def test_a_long_page_about_a_check_is_no_check(fake: FakeBrowser) -> None:
    """An article can hold the words of a check."""
    fake.shown["text"] = "Just a moment... " + "word " * 300

    assert envelope_of(URL)["ok"]


@pytest.mark.parametrize(
    ("text", "link"),
    [
        ("Enter your e-mail address. Verify to continue.", "https://a.test/"),
        ("A list.", "https://geo.captcha-delivery.com/interstitial/"),
    ],
    ids=["sign-in", "link"],
)
def test_a_short_page_with_no_check_is_a_page(
    fake: FakeBrowser, text: str, link: str
) -> None:
    """A sign-in page has words like a check, and a page can link to a check."""
    fake.shown |= {"title": "Sign in", "text": text, "links": [[link, ""]]}

    assert envelope_of(URL)["ok"]


def test_a_check_with_no_title_is_named_by_its_address(fake: FakeBrowser) -> None:
    """The message tells which page it is."""
    fake.answers = [(202, CHALLENGE)]
    fake.shown |= {"title": "", "text": ""}

    assert "'https://example.org/shown'" in envelope_of(URL)["error"]["message"]
