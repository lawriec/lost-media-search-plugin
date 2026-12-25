"""`lmt archive get` with Common Crawl: one record, in ARC or WARC, and its text."""

import gzip
import io
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import RateLimitedError, ServiceFailedError
from lost_media_toolkit.models.timestamps import iso
from warcio.statusandheaders import StatusAndHeaders
from warcio.warcwriter import WARCWriter

from tests.toolkit.commands.archive_run import (
    AVAILABLE,
    CDX,
    PLAYBACK,
    passed,
    read,
    reasons,
    run,
    text_of,
    wayback,
)
from tests.toolkit.fake_crawls import DATA, FakeCrawls, Line, line
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorded import answer
from tests.toolkit.recorders.common_crawl import (
    GNU,
    GNU_RECORD,
    GNU_TIME,
    OLD,
    WARC_CRAWL,
    WARC_RECORD,
    WARC_TIME,
)

ONLY = ("--in", "commoncrawl")
KEY = "org,gnu)/home.fr.html"
NEXT = "CC-MAIN-2009-2010"
WARC_HEAD = b"WARC/"


def body_of(name: str) -> bytes:
    """Give the HTTP body of a recorded record, without the code of the toolkit.

    An ARC record gives its length at the end of its first line, and a WARC
    record gives it in its Content-Length header.
    """
    data = gzip.decompress(answer(f"common-crawl/{name}").content)
    if data.startswith(WARC_HEAD):
        head, rest = data.split(b"\r\n\r\n", 1)
        fields = dict(line.split(b": ", 1) for line in head.split(b"\r\n")[1:])
        block = rest[: int(fields[b"Content-Length"])]
    else:
        head, rest = data.split(b"\n", 1)
        block = rest[: int(head.split()[-1])]
    return block.split(b"\r\n\r\n", 1)[1]


def place(record: tuple[str, int, int]) -> dict[str, str]:
    """Give the fields of an index line for the place of a record."""
    filename, offset, length = record
    return {"filename": filename, "offset": str(offset), "length": str(length)}


def gnu(timestamp: str, record: tuple[str, int, int], **fields: str) -> Line:
    """Give a line of the index for the GNU page."""
    return line(KEY, timestamp, f"http://{GNU}", **place(record), **fields)


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host with the recorded records of the GNU page."""
    fake = FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state"))
    other = ("other.arc.gz", 0, 9)
    fake.add(OLD, [[gnu("20080704065823", other), gnu(GNU_TIME, GNU_RECORD)]])
    fake.add(WARC_CRAWL, [[gnu(WARC_TIME, WARC_RECORD)]])
    fake.web.add(f"{DATA}/{GNU_RECORD[0]}", answer("common-crawl/record-gnu"))
    fake.web.add(f"{DATA}/{WARC_RECORD[0]}", answer("common-crawl/record-gnu-2016"))
    return fake


def warc_record(
    body: bytes,
    content_type: str = "text/html",
    *,
    truncated: bool = False,
    status: str = "200 OK",
    extra: list[tuple[str, str]] | None = None,
) -> bytes:
    """Give one gzipped WARC response record, as one member of a crawl file."""
    buffer = io.BytesIO()
    writer = WARCWriter(buffer, gzip=True)
    headers = StatusAndHeaders(
        status,
        [("Content-Type", content_type), *(extra or [])],
        protocol="HTTP/1.1",
    )
    warc_headers = {"WARC-Truncated": "length"} if truncated else None
    record = writer.create_warc_record(
        f"http://{GNU}",
        "response",
        payload=io.BytesIO(body),
        http_headers=headers,
        warc_headers_dict=warc_headers,
    )
    writer.write_record(record)
    return buffer.getvalue()


def give(crawls: FakeCrawls, record: bytes) -> None:
    """Give another record in place of the recorded one of 2016."""
    crawls.web.routes[f"{DATA}/{WARC_RECORD[0]}"] = [
        httpx.Response(206, content=record)
    ]


def test_get_writes_the_body_of_an_old_arc_record(crawls: FakeCrawls) -> None:
    """Trap: records of 2008 to 2012 are ARC records, not WARC records."""
    result = passed("get", GNU, *ONLY, "--at", "200811", "--text")

    path = Path(result["path"])
    assert path.read_bytes() == body_of("record-gnu")
    assert path.suffix == ".html"
    assert "-commoncrawl-" in path.name
    text = Path(result["text_path"]).read_text(encoding="utf-8")
    assert text.startswith("Le système d'exploitation GNU\n")
    assert "Qu'est-ce qu'un logiciel libre ?" in text
    expected = {
        "archive": "commoncrawl",
        "requested": "2008-11",
        "timestamp": iso(GNU_TIME),
        "url": f"http://{GNU}",
        "status": 200,
        "mime": "text/html",
        "charset": "utf-8",
        "size": len(body_of("record-gnu")),
        "truncated": False,
        "crawl": OLD,
        "format": "arc",
    }
    assert {key: result[key] for key in expected} == expected
    assert crawls.web.to(AVAILABLE) == []


def test_the_record_comes_with_a_range_request_to_the_https_host(
    crawls: FakeCrawls,
) -> None:
    """Trap: anonymous S3 gives 403, so the data comes from data.commoncrawl.org."""
    filename, offset, length = GNU_RECORD

    passed("get", GNU, *ONLY, "--at", GNU_TIME)

    [request] = crawls.web.to(f"{DATA}/{filename}")
    assert request.url.scheme == "https"
    assert request.headers["Range"] == f"bytes={offset}-{offset + length - 1}"


def test_get_reads_a_warc_record(crawls: FakeCrawls) -> None:
    """A record of a later crawl is WARC, and --crawl selects the crawl."""
    result = passed("get", GNU, *ONLY, "--at", "2016", "--crawl", WARC_CRAWL)

    assert result["format"] == "warc"
    assert result["timestamp"] == iso(WARC_TIME)
    assert Path(result["path"]).read_bytes() == body_of("record-gnu-2016")
    assert crawls.read() == [WARC_CRAWL]


def test_get_takes_the_capture_nearest_to_the_timestamp(crawls: FakeCrawls) -> None:
    """The capture of 20081120 is 50 days after the time, and the other one 89 before.

    The year of the time selects the crawls, and the warning gives the distance.
    """
    _code, envelope = run("get", GNU, *ONLY, "--at", "20081001")

    assert envelope["result"]["timestamp"] == iso(GNU_TIME)
    assert crawls.read() == [OLD]
    assert "the distance is 49 days" in envelope["warnings"][0]


def test_a_capture_inside_the_period_is_nearer_than_one_before_it(
    crawls: FakeCrawls,
) -> None:
    """A crawl can go over the end of a year."""
    crawls.add(
        OLD,
        [
            [
                gnu("20081231235959", ("other.arc.gz", 0, 9)),
                gnu("20090105000000", GNU_RECORD),
            ]
        ],
    )

    result = passed("get", GNU, *ONLY, "--at", "2009")

    assert result["timestamp"] == "2009-01-05T00:00:00Z"


def test_a_full_timestamp_reads_only_the_crawls_that_hold_it(
    crawls: FakeCrawls,
) -> None:
    """A year can have 12 crawls, and one search costs some requests."""
    passed("get", GNU, *ONLY, "--at", WARC_TIME)

    assert crawls.read() == [WARC_CRAWL]


def test_latest_starts_with_the_newest_crawl_and_stops_at_a_capture(
    crawls: FakeCrawls,
) -> None:
    """A capture with no body, such as a revisit, does not count."""
    newest, second, third = newest_crawls(3)
    crawls.add(newest, [[gnu("20260101000000", GNU_RECORD, mime="warc/revisit")]])
    crawls.add(
        second,
        [[gnu("20250101000000", ("other", 0, 9)), gnu("20250102000000", GNU_RECORD)]],
    )

    result = passed("get", GNU, *ONLY)

    assert result["requested"] == "latest"
    assert result["timestamp"] == "2025-01-02T00:00:00Z"
    assert crawls.read() == [newest, second]
    assert third not in read(result)
    assert result["archives"]["commoncrawl"]["state"] == "complete"


def newest_crawls(number: int) -> list[str]:
    """Give the IDs of the newest crawls in the recorded list."""
    crawls = answer("common-crawl/collinfo").json()
    ordered = sorted(crawls, key=lambda crawl: crawl["from"], reverse=True)
    return [crawl["id"] for crawl in ordered[:number]]


def test_latest_reads_at_most_12_crawls(crawls: FakeCrawls) -> None:
    """The result names the crawls that the command did not read."""
    result = passed("get", "never.example", *ONLY)

    assert result["path"] is None
    assert crawls.read() == newest_crawls(12)
    assert result["archives"]["commoncrawl"]["state"] == "more"
    assert reasons(result)[OLD] == "later"


def test_the_charset_of_the_header_decodes_the_text(crawls: FakeCrawls) -> None:
    """Trap: an old page can be in windows-1252, and its header names the charset.

    The test makes the record by hand, because no recorded page gives a charset in
    its header.
    """
    page = b"<html><body><p>r\xe9sum\xe9 \x93quoted\x94</p></body></html>"
    give(crawls, warc_record(page, "text/html; charset=windows-1252"))

    result = passed("get", GNU, *ONLY, "--at", WARC_TIME, "--text")

    assert result["charset"] == "windows-1252"
    text = Path(result["text_path"]).read_text(encoding="utf-8")
    assert text == "résumé \u201cquoted\u201d\n"


def test_a_binary_body_goes_to_a_file_with_no_text(crawls: FakeCrawls) -> None:
    """Trap: a binary body is not decoded and not printed.

    The test makes the image record by hand, because the crawls hold few images.
    """
    image = b"\xff\xd8\xff\xe0QXJPEGBODY"
    give(crawls, warc_record(image, "image/jpeg"))

    lines, errors = text_of("get", GNU, *ONLY, "--at", WARC_TIME, "--text")

    path = Path(lines[1])
    assert path.suffix == ".jpg"
    assert path.read_bytes() == image
    assert "QXJPEGBODY" not in "".join(lines)
    assert "no text" in errors


def test_a_truncated_record_is_reported(crawls: FakeCrawls) -> None:
    """Trap: the crawler can keep only the start of a large body.

    The test makes the truncated record by hand, because a real one is large.
    """
    give(crawls, warc_record(b"<p>start", truncated=True))

    _code, envelope = run("get", GNU, *ONLY, "--at", WARC_TIME)

    assert envelope["result"]["truncated"] is True
    assert "only the start" in str(envelope["warnings"])


def test_a_body_shorter_than_its_length_header_is_truncated(
    crawls: FakeCrawls,
) -> None:
    """An ARC record has no truncation field, so the length header tells it.

    The test makes the short record by hand, because the crawls hold it rarely.
    """
    response = b"HTTP/1.0 200 OK\r\nContent-Length: 500\r\n\r\n<p>start"
    header = f"http://{GNU} 10.0.0.1 {GNU_TIME} text/html {len(response)}\n"
    give(crawls, gzip.compress(header.encode() + response))

    assert passed("get", GNU, *ONLY, "--at", WARC_TIME)["truncated"] is True


@pytest.mark.parametrize(
    "record",
    [b"not gzip", gzip.compress(b"not a record"), gzip.compress(b"")],
)
def test_a_damaged_record_stops_with_exit_code_4(
    crawls: FakeCrawls, record: bytes
) -> None:
    """The command does not give a body that it cannot read.

    The test makes the damaged records by hand, because the service gives them rarely.
    """
    give(crawls, record)

    code, envelope = run("get", GNU, *ONLY, "--at", WARC_TIME)

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "bad_answer"
    assert not any(Path("files").iterdir())


def test_a_page_with_no_capture_gives_an_empty_result(crawls: FakeCrawls) -> None:
    """The result is never null, and it tells what the command asked."""
    code, envelope = run("get", "never.example", *ONLY, "--at", "2008")
    lines, _errors = text_of("get", "never.example", *ONLY, "--at", "2008")

    assert code == 0
    assert envelope["summary"] == "no capture of never.example"
    assert envelope["result"]["path"] is None
    assert read(envelope["result"]) == [OLD]
    assert lines == [
        "no capture of never.example.",
        "Wayback Machine: not asked.",
        "Common Crawl: 0 captures, complete. Crawls: 1 read (2008).",
    ]
    assert crawls.read() == [OLD]


def test_a_year_with_no_crawl_gives_no_capture(crawls: FakeCrawls) -> None:
    """Common Crawl has no crawl of 2011, and that is not an error."""
    code, envelope = run("get", GNU, *ONLY, "--at", "2011")

    assert code == 0
    assert envelope["result"]["path"] is None
    assert envelope["warnings"] == ["Common Crawl has no crawl of 2011."]
    assert crawls.parts == []


def test_out_writes_the_record_to_the_given_path(
    crawls: FakeCrawls, tmp_path: Path
) -> None:
    """The user can name the file, and the text goes next to it."""
    assert crawls.crawls
    out = tmp_path / "gnu.html"

    result = passed("get", GNU, *ONLY, "--at", GNU_TIME, "--text", "--out", str(out))

    assert out.read_bytes() == body_of("record-gnu")
    assert result["text_path"] == str(tmp_path / "gnu.html.txt")


def test_the_wayback_machine_comes_first(crawls: FakeCrawls) -> None:
    """With a capture in the period, Common Crawl gets no request."""
    crawls.web.add(AVAILABLE, wayback("available"))
    crawls.web.add(PLAYBACK, wayback("playback-page"))

    result = passed("get", "example.com", "--at", "20050601")

    assert result["archive"] == "wayback"
    assert result["archives"]["commoncrawl"]["state"] == "not_asked"
    assert crawls.parts == []


def add_far_capture(crawls: FakeCrawls) -> None:
    """Make the Wayback Machine give only its capture of 2005-06-01."""
    crawls.web.add(AVAILABLE, wayback("available"))
    crawls.web.add(CDX, wayback("cdx-closest"))
    crawls.web.add(PLAYBACK, wayback("playback-page"))


def test_the_nearer_capture_of_the_two_archives_is_the_result(
    crawls: FakeCrawls,
) -> None:
    """A warning names the archive when it is Common Crawl."""
    add_far_capture(crawls)

    _code, envelope = run("get", GNU, "--at", "200811")

    assert envelope["result"]["archive"] == "commoncrawl"
    assert envelope["result"]["timestamp"] == iso(GNU_TIME)
    assert envelope["warnings"] == ["the capture is from Common Crawl."]


@pytest.mark.parametrize("page", ["none", "far"])
def test_the_capture_of_the_wayback_machine_stays_when_it_is_nearer(
    crawls: FakeCrawls, page: str
) -> None:
    """Common Crawl has no capture, or one that is not nearer."""
    add_far_capture(crawls)
    if page == "none":
        crawls.add(OLD, [[line("org,other)/", GNU_TIME)]])
    else:
        crawls.add(OLD, [[gnu("20090109000000", GNU_RECORD)]])

    _code, envelope = run(
        "get", GNU, "--at", "20080101" if page == "none" else "200601"
    )

    result = envelope["result"]
    assert result["archive"] == "wayback"
    assert result["archives"]["commoncrawl"]["state"] == "complete"
    assert "is not at the requested time" in envelope["warnings"][-1]


def test_a_record_that_fails_leaves_the_capture_of_the_wayback_machine(
    crawls: FakeCrawls,
) -> None:
    """The farther capture is better than an error.

    The test makes the damaged record by hand, because the service gives it rarely.
    """
    add_far_capture(crawls)
    crawls.web.routes[f"{DATA}/{GNU_RECORD[0]}"] = [httpx.Response(206, content=b"x")]

    code, envelope = run("get", GNU, "--at", "200811")

    assert code == 0
    assert envelope["result"]["archive"] == "wayback"
    assert f"the record at {iso(GNU_TIME)} failed" in envelope["warnings"][0]


def test_common_crawl_answers_for_an_excluded_site(crawls: FakeCrawls) -> None:
    """The state of the Wayback Machine is in the result, with a warning."""
    crawls.web.add(AVAILABLE, wayback("available-excluded"))
    crawls.web.add(CDX, wayback("cdx-excluded"))

    code, envelope = run("get", GNU, "--at", "200811")

    assert code == 0
    assert envelope["result"]["archive"] == "commoncrawl"
    assert envelope["result"]["archives"]["wayback"]["state"] == "excluded"
    assert envelope["warnings"][0].startswith("Wayback Machine: ")


def test_when_the_two_archives_fail_the_error_names_each_one(
    crawls: FakeCrawls,
) -> None:
    """The test makes the refusal by hand, because a recording must not cause one."""
    crawls.web.add(AVAILABLE, wayback("available-excluded"))
    crawls.web.add(CDX, wayback("cdx-excluded"))
    crawls.web.serve(DATA, lambda _request: httpx.Response(403))

    code, envelope = run("get", GNU, "--at", "200811")

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "each_archive_failed"


def test_a_refusal_after_a_capture_still_gives_the_capture(crawls: FakeCrawls) -> None:
    """The nearest capture of the crawls that answered is the result.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    crawls.web.serve(
        DATA,
        lambda request: (
            html_answer(403) if NEXT in request.url.path else crawls.handle(request)
        ),
    )

    code, envelope = run("get", GNU, *ONLY, "--at", "2009")

    assert code == 0
    assert envelope["result"]["timestamp"] == iso(GNU_TIME)
    assert envelope["result"]["archives"]["commoncrawl"]["state"] == "stopped"
    assert reasons(envelope["result"]) == {NEXT: "refused"}
    assert "gave 403" in envelope["warnings"][0]


def test_a_refusal_with_no_capture_before_it_is_an_error(crawls: FakeCrawls) -> None:
    """The command cannot say that there is no capture.

    The test makes the refusal by hand, because a recording must not cause one.
    """
    crawls.add(OLD, [[line("org,other)/", GNU_TIME)]])
    crawls.web.serve(
        DATA,
        lambda request: (
            html_answer(403) if NEXT in request.url.path else crawls.handle(request)
        ),
    )

    code, envelope = run("get", GNU, *ONLY, "--at", "2009")

    assert code == RateLimitedError.exit_code
    assert envelope["error"]["code"] == "rate_limited"


@pytest.mark.parametrize("command", [("get",), ("changes",)])
def test_only_damaged_crawls_is_an_error_when_there_is_no_next_part(
    crawls: FakeCrawls, command: tuple[str]
) -> None:
    """These two commands have no --resume, so "no capture" is not true.

    The test makes the 404 answers by hand, because no recorded crawl has them.
    """
    crawls.web.serve(DATA, lambda _request: httpx.Response(404))

    code, envelope = run(*command, GNU, *ONLY)

    assert code == ServiceFailedError.exit_code
    assert envelope["error"]["code"] == "each_crawl_failed"


@pytest.mark.parametrize(("at", "moved_at"), [("2008", "0101"), ("latest", "1231")])
def test_the_page_comes_before_its_redirect_of_the_same_period(
    crawls: FakeCrawls, at: str, moved_at: str
) -> None:
    """A redirect to https has the same key as the page, and it has no text."""
    other = ("other.arc.gz", 0, 9)
    moved = gnu(f"2008{moved_at}000000", other, status="301", redirect=f"https://{GNU}")
    crawls.add(OLD, [[moved, gnu(GNU_TIME, GNU_RECORD)]])

    found = passed("get", GNU, *ONLY, "--at", at, "--crawl", OLD)

    assert found["timestamp"] == iso(GNU_TIME)


def test_a_redirect_names_its_target(crawls: FakeCrawls) -> None:
    """The file is not the page that the agent wants."""
    target = f"https://{GNU}"
    crawls.add(OLD, [[gnu(GNU_TIME, GNU_RECORD, status="301", redirect=target)]])

    _code, envelope = run("get", GNU, *ONLY, "--at", GNU_TIME)

    assert f"is a redirect to {target}" in envelope["warnings"][0]
