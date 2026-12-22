"""The checks of SearXNG and of each region proxy for `lmt doctor`."""

from collections.abc import Mapping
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
    *names: str,
    empty: tuple[str, ...] = (),
    failed: Mapping[str, str] | None = None,
) -> httpx.Response:
    """Give the recorded answer of a search with a result from only these engines.

    `empty` names the engines that answer with nothing, and `failed` gives the
    reason of each engine that did not answer.
    """
    body = recorded("general")
    rows = [{**body["results"][0], "engines": list(names)}] if names else []
    silent = [[name, reason] for name, reason in (failed or {}).items()]
    body = {**body, "results": rows, "unresponsive_engines": silent}
    return changed(body, *names, *empty)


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
    """The check starts the process. A plain search asks many more engines."""
    checks = run_checks()

    assert [check.name for check in checks] == ["SearXNG", "contact address"]
    assert checks[0] == Check(
        "SearXNG", "ok", f"answers from google cse, yahoo, yandex. {OTHERS}"
    )
    [sent] = web.to(SEARCH)
    assert sent.url.params["engines"] == "google cse,yahoo,yandex"


def test_the_check_names_each_index_that_gave_no_answer(web: FakeWeb) -> None:
    """Some engines refuse some network addresses, and the search still works."""
    web.routes[SEARCH] = [indexes("yandex", failed={"yahoo": "access denied"})]

    check = searxng_checks.check_searxng()

    assert check.state == "ok"
    assert check.detail.startswith("answers from yandex; no result from ")
    assert "yahoo (access denied)" in check.detail


@pytest.mark.parametrize(
    "answer_of_google", ["server API error", "with an empty answer"]
)
def test_the_check_names_the_last_day_of_google_when_it_stopped(
    web: FakeWeb, answer_of_google: str
) -> None:
    """The query has many pages, so an empty answer needs no second query."""
    web.routes[SEARCH] = [
        indexes("yahoo", "yandex", failed={"google cse": answer_of_google})
        if "error" in answer_of_google
        else indexes("yandex", empty=("google cse",))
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


GOOGLE_ENDS = "Google ends the search that this engine uses on 2027-01-01"


@pytest.mark.parametrize(
    ("google", "yahoo", "yandex", "state"),
    [
        ("access denied", "Suspended: CAPTCHA", "too many requests", "refused"),
        ("too many requests", "timeout", "timeout", "down"),
        ("server API error", "HTTP error", "parsing error", "down"),
    ],
)
def test_three_failures_do_not_blame_the_install(
    web: FakeWeb, google: str, yahoo: str, yandex: str, state: str
) -> None:
    """The state is a refusal only when each of the three engines refuses."""
    failed = {"google cse": google, "yahoo": yahoo, "yandex": yandex}
    web.routes[SEARCH] = [indexes(failed=failed)]

    check = searxng_checks.check_searxng()

    assert check.state == state
    for reason in failed.values():
        assert reason in check.detail
    assert "Use the web search of the harness" in check.remedy
    assert "allow access" not in check.remedy
    assert (GOOGLE_ENDS in check.detail) == (google == "server API error")


def test_with_no_connection_the_remedy_names_the_hosts(web: FakeWeb) -> None:
    """A closed network looks the same as three engines that are down."""
    failed = {
        "google cse": "timeout",
        "yahoo": "HTTP connection error",
        "yandex": "network error",
    }
    web.routes[SEARCH] = [indexes(failed=failed)]

    check = searxng_checks.check_searxng()

    assert check.state == "down"
    hosts = "www.google.com, cse.google.com, search.yahoo.com and yandex.com"
    assert f"allow access to {hosts}" in check.remedy


def test_an_empty_answer_is_not_an_answer(web: FakeWeb) -> None:
    """SearXNG gives no error when a site has a new form that it cannot read."""
    web.routes[SEARCH] = [indexes("google cse", empty=("yahoo", "yandex"))]

    check = searxng_checks.check_searxng()

    assert check.state == "ok"
    assert check.detail.startswith(
        "answers from google cse; no result from yahoo, yandex (an empty answer)."
    )


def test_three_empty_answers_are_no_proof_of_a_search(web: FakeWeb) -> None:
    """The query has many pages in each index."""
    web.routes[SEARCH] = [indexes(empty=("google cse", "yahoo", "yandex"))]

    check = searxng_checks.check_searxng()

    assert check.state == "down"
    assert "yahoo, yandex (an empty answer)" in check.detail


@pytest.mark.parametrize(
    "broken",
    [
        httpx.Response(500),
        httpx.Response(404),
        httpx.Response(429),
        httpx.Response(200, text="<html>"),
    ],
)
def test_a_bad_answer_of_the_local_process_gets_a_restart(
    web: FakeWeb, broken: httpx.Response
) -> None:
    """The process is on this computer, so a later try does not correct it."""
    web.routes[SEARCH] = [broken]

    check = searxng_checks.check_searxng()

    assert check.state == "fail"
    assert check.remedy.startswith("Run `lmt search --stop`")


def test_a_process_without_an_engine_of_the_check_gets_a_restart(web: FakeWeb) -> None:
    """The user gave no name of an engine, so the user cannot correct one."""
    known = answer("searxng/config").json()
    known["engines"] = [
        engine for engine in known["engines"] if engine["name"] != "yahoo"
    ]
    web.routes[CONFIG] = [httpx.Response(200, json=known)]

    check = searxng_checks.check_searxng()

    assert check.state == "fail"
    assert check.remedy.startswith("Run `lmt search --stop`")
