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

from tests.commands.test_commoncrawl import (
    MIDDLE,
    NEW,
    OLD,
    collinfo,
    index,
    line,
    lines,
    no_captures,
    result_of,
    run,
)
from tests.fake_web import FakeWeb, html_answer

COLLINFO = "index.commoncrawl.org/collinfo.json"
DATA = "data.commoncrawl.org/"
GEOCITIES = "http://www.geocities.com/Area51/"
OLD_PAGE = b"<html><body><h1>Area 51</h1><p>r\xe9sum\xe9 \x93news\x94</p></body></html>"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with the list of crawls."""
    fake = FakeWeb.install(monkeypatch, tmp_path / "state")
    fake.add(COLLINFO, collinfo())
    return fake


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
        "http://vine.co/",
        "response",
        payload=io.BytesIO(body),
        http_headers=headers,
        warc_headers_dict=warc_headers,
    )
    writer.write_record(record)
    return buffer.getvalue()


def arc_record(body: bytes, content_type: str = "text/html") -> bytes:
    """Give one gzipped ARC record, as the crawls of 2008 to 2012 hold them."""
    response = (
        b"HTTP/1.0 200 OK\r\nContent-Type: "
        + content_type.encode()
        + b"\r\n\r\n"
        + body
    )
    header = f"{GEOCITIES} 10.0.0.1 20080601000000 text/html {len(response)}\n"
    return gzip.compress(header.encode() + response)


def ranged(record: bytes) -> httpx.Response:
    """Give the answer of a Range request."""
    return httpx.Response(206, content=record)


def test_get_writes_the_body_of_an_old_arc_record(web: FakeWeb) -> None:
    """Trap: records of 2008 to 2012 are ARC, and their charset can be windows-1252."""
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(DATA, ranged(arc_record(OLD_PAGE, "text/html; charset=windows-1252")))

    code, envelope = run("geocities.com/Area51/", "--get", "2008", "--text")

    assert code == 0
    result = result_of(envelope)
    path = Path(str(result["path"]))
    assert path.read_bytes() == OLD_PAGE
    assert path.suffix == ".html"
    text = Path(str(result["text_path"])).read_text(encoding="utf-8")
    assert text == "Area 51\nrésumé “news”\n"
    assert {key: result[key] for key in ("crawl", "format", "status", "mime")} == {
        "crawl": OLD,
        "format": "arc",
        "status": 200,
        "mime": "text/html",
    }
    assert result["charset"] == "windows-1252"
    assert result["length"] == len(OLD_PAGE)
    assert result["truncated"] is False


def test_the_record_comes_with_a_range_request_to_the_https_host(
    web: FakeWeb,
) -> None:
    """Trap: anonymous S3 gives 403, so the data comes from data.commoncrawl.org."""
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(DATA, ranged(arc_record(OLD_PAGE)))

    run("geocities.com/Area51/", "--get", "2008")

    request = web.to(DATA)[0]
    assert request.url == httpx.URL(
        "https://data.commoncrawl.org/crawl-002/2008/a.arc.gz"
    )
    assert request.headers["Range"] == "bytes=1000-1299"
    assert ("data.commoncrawl.org", 0.5) in web.paced


def test_get_reads_a_warc_record(web: FakeWeb) -> None:
    """A record of a later crawl is WARC."""
    web.add(index(NEW), lines(line("20160210000000", "http://vine.co/")))
    web.add(DATA, ranged(warc_record(b"<p>vine</p>")))

    _code, envelope = run("vine.co/", "--get", "2016")

    assert result_of(envelope)["format"] == "warc"
    assert Path(str(result_of(envelope)["path"])).read_bytes() == b"<p>vine</p>"


def test_get_takes_the_capture_nearest_to_the_timestamp(web: FakeWeb) -> None:
    """Of the captures in the crawls of that year, the nearest one comes back."""
    web.add(
        index(OLD),
        lines(line("20080601000000"), line("20081201000000"), line("20080101000000")),
    )
    web.add(DATA, ranged(arc_record(OLD_PAGE)))

    _code, envelope = run("geocities.com/Area51/", "--get", "200811")

    assert result_of(envelope)["timestamp"] == "20081201000000"
    assert web.to(index(MIDDLE)) == []


def test_get_searches_only_the_named_crawl(web: FakeWeb) -> None:
    """With --crawl, no other crawl gets a query."""
    web.add(index(MIDDLE), lines(line("20120301000000")))
    web.add(DATA, ranged(arc_record(OLD_PAGE)))

    _code, envelope = run("geocities.com/Area51/", "--get", "2012", "--crawl", MIDDLE)

    assert result_of(envelope)["crawl"] == MIDDLE


def test_a_binary_body_goes_to_a_file_with_no_text(web: FakeWeb) -> None:
    """Trap: a binary body is not decoded and not printed."""
    image = b"\xff\xd8\xff\xe0QXJPEGBODY"
    web.add(index(NEW), lines(line("20160210000000", "http://vine.co/a.jpg")))
    web.add(DATA, ranged(warc_record(image, "image/jpeg")))

    result = CliRunner().invoke(
        main, ["commoncrawl", "vine.co/a.jpg", "--get", "2016", "--text"]
    )

    assert result.exit_code == 0
    path = Path(result.stdout.splitlines()[1])
    assert path.suffix == ".jpg"
    assert path.read_bytes() == image
    assert "QXJPEGBODY" not in result.stdout
    assert "no text" in result.stderr


def test_a_truncated_record_is_reported(web: FakeWeb) -> None:
    """Trap: the crawler can keep only the start of a large body."""
    web.add(index(NEW), lines(line("20160210000000", "http://vine.co/")))
    web.add(DATA, ranged(warc_record(b"<p>start", truncated=True)))

    _code, envelope = run("vine.co/", "--get", "2016")

    assert result_of(envelope)["truncated"] is True
    assert "only the start" in str(envelope["warnings"])


def test_a_body_shorter_than_its_length_header_is_truncated(web: FakeWeb) -> None:
    """An ARC record has no truncation field, so the length header tells it."""
    web.add(index(OLD), lines(line("20080601000000")))
    response = b"HTTP/1.0 200 OK\r\nContent-Length: 500\r\n\r\n<p>start"
    header = f"{GEOCITIES} 10.0.0.1 20080601000000 text/html {len(response)}\n"
    web.add(DATA, ranged(gzip.compress(header.encode() + response)))

    _code, envelope = run("geocities.com/Area51/", "--get", "2008")

    assert result_of(envelope)["truncated"] is True


def test_a_page_with_no_capture_gives_an_empty_result(web: FakeWeb) -> None:
    """No capture in the crawls of that year is not an error."""
    web.add(index(OLD), no_captures())

    code, envelope = run("never.example/", "--get", "2008")

    assert code == 0
    assert envelope["result"] is None
    assert envelope["summary"] == "no capture of never.example/ in 1 crawl"
    assert web.to(DATA) == []


def test_when_each_crawl_of_the_year_fails_the_exit_code_is_4(web: FakeWeb) -> None:
    """With no answer, the command cannot say that there is no capture."""
    web.add(index(OLD), *[html_answer(504)] * 5)

    code, _envelope = run("vine.co/", "--get", "2008")

    assert code == ServiceFailedError.exit_code


@pytest.mark.parametrize(
    "record",
    [b"not gzip", gzip.compress(b"not a record"), gzip.compress(b"")],
)
def test_a_damaged_record_stops_with_exit_code_4(web: FakeWeb, record: bytes) -> None:
    """The command does not give a body that it cannot read."""
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(DATA, ranged(record))

    code, envelope = run("geocities.com/Area51/", "--get", "2008")

    assert code == ServiceFailedError.exit_code
    error = envelope["error"]
    assert isinstance(error, dict)
    assert error["code"] == "bad_answer"


def test_a_date_that_does_not_exist_is_a_usage_error(web: FakeWeb) -> None:
    """Month 13 is not a time."""
    code, _envelope = run("vine.co/", "--get", "20081301")

    assert code == InvalidInputError.exit_code
    assert web.requests == []


def test_out_writes_the_record_to_the_given_path(web: FakeWeb, tmp_path: Path) -> None:
    """The user can name the file, and the text goes next to it."""
    web.add(index(OLD), lines(line("20080601000000")))
    web.add(DATA, ranged(arc_record(OLD_PAGE)))
    out = tmp_path / "area51.html"

    _code, envelope = run(
        "geocities.com/Area51/", "--get", "2008", "--text", "--out", str(out)
    )

    assert out.read_bytes() == OLD_PAGE
    assert result_of(envelope)["text_path"] == str(tmp_path / "area51.html.txt")


def test_a_year_with_no_crawl_gives_no_capture(web: FakeWeb) -> None:
    """Common Crawl has no crawl of 2011, and that is not an error."""
    code, envelope = run("vine.co/", "--get", "2011")

    assert code == 0
    assert envelope["result"] is None
    assert "no crawl" in str(envelope["warnings"])
    assert web.to("index.commoncrawl.org/CC") == []
