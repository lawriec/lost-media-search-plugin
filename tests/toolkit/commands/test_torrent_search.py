"""The command `lmt torrent search`, with the recorded answers of the indexes."""

import json
import re
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import bittorrent
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    NetworkBlockedError,
    ServiceFailedError,
)
from lost_media_toolkit.services.torrent_indexes import INDEXES

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import answer, json_of

HOSTS = {name: httpx.URL(index.url).host for name, index in INDEXES.items()}
LIMIT = httpx.Response(429, headers={"Retry-After": "0"})
INTERVAL = 5
# These torrents are each in the answers of two indexes.
SPANISH_COPY = "724a1931de2f3ec346818523e9b3eed3b58fa887"
FILM = "43f4001de4ab25d521c63684e2b69804193ed9d9"
TRAILER_FILES = 1257
# Each magnet link of the index has this tracker.
TRACKERS = {
    "bt4g": "https://tracker.bt4g.com:443/announce",
    "bitsearch": "udp://tracker.bitsearch.to:1337/announce",
}
TRAILER = "2dcbbf80495903e7c57079cffe67d53b65c04e52"


def add_answers(web: FakeWeb, kind: str = "film", **others: httpx.Response) -> None:
    """Give each index its recorded answer, or the answer in `others`, two times."""
    for name, host in HOSTS.items():
        for _ in range(2):
            web.add(host, others.get(name) or answer(f"torrent-indexes/{name}-{kind}"))


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def invoke(*args: str) -> Result:
    """Run `lmt torrent search` with its arguments."""
    return CliRunner().invoke(main, ["torrent", "search", *args])


def search(*args: str) -> dict[str, Any]:
    """Run `lmt torrent search` with --json, and give the envelope."""
    return json.loads(invoke(*args, "--json").stdout)


def full(envelope: dict[str, Any]) -> list[dict[str, Any]]:
    """Give each row of the result, from the file when there is one."""
    if not envelope["files"]:
        return envelope["result"]["torrents"]
    [path] = envelope["files"]
    return json.loads(Path(path).read_text(encoding="utf-8"))["torrents"]


def states(envelope: dict[str, Any]) -> dict[str, str]:
    """Give the state of each index by its name."""
    return {row["name"]: row["state"] for row in envelope["result"]["indexes"]}


def by_hash(envelope: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Give each row by its info hash."""
    return {row["infohash"]: row for row in full(envelope)}


def test_the_indexes_give_one_row_for_each_info_hash(web: FakeWeb) -> None:
    """The command asks each index one time, and joins the rows."""
    add_answers(web)

    envelope = search("sintel")

    assert envelope["ok"], envelope["error"]
    rows = full(envelope)
    hashes = [row["infohash"] for row in rows]
    assert len(hashes) == len(set(hashes)) == envelope["result"]["count"]
    assert states(envelope) == dict.fromkeys(INDEXES, "ok")
    counts = [row["count"] for row in envelope["result"]["indexes"]]
    assert sum(counts) == sum(len(row["indexes"]) for row in rows) > len(rows)
    assert len(web.requests) == len(INDEXES)
    assert {request.url.params["q"] for request in web.requests} == {"sintel"}
    assert sorted(web.paced) == sorted((host, INTERVAL) for host in HOSTS.values())


def test_the_first_row_of_each_index_comes_first(web: FakeWeb) -> None:
    """The output shows five rows, so an index with many rows hides no other one."""
    add_answers(web)
    firsts = {full(search("sintel", "--index", name))[0]["infohash"] for name in HOSTS}

    rows = search("sintel")["result"]["torrents"]

    assert {row["infohash"] for row in rows} == firsts


def test_a_row_takes_the_exact_size_and_the_oldest_date(web: FakeWeb) -> None:
    """The size of The Pirate Bay is exact, and the one of Bitsearch is rounded."""
    add_answers(web)
    recorded = json_of("torrent-indexes/piratebay-film")
    assert isinstance(recorded, list)
    [listed] = [row for row in recorded if row["info_hash"].lower() == SPANISH_COPY]

    row = by_hash(search("sintel"))[SPANISH_COPY]

    assert row["indexes"] == ["piratebay", "bitsearch"]
    assert row["size"] == int(listed["size"])
    assert row["file_count"] == int(listed["num_files"])
    assert row["date"] == "2011-01-19"
    assert row["torrent_url"].startswith("https://bitsearch.eu/download/torrent/")
    page, other = row["pages"]
    assert page == f"https://thepiratebay.org/description.php?id={listed['id']}"
    assert other.startswith("https://bitsearch.eu/torrent/")


def test_a_row_takes_the_highest_counts_of_seeds_and_leechers(web: FakeWeb) -> None:
    """The indexes ask the trackers at different times."""
    add_answers(web)
    names = ("piratebay", "filemood")
    each = [by_hash(search("sintel", "--index", name))[FILM] for name in names]
    add_answers(web)

    row = by_hash(search("sintel"))[FILM]

    assert row["indexes"] == ["piratebay", "filemood"]
    for field in ("seeders", "leechers"):
        first, second = (found[field] for found in each)
        assert first != second
        assert row[field] == max(first, second)


def test_the_size_with_more_digits_wins(web: FakeWeb) -> None:
    """Bitsearch gives 950.04 MB of 1,048,576 bytes, and Filemood 996.2 of 1,000,000."""
    add_answers(web)

    row = by_hash(search("sintel", "--index", "filemood", "--index", "bitsearch"))[
        TRAILER
    ]

    assert row["indexes"] == ["filemood", "bitsearch"]
    assert row["size"] == round(950.04 * 1024**2)
    assert row["date"] == "2025-08-11"
    assert row["file_count"] == TRAILER_FILES


def test_filemood_gives_the_files_that_match(web: FakeWeb) -> None:
    """The name of the torrent does not have the word, and a file inside has it."""
    add_answers(web)

    rows = full(search("sintel", "--index", "filemood"))

    [collection] = [row for row in rows if row["name"].startswith("Avatar")]
    assert collection["matched_files"] == ["317 De Spelers van het Sintel Eiland.m4v"]
    assert collection["torrent_url"] is None
    assert collection["date"] is None


def test_nyaa_gives_the_address_of_the_torrent_file(web: FakeWeb) -> None:
    """The file list of a .torrent file needs no peer."""
    add_answers(web)

    [row] = full(search("sintel", "--index", "nyaa"))

    assert row["infohash"] == "d8ffc008b02c79e68510afaa851838b604d7ba70"
    assert row["torrent_url"] == "https://nyaa.si/download/567811.torrent"
    assert row["pages"] == ["https://nyaa.si/view/567811"]
    assert row["size"] == round(523.5 * 1024**2)
    assert row["date"] == "2014-06-24"
    assert row["file_count"] is None


def test_the_address_of_a_torrent_file_has_no_space_and_no_bracket(
    web: FakeWeb,
) -> None:
    """A tool such as curl refuses such an address."""
    add_answers(web)

    rows = full(search("sintel", "--index", "bitsearch"))

    urls = [row["torrent_url"] for row in rows]
    assert all(re.fullmatch(r"https://[\w./?=&%~-]+", url) for url in urls)
    assert any("%20" in url for url in urls)


CARD = """Found 1 result in 2ms<div class="torrent-result-card">
<h3><a href="/torrent/1">x</a></h3>
<div class="torrent-result-meta"><span>Other</span><span>N/A</span></div>
<b data-swarm-field="seeders">1,204</b><b data-swarm-field="leechers">0</b>
<a href="magnet:?xt&#x3D;urn:btih:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA">M</a>
</div>"""


def test_a_result_of_bitsearch_can_have_missing_parts(web: FakeWeb) -> None:
    """One such result does not hide the others. The page is made by hand."""
    web.add(HOSTS["bitsearch"], html_answer(200, CARD))

    [row] = full(search("sintel", "--index", "bitsearch"))

    assert row["infohash"] == "a" * 40
    assert (row["size"], row["date"], row["torrent_url"]) == (None, None, None)
    assert row["seeders"] == int("1204")


def test_bt4g_gives_no_seeds(web: FakeWeb) -> None:
    """A value that no index gives is null."""
    add_answers(web)

    rows = full(search("sintel", "--index", "bt4g"))

    assert {row["seeders"] for row in rows} == {None}
    assert all(row["size"] and row["date"] for row in rows)


def test_a_magnet_has_the_hash_the_name_and_each_tracker(web: FakeWeb) -> None:
    """The link goes to libtorrent with no change."""
    add_answers(web)

    rows = full(search("sintel"))

    for row in rows:
        params = bittorrent.load(row["magnet"])
        assert bittorrent.infohash(params) == row["infohash"]
        assert params.name == row["name"]
        for index in set(row["indexes"]) & set(TRACKERS):
            assert TRACKERS[index] in params.trackers


def test_no_result_is_no_error(web: FakeWeb) -> None:
    """The Pirate Bay gives one false row for it, and the row is not a torrent."""
    add_answers(web, "nothing")

    envelope = search("lmtnoresult")

    assert envelope["ok"]
    assert envelope["result"]["torrents"] == []
    assert states(envelope) == dict.fromkeys(INDEXES, "empty")
    assert envelope["warnings"] == []


def test_the_text_of_an_empty_result_names_the_indexes(web: FakeWeb) -> None:
    """An index that refused can have the torrent. Its answer is made by hand."""
    add_answers(web, "nothing", filemood=LIMIT)

    result = invoke("lmtnoresult")

    assert result.exit_code == 0
    assert result.stdout.startswith(
        "no torrents for 'lmtnoresult'.\nIndexes that answered: piratebay (none), "
        "bt4g (none), bitsearch (none), nyaa (none).\n"
    )
    assert "filemood refused: filemood.com gave 429" in result.stdout
    assert "https://filemood.com/result?q=lmtnoresult" in result.stdout
    assert "does not prove" in result.stdout
    assert "magnet:" not in result.stdout


def test_the_plain_text_gives_the_hash_and_the_form_of_a_magnet(web: FakeWeb) -> None:
    """The last line is there also when the first line names a file."""
    add_answers(web)

    short = invoke("sintel", "--index", "nyaa").stdout.splitlines()
    large = invoke("sintel").stdout.splitlines()

    assert short[0] == "1 torrent for 'sintel':"
    assert short[2].startswith("d8ffc008b02c79e68510afaa851838b604d7ba70 | [Devil")
    assert " | 548.9 MB | " in short[2]
    assert short[2].endswith(" | 2014-06-24 | nyaa")
    assert re.match(
        r"\d+ torrents for 'sintel'\. The first 5 are here, and all \d+ are in ",
        large[0],
    )
    assert any(" | files: Sintel.de.srt, " in line for line in large)
    for lines in (short, large):
        assert lines[-1].endswith("in this form: magnet:?xt=urn:btih:<hash>")


@pytest.mark.parametrize(
    ("failure", "state", "reason"),
    [
        (LIMIT, "refused", "429"),
        (html_answer(403), "refused", "403"),
        (html_answer(503), "failed", "503"),
    ],
    ids=["rate limit", "refusal", "down"],
)
def test_an_index_that_gives_nothing_does_not_stop_the_others(
    web: FakeWeb, failure: httpx.Response, state: str, reason: str
) -> None:
    """A warning names the index with its search page. The answers are made by hand."""
    add_answers(web, bitsearch=failure)

    envelope = search("big buck bunny")

    assert envelope["ok"]
    assert envelope["result"]["count"]
    [bad] = [row for row in envelope["result"]["indexes"] if row["state"] != "ok"]
    assert (bad["name"], bad["state"], bad["count"]) == ("bitsearch", state, 0)
    assert reason in bad["reason"]
    assert bad["search_url"] == "https://bitsearch.eu/search?q=big+buck+bunny"
    [warning] = envelope["warnings"]
    assert warning.startswith(f"bitsearch {state}: ")
    assert bad["search_url"] in warning


def test_a_rate_limit_gets_one_retry_after_some_seconds(web: FakeWeb) -> None:
    """Filemood gives 429 with "Retry-After: 0", which is made by hand here."""
    web.add(HOSTS["filemood"], LIMIT, answer("torrent-indexes/filemood-film"))

    envelope = search("sintel", "--index", "filemood")

    assert states(envelope) == {"filemood": "ok"}
    assert web.waits == [7]


def test_a_wrong_certificate_of_one_site_does_not_stop_the_others(
    web: FakeWeb,
) -> None:
    """The error is made by hand, as the transport of the client gives it."""
    add_answers(web)
    web.routes[HOSTS["nyaa"]] = [
        NetworkBlockedError(
            "the certificate of nyaa.si is not trusted.",
            not_done="x.",
            next_step="x.",
            code="certificate_not_trusted",
        )
    ]

    envelope = search("sintel")

    assert states(envelope)["nyaa"] == "failed"
    assert envelope["ok"]


def test_a_certificate_that_no_index_passes_gives_its_remedy(web: FakeWeb) -> None:
    """A proxy that decrypts the connections is the cause. The error is made by hand."""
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

    envelope = search("sintel")

    assert envelope["error"]["code"] == "certificate_not_trusted"
    assert envelope["error"]["next"] == "set SSL_CERT_FILE."
    assert states(envelope) == dict.fromkeys(INDEXES, "failed")


def test_a_dead_proxy_stops_the_command(web: FakeWeb) -> None:
    """The cause is the same for each index. The error is made by hand."""
    for host in HOSTS.values():
        web.add(
            host,
            NetworkBlockedError(
                "the proxy does not answer.",
                not_done="x.",
                next_step="start the proxy.",
                code="dead_proxy",
            ),
        )

    assert search("sintel")["error"]["code"] == "dead_proxy"


def test_the_command_fails_when_no_index_answers(web: FakeWeb) -> None:
    """The partial result gives each search page. The errors are made by hand."""
    for host in HOSTS.values():
        web.add(host, *[httpx.ConnectError("refused")] * 4)

    envelope = search("sintel")
    plain = invoke("sintel")

    assert envelope["error"]["code"] == "indexes_failed"
    assert envelope["error"]["exit"] == ServiceFailedError.exit_code
    assert states(envelope) == dict.fromkeys(INDEXES, "failed")
    links = [row["search_url"] for row in envelope["result"]["indexes"]]
    assert links[0] == "https://thepiratebay.org/search.php?q=sintel"
    assert plain.exit_code == ServiceFailedError.exit_code
    assert all(link in plain.stdout for link in links)


def rss(item: str = "", root: str = "rss", start: str = "") -> httpx.Response:
    """Give a feed that is made by hand."""
    return httpx.Response(
        200, text=f"{start}<{root}><channel>{item}</channel></{root}>"
    )


# The date is too large for a date of Python.
PIRATEBAY_ROW = {
    "id": "7",
    "name": "x",
    "info_hash": "A" * 40,
    "size": "1",
    "num_files": "1",
    "seeders": "0",
    "leechers": "0",
    "added": "9" * 30,
}
BOMB = '<!DOCTYPE rss [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;">]>'


@pytest.mark.parametrize(
    ("name", "changed"),
    [
        ("piratebay", json_answer({"error": "x"})),
        ("piratebay", json_answer([{"id": "7", "name": "x"}])),
        ("piratebay", html_answer(200)),
        ("bt4g", html_answer(200, "<html><p>One moment...</html>")),
        ("bt4g", rss(root="feed")),
        ("bt4g", rss("<item><title>&b;</title></item>", start=BOMB)),
        ("nyaa", rss("<item><title>x</title></item>")),
        ("nyaa", rss(start='<?xml version="1.0" encoding="x-none"?>')),
        ("piratebay", json_answer([PIRATEBAY_ROW])),
        ("bitsearch", html_answer(200, "<p>One moment...</p>")),
        ("bitsearch", html_answer(200, "<p>Found 1,204 results in 3ms</p>")),
        (
            "bitsearch",
            html_answer(200, 'Found 1 results<p class="torrent-result-card">x</p>'),
        ),
        ("filemood", html_answer(200, "<p>One moment...</p>")),
    ],
)
def test_an_answer_with_another_form_is_not_an_empty_result(
    web: FakeWeb, name: str, changed: httpx.Response
) -> None:
    """If not, an agent records a false dead end. The answers are made by hand."""
    web.add(HOSTS[name], changed)

    envelope = search("sintel", "--index", name)

    assert envelope["error"]["code"] == "indexes_failed"
    assert states(envelope) == {name: "failed"}


def magnet_item(topic: str) -> str:
    """Give an item of BT4G that is made by hand, with an exact topic."""
    return (
        f"<item><title>x</title><link>magnet:?xt={topic}</link><guid>g</guid>"
        "<pubDate>Tue,22 Dec 2026 22:22:54 -0000</pubDate>"
        "<description>x&lt;br&gt;?&lt;br&gt;Movie&lt;br&gt;h</description></item>"
    )


V2 = magnet_item(f"urn:btmh:1220{'a' * 64}")
V1 = magnet_item(f"urn:btih:{'B' * 40}")


def test_a_torrent_with_no_hash_of_version_1_is_not_in_the_rows(web: FakeWeb) -> None:
    """The other rows stay, also one with no size. The answer is made by hand."""
    web.add(HOSTS["bt4g"], rss(V2 + V1))

    [row] = full(search("sintel", "--index", "bt4g"))

    assert row["infohash"] == "b" * 40
    assert row["size"] is None


def test_an_answer_with_no_hash_at_all_has_another_form(web: FakeWeb) -> None:
    """The command can join no row of it. The answer is made by hand."""
    web.add(HOSTS["bt4g"], rss(V2))

    [row] = search("sintel", "--index", "bt4g")["result"]["indexes"]

    assert row["state"] == "failed"
    assert "no row has an info hash" in row["reason"]


@pytest.mark.parametrize(
    ("args", "code", "told"),
    [
        (("sintel", "--index", "1337x"), "unknown_index", "bt4g, bitsearch, nyaa"),
        ((" ",), "no_query", "lmt torrent search sintel"),
    ],
)
def test_a_wrong_input_sends_no_request(
    web: FakeWeb, args: tuple[str, ...], code: str, told: str
) -> None:
    """The error of a wrong name gives all the names."""
    error = search(*args)["error"]

    assert (error["code"], error["exit"]) == (code, InvalidInputError.exit_code)
    assert told in error["next"]
    assert web.requests == []


def test_an_index_that_is_there_two_times_gets_one_request(web: FakeWeb) -> None:
    """The option --index can repeat."""
    add_answers(web)

    envelope = search("sintel", *["--index", "nyaa"] * 2, "--index", "piratebay")

    assert list(states(envelope)) == ["nyaa", "piratebay"]
    assert len(web.requests) == len(states(envelope))
