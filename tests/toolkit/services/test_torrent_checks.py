"""The check of the torrent indexes for `lmt doctor`."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import NetworkBlockedError
from lost_media_toolkit.services.torrent_indexes import check_torrent_indexes

from tests.toolkit.commands.test_torrent_search import HOSTS, add_answers
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorded import answer


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def test_the_check_asks_each_index_but_filemood(web: FakeWeb) -> None:
    """Filemood can refuse a second request, which the user then needs."""
    add_answers(web)

    check = check_torrent_indexes()

    assert (check.state, check.remedy) == ("ok", "")
    assert check.detail == "piratebay, bt4g, bitsearch, nyaa answered."
    asked = sorted(request.url.host for request in web.requests)
    assert asked == sorted(host for name, host in HOSTS.items() if name != "filemood")


def test_one_answer_is_sufficient_and_the_detail_names_the_others(
    web: FakeWeb,
) -> None:
    """The command works with each index that answers. The errors are made by hand."""
    add_answers(
        web, piratebay=html_answer(503), bt4g=html_answer(403), nyaa=html_answer(503)
    )

    check = check_torrent_indexes()

    assert check.state == "ok"
    assert check.detail.startswith("bitsearch answered. apibay.org gave 503")
    assert "bt4gprx.com gave 403" in check.detail
    assert "nyaa.si gave 503" in check.detail


def test_an_index_that_does_not_find_the_film_is_no_good_answer(
    web: FakeWeb,
) -> None:
    """Each index has the film, so an empty list is a defect of the service."""
    add_answers(web, "nothing", nyaa=answer("torrent-indexes/nyaa-film"))

    check = check_torrent_indexes()

    assert check.state == "ok"
    assert check.detail.startswith("nyaa answered. piratebay found nothing")


def test_the_check_is_down_when_no_index_finds_the_film(web: FakeWeb) -> None:
    """The remedy gives another route."""
    add_answers(web, "nothing")

    assert check_torrent_indexes().state == "down"


def test_the_check_is_down_when_no_index_answers(web: FakeWeb) -> None:
    """The remedy names the hosts for a closed network. The error is made by hand."""
    for host in HOSTS.values():
        web.add(host, httpx.ConnectError("refused"))

    check = check_torrent_indexes()

    assert check.state == "down"
    assert "`lmt torrent search` names" in check.remedy
    assert "allow access to apibay.org, bt4gprx.com" in check.remedy
    assert all(
        host in check.detail for name, host in HOSTS.items() if name != "filemood"
    )


def test_the_check_is_refused_when_one_refuses_and_no_other_answers(
    web: FakeWeb,
) -> None:
    """The network works, so it is not the cause. The answers are made by hand."""
    down = html_answer(503)
    add_answers(web, piratebay=down, bt4g=down, bitsearch=down, nyaa=html_answer(403))

    assert check_torrent_indexes().state == "refused"


def test_a_certificate_that_is_not_trusted_is_down(web: FakeWeb) -> None:
    """The error is made by hand, as the transport of the client gives it."""
    for host in HOSTS.values():
        web.add(
            host,
            NetworkBlockedError(
                "the certificate is not trusted.",
                not_done="x.",
                next_step="set SSL_CERT_FILE.",
                code="certificate_not_trusted",
            ),
        )

    check = check_torrent_indexes()

    assert check.state == "down"
    assert "Set SSL_CERT_FILE." in check.remedy
