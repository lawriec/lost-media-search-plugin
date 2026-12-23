"""The stops at a limit, and the next part with `--resume`."""

import json
import os
import time
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.services import crawl_reader

from tests.toolkit.commands.archive_run import (
    CDX,
    passed,
    read,
    reasons,
    run,
    text_of,
    wayback,
)
from tests.toolkit.fake_crawls import DATA, FakeCrawls, line
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.wayback_machine import FIELDS

ONLY = ("--in", "commoncrawl")
OLD, NEXT, LAST_OLD = "CC-MAIN-2008-2009", "CC-MAIN-2009-2010", "CC-MAIN-2012"
CHOSEN = (*ONLY, "--crawl", OLD, "--crawl", NEXT, "--crawl", LAST_OLD)
SITE = ("a.com", "--match", "host")
PAGES = 12
ROWS = 5
LONG_AGO = 31 * 24 * 3600


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host, where three crawls have 12 captures in 4 blocks."""
    fake = FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state"))
    for crawl, year in ((OLD, "2008"), (NEXT, "2009"), (LAST_OLD, "2012")):
        rows = [
            line(f"com,a)/{number // 2}", f"{year}06010000{number:02}")
            for number in range(PAGES)
        ]
        blocks = [rows[at : at + 3] for at in range(0, PAGES, 3)]
        fake.add(crawl, blocks[:2], blocks[2:])
    return fake


def places(result: dict) -> list[tuple[str, str]]:
    """Give the crawl and the time of each capture."""
    return [(row["crawl"], row["timestamp"]) for row in result["captures"]]


def in_parts(first: dict, *options: str) -> tuple[list[dict], list[tuple[str, str]]]:
    """Follow the resume keys, and give each part and all captures in order."""
    parts = [first]
    while parts[-1]["resume_key"] is not None:
        parts.append(passed("list", "--resume", parts[-1]["resume_key"], *options))
    return parts, sorted(place for part in parts for place in places(part))


@pytest.mark.parametrize("limit", ["1", "5", "12", "13", "35"])
def test_the_parts_of_a_limit_give_the_rows_of_one_large_call(
    crawls: FakeCrawls, limit: str
) -> None:
    """A part can end inside a block, at the end of a block and between two crawls."""
    assert crawls.crawls
    whole = passed("list", *SITE, *CHOSEN)
    first = passed("list", *SITE, *CHOSEN, "--limit", limit)

    parts, joined = in_parts(first)

    assert joined == sorted(places(whole))
    assert len(joined) == 3 * PAGES
    assert all(part["count"] <= int(limit) for part in parts)
    states = [part["archives"]["commoncrawl"]["state"] for part in parts]
    assert states == ["more"] * (len(parts) - 1) + ["complete"]


def test_a_crawl_that_a_limit_cut_is_read_and_also_not_read(
    crawls: FakeCrawls,
) -> None:
    """The result names the limit for each crawl that is left."""
    assert crawls.crawls
    code, envelope = run("list", *SITE, *CHOSEN, "--limit", "14")

    assert code == 0
    result = envelope["result"]
    assert read(result) == [OLD, NEXT]
    assert reasons(result) == {NEXT: "later", LAST_OLD: "later"}
    assert "There is more in Common Crawl" in envelope["summary"]
    assert "a limit stopped the read of Common Crawl" in envelope["warnings"][0]


def test_the_parts_of_a_number_of_crawls_give_the_rows_of_one_call(
    crawls: FakeCrawls,
) -> None:
    """Each part reads the next crawls in the order of the choice."""
    assert crawls.crawls
    whole = passed("list", *SITE, *CHOSEN)
    first = passed("list", *SITE, *CHOSEN, "--max-crawls", "2")

    parts, joined = in_parts(first)

    assert [read(part) for part in parts] == [[OLD, NEXT], [LAST_OLD]]
    assert reasons(first) == {LAST_OLD: "later"}
    assert joined == sorted(places(whole))


def test_the_parts_of_a_number_of_blocks_give_the_rows_of_one_call(
    crawls: FakeCrawls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A crawl that does not fit into the call is for the next part."""
    whole = passed("list", *SITE, *CHOSEN)
    monkeypatch.setattr(crawl_reader, "BLOCKS_IN_A_CALL", 9)
    crawls.parts.clear()
    first = passed("list", *SITE, *CHOSEN)

    parts, joined = in_parts(first)

    assert [read(part) for part in parts] == [[OLD, NEXT], [LAST_OLD]]
    assert reasons(first) == {LAST_OLD: "later"}
    assert joined == sorted(places(whole))


def test_a_part_after_a_refusal_continues_at_the_crawl_that_was_refused(
    crawls: FakeCrawls,
) -> None:
    """The key also comes with the error."""
    whole = passed("list", *SITE, *CHOSEN)
    crawls.web.serve(
        DATA,
        lambda request: (
            html_answer(403) if NEXT in request.url.path else crawls.handle(request)
        ),
    )
    _code, envelope = run("list", *SITE, *CHOSEN)
    crawls.web.serve(DATA, crawls.handle)

    _parts, joined = in_parts(envelope["result"])

    assert joined == sorted(places(whole))


def test_the_parts_of_a_query_with_another_key_give_each_row(
    crawls: FakeCrawls,
) -> None:
    """The next part also reads the range of the path."""
    crawls.add(
        OLD,
        [
            [
                line(
                    f"com,a)/v?odd{number}",
                    f"2008060100000{number}",
                    "http://a.com/v?i=1",
                )
                for number in range(ROWS)
            ]
        ],
    )
    first = passed("list", "a.com/v?i=1", *ONLY, "--crawl", OLD, "--limit", "2")

    parts, joined = in_parts(first)

    assert [part["count"] for part in parts] == [2, 2, 1]
    assert len(set(joined)) == ROWS


def test_a_changed_index_starts_the_crawl_again(crawls: FakeCrawls) -> None:
    """The kept place is not in the new files, and a row can then come again."""
    first = passed("list", *SITE, *ONLY, "--crawl", OLD, "--limit", "7")
    crawls.version = '"two"'
    crawls.add(OLD, [[line("com,a)/new", "20080601000000")]])

    rest = passed("list", "--resume", first["resume_key"])

    assert places(rest) == [(OLD, "20080601000000")]


def test_the_two_archives_continue_apart_from_each_other(crawls: FakeCrawls) -> None:
    """An archive that is complete gets no request in the next part."""
    crawls.web.add(CDX, wayback("cdx-one"))
    first = passed("list", *SITE, "--from", "2008", "--to", "2012", "--limit", "30")

    rest = passed("list", "--resume", first["resume_key"])

    assert first["archives"]["wayback"]["state"] == "complete"
    assert rest["archives"]["wayback"]["state"] == "complete"
    assert rest["archives"]["wayback"]["count"] == 0
    assert len(crawls.web.to(CDX)) == 1
    assert first["count"] + rest["count"] == 3 * PAGES


def test_the_text_of_a_next_part_names_the_archive_that_is_finished(
    crawls: FakeCrawls,
) -> None:
    """The count of that archive is in the part before."""
    crawls.web.add(CDX, wayback("cdx-one"))
    first = passed("list", *SITE, "--from", "2008", "--to", "2012", "--limit", "30")

    lines, _errors = text_of("list", "--resume", first["resume_key"])

    assert lines[1] == "Wayback Machine: an earlier part finished it."


def test_the_same_key_gives_the_same_part_again(crawls: FakeCrawls) -> None:
    """The command never changes the file of a key."""
    assert crawls.crawls
    key = passed("list", *SITE, *CHOSEN, "--limit", "5")["resume_key"]

    once = passed("list", "--resume", key)
    again = passed("list", "--resume", key)

    assert once["captures"] == again["captures"]
    assert once["resume_key"] != again["resume_key"]


def test_a_failed_archive_gets_its_place_again(crawls: FakeCrawls) -> None:
    """The Wayback Machine failed, and the next part asks it again.

    The test makes the 503 answers by hand, because the service gives them rarely.
    """
    crawls.web.add(CDX, *[html_answer(503)] * 5, wayback("cdx-one"))
    first = passed("list", *SITE, "--from", "2008", "--to", "2008")

    rest = passed("list", "--resume", first["resume_key"])

    assert first["archives"]["wayback"]["state"] == "failed"
    assert rest["archives"]["wayback"]["state"] == "complete"
    assert "resumeKey" not in crawls.web.to(CDX)[-1].url.params


@pytest.mark.parametrize("key", ["0123abcd", "../../x", ""])
def test_a_key_that_does_not_exist_has_its_own_code(
    crawls: FakeCrawls, key: str
) -> None:
    """The command sends no request, and it reads no file outside the folder."""
    code, envelope = run("list", "--resume", key)

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "resume_not_found"
    assert crawls.web.requests == []


def test_a_key_of_the_other_command_is_a_usage_error(crawls: FakeCrawls) -> None:
    """The next step names the command of the key."""
    assert crawls.crawls
    key = passed("list", *SITE, *CHOSEN, "--limit", "5")["resume_key"]

    code, envelope = run("summary", "--resume", key)

    assert code == InvalidInputError.exit_code
    assert f"lmt archive list --resume {key}" in envelope["error"]["next"]


def test_a_key_is_deleted_after_30_days(crawls: FakeCrawls, tmp_path: Path) -> None:
    """The next key deletes the old files."""
    assert crawls.crawls
    old = passed("list", *SITE, *CHOSEN, "--limit", "5")["resume_key"]
    folder = tmp_path / "state" / "archive"
    then = time.time() - LONG_AGO
    os.utime(folder / f"{old}.json", (then, then))

    new = passed("list", *SITE, *CHOSEN, "--limit", "5")["resume_key"]

    assert [path.stem for path in folder.iterdir()] == [new]


def test_the_parts_of_a_summary_add_their_counts(crawls: FakeCrawls) -> None:
    """The last part has the counts and the crawls of all parts."""
    whole = passed("summary", *SITE, *CHOSEN)
    crawls.crawls[NEXT] = {}
    without = passed("summary", *SITE, *CHOSEN)

    first = passed("summary", *SITE, *CHOSEN, "--max-crawls", "2")
    last = passed("summary", "--resume", first["resume_key"])

    assert whole["counts"]["commoncrawl"]["captures"] == 3 * PAGES
    assert first["counts"]["commoncrawl"]["captures"] == PAGES
    assert last["counts"] == without["counts"]
    assert last["archives"] == without["archives"]
    assert reasons(last) == {NEXT: "failed"}


def test_a_crawl_that_more_parts_read_counts_one_time(crawls: FakeCrawls) -> None:
    """A refusal can stop a summary inside a crawl."""
    whole = passed("summary", *SITE, *CHOSEN)

    def handle(request: httpx.Request) -> httpx.Response:
        second = NEXT in request.url.path and "cdx-00001" in request.url.path
        return html_answer(403) if second else crawls.handle(request)

    crawls.web.serve(DATA, handle)
    _code, envelope = run("summary", *SITE, *CHOSEN)
    crawls.web.serve(DATA, crawls.handle)

    rest = passed("summary", "--resume", envelope["result"]["resume_key"])

    assert rest["counts"] == whole["counts"]
    assert rest["archives"] == whole["archives"]


def test_a_summary_keeps_the_crawls_of_an_archive_that_is_finished(
    crawls: FakeCrawls,
) -> None:
    """Only the Wayback Machine has more, so the crawls come from the part before."""
    names = FIELDS.split(",")
    row = ["com,a)/", "20080101000000", "http://a.com/", "text/html", "200", "A", "9"]
    crawls.web.add(CDX, *[json_answer([names, row, [], ["key"]]) for _ in range(2)])
    crawls.web.add(CDX, json_answer([names, row]))
    first = passed("summary", *SITE, "--from", "2008", "--to", "2008")
    second = passed("summary", "--resume", first["resume_key"])
    third = passed("summary", "--resume", second["resume_key"])

    assert [
        part["counts"]["wayback"]["captures"] for part in (first, second, third)
    ] == [
        1,
        2,
        3,
    ]
    assert third["archives"]["commoncrawl"] == first["archives"]["commoncrawl"]
    assert third["counts"]["commoncrawl"] == first["counts"]["commoncrawl"]


def test_the_file_of_a_key_holds_the_question(
    crawls: FakeCrawls, tmp_path: Path
) -> None:
    """A person can read which address a key is for."""
    assert crawls.crawls
    key = passed("list", *SITE, *CHOSEN, "--limit", "5")["resume_key"]

    kept = json.loads((tmp_path / "state" / "archive" / f"{key}.json").read_text())

    assert kept["question"]["url"] == "a.com"
    assert kept["kind"] == "list"
