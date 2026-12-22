"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import json
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import ServiceFailedError, SetupMissingError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import searxng_checks
from lost_media_toolkit.services.searxng_checks import OTHERS

from tests.toolkit.commands.test_search import (
    CONFIG,
    DEAD_PROXY,
    SEARCH,
    changed,
    recorded,
)
from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer
from tests.toolkit.services.test_searxng_server import ARCHIVE, source_archive


def indexes(
    *names: str, with_results: tuple[str, ...] | None = None, **failed: str
) -> httpx.Response:
    """Give the recorded answer of a search with only these engines.

    `failed` gives the reason of each engine that did not answer.
    """
    body = recorded("general")
    found = names if with_results is None else with_results
    rows = [{**body["results"][0], "engines": list(found)}]
    silent = [[name, reason] for name, reason in failed.items()]
    return changed({**body, "results": rows, "unresponsive_engines": silent}, *names)


@pytest.fixture(autouse=True)
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture(autouse=True)
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with one answer for the check of SearXNG."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())
    web.add(CONFIG, answer("searxng/config"))
    web.add(SEARCH, indexes("google cse", "yahoo", "yandex"))
    return web


def run_checks() -> list[Check]:
    """Run each check in its order."""
    return [check() for check in searxng_checks.doctor_checks()]


def test_the_check_sends_one_query_to_three_large_indexes(web: FakeWeb) -> None:
    """The check starts the process. Each session of an agent runs it."""
    checks = run_checks()

    assert [check.name for check in checks] == ["SearXNG", "contact address"]
    assert checks[0] == Check(
        "SearXNG", "ok", f"answers from google cse, yahoo, yandex. {OTHERS}"
    )
    [sent] = web.to(SEARCH)
    assert sent.url.params["engines"] == "google cse,yahoo,yandex"


def test_the_check_names_each_index_that_gave_no_answer(web: FakeWeb) -> None:
    """Some engines refuse some network addresses, and the search still works."""
    web.routes[SEARCH] = [indexes("yandex", yahoo="access denied")]

    check = searxng_checks.check_searxng()

    assert check.state == "ok"
    assert check.detail.startswith("answers from yandex; no answer from ")
    assert "yahoo (access denied)" in check.detail


@pytest.mark.parametrize(
    "answer_of_google", ["server API error", "with an empty answer"]
)
def test_the_check_names_the_last_day_of_google_when_it_stopped(
    web: FakeWeb, answer_of_google: str
) -> None:
    """The query has many pages, so an empty answer needs no second query."""
    web.routes[SEARCH] = [
        indexes("yahoo", "yandex", **{"google cse": answer_of_google})
        if "error" in answer_of_google
        else indexes("google cse", "yandex", with_results=("yandex",))
    ]

    check = searxng_checks.check_searxng()

    assert check.state == "ok"
    assert "2027-01-01, so google cse can stop for good" in check.detail
    assert len(web.to(SEARCH)) == 1


def test_with_no_contact_address_the_check_tells_how_to_turn_on_the_engines() -> None:
    """These engines do not load with no address, and the user decides about it."""
    check = searxng_checks.check_contact()

    assert check.state == "skip"
    assert "wikipedia, wikidata, openstreetmap" in check.detail
    assert "LMT_CONTACT" in check.remedy
    services = "Wikipedia, Wikidata, Keenable, Mwmbl and Reader Funded"
    assert services in check.remedy


def test_the_check_of_the_contact_address_does_not_show_the_address(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The report of the doctor can go into a bug report."""
    monkeypatch.setenv("LMT_CONTACT", "me@example.org")

    check = searxng_checks.check_contact()

    assert check.state == "ok"
    assert "example.org" not in check.detail + check.remedy


def test_a_local_process_that_does_not_answer_gets_one_request(web: FakeWeb) -> None:
    """Each request goes on to the engines, and the network is not the cause."""
    web.routes[SEARCH] = [httpx.ReadTimeout("slow")]

    check = searxng_checks.check_searxng()

    assert check.state == "fail"
    assert check.remedy.startswith("Run `lmt search --stop`")
    assert len(web.to(SEARCH)) == 1


def test_each_proxy_has_a_check_of_its_connection(
    web: FakeWeb, programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The name of the check is the variable. The check starts no other process."""
    monkeypatch.setenv("LMT_PROXY_JP", DEAD_PROXY)

    checks = run_checks()

    assert [check.name for check in checks] == [
        "SearXNG",
        "LMT_PROXY_JP",
        "contact address",
    ]
    assert [check.state for check in checks] == ["ok", "ok", "skip"]
    assert "sends no search through it" in checks[1].detail
    assert len(web.to(SEARCH)) == 1
    assert programs.alive == {1}


def test_a_dead_proxy_fails_with_its_remedy(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The detail shows no password, and the check of SearXNG still passes."""
    monkeypatch.setenv("LMT_PROXY_JP", DEAD_PROXY)
    programs.dead_ports[1080] = "Connection refused"

    default, proxy, _ = run_checks()

    assert default.state == "ok"
    assert proxy.state == "fail"
    assert "Connection refused" in proxy.detail
    assert "s3cret" not in proxy.detail
    assert proxy.remedy == (
        "Start the proxy, remove LMT_PROXY_JP, or search with no region."
    )


def test_a_proxy_for_an_unknown_region_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """No search would ever use such a variable."""
    monkeypatch.setenv("LMT_PROXY_JAPAN", DEAD_PROXY)

    check = run_checks()[1]

    assert check.state == "fail"
    assert check.detail == "'japan' is not a region code."
    assert "LMT_PROXY_JAPAN" in check.remedy


def test_an_install_that_fails_gives_the_hosts(programs: FakePrograms) -> None:
    """In a closed sandbox, the remedy names the hosts to allow."""
    programs.fail = ServiceFailedError("no route.", not_done="x.", next_step="x.")

    check = run_checks()[0]

    assert check.state == "fail"
    assert "no route" in check.detail
    assert "llow access to github.com and pypi.org" in check.remedy


def test_with_no_uv_the_remedy_is_its_install(programs: FakePrograms) -> None:
    """Access to a host does not help when uv is missing."""
    programs.fail = SetupMissingError(
        "the program 'uv' is not on PATH.", not_done="x.", next_step="install uv."
    )

    check = run_checks()[0]

    assert check == Check(
        "SearXNG", "fail", "the program 'uv' is not on PATH.", "Install uv."
    )


def test_a_process_that_does_not_start_gives_the_remedy(
    programs: FakePrograms,
) -> None:
    """The log tells more than the check."""
    programs.stops_at_once = True

    check = run_checks()[0]

    assert check.state == "fail"
    assert check.remedy.startswith("Read the log ")


@pytest.mark.parametrize(
    ("reason", "state"),
    [
        ("access denied", "refused"),
        ("Suspended: CAPTCHA", "refused"),
        ("HTTP connection error", "down"),
    ],
)
def test_engines_that_give_nothing_do_not_blame_the_install(
    web: FakeWeb, reason: str, state: str
) -> None:
    """The install is good, so access to its hosts does not help.

    The test puts other reasons of SearXNG in the recorded answer.
    """
    recorded = answer("searxng/refused")
    data = json.loads(recorded.content)
    data["unresponsive_engines"] = [["qwant", reason]]
    web.routes[SEARCH] = [
        httpx.Response(200, headers=recorded.headers, content=json.dumps(data))
    ]

    check = run_checks()[0]

    assert check.state == state
    assert reason in check.detail
    assert "Use the web search of the harness" in check.remedy
