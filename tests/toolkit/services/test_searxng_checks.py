"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

import json
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import ServiceFailedError, SetupMissingError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import searxng, searxng_checks

from tests.toolkit.commands.test_search import (
    CONFIG,
    DEAD_PROXY,
    SEARCH,
    answered,
    changed,
)
from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import answer, json_of
from tests.toolkit.services.test_searxng_server import ARCHIVE, source_archive


@pytest.fixture(autouse=True)
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture(autouse=True)
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with one answer for the check of SearXNG."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())
    web.add(CONFIG, answer("searxng/config"), answer("searxng/config"))
    web.add(SEARCH, answer("searxng/general"), answer("searxng/region"))
    return web


def run_checks() -> list[Check]:
    """Run each check in its order."""
    return [check() for check in searxng_checks.doctor_checks()]


def test_with_no_proxy_there_is_one_check_with_a_search(web: FakeWeb) -> None:
    """The check starts the process, and sends one query.

    The detail also names each engine that refuses this network address.
    """
    checks = run_checks()

    names = ", ".join(answered("general"))
    recorded = json_of("searxng/general")
    assert isinstance(recorded, dict)
    silent = searxng.reasons(dict(recorded["unresponsive_engines"]))
    detail = f"answers from {names}. No answer from {silent}."
    assert checks[0] == Check("SearXNG", "ok", detail)
    assert "duckduckgo" in silent
    assert [check.name for check in checks] == ["SearXNG", "contact address"]
    assert len(web.to(SEARCH)) == 1


def test_when_each_engine_answers_the_check_names_no_other(web: FakeWeb) -> None:
    """The test makes this answer by hand, because some engine always refuses."""
    recorded = json_of("searxng/general")
    assert isinstance(recorded, dict)
    silent = [name for name, _reason in recorded["unresponsive_engines"]]
    engines = sorted([*answered("general"), *silent])
    web.routes[SEARCH] = [changed({**recorded, "unresponsive_engines": []}, *engines)]

    check = searxng_checks.check_searxng()

    assert check.detail == f"answers from {', '.join(engines)}."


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


def test_an_answer_with_nothing_from_a_wiki_is_not_an_answer(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Wikipedia looks only for a title, so it answers when each index refuses."""
    monkeypatch.setenv("LMT_CONTACT", "me@example.org")
    refused = answer("searxng/refused")
    refused.headers["server-timing"] = "total_0_wikipedia;dur=1, total_1_wikidata;dur=1"
    web.routes[SEARCH] = [refused]

    check = searxng_checks.check_searxng()

    assert check.state == "refused"
    assert "access denied" in check.detail


def test_a_local_process_that_does_not_answer_gets_one_request(web: FakeWeb) -> None:
    """Each request goes on to all engines, and the network is not the cause."""
    web.routes[SEARCH] = [httpx.ReadTimeout("slow")]

    check = searxng_checks.check_searxng()

    assert check.state == "fail"
    assert check.remedy.startswith("Run `lmt search --stop`")
    assert len(web.to(SEARCH)) == 1


def test_each_proxy_has_a_check_with_one_search_through_it(
    web: FakeWeb, programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The name of the check is the variable."""
    monkeypatch.setenv("LMT_PROXY_JP", DEAD_PROXY)

    checks = run_checks()

    assert [check.name for check in checks] == [
        "SearXNG",
        "LMT_PROXY_JP",
        "contact address",
    ]
    assert [check.state for check in checks] == ["ok", "ok", "skip"]
    assert web.to(SEARCH)[1].url.params["language"] == "ja-JP"
    assert programs.alive == {1, 2}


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


def test_an_install_that_fails_is_not_the_fault_of_the_proxy(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The remedy comes from the error, and not from the name of the check."""
    monkeypatch.setenv("LMT_PROXY_JP", DEAD_PROXY)
    programs.fail = ServiceFailedError("no route.", not_done="x.", next_step="x.")

    proxy = run_checks()[1]

    assert proxy.state == "fail"
    assert "llow access to github.com and pypi.org" in proxy.remedy
