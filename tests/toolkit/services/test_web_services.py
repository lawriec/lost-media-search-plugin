"""The checks of the services that the skill reads with one request."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.commands.doctor import run_check
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import web_services

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import answer

WIKI = "lostmediawiki.com/w/api.php"
NAMES = [
    "Internet Archive search",
    "Wikipedia",
    "Lost Media Wiki",
    "Lost Media Archive",
    "Reddit archive",
]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def route(service: web_services.Service) -> str:
    """Give the host and the path of the service."""
    return service.url.removeprefix("https://")


def add_answers(web: FakeWeb) -> None:
    """Give each service its answer.

    The answer of the Reddit archive is made by hand, in the form of its API
    document, because the service is often down.
    """
    for service in web_services.SERVICES:
        name = service.name.lower().replace(" ", "-")
        web.add(
            route(service),
            json_answer({"data": [{"id": "1abcde", "created_utc": 1797900000}]})
            if service.name == "Reddit archive"
            else answer(f"web-services/{name}"),
        )


def checks() -> dict[str, Check]:
    """Run each check, and give the results by their names."""
    found = [run_check(each) for each in web_services.doctor_checks()]
    return {check.name: check for [check] in found}


def test_each_service_that_gives_a_result_works(web: FakeWeb) -> None:
    """One request goes to each service."""
    add_answers(web)

    results = checks()

    assert list(results) == NAMES
    assert {check.state for check in results.values()} == {"ok"}
    assert len(web.requests) == len(NAMES)


def test_a_challenge_is_a_refusal_and_gets_no_second_request(web: FakeWeb) -> None:
    """The remedy is an archived copy, the browser or the user.

    The test makes the answer by hand, with the header that Cloudflare gives.
    """
    add_answers(web)
    refusal = httpx.Response(403, headers={"cf-mitigated": "challenge"})
    web.routes[WIKI] = [refusal]

    check = checks()["Lost Media Wiki"]

    assert check.state == "refused"
    assert "403 Forbidden, with a challenge" in check.detail
    assert "lmt archive get" in check.remedy
    assert len(web.to(WIKI)) == 1


def test_a_reddit_archive_with_no_interface_is_down(web: FakeWeb) -> None:
    """The test makes the answer by hand, as the service gives it on a bad day."""
    add_answers(web)
    web.routes["arctic-shift.photon-reddit.com/api/posts/search"] = [
        httpx.Response(404, text="404 Not Found")
    ]

    check = checks()["Reddit archive"]

    assert check.state == "down"
    assert "404" in check.detail
    assert "link" in check.remedy
    assert "https://status.arctic-shift.photon-reddit.com" in check.remedy


@pytest.mark.parametrize(
    "bad",
    [
        json_answer({"error": {"code": "internal_api_error_DBQueryError"}}),
        json_answer({"query": None}),
        json_answer([]),
        html_answer(200, "<html>Technical difficulties</html>"),
    ],
)
def test_an_answer_with_no_result_is_not_an_answer(
    web: FakeWeb, bad: httpx.Response
) -> None:
    """MediaWiki gives an error with the status 200.

    The test makes the answers by hand, because the services give them rarely.
    """
    add_answers(web)
    web.routes[WIKI] = [bad]

    check = checks()["Lost Media Wiki"]

    assert check.state == "down"
    assert "lostmediawiki.com" in check.detail


def test_a_service_that_the_network_closes_names_its_host(web: FakeWeb) -> None:
    """In a closed sandbox, the remedy names the host to allow."""
    add_answers(web)
    web.routes[WIKI] = [httpx.ConnectError("refused")]

    check = checks()["Lost Media Wiki"]

    assert check.state == "down"
    assert "allow access to lostmediawiki.com" in check.remedy
