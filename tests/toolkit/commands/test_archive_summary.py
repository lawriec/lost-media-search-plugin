"""`lmt archive summary`: the counts of a site or a folder."""

import json
from pathlib import Path

import pytest
from lost_media_toolkit.models.errors import InvalidInputError, RateLimitedError
from lost_media_toolkit.models.timestamps import iso

from tests.toolkit.commands.archive_run import (
    CDX,
    passed,
    reasons,
    run,
    text_of,
    wayback,
)
from tests.toolkit.fake_crawls import DATA, FakeCrawls, line
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorders.wayback_machine import FOLDER

ONLY = ("--in", "commoncrawl")
CRAWL = "CC-MAIN-2024-10"
CHOSEN = (*ONLY, "--crawl", CRAWL)
TIME = "20240301000000"
CAPTURES = 5
SHOWN = 20
SITES = 30
BLOCKS = 90


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host, where one crawl has a small site."""
    fake = FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state"))
    fake.add(
        CRAWL,
        [
            [
                line("com,a)/", TIME, languages="eng"),
                line("com,a)/", "20240302000000", languages="eng,jpn"),
                line("com,a)/video/2001/b.swf", TIME, mime="application/x-flash"),
                line("com,a)/video/c.swf?x=1.gif", TIME, status="404"),
                line("com,a)/video/old", TIME, mime="", status=""),
                line("com,a,www2)/video/d.html", TIME),
            ]
        ],
    )
    return fake


def test_the_counts_of_a_site(crawls: FakeCrawls) -> None:
    """A capture is one row, and an address can have more of them."""
    assert crawls.crawls

    result = passed("summary", "a.com", *CHOSEN)

    assert result["match"] == "host"
    assert result["counts"]["commoncrawl"] == {
        "captures": 5,
        "addresses": 4,
        "first": iso(TIME),
        "last": "2024-03-02T00:00:00Z",
        "by_path": {"/video/": 3, "/": 2},
        "by_status": {"200": 3, "404": 1, "none": 1},
        "by_mime": {"text/html": 3, "application/x-flash": 1, "none": 1},
        "by_year": {"2024": 5},
        "by_extension": {"none": 3, "swf": 2},
        "by_language": {"eng": 2, "jpn": 1},
    }


def test_the_paths_are_below_the_folder_of_the_address(crawls: FakeCrawls) -> None:
    """To see the next level, the agent gives the folder as the address."""
    assert crawls.crawls

    folder = passed("summary", "a.com/video/", *CHOSEN)
    domain = passed("summary", "a.com", *CHOSEN, "--match", "domain")

    assert folder["match"] == "prefix"
    assert folder["counts"]["commoncrawl"]["by_path"] == {
        "/video/": 2,
        "/video/2001/": 1,
    }
    assert domain["counts"]["commoncrawl"]["by_path"] == {
        "a.com/video/": 3,
        "a.com/": 2,
        "www2.a.com/video/": 1,
    }


def test_the_summary_of_the_wayback_machine_reads_a_large_part(
    crawls: FakeCrawls,
) -> None:
    """One part is one query with 50,000 lines, and there is no language."""
    crawls.web.add(CDX, wayback("cdx-extension"))

    result = passed("summary", FOLDER, "--in", "wayback", "--ext", "jpg,gif")

    assert crawls.web.to(CDX)[0].url.params["limit"] == "50000"
    counts = result["counts"]["wayback"]
    rows = len(wayback("cdx-extension").json()) - 3
    assert counts["captures"] == rows
    assert counts["by_extension"] == {"jpg": rows}
    assert counts["by_path"] == {"/graphics/": rows}
    assert counts["by_language"] is None
    assert result["archives"]["wayback"]["state"] == "more"
    assert result["resume_key"] is not None


def test_a_file_holds_all_values_and_the_result_the_largest_ones(
    crawls: FakeCrawls,
) -> None:
    """The result stays small for a site with many folders. A year is never left out."""
    rows = [
        line(f"com,a)/{number:03}/", f"{1990 + number}0101000000")
        for number in range(SITES)
    ]
    crawls.add(CRAWL, [[*rows, line("com,a)/029/b", TIME)]])

    code, envelope = run("summary", "a.com", *CHOSEN)
    lines, _errors = text_of("summary", "a.com", *CHOSEN)

    assert code == 0
    result = envelope["result"]
    shown = result["counts"]["commoncrawl"]
    assert next(iter(shown["by_path"].items())) == ("/029/", 2)
    assert len(shown["by_path"]) == SHOWN
    assert len(shown["by_year"]) == SITES + 1
    full = json.loads(Path(result["path"]).read_text(encoding="utf-8"))
    assert len(full["counts"]["commoncrawl"]["by_path"]) == SITES
    assert envelope["files"] == [result["path"]]
    [paths] = [text for text in lines if text.startswith("  paths: ")]
    assert paths.startswith("  paths: /029/ (2), ")
    assert paths.endswith(", and 10 more")


def test_the_text_tells_what_the_counts_cover(crawls: FakeCrawls) -> None:
    """Trap: with one crawl of each year, the years of Common Crawl are a sample."""
    crawls.web.add(CDX, wayback("cdx-empty"))

    lines, _errors = text_of("summary", "a.com")

    assert lines[0].endswith("captures of a.com with --match host.")
    assert "  These counts are only for the crawls that the command read." in lines
    assert any(text.startswith("Next part: lmt archive summary --re") for text in lines)
    assert "  statuses: 200 (3), 404 (1), none (1)" in lines
    # The Wayback Machine has no capture, so it has no counts.
    assert sum(text.startswith("Wayback Machine:") for text in lines) == 1


def test_the_text_of_the_wayback_machine_has_no_languages(crawls: FakeCrawls) -> None:
    """The archive does not give the language of a page."""
    crawls.web.add(CDX, wayback("cdx-one"))

    lines, _errors = text_of("summary", "example.com", "--in", "wayback")

    assert "  types: text/html (2)" in lines
    assert not any("languages" in text for text in lines)


def test_a_summary_with_no_answer_leaves_no_file(crawls: FakeCrawls) -> None:
    """A file with zero counts looks like a result.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    crawls.web.serve(DATA, lambda _request: html_answer(403))

    code, envelope = run("summary", "a.com", *CHOSEN)

    assert code == RateLimitedError.exit_code
    assert envelope["files"] == []
    assert not any(Path("files").iterdir())


def test_a_site_that_is_too_large_gives_an_example_of_a_narrower_path(
    crawls: FakeCrawls,
) -> None:
    """The command reads no block, and the error gives the size."""
    many = [[line(f"com,a)/folder{number:03}/x", TIME)] for number in range(BLOCKS)]
    crawls.add(CRAWL, many)

    code, envelope = run("summary", "a.com", *CHOSEN)

    assert code == InvalidInputError.exit_code
    error = envelope["error"]
    assert error["code"] == "too_large"
    assert "needs 90 blocks" in error["message"]
    assert 'for example "a.com/folder0' in error["next"]


@pytest.mark.parametrize(
    ("args", "advice"),
    [
        (("a.com/folder/",), 'for example "a.com/folder/0'),
        (("a.com/folder", "--match", "exact"), "use --in wayback"),
    ],
)
def test_the_advice_for_a_large_question_is_below_its_address(
    crawls: FakeCrawls, args: tuple[str, ...], advice: str
) -> None:
    """One address with too many captures has no narrower path."""
    if "exact" in args:
        blocks = [
            [line("com,a)/folder", f"200806010000{number:02}")]
            for number in range(BLOCKS)
        ]
    else:
        blocks = [
            [line(f"com,a)/folder/{number:03}", TIME)] for number in range(BLOCKS)
        ]
    crawls.add(CRAWL, blocks)

    code, envelope = run("summary", *args, *CHOSEN)

    assert code == InvalidInputError.exit_code
    assert advice in envelope["error"]["next"]


def test_a_crawl_that_is_too_large_is_named_next_to_the_others(
    crawls: FakeCrawls,
) -> None:
    """The size of a site is not the same in each crawl."""
    small = "CC-MAIN-2008-2009"
    crawls.add(CRAWL, [[line(f"com,a)/{number:03}", TIME)] for number in range(BLOCKS)])

    code, envelope = run("summary", "a.com", *CHOSEN, "--crawl", small)

    assert code == 0
    result = envelope["result"]
    assert reasons(result) == {CRAWL: "too_large"}
    [large] = result["archives"]["commoncrawl"]["crawls_not_read"]
    assert large["blocks"] == BLOCKS
    assert "megabytes" in large
    assert result["archives"]["commoncrawl"]["state"] == "more"
    assert result["resume_key"] is None
    assert "narrower path" in envelope["warnings"][0]
    assert envelope["summary"].endswith("Common Crawl: there is more")


def test_a_summary_that_a_refusal_stopped_gives_its_counts(crawls: FakeCrawls) -> None:
    """The exit code is 5, and the result has the counts and the key.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    later = "CC-MAIN-2024-18"
    crawls.web.serve(
        DATA,
        lambda request: (
            html_answer(403) if later in request.url.path else crawls.handle(request)
        ),
    )

    code, envelope = run("summary", "a.com", *CHOSEN, "--crawl", later)

    assert code == RateLimitedError.exit_code
    result = envelope["result"]
    assert result["counts"]["commoncrawl"]["captures"] == CAPTURES
    assert reasons(result) == {later: "refused"}
    assert result["resume_key"] is not None
