"""The places and the requests of a file at a web address."""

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

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Give a part of the data, or all of it with no ranges."""
        place = int(request.headers["Range"].removeprefix("bytes=").removesuffix("-"))
        self.places.append(place)
        if not self.ranges:
            return httpx.Response(200, stream=httpx.ByteStream(DATA))
        size = {"Content-Range": f"bytes {place}-{len(DATA) - 1}/{len(DATA)}"}
        part = httpx.ByteStream(DATA[place:])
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
