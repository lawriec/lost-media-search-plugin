"""The checks of `lmt doctor` for the wikis."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.commands.doctor import run_check
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import wiki

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import answer

LOST = "lostmediawiki.com/w/api.php"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def add_wikis(web: FakeWeb) -> None:
    """Give each wiki of the doctor its answer."""
    for name, api in wiki.CHECKED.items():
        file = f"wiki/check-{name.lower().replace(' ', '-')}"
        web.add(api.removeprefix("https://"), answer(file))


def checks() -> dict[str, Check]:
    """Run each check, and give the results by their names."""
    found = [run_check(each) for each in wiki.doctor_checks()]
    return {check.name: check for [check] in found}


def test_each_wiki_that_gives_a_result_works(web: FakeWeb) -> None:
    """One request goes to each wiki."""
    add_wikis(web)

    results = checks()

    assert list(results) == ["Wikipedia", "Lost Media Wiki", "Lost Media Archive"]
    assert {check.state for check in results.values()} == {"ok"}
    assert len(web.requests) == len(results)


def test_a_challenge_is_a_refusal_and_gets_no_second_request(web: FakeWeb) -> None:
    """The remedy is an archived copy, the browser or the user.

    The test makes the answer by hand, with the header that Cloudflare gives.
    """
    add_wikis(web)
    web.routes[LOST] = [httpx.Response(403, headers={"cf-mitigated": "challenge"})]

    check = checks()["Lost Media Wiki"]

    assert check.state == "refused"
    assert "403 Forbidden, with a challenge" in check.detail
    assert "lmt archive get" in check.remedy
    assert len(web.to(LOST)) == 1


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
    add_wikis(web)
    web.routes[LOST] = [bad]

    check = checks()["Lost Media Wiki"]

    assert check.state == "down"
    assert "lostmediawiki.com" in check.detail


def test_a_wiki_that_the_network_closes_names_its_host(web: FakeWeb) -> None:
    """In a closed sandbox, the remedy names the host to allow."""
    add_wikis(web)
    web.routes[LOST] = [httpx.ConnectError("refused")]

    check = checks()["Lost Media Wiki"]

    assert check.state == "down"
    assert "allow access to lostmediawiki.com" in check.remedy
