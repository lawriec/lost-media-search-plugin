"""The redirects that the HTTP client follows, and the limit of a download."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.client import http
from lost_media_toolkit.client.policies import COMMUNITY_FORUM, DEFAULT_POLICY
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.services.model_service import TIME_LIMITS

from tests.toolkit.fake_web import FakeWeb

ASKED = "https://forums.lostmediawiki.com/thread/1"
OTHER = "http://127.0.0.1:631/admin"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web that sends the first request on to another address."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def sent_on(web: FakeWeb, target: str) -> None:
    """Let the address give a redirect to the target, which gives a page."""
    web.add(
        "forums.lostmediawiki.com/", httpx.Response(302, headers={"Location": target})
    )
    web.add("", httpx.Response(200, text="a page"))


def test_a_redirect_to_another_site_is_no_answer_of_a_community_site(
    web: FakeWeb,
) -> None:
    """The reader would take a page of the local network as a page of the thread."""
    sent_on(web, OTHER)

    with http.Client() as client, pytest.raises(ServiceFailedError) as caught:
        client.get(ASKED, policy=COMMUNITY_FORUM)

    assert caught.value.code == "bad_answer"
    assert "127.0.0.1" in caught.value.message
    assert len(web.requests) == 1


@pytest.mark.parametrize(
    ("target", "policy"),
    [(OTHER, DEFAULT_POLICY), ("https://www.lostmediawiki.com/a", COMMUNITY_FORUM)],
)
def test_a_redirect_that_the_rules_permit_gives_its_page(
    web: FakeWeb, target: str, policy: http.HostPolicy
) -> None:
    """Most commands read a page at its new address, and a site has more hosts."""
    sent_on(web, target)

    with http.Client() as client:
        assert client.get(ASKED, policy=policy).text == "a page"


def test_the_key_of_the_model_service_does_not_go_to_another_host(
    web: FakeWeb,
) -> None:
    """The client keeps a header such as this one after a redirect."""
    sent_on(web, "https://example.org/")

    with http.Client() as client:
        answer = client.post(
            ASKED, body={}, headers={"x-goog-api-key": "k"}, policy=TIME_LIMITS
        )

    assert answer.is_redirect
    assert len(web.requests) == 1


def test_a_download_stops_at_its_limit_and_keeps_no_file(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The data of an item can name no size, so only the bytes tell it."""
    web.add("example.org/", httpx.Response(200, content=b"x" * 11))
    folder = tmp_path / "files"

    with http.Client() as client, pytest.raises(ServiceFailedError) as caught:
        client.download("https://example.org/a.zip", folder / "a.zip", most=10)

    assert "more than 10 bytes" in caught.value.message
    assert caught.value.code == "bad_answer"
    assert list(folder.iterdir()) == []
