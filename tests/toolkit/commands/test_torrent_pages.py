"""The option --pages of `lmt torrent search`, with recorded pages of the indexes."""

import math
import re
from pathlib import Path
from typing import Any

import httpx
import pytest
from lost_media_toolkit.models.errors import InvalidInputError, NetworkBlockedError
from lost_media_toolkit.services.torrent_indexes import MOST_PAGES
from lost_media_toolkit.services.torrent_rows import BITSEARCH_TOTAL, FILEMOOD_TOTAL

from tests.toolkit.commands.test_torrent_search import (
    HOSTS,
    add_answers,
    full,
    invoke,
    search,
)
from tests.toolkit.fake_web import Answer, FakeWeb, html_answer
from tests.toolkit.recorded import answer

PAGE = 20
HASH = re.compile(r"\b[0-9a-fA-F]{2}([0-9a-fA-F]{38})\b")


def total_of(name: str) -> int:
    """Give the number of torrents that the recorded page of an index tells."""
    form = {"bitsearch": BITSEARCH_TOTAL, "filemood": FILEMOOD_TOTAL}[name]
    text = re.sub(r"<[^>]+>", " ", answer(f"torrent-indexes/{name}-film").text)
    found = form.search(text)
    assert found is not None
    return int(found[1].replace(",", ""))


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def index_of(envelope: dict[str, Any], name: str) -> dict[str, Any]:
    """Give the row of one index."""
    [row] = [row for row in envelope["result"]["indexes"] if row["name"] == name]
    return row


def add_pages(web: FakeWeb, name: str, *others: Answer) -> None:
    """Give the first two recorded pages of an index, or another second page."""
    second = others or (answer(f"torrent-indexes/{name}-film-2"),)
    web.add(HOSTS[name], answer(f"torrent-indexes/{name}-film"), *second)


def page_with_new_hashes(name: str, number: int) -> httpx.Response:
    """Give the first recorded page of an index with an info hash of its own."""
    text = answer(f"torrent-indexes/{name}-film").text
    return html_answer(200, HASH.sub(rf"{number:02x}\1", text))


@pytest.mark.parametrize(
    ("name", "turn"), [("bitsearch", ("page", "2")), ("filemood", ("f", "20"))]
)
def test_the_command_reads_a_second_page(
    web: FakeWeb, name: str, turn: tuple[str, str]
) -> None:
    """The second page has other torrents, and the first request has no page number."""
    add_pages(web, name)

    envelope = search("sintel", "--index", name, "--pages", "2")

    first, second = web.requests
    assert turn[0] not in first.url.params
    assert second.url.params[turn[0]] == turn[1]
    assert second.url.params["q"] == "sintel"
    row = index_of(envelope, name)
    assert row["more"] is True
    assert PAGE < row["count"] == len(full(envelope)) <= 2 * PAGE


def test_an_index_that_gives_page_1_again_has_more_torrents(web: FakeWeb) -> None:
    """The command did not read the other torrents, so it does not look complete."""
    add_pages(web, "filemood", answer("torrent-indexes/filemood-film"))

    envelope = search("sintel", "--index", "filemood", "--pages", "9")

    row = index_of(envelope, "filemood")
    assert row["count"] == len(full(envelope)) == PAGE
    assert (row["total"], row["more"]) == (total_of("filemood"), True)
    assert (
        "page 2 of filemood has only torrents of the pages before it" in (row["reason"])
    )
    assert len(web.requests) == len(("page 1", "page 2"))


def test_the_command_stops_at_the_last_page(web: FakeWeb) -> None:
    """A page after the last one has no torrents, and it looks like a failure.

    The number of the page tells the end.
    """
    total = total_of("bitsearch")
    add_pages(
        web, "bitsearch", *(page_with_new_hashes("bitsearch", n) for n in range(9))
    )

    envelope = search("sintel", "--index", "bitsearch", "--pages", "10")

    row = index_of(envelope, "bitsearch")
    assert len(web.requests) == math.ceil(total / PAGE) < MOST_PAGES
    assert (row["total"], row["more"]) == (total, False)
    assert envelope["warnings"] == []


def test_the_result_tells_when_an_index_has_more(web: FakeWeb) -> None:
    """The first page alone looks like a full list. BT4G does not tell its number."""
    add_answers(web)

    envelope = search("sintel")
    plain = invoke("sintel").stdout

    bitsearch = index_of(envelope, "bitsearch")
    assert (bitsearch["total"], bitsearch["more"]) == (total_of("bitsearch"), True)
    assert (index_of(envelope, "bt4g")["total"]) is None
    assert (index_of(envelope, "bt4g")["more"]) is None
    assert f"bitsearch ({PAGE}, of {total_of('bitsearch')})" in plain
    assert "bitsearch and filemood: there are more torrents. Give a larger" in plain


def test_an_index_with_one_page_gets_one_request(web: FakeWeb) -> None:
    """BT4G and Nyaa give the same rows again for a second page."""
    add_answers(web, "nothing")

    envelope = search("lmtnoresult", "--pages", "3")

    assert envelope["ok"]
    assert len(web.requests) == len(HOSTS)
    assert index_of(envelope, "bitsearch")["more"] is False
    assert index_of(envelope, "filemood")["more"] is False


def test_a_second_page_that_fails_keeps_the_first_one(web: FakeWeb) -> None:
    """The warning tells it. The error is made by hand."""
    add_pages(web, "bitsearch", html_answer(403))
    add_pages(web, "bitsearch", html_answer(403))

    envelope = search("sintel", "--index", "bitsearch", "--pages", "3")
    plain = invoke("sintel", "--index", "bitsearch", "--pages", "3").stdout

    row = index_of(envelope, "bitsearch")
    assert (row["state"], row["count"], row["more"]) == ("ok", PAGE, True)
    assert "403" in row["reason"]
    [warning] = envelope["warnings"]
    assert warning.startswith("bitsearch gave 20 torrents and then failed: ")
    assert warning in plain
    assert "there are more torrents" not in plain


def test_a_later_page_with_no_torrents_does_not_change_the_total(web: FakeWeb) -> None:
    """The site can say "no results" for page 2, and the first page is still true."""
    add_pages(web, "bitsearch", answer("torrent-indexes/bitsearch-nothing"))

    envelope = search("sintel", "--index", "bitsearch", "--pages", "2")

    row = index_of(envelope, "bitsearch")
    assert (row["count"], row["total"]) == (PAGE, total_of("bitsearch"))
    assert row["more"] is True
    assert "no torrents" in row["reason"]


def test_a_network_that_stops_keeps_the_earlier_pages(web: FakeWeb) -> None:
    """The same error on page 1 stops the command. The error is made by hand."""
    stopped = NetworkBlockedError(
        "the proxy does not answer.",
        not_done="x.",
        next_step="start the proxy.",
        code="dead_proxy",
    )
    add_pages(web, "filemood", stopped)

    envelope = search("sintel", "--index", "filemood", "--pages", "2")

    assert envelope["ok"]
    assert index_of(envelope, "filemood")["count"] == PAGE
    assert index_of(envelope, "filemood")["reason"] == "the proxy does not answer."


@pytest.mark.parametrize("pages", ["0", "11"])
def test_a_number_of_pages_outside_the_limits_sends_no_request(
    web: FakeWeb, pages: str
) -> None:
    """The limit keeps the number of requests to a site small."""
    result = invoke("sintel", "--pages", pages)

    assert result.exit_code == InvalidInputError.exit_code
    assert "1<=x<=10" in result.output
    assert web.requests == []


def test_at_the_most_pages_there_is_no_advice_for_a_larger_number(
    web: FakeWeb,
) -> None:
    """The index has more pages than the command reads at most."""
    pages = [page_with_new_hashes("filemood", number) for number in range(10)]
    web.add(HOSTS["filemood"], *pages)

    plain = invoke("sintel", "--index", "filemood", "--pages", "10").stdout

    assert "filemood: there are more torrents. Give more words." in plain
