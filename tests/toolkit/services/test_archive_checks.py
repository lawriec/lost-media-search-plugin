"""The checks of the two web archives for `lmt doctor`."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import NetworkBlockedError
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import common_crawl, wayback_machine

from tests.toolkit.commands.test_commoncrawl import COLLINFO, index, no_captures
from tests.toolkit.commands.test_wayback import AVAILABLE, CDX, wayback
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorded import answer, json_of


def crawl_list() -> httpx.Response:
    """Give the recorded list of crawls."""
    return answer("common-crawl/collinfo")


def check_answers() -> list[httpx.Response]:
    """Give the recorded answers of the newest crawl to the check."""
    return [
        answer(f"common-crawl/{name}") for name in ("index-check-pages", "index-check")
    ]


def newest_crawl() -> str:
    """Give the ID of the newest crawl in the recorded list of crawls.

    The list grows with each crawl, so the test reads the ID from the recording.
    """
    crawls = json_of("common-crawl/collinfo")
    assert isinstance(crawls, list)
    return max(crawls, key=lambda crawl: crawl["from"])["id"]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def run_checks() -> dict[str, Check]:
    """Run the checks of the archives, and give them by their names."""
    return {
        check.name: check
        for check in (
            run()
            for run in [
                *wayback_machine.doctor_checks(),
                *common_crawl.doctor_checks(),
            ]
        )
    }


def test_the_wayback_check_asks_the_availability_api_and_the_cdx(
    web: FakeWeb,
) -> None:
    """One real call to each Wayback host, for example.com."""
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())

    check = run_checks()["Wayback"]

    assert check.state == "ok"
    assert web.to(AVAILABLE)[0].url.params["url"] == "example.com"
    assert web.to(CDX)[0].url.params["limit"] == "1"


def test_the_wayback_check_names_the_host_that_failed(web: FakeWeb) -> None:
    """In a closed sandbox, the detail names the host, and the remedy allows it.

    The test makes the 503 answers by hand, because the service gives them rarely.
    """
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, *[html_answer(503)] * 5)
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())

    check = run_checks()["Wayback"]

    assert check.state == "fail"
    assert "web.archive.org" in check.detail
    assert check.remedy == "Allow access to archive.org and web.archive.org."


def test_a_dead_proxy_gives_its_own_remedy(web: FakeWeb) -> None:
    """Access to the hosts of the archives does not help here."""
    dead = NetworkBlockedError("x.", not_done="x.", next_step="start the proxy.")
    web.add(AVAILABLE, dead)
    web.add(COLLINFO, dead)

    checks = run_checks()

    assert {check.state for check in checks.values()} == {"fail"}
    assert {check.remedy for check in checks.values()} == {"Start the proxy."}


def test_the_common_crawl_check_asks_the_index_of_the_newest_crawl(
    web: FakeWeb,
) -> None:
    """The check asks the newest crawl about example.com, and one capture is enough."""
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())

    check = run_checks()["Common Crawl"]

    assert check.state == "ok"
    assert newest_crawl() in check.detail
    assert web.to(index(newest_crawl()))[0].url.params["url"] == "example.com"


def test_no_captures_is_an_answer_and_the_check_passes(
    web: FakeWeb,
) -> None:
    """The index gives 0 pages when the crawl has no capture of the address."""
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), no_captures())

    check = common_crawl.check_common_crawl()

    assert check.state == "ok"


def test_the_common_crawl_check_names_the_host_that_failed(web: FakeWeb) -> None:
    """The remedy names both hosts of Common Crawl.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    web.add(COLLINFO, *[html_answer(504)] * 5)

    check = run_checks()["Common Crawl"]

    assert check.state == "fail"
    assert "index.commoncrawl.org" in check.detail
    assert check.remedy == (
        "Allow access to index.commoncrawl.org and data.commoncrawl.org."
    )
