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

ONE_REQUEST = "to one request."


def crawl_list() -> httpx.Response:
    """Give the recorded list of crawls."""
    return answer("common-crawl/collinfo")


def check_answers() -> list[httpx.Response]:
    """Give the recorded answer of the newest crawl to the check."""
    return [answer("common-crawl/index-check-pages")]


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


def test_a_wayback_machine_that_is_down_gets_no_second_request(web: FakeWeb) -> None:
    """The remedy is the other archive.

    The test makes the 503 answer by hand, because the service gives it rarely.
    """
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, html_answer(503))
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())

    check = run_checks()["Wayback"]

    assert check.state == "down"
    assert "web.archive.org gave 503" in check.detail
    assert check.detail.endswith(ONE_REQUEST)
    assert "lmt commoncrawl" in check.remedy
    assert "allow access" not in check.remedy


def test_a_dead_proxy_gives_its_own_remedy(web: FakeWeb) -> None:
    """Access to the hosts of the archives does not help here."""
    dead = NetworkBlockedError("x.", not_done="x.", next_step="start the proxy.")
    web.add(AVAILABLE, dead)
    web.add(COLLINFO, dead)

    checks = run_checks()

    assert {check.state for check in checks.values()} == {"fail"}
    assert {check.remedy for check in checks.values()} == {"Start the proxy."}


def test_a_certificate_that_is_not_trusted_is_not_a_defect_of_the_set_up(
    web: FakeWeb,
) -> None:
    """The cause can be the site or the network, so the remedy gives both ways."""
    error = NetworkBlockedError(
        "x.", not_done="x.", next_step="set it.", code="certificate_not_trusted"
    )
    web.add(AVAILABLE, error)
    web.add(COLLINFO, error)

    checks = run_checks()

    assert {check.state for check in checks.values()} == {"down"}
    assert "Set it." in checks["Wayback"].remedy
    assert "Use `lmt commoncrawl`" in checks["Wayback"].remedy


def test_the_common_crawl_check_asks_the_index_of_the_newest_crawl(
    web: FakeWeb,
) -> None:
    """The number of pages is one request, and the index often fails at it."""
    web.add(AVAILABLE, wayback("available-latest"))
    web.add(CDX, wayback("cdx-one"))
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), *check_answers())

    check = run_checks()["Common Crawl"]

    assert check.state == "ok"
    assert newest_crawl() in check.detail
    [sent] = web.to(index(newest_crawl()))
    assert sent.url.params["url"] == "example.com"
    assert sent.url.params["showNumPages"] == "true"


def test_no_captures_is_an_answer_and_the_check_passes(
    web: FakeWeb,
) -> None:
    """The index gives 0 pages when the crawl has no capture of the address."""
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), no_captures())

    check = common_crawl.check_common_crawl()

    assert check.state == "ok"


def test_an_index_that_gives_504_is_down_and_gets_no_second_request(
    web: FakeWeb,
) -> None:
    """The command sends the request again by itself, so it can still work.

    The test makes the 504 answer by hand, because the service gives it at random.
    """
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), html_answer(504))

    check = common_crawl.check_common_crawl()

    assert check.state == "down"
    assert "index.commoncrawl.org gave 504" in check.detail
    assert check.detail.endswith(ONE_REQUEST)
    assert "Use `lmt wayback`" in check.remedy
    assert "it can still work" in check.remedy


def test_an_archive_that_refuses_gets_no_more_requests(web: FakeWeb) -> None:
    """The advice to try again is for a short failure, and not for a refusal.

    The test makes the 403 answer by hand, because the service gives it rarely.
    """
    web.add(COLLINFO, crawl_list())
    web.add(index(newest_crawl()), html_answer(403))

    check = common_crawl.check_common_crawl()

    assert check.state == "refused"
    assert "no more requests" in check.remedy
    assert "still work" not in check.remedy


def test_an_archive_that_the_network_closes_names_its_hosts(web: FakeWeb) -> None:
    """In a closed sandbox, the remedy names the hosts to allow."""
    web.add(AVAILABLE, httpx.ConnectError("refused"))
    web.add(COLLINFO, httpx.ConnectError("refused"))

    checks = run_checks()

    assert {check.state for check in checks.values()} == {"down"}
    assert "allow access to archive.org and web.archive.org." in (
        checks["Wayback"].remedy
    )
    assert "allow access to index.commoncrawl.org and data.commoncrawl.org." in (
        checks["Common Crawl"].remedy
    )
