"""The three checks of the community sites in `lmt doctor`."""

import json
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.commands.forum_run import (
    ARCHIVE_WIKI,
    FORUM,
    OLD,
    PLAYBACK,
    SCRIPT,
    Data,
    changed_page,
    page,
    talk,
)
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorded import answer

NAMES = "LMW forum,Fandom Discussions,Reddit captures"
ROUTES = {
    "LMW forum": f"{FORUM}{OLD}",
    "Fandom Discussions": f"{ARCHIVE_WIKI}{SCRIPT}",
    "Reddit captures": PLAYBACK,
}


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def add_answers(web: FakeWeb) -> None:
    """Let each site answer the request of its check."""
    web.add(ROUTES["LMW forum"], page("thread-first"))
    web.add(ROUTES["Fandom Discussions"], talk("threads"))
    web.add(ROUTES["Reddit captures"], answer("reddit/old"))


def states(names: str = NAMES) -> dict[str, Data]:
    """Give the result of each check by its name."""
    result = CliRunner().invoke(main, ["doctor", "--only", names, "--json"])
    checks = json.loads(result.stdout)["result"]["checks"]
    return {check["name"]: check for check in checks}


def test_each_route_gets_one_request(web: FakeWeb) -> None:
    """The check reads the answer, and Reddit itself gets no request."""
    add_answers(web)

    found = states()

    assert {name: check["state"] for name, check in found.items()} == dict.fromkeys(
        ROUTES, "ok"
    )
    assert len(web.requests) == len(ROUTES)
    assert not web.to("www.reddit.com")
    [asked] = web.to(ROUTES["Fandom Discussions"])
    assert asked.url.params["limit"] == "2"


@pytest.mark.parametrize("name", ROUTES)
def test_a_site_that_refuses_has_another_way(web: FakeWeb, name: str) -> None:
    """The remedy names the paid search, and the site gets no other request."""
    web.add(ROUTES[name], httpx.Response(403, text="no"))

    check = states(name)[name]

    assert check["state"] == "refused"
    assert "lmt forum search <words>" in check["remedy"]
    assert len(web.requests) == 1


@pytest.mark.parametrize(
    ("name", "given"),
    [
        ("LMW forum", changed_page("thread-first", ("mini-profile", "profile"))),
        ("Reddit captures", html_answer(200, "<html>Log in</html>")),
    ],
)
def test_a_page_with_a_new_form_is_no_good_state(
    web: FakeWeb, name: str, given: httpx.Response
) -> None:
    """The site answers, and the reader cannot use the answer."""
    web.add(ROUTES[name], given)

    check = states(name)[name]

    assert check["state"] == "down"
    assert "does not know its form" in check["detail"]


def test_a_deleted_thread_is_no_defect_of_the_set_up(web: FakeWeb) -> None:
    """The user cannot correct it, so the state is not `fail`."""
    web.add(ROUTES["LMW forum"], page("thread-missing"))

    check = states("LMW forum")["LMW forum"]

    assert check["state"] == "down"
    assert "lmt forum search" in check["remedy"]
