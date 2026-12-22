"""The command `lmt commoncrawl --get`: one record, in ARC or WARC, and its text."""

import gzip
import io
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from warcio.statusandheaders import StatusAndHeaders
from warcio.warcwriter import WARCWriter

from tests.toolkit.commands.test_commoncrawl import (
    INDEX,
    MIDDLE,
    add_gnu,
    common_crawl,
    index,
    no_captures,
    one_page,
    result_of,
    run,
)
from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.recorders.common_crawl import (
    GNU,
    GNU_RECORD,
    GNU_TIME,
    NO_PAGE,
    OLD,
    WARC_CRAWL,
    WARC_TIME,
)

COLLINFO = "index.commoncrawl.org/collinfo.json"
DATA = "data.commoncrawl.org/"
WARC_HEAD = b"WARC/"


def body_of(name: str) -> bytes:
    """Give the HTTP body of a recorded record, without the code of the toolkit.

    An ARC record gives its length at the end of its first line, and a WARC
    record gives it in its Content-Length header.
    """
    data = gzip.decompress(common_crawl(name).content)
    if data.startswith(WARC_HEAD):
        head, rest = data.split(b"\r\n\r\n", 1)
        fields = dict(line.split(b": ", 1) for line in head.split(b"\r\n")[1:])
        block = rest[: int(fields[b"Content-Length"])]
    else:
        head, rest = data.split(b"\n", 1)
        block = rest[: int(head.split()[-1])]
    return block.split(b"\r\n\r\n", 1)[1]


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with the recorded list of crawls."""
    fake = FakeWeb.install(monkeypatch, tmp_path / "state")
    fake.add(COLLINFO, common_crawl("collinfo"))
    return fake


def add_record(web: FakeWeb) -> None:
    """Add the captures of the GNU page in 2008, and the ARC record of 20081120."""
    add_gnu(web, OLD)
    web.add(DATA, common_crawl("record-gnu"))


def warc_record(
    body: bytes,
    content_type: str = "text/html",
    *,
    truncated: bool = False,
    extra: list[tuple[str, str]] | None = None,
) -> bytes:
    """Give one gzipped WARC response record, as one member of a crawl file."""
    buffer = io.BytesIO()
    writer = WARCWriter(buffer, gzip=True)
    headers = StatusAndHeaders(
        "200 OK",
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


def ranged(record: bytes) -> httpx.Response:
    """Give the answer of a Range request."""
    return httpx.Response(206, content=record)


def test_get_writes_the_body_of_an_old_arc_record(web: FakeWeb) -> None:
    """Trap: records of 2008 to 2012 are ARC records, not WARC records."""
    add_record(web)

    code, envelope = run(GNU, "--get", "200811", "--text")

    assert code == 0
    result = result_of(envelope)
    path = Path(str(result["path"]))
    assert path.read_bytes() == body_of("record-gnu")
    assert path.suffix == ".html"
    text = Path(str(result["text_path"])).read_text(encoding="utf-8")
    assert text.startswith("Le système d'exploitation GNU\n")
    assert "Qu'est-ce qu'un logiciel libre ?" in text
    assert {key: result[key] for key in ("crawl", "format", "status", "mime")} == {
        "crawl": OLD,
        "format": "arc",
        "status": 200,
        "mime": "text/html",
    }
    assert result["timestamp"] == GNU_TIME
    assert result["charset"] == "utf-8"
    assert result["length"] == len(body_of("record-gnu"))
    assert result["truncated"] is False


def test_the_record_comes_with_a_range_request_to_the_https_host(
    web: FakeWeb,
) -> None:
    """Trap: anonymous S3 gives 403, so the data comes from data.commoncrawl.org."""
    add_record(web)
    filename, offset, length = GNU_RECORD

    run(GNU, "--get", GNU_TIME)

    request = web.to(DATA)[0]
    assert request.url == httpx.URL(f"https://data.commoncrawl.org/{filename}")
    assert request.headers["Range"] == f"bytes={offset}-{offset + length - 1}"
    assert ("data.commoncrawl.org", 0.5) in web.paced


def test_get_reads_a_warc_record(web: FakeWeb) -> None:
    """A record of a later crawl is WARC."""
    web.add(index(WARC_CRAWL), one_page(), common_crawl("index-gnu-2016"))
    web.add(DATA, common_crawl("record-gnu-2016"))

    _code, envelope = run(GNU, "--get", "2016", "--crawl", WARC_CRAWL)

    result = result_of(envelope)
    assert result["format"] == "warc"
    assert result["timestamp"] == WARC_TIME
    assert Path(str(result["path"])).read_bytes() == body_of("record-gnu-2016")


def test_get_takes_the_capture_nearest_to_the_timestamp(web: FakeWeb) -> None:
    """Of the captures in the crawls of that year, the nearest one comes back.

    The capture of 20081120 is 50 days after the time, and the capture of
    20080704 is 89 days before it.
    """
    add_record(web)

    _code, envelope = run(GNU, "--get", "20081001")

    assert result_of(envelope)["timestamp"] == GNU_TIME
    assert web.to(index(MIDDLE)) == []


def test_get_searches_only_the_named_crawl(web: FakeWeb) -> None:
    """With --crawl, no other crawl gets a query."""
    add_record(web)

    _code, envelope = run(GNU, "--get", "2009", "--crawl", OLD)

    assert result_of(envelope)["crawl"] == OLD
    assert web.to(index(MIDDLE)) == []


def test_the_charset_of_the_header_decodes_the_text(web: FakeWeb) -> None:
    """Trap: an old page can be in windows-1252, and its header names the charset.

    The test makes the record by hand, because no recorded page gives a charset in
    its header.
    """
    page = b"<html><body><p>r\xe9sum\xe9 \x93quoted\x94</p></body></html>"
    web.add(index(WARC_CRAWL), one_page(), common_crawl("index-gnu-2016"))
    web.add(DATA, ranged(warc_record(page, "text/html; charset=windows-1252")))

    _code, envelope = run(GNU, "--get", "2016", "--crawl", WARC_CRAWL, "--text")

    result = result_of(envelope)
    assert result["charset"] == "windows-1252"
    text = Path(str(result["text_path"])).read_text(encoding="utf-8")
    assert text == "résumé \u201cquoted\u201d\n"


def test_a_binary_body_goes_to_a_file_with_no_text(web: FakeWeb) -> None:
    """Trap: a binary body is not decoded and not printed.

    The test makes the image record by hand, because the crawls hold few images.
    """
    image = b"\xff\xd8\xff\xe0QXJPEGBODY"
    web.add(index(WARC_CRAWL), one_page(), common_crawl("index-gnu-2016"))
    web.add(DATA, ranged(warc_record(image, "image/jpeg")))

    result = CliRunner().invoke(
        main, ["commoncrawl", GNU, "--get", "2016", "--crawl", WARC_CRAWL, "--text"]
    )

    assert result.exit_code == 0
    path = Path(result.stdout.splitlines()[1])
    assert path.suffix == ".jpg"
    assert path.read_bytes() == image
    assert "QXJPEGBODY" not in result.stdout
    assert "no text" in result.stderr


def test_a_truncated_record_is_reported(web: FakeWeb) -> None:
    """Trap: the crawler can keep only the start of a large body.

    The test makes the truncated record by hand, because a real one is large.
    """
    web.add(index(WARC_CRAWL), one_page(), common_crawl("index-gnu-2016"))
    web.add(DATA, ranged(warc_record(b"<p>start", truncated=True)))

    _code, envelope = run(GNU, "--get", "2016", "--crawl", WARC_CRAWL)

    assert result_of(envelope)["truncated"] is True
    assert "only the start" in str(envelope["warnings"])


def test_a_body_shorter_than_its_length_header_is_truncated(web: FakeWeb) -> None:
    """An ARC record has no truncation field, so the length header tells it.

    The test makes the short record by hand, because the crawls hold it rarely.
    """
    add_gnu(web, OLD)
    response = b"HTTP/1.0 200 OK\r\nContent-Length: 500\r\n\r\n<p>start"
    header = f"http://{GNU} 10.0.0.1 {GNU_TIME} text/html {len(response)}\n"
    web.add(DATA, ranged(gzip.compress(header.encode() + response)))

    _code, envelope = run(GNU, "--get", "2008")

    assert result_of(envelope)["truncated"] is True


def test_a_page_with_no_capture_gives_an_empty_result(web: FakeWeb) -> None:
    """No capture in the crawls of that year is not an error."""
    web.add(index(OLD), no_captures())

    code, envelope = run(NO_PAGE, "--get", "2008")

    assert code == 0
    assert envelope["result"] is None
    assert envelope["summary"] == f"no capture of {NO_PAGE} in 1 crawl"
    assert web.to(DATA) == []


def test_when_each_crawl_of_the_year_fails_the_exit_code_is_4(web: FakeWeb) -> None:
    """With no answer, the command cannot say that there is no capture.

    The test makes the 504 answers by hand, because the service gives them at random.
    """
    web.add(index(OLD), *[html_answer(504)] * 5)

    code, _envelope = run(GNU, "--get", "2008")

    assert code == ServiceFailedError.exit_code


@pytest.mark.parametrize(
    "record",
    [b"not gzip", gzip.compress(b"not a record"), gzip.compress(b"")],
)
def test_a_damaged_record_stops_with_exit_code_4(web: FakeWeb, record: bytes) -> None:
    """The command does not give a body that it cannot read.

    The test makes the damaged records by hand, because the service gives them rarely.
    """
    add_gnu(web, OLD)
    web.add(DATA, ranged(record))

    code, envelope = run(GNU, "--get", "2008")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "bad_answer"


def test_a_date_that_does_not_exist_is_a_usage_error(web: FakeWeb) -> None:
    """Month 13 is not a time."""
    code, _envelope = run(GNU, "--get", "20081301")

    assert code == InvalidInputError.exit_code
    assert web.requests == []


def test_out_writes_the_record_to_the_given_path(web: FakeWeb, tmp_path: Path) -> None:
    """The user can name the file, and the text goes next to it."""
    add_record(web)
    out = tmp_path / "gnu.html"

    _code, envelope = run(GNU, "--get", GNU_TIME, "--text", "--out", str(out))

    assert out.read_bytes() == body_of("record-gnu")
    assert result_of(envelope)["text_path"] == str(tmp_path / "gnu.html.txt")


def test_a_year_with_no_crawl_gives_no_capture(web: FakeWeb) -> None:
    """Common Crawl has no crawl of 2011, and that is not an error."""
    code, envelope = run(GNU, "--get", "2011")

    assert code == 0
    assert envelope["result"] is None
    assert "no crawl" in str(envelope["warnings"])
    assert web.to(INDEX + "CC") == []
