"""The places and the requests of a file at a web address."""

import gzip

import httpx
import pytest
from lost_media_toolkit.client import network, web_file
from lost_media_toolkit.models.errors import ToolkitError

URL = "https://example.org/film.mkv"
DATA = bytes(range(256)) * 4096


class Server:
    """Gives the data from the place in `Range`, and keeps each place."""

    def __init__(self) -> None:
        """Start with no requests."""
        self.places: list[int] = []
        self.ranges = True
        self.most = len(DATA)
        self.headers: dict[str, str] = {}

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Give a part of the data, or all of it with no ranges."""
        start, _, last = request.headers["Range"].removeprefix("bytes=").partition("-")
        place, end = int(start), int(last or len(DATA) - 1) + 1
        self.places.append(place)
        if not self.ranges:
            full = httpx.ByteStream(DATA)
            return httpx.Response(200, stream=full, headers=self.headers)
        size = {"Content-Range": f"bytes {place}-{len(DATA) - 1}/{len(DATA)}"}
        part = httpx.ByteStream(DATA[place:end][: self.most])
        return httpx.Response(206, stream=part, headers=size)


@pytest.fixture
def server() -> Server:
    """Give a server with the data."""
    return Server()


@pytest.fixture
def failures() -> list[ToolkitError]:
    """Give the list of the failures of the file."""
    return []


@pytest.fixture
def file(server: Server, failures: list[ToolkitError]) -> web_file.WebFile:
    """Give the file at the start of the data."""
    session = network.session(httpx.MockTransport(server.handle))
    return web_file.WebFile(session, URL, failures)


def test_a_near_place_needs_no_new_request(
    file: web_file.WebFile, server: Server
) -> None:
    """The file reads forward to it, because a new request takes longer."""
    assert file.read(4) == DATA[:4]
    assert file.seek(web_file.CHUNK, 1) == file.tell() == web_file.CHUNK + 4

    assert file.read(4) == DATA[file.tell() - 4 : file.tell()]
    assert server.places == [0]


def test_each_other_place_starts_a_new_request(
    file: web_file.WebFile, server: Server
) -> None:
    """PyAV goes to the end of a file for its index, and then back."""
    end = len(DATA)
    assert file.seekable()

    assert file.seek(-3, 2) == end - 3
    assert file.read(100) == DATA[-3:]
    assert file.read(100) == b""
    file.seek(1)
    assert file.read(2) == DATA[1:3]

    assert server.places == [0, end - 3, 1]


def test_a_server_that_stops_giving_parts_is_a_failure(
    file: web_file.WebFile, server: Server, failures: list[ToolkitError]
) -> None:
    """The start of the file must not come in the place of the other part."""
    server.ranges = False

    file.seek(-3, 2)

    assert file.read(3) == b""
    assert "does not give a part of the file" in failures[0].message


def read_all(file: web_file.WebFile) -> bytes:
    """Read the file to its end."""
    return b"".join(iter(lambda: file.read(web_file.CHUNK), b""))


def test_a_short_answer_is_not_the_end_of_the_file(
    server: Server, failures: list[ToolkitError]
) -> None:
    """Some servers give only a small part for each request."""
    server.most = 300_000
    session = network.session(httpx.MockTransport(server.handle))

    assert read_all(web_file.WebFile(session, URL, failures)) == DATA
    assert server.places == [0, 300_000, 600_000, 900_000]


def test_an_answer_with_no_more_data_is_a_failure(
    file: web_file.WebFile, server: Server, failures: list[ToolkitError]
) -> None:
    """The file is not complete, so its last picture is not the last one."""
    server.most = 0
    file.seek(-3, 2)

    assert file.read(3) == b""
    assert "ends before the end of the file" in failures[0].message


def test_a_place_after_the_end_needs_no_request(
    file: web_file.WebFile, server: Server, failures: list[ToolkitError]
) -> None:
    """The index of a film that is cut off names such places."""
    file.seek(2 * len(DATA))

    assert file.read(3) == b""
    assert (server.places, failures) == ([0], [])


def test_a_range_of_a_file_starts_and_ends_at_its_places(
    server: Server, failures: list[ToolkitError]
) -> None:
    """A playlist can name each part as a range of one file."""
    session = network.session(httpx.MockTransport(server.handle))

    part = web_file.WebFile(session, URL, failures, web_file.Part(5, 9))

    assert read_all(part) == DATA[5:9]


def test_a_full_answer_can_tell_that_the_server_gives_parts(
    server: Server, failures: list[ToolkitError]
) -> None:
    """Some servers answer the first request with 200 and `Accept-Ranges`."""
    server.ranges = False
    server.headers = {"Accept-Ranges": "bytes", "Content-Length": str(len(DATA))}
    session = network.session(httpx.MockTransport(server.handle))

    assert web_file.WebFile(session, URL, failures).seekable()


def test_a_compressed_answer_is_read_from_its_start(
    failures: list[ToolkitError],
) -> None:
    """A server can send gzip, although the request does not accept it."""
    body = gzip.compress(DATA)

    def handle(_request: httpx.Request) -> httpx.Response:
        headers = {"Content-Encoding": "gzip", "Content-Length": str(len(body))}
        return httpx.Response(200, stream=httpx.ByteStream(body), headers=headers)

    file = web_file.WebFile(network.session(httpx.MockTransport(handle)), URL, failures)

    assert not file.seekable()
    assert read_all(file) == DATA


def test_an_address_that_expired_is_found_again(
    server: Server, failures: list[ToolkitError]
) -> None:
    """A redirect can give a signed address that is good one time."""
    good: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.url == URL:
            good.append(f"{URL}?signature={len(good)}")
            return httpx.Response(302, headers={"Location": good[-1]})
        if request.url != good[-1] or len(server.places) == len(good):
            return httpx.Response(403)
        return server.handle(request)

    file = web_file.WebFile(network.session(httpx.MockTransport(handle)), URL, failures)
    file.seek(-3, 2)

    assert file.read(3) == DATA[-3:]
    assert failures == []
