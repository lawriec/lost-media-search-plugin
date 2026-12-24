"""`lmt archive changes`: the versions of a page, with the links first."""

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import httpx
import pytest
from lost_media_toolkit.models.errors import RateLimitedError, ServiceFailedError
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import pages

from tests.toolkit.commands.archive_run import (
    CDX,
    PLAYBACK,
    passed,
    run,
    text_of,
    wayback,
)
from tests.toolkit.commands.test_archive_get_crawl import warc_record
from tests.toolkit.fake_crawls import DATA, FakeCrawls, line
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.wayback_machine import (
    CHANGED,
    CHANGED_URL,
    FIELDS,
    FIRST_VERSION,
    LAST_VERSION,
)

ONLY = ("--in", "wayback")
CRAWL = "CC-MAIN-2024-10"
PAGE = "http://a.com/"
EXAMPLES = 5


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def add_captures(
    web: FakeWeb,
    bodies: Sequence[str | httpx.Response],
    mime: str = "text/html",
    first: int = 2001,
) -> list[str]:
    """Add one capture for each body, one in each year, and give the time of each row.

    The rows and the pages are made by hand, so that a test can name each difference.
    """
    times = [f"{first + number}0101000000" for number in range(len(bodies))]
    rows = [["com,a)/", time, PAGE, mime, "200", f"D{time}", "9"] for time in times]
    web.add(CDX, json_answer([FIELDS.split(","), *rows]))
    for time, body in zip(times, bodies, strict=True):
        answered = html_answer(200, body) if isinstance(body, str) else body
        web.add(f"{PLAYBACK}{time}id_/", *[answered] * 5)
    return [iso(time) for time in times]


def version_times(result: dict[str, Any]) -> list[str]:
    """Give the timestamp of each version."""
    return [version["timestamp"] for version in result["versions"]]


def test_the_versions_of_a_real_page_give_the_links_first(web: FakeWeb) -> None:
    """The page of 2004 has a link to a translation that the page of 2001 has not."""
    web.add(CDX, wayback("cdx-changes"))
    for time in (FIRST_VERSION, LAST_VERSION):
        web.add(f"{PLAYBACK}{time}", wayback(f"playback-changes-{time}"))

    code, envelope = run("changes", CHANGED, *ONLY, "--to", "2004", "--limit", "2")

    assert code == 0
    result = envelope["result"]
    captures = wayback("cdx-changes").json()[1:]
    digests = {row[5] for row in captures}
    assert result["captures"] == len(captures)
    assert result["different_digests"] == len(digests)
    assert result["compared"] == len(result["versions"])
    assert result["left_out"] == len(digests) - 2
    assert result["longest_gap"] == {
        "since": iso(FIRST_VERSION),
        "until": iso(LAST_VERSION),
    }
    first, last = result["versions"]
    assert first["links_added"] is None
    assert first["diff_path"] is None
    assert last["archive"] == "wayback"
    assert (
        "http://www.gnu.org:80/graphics/meditate.ro.html"
        in (last["links_added"]["examples"])
    )
    assert last["links_removed"] == {"count": 0, "examples": []}
    assert (
        "[Levitating, Meditating, Flue-playing Gnu] [ English | Romanian ]"
        in (last["lines_added"]["examples"])
    )
    difference = Path(last["diff_path"]).read_text(encoding="utf-8")
    assert f"from {iso(FIRST_VERSION)} to {iso(LAST_VERSION)}" in difference
    assert difference.index("+ http://") < difference.index("lines added: ")
    assert difference.count("\n+ ") == (
        last["links_added"]["count"] + last["lines_added"]["count"]
    )
    assert envelope["files"] == [first["path"], last["path"], last["diff_path"]]
    params = web.to(CDX)[0].url.params
    assert params["filter"] == "statuscode:200"
    assert params["to"] == "2004"
    assert f"id_/{CHANGED_URL}" in web.to(PLAYBACK)[1].url.path


def test_a_version_gives_only_some_examples(web: FakeWeb) -> None:
    """The file with the difference has all of them."""
    lines = [f"tape {number}" for number in range(EXAMPLES + 1)]
    add_captures(web, ["x", "x" + "".join(f"<p>{line}</p>" for line in lines)])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    assert last["lines_added"] == {"count": len(lines), "examples": lines[:EXAMPLES]}
    difference = Path(last["diff_path"]).read_text(encoding="utf-8")
    assert all(f"+ {line}\n" in difference for line in lines)


def test_other_markup_for_the_same_text_is_no_change(web: FakeWeb) -> None:
    """A program can write the lines of the HTML and a tag in another way."""
    add_captures(web, ["<p>a lost\nepisode</p>", "<p>a <b>lost</b> episode</p>"])

    envelope = passed("changes", "a.com", *ONLY)

    assert envelope["no_difference"] == 1


def test_the_text_gives_each_version_and_the_longest_gap(web: FakeWeb) -> None:
    """A person sees what is left out, and the options for a closer look."""
    times = add_captures(web, ["<a href=/a>A</a>", "x", "<a href=/b>B</a>"])

    lines, _errors = text_of("changes", "a.com", *ONLY, "--limit", "2")
    period = f"--from {times[0]} --to {times[2]}"

    assert lines[:5] == [
        "3 captures with status 200 of a.com, with 3 different digests.",
        "Wayback Machine: 3 captures, complete.",
        "Common Crawl: not asked.",
        "2 compared, 1 left out, 0 with no difference.",
        f"The longest time with captures that are left out: {period}",
    ]
    assert lines[5] == f"{times[0]} wayback"
    assert lines[6].startswith("  file: ")
    assert lines[7:15] == [
        f"{times[2]} wayback",
        "  links added: 1",
        "    http://a.com/b",
        "  links removed: 1",
        "    http://a.com/a",
        "  lines added: 1",
        "    B",
        "  lines removed: 1",
    ]
    assert lines[-1].startswith("  full difference: ")


def test_a_capture_with_no_difference_goes_out_of_the_list(web: FakeWeb) -> None:
    """Trap: a different digest does not prove a change that a person can see.

    The order of the links and the lines does not count, and neither does the scheme.
    """
    times = add_captures(
        web,
        [
            "<p>one</p><p>two</p><a href='http://www.a.com:80/x'></a><!-- 1 -->",
            "<p>two</p><p>one</p><a href='https://a.com/x#part'></a><!-- 2 -->",
            "<p>two</p><p>three</p>",
        ],
    )

    result = passed("changes", "a.com", *ONLY)

    assert result["compared"] == len(times)
    assert result["no_difference"] == 1
    assert version_times(result) == [times[0], times[2]]
    assert result["versions"][1]["links_removed"]["count"] == 1
    assert result["longest_gap"] is None


def test_the_chosen_captures_are_at_equal_distances_in_time(web: FakeWeb) -> None:
    """The first and the last one are always there."""
    times = add_captures(web, [f"<p>{number}</p>" for number in range(9)])

    result = passed("changes", "a.com", *ONLY, "--limit", "3")

    assert version_times(result) == [times[0], times[4], times[8]]
    assert result["left_out"] == len(times) - 3


def test_the_two_archives_give_one_list_of_versions(web: FakeWeb) -> None:
    """One digest is one version, also when the two archives have it."""
    crawls = FakeCrawls.install(web)
    add_captures(web, ["<p>old</p>"], first=2024)
    crawls.add(
        CRAWL,
        [
            [
                line("com,a)/", "20240301000000", PAGE, digest="D20240101000000"),
                line("com,a)/", "20240302000000", PAGE, digest="new"),
            ]
        ],
    )
    body = warc_record(b"<p>new</p>", truncated=True)
    web.add(f"{DATA}/crawl-data/file.warc.gz", httpx.Response(206, content=body))

    code, envelope = run("changes", "a.com", "--from", "2024", "--to", "20240310")

    assert code == 0
    result = envelope["result"]
    assert (result["captures"], result["different_digests"]) == (3, 2)
    old, new = result["versions"]
    assert (old["archive"], old["crawl"], old["truncated"]) == ("wayback", None, None)
    assert (new["archive"], new["crawl"], new["truncated"]) == (
        "commoncrawl",
        CRAWL,
        True,
    )
    assert any("only the start" in warning for warning in envelope["warnings"])


def test_a_limit_of_the_crawls_asks_for_a_shorter_period(web: FakeWeb) -> None:
    """The command has no `--resume`."""
    crawls = FakeCrawls.install(web)

    _code, envelope = run(
        "changes", "a.com", "--in", "commoncrawl", "--max-crawls", "1"
    )

    assert crawls.read() == ["CC-MAIN-2008-2009"]
    assert envelope["result"]["archives"]["commoncrawl"]["state"] == "more"
    assert "Give a shorter period with --from and --to" in envelope["warnings"][0]


def test_a_row_with_no_digest_is_its_own_version(web: FakeWeb) -> None:
    """The command cannot know that its content is equal to another one."""
    crawls = FakeCrawls.install(web)
    crawls.add(
        CRAWL,
        [[line("com,a)/", f"2024030{day}000000", PAGE, digest="") for day in (1, 2)]],
    )
    bodies = [warc_record(text) for text in (b"<p>1</p>", b"<p>2</p>")]
    web.add(
        f"{DATA}/crawl-data/file.warc.gz",
        *[httpx.Response(206, content=body) for body in bodies],
    )

    result = passed("changes", "a.com", "--in", "commoncrawl", "--crawl", CRAWL)

    assert result["different_digests"] == len(bodies)
    lines, _errors = lines_of_crawl(web, bodies)
    assert f"2024-03-01T00:00:00Z commoncrawl:{CRAWL}" in lines


def lines_of_crawl(web: FakeWeb, bodies: list[bytes]) -> tuple[list[str], str]:
    """Give the text of the same command."""
    web.add(
        f"{DATA}/crawl-data/file.warc.gz",
        *[httpx.Response(206, content=body) for body in bodies],
    )
    return text_of("changes", "a.com", "--in", "commoncrawl", "--crawl", CRAWL)


def test_a_file_that_is_not_text_gives_its_versions_and_no_download(
    web: FakeWeb,
) -> None:
    """The dates and the digests tell when a picture or a film changed."""
    times = add_captures(web, ["a", "b"], mime="video/mp4")

    result = passed("changes", "a.com", *ONLY)

    assert version_times(result) == times
    assert result["compared"] == 0
    assert all(version["path"] is None for version in result["versions"])
    assert web.to(PLAYBACK) == []


def test_an_address_with_no_capture_gives_no_versions(web: FakeWeb) -> None:
    """The text still says what the command asked."""
    web.add(CDX, wayback("cdx-empty"), wayback("cdx-empty"))

    result = passed("changes", "a.com", *ONLY)
    lines, _errors = text_of("changes", "a.com", *ONLY)

    assert result["versions"] == []
    assert lines == [
        "0 captures with status 200 of a.com, with 0 different digests.",
        "Wayback Machine: 0 captures, complete.",
        "Common Crawl: not asked.",
    ]


def test_a_capture_that_fails_is_left_out(web: FakeWeb) -> None:
    """The others are still compared.

    The test makes the 503 answers by hand, because the service gives them rarely.
    """
    failed = html_answer(503)
    missing = wayback("playback-no-capture")
    picture = httpx.Response(200, headers={"Content-Type": "image/png"}, content=b"x")
    times = add_captures(web, ["<p>1</p>", failed, missing, picture, "<p>2</p>"])

    code, envelope = run("changes", "a.com", *ONLY)

    assert code == 0
    assert version_times(envelope["result"]) == [times[0], times[4]]
    assert envelope["result"]["left_out"] == len(times) - 2
    warnings = envelope["warnings"]
    assert f"the capture at {times[1]} failed" in warnings[0]
    assert f"no body for the capture at {times[2]}" in warnings[1]
    assert f"the capture at {times[3]} is image/png, and not text" in warnings[2]


def test_an_error_page_of_a_crawl_with_no_status_is_left_out(web: FakeWeb) -> None:
    """Trap: two crawls of 2015 have no status in their index, but the record has it.

    The test makes the records by hand, because no recorded page is of these crawls.
    """
    crawls = FakeCrawls.install(web)
    crawl = "CC-MAIN-2015-06"
    times = ("20150201000000", "20150202000000")
    rows = [line("com,a)/", time, PAGE, mime="", status="") for time in times]
    crawls.add(crawl, [rows])
    page = warc_record(b"<p>page</p>")
    moved = warc_record(b"<p>Moved</p>", status="301 Moved")
    answers = [httpx.Response(206, content=body) for body in (page, moved)]
    web.add(f"{DATA}/crawl-data/file.warc.gz", *answers)

    code, envelope = run("changes", "a.com", "--in", "commoncrawl", "--crawl", crawl)

    assert code == 0
    assert version_times(envelope["result"]) == [iso(times[0])]
    assert envelope["result"]["left_out"] == 1
    assert f"at {iso(times[1])} has the status 301" in str(envelope["warnings"])
    assert len(list(Path("files").iterdir())) == 1


def test_the_longest_gap_counts_captures_with_no_difference(web: FakeWeb) -> None:
    """Trap: a page can change and change back, and only the gap tells about it.

    The test makes the pages by hand, because the recorded page did not change back.
    """
    times = add_captures(web, ["<p>A</p>", "<p>B</p>", "<p>A</p><!-- 1 -->"])

    result = passed("changes", "a.com", *ONLY, "--limit", "2")

    assert version_times(result) == [times[0]]
    assert result["longest_gap"] == {
        "since": times[0],
        "until": times[2],
    }


@pytest.mark.parametrize("good", [0, 1])
def test_a_rate_limit_stops_the_captures(web: FakeWeb, good: int) -> None:
    """The versions before it are the result, or the error when there is none.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    limited = httpx.Response(429, headers={"Retry-After": "900"})
    add_captures(web, [*["<p>1</p>"] * good, limited, "<p>2</p>"])

    code, envelope = run("changes", "a.com", *ONLY)

    assert len(web.to(PLAYBACK)) == good + 1
    if good:
        assert code == 0
        assert len(envelope["result"]["versions"]) == 1
        assert "429" in envelope["warnings"][0]
    else:
        assert code == RateLimitedError.exit_code


def test_a_list_that_fails_stops_the_command(web: FakeWeb) -> None:
    """There is nothing to compare."""
    web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run("changes", "a.com", *ONLY)

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "site_excluded"


def test_a_long_list_of_versions_goes_to_a_file(web: FakeWeb) -> None:
    """The envelope holds the first versions."""
    times = add_captures(web, [f"<p>{number}</p>" for number in range(30)])

    _code, envelope = run("changes", "a.com", *ONLY, "--limit", "30")

    assert len(envelope["result"]["versions"]) == EXAMPLES
    full = json.loads(Path(envelope["files"][-1]).read_text(encoding="utf-8"))
    assert version_times(full) == times


def test_the_links_of_a_page() -> None:
    """A frame, a player, an audio and a video are links, and a picture is not."""
    page = b"""
        <base href="/base/"><a href="one#part">1</a><a name="no">2</a>
        <map><area href="//b.com/map"></map><iframe src="frame"></iframe>
        <object data="o.swf"><param name="Movie" value="m.swf">
        <param name="quality" value="high"><embed src="e.swf"></object>
        <audio src="a.mp3"></audio><video><source src="v.mp4"></video>
        <img src="i.gif"><script src="s.js"></script>
        <a href="javascript:void(0)">3</a><a href="JavaScript:x()">3</a>
        <a href="http://[bad">4</a><a href="">5</a>
    """

    found = pages.links(page, "http://a.com/x/y", None)

    assert found == {
        "http://a.com/base/",
        "http://a.com/base/one",
        "http://b.com/map",
        "http://a.com/base/frame",
        "http://a.com/base/o.swf",
        "http://a.com/base/m.swf",
        "http://a.com/base/e.swf",
        "http://a.com/base/a.mp3",
        "http://a.com/base/v.mp4",
    }


def test_the_links_of_a_page_with_no_base_or_a_bad_one() -> None:
    """The address of the page is then the start of each link."""
    assert pages.links(b"<a href=b>", "http://a.com/x/", None) == {"http://a.com/x/b"}
    bad = b"<base href='http://[bad'><a href=b>"
    assert pages.links(bad, "http://a.com/x/", None) == {"http://a.com/x/b"}


FRENCH = "<p>Été à la plage, déjà vu</p>".encode("cp1252")
IN_UTF_8 = "<p>café</p>".encode()
FRENCH_AS_READ = pages.page_text(FRENCH, "text/html", None)


def raw_page(body: bytes) -> httpx.Response:
    """Give a page whose header names no charset, as an old server does."""
    return httpx.Response(200, content=body, headers={"Content-Type": "text/html"})


@pytest.mark.parametrize("between", [[], [b"<p>plain</p>"]], ids=["next", "later"])
def test_a_page_with_no_charset_has_no_false_change(
    web: FakeWeb, between: list[bytes]
) -> None:
    """Trap: detection gives another charset when a line comes to the same text.

    A page of ASCII between the two does not tell its charset.
    """
    more = FRENCH + b"<p>The lost episodes</p>"
    assert pages.charset_of(FRENCH, "text/html") != pages.charset_of(more, "text/html")
    add_captures(web, [raw_page(body) for body in (FRENCH, *between, more)])

    first, *_plain, last = passed("changes", "a.com", *ONLY)["versions"]

    assert first["path"] is not None
    if between:
        text = Path(last["diff_path"]).read_text(encoding="utf-8")
        [line] = [line for line in text.splitlines() if "plage" in line]
        assert line == f"+ {FRENCH_AS_READ}"
    else:
        assert last["lines_added"] == {"count": 1, "examples": ["The lost episodes"]}
        assert last["lines_removed"]["count"] == 0


@pytest.mark.parametrize(
    ("before", "after", "line"),
    [(FRENCH, IN_UTF_8, "café"), (IN_UTF_8, FRENCH, "plage")],
    ids=["to UTF-8", "from UTF-8"],
)
def test_a_page_can_change_its_charset(
    web: FakeWeb, before: bytes, after: bytes, line: str
) -> None:
    """The earlier charset applies only when UTF-8 does not decode the page."""
    add_captures(web, [raw_page(before), raw_page(after)])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    [added] = last["lines_added"]["examples"]
    assert line in added
    assert "Ã" not in added


def test_the_first_capture_also_gets_utf_8_first(web: FakeWeb) -> None:
    """Trap: the bytes of one soft hyphen are also two characters of windows-1252."""
    text = "Kinder\N{SOFT HYPHEN}programm"
    before = f"<p>{text}</p>".encode()
    add_captures(web, [raw_page(before), raw_page(b"<p>news of the day</p>")])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    assert last["lines_removed"]["examples"] == [text]


@pytest.mark.parametrize("place", ["header", "page"])
def test_a_declared_charset_wins_over_the_earlier_one(web: FakeWeb, place: str) -> None:
    """The charset of the capture before it also decodes these bytes, to noise."""
    page = "<p>Привет</p>"
    kind = "text/html"
    if place == "header":
        kind += "; charset=windows-1251"
    else:
        page = f'<meta charset="windows-1251">{page}'
    body = page.encode("windows-1251")
    declared = httpx.Response(200, content=body, headers={"Content-Type": kind})
    add_captures(web, [raw_page(FRENCH), declared])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    assert last["lines_added"]["examples"] == ["Привет"]


def test_a_byte_order_mark_declares_the_charset(web: FakeWeb) -> None:
    """The charset of the capture before it also decodes these bytes, to noise."""
    marked = "<p>Été à la mer</p>".encode("utf-16")
    add_captures(web, [raw_page(FRENCH), raw_page(marked)])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    assert last["lines_added"]["examples"] == ["Été à la mer"]


JAPANESE = "日本のアニメ番組の一覧です。昔のテレビ番組を探しています。"


@pytest.mark.parametrize(
    ("before", "content_type", "body", "line"),
    [
        (
            "<p>été</p>".encode("latin-1"),
            "text/html; charset=iso-8859-1",
            f"<p>{JAPANESE}</p>".encode("shift_jis"),
            JAPANESE,
        ),
        (
            "<p>été</p>".encode("utf-16"),
            "text/html",
            "<p>Été à la mer </p>".encode("cp1252"),
            None,
        ),
    ],
    ids=["ISO-8859-1", "UTF-16"],
)
def test_a_charset_that_decodes_each_page_does_not_make_noise(
    web: FakeWeb, before: bytes, content_type: str, body: bytes, line: str | None
) -> None:
    """The next page is in another charset, and detection reads it."""
    first = httpx.Response(200, content=before, headers={"Content-Type": content_type})
    add_captures(web, [first, raw_page(body)])

    _first, last = passed("changes", "a.com", *ONLY)["versions"]

    expected = line or pages.page_text(body, "text/html", None)
    assert last["lines_added"]["examples"] == [expected]


@pytest.mark.parametrize("bad", [b"", b"\xff"], ids=["cut", "damaged"])
def test_a_body_that_ends_in_a_character(web: FakeWeb, bad: bytes) -> None:
    """Common Crawl cuts a long body at a fixed number of bytes.

    A damaged body is not UTF-8, and the command reads it with detection.
    """
    crawls = FakeCrawls.install(web)
    crawls.add(
        CRAWL,
        [
            [
                line("com,a)/", f"2024030{day}000000", PAGE, digest=f"D{day}")
                for day in (1, 2)
            ]
        ],
    )
    whole = "<p>Été à la mer</p><p>".encode()
    cut = whole + bad + "é".encode()[:1]
    records = [warc_record(whole), warc_record(cut, truncated=True)]
    web.add(
        f"{DATA}/crawl-data/file.warc.gz",
        *[httpx.Response(206, content=record) for record in records],
    )

    result = passed("changes", "a.com", "--in", "commoncrawl", "--crawl", CRAWL)

    assert result["no_difference"] == (0 if bad else 1)
