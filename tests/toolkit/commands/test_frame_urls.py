"""The command `lmt frame` with a URL, on a local web server."""

import sys
from collections.abc import Iterator
from http import HTTPStatus
from pathlib import Path

import av
import av.error
import certifi
import pytest
from lost_media_toolkit.client.http import USER_AGENT
from lost_media_toolkit.client.ports import free_port
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    SetupMissingError,
)

from tests.toolkit.count_film import count_film, envelope_of, error_of, run, shown
from tests.toolkit.local_proxy import NAME, VARIABLES, LocalProxy
from tests.toolkit.make_media import TONE, make
from tests.toolkit.media_server import MediaServer

FEW_REQUESTS = 6
PROXY = "http://me:p%23w@example.net:80"
FILM = f"{NAME}/The%20Film.mkv?key=1"


@pytest.fixture(autouse=True)
def no_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the proxy and the certificates of the computer that runs the tests."""
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(scope="module")
def film(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Give a count film of 4 s."""
    return count_film(tmp_path_factory.mktemp("film") / "film.mkv")


@pytest.fixture(scope="module")
def server(film: Path) -> Iterator[MediaServer]:
    """Give a server with the film."""
    running = MediaServer(film)
    yield running
    running.close()


@pytest.fixture
def certificate(tmp_path: Path) -> Path:
    """Give the path of the authority for the server with https."""
    return tmp_path / "server.pem"


@pytest.fixture
def secure_server(film: Path, certificate: Path) -> Iterator[MediaServer]:
    """Give a server with the film, and with a certificate that nobody knows."""
    running = MediaServer(film, certificate)
    yield running
    running.close()


@pytest.fixture
def proxy(server: MediaServer) -> Iterator[LocalProxy]:
    """Give a proxy that sends each request to the server with http."""
    running = LocalProxy(server.port)
    yield running
    running.close()


@pytest.fixture
def options(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str]]:
    """Give the options that PyAV gets for each URL. It opens none of them."""
    sent: list[dict[str, str]] = []

    def refuse(_url: str, *, options: dict[str, str], timeout: int) -> None:
        sent.append(options)
        raise av.error.FFmpegError(timeout, "no network in this test")

    monkeypatch.setattr(av, "open", refuse)
    return sent


@pytest.mark.parametrize(
    ("system", "names"),
    [
        ("linux", {"user_agent", "http_proxy", "ca_file"}),
        ("darwin", {"user_agent", "http_proxy"}),
        ("win32", {"user_agent", "http_proxy"}),
    ],
)
def test_only_linux_gets_the_ca_bundle(
    monkeypatch: pytest.MonkeyPatch,
    options: list[dict[str, str]],
    system: str,
    names: set[str],
) -> None:
    """PyAV on macOS refuses https with a CA file, and on Windows it ignores the file.

    These systems have their own certificates.
    """
    monkeypatch.setattr(sys, "platform", system)

    error_of(run("https://example.org/film.mp4", "--at", "1"), ServiceFailedError)

    assert set(options[0]) == names


@pytest.mark.skipif(
    sys.platform != "linux", reason="Only PyAV on Linux reads a CA bundle."
)
def test_the_ca_bundle_makes_https_work(
    secure_server: MediaServer, certificate: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The authority of the server is in the place of the CA bundle."""
    monkeypatch.setattr(certifi, "where", lambda: str(certificate))

    result = run(secure_server.url, "--at", "1")

    assert shown(result) == [(1.0, 25)]


def test_a_url_gives_frames_with_no_download(
    server: MediaServer, tmp_path: Path
) -> None:
    """The server sees the name of the toolkit."""
    result = run(server.url, "--at", "1,3")

    assert shown(result) == [(1.0, 25), (3.0, 75)]
    assert envelope_of(result)["warnings"] == []
    assert set(server.agents) == {USER_AGENT}
    assert [
        path.name.partition("-frame-")[2]
        for path in sorted((tmp_path / "files").iterdir())
    ] == ["00-00-01-000-the-film.png", "00-00-03-000-the-film.png"]


def separated(source: Path, target: Path) -> Path:
    """Copy a film so that all of its picture data comes before its sound data."""
    with (
        av.open(str(source)) as film,
        av.open(str(target), "w", options={"max_interleave_delta": "1"}) as copy,
    ):
        streams = {
            stream.index: copy.add_stream_from_template(stream)
            for stream in film.streams
        }
        for stream in film.streams:
            film.seek(0)
            for packet in film.demux(stream):
                if packet.dts is not None:
                    packet.stream = streams[stream.index]
                    copy.mux(packet)
    return target


def test_a_url_with_the_sound_far_from_the_picture_needs_few_requests(
    server: MediaServer, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A read of the sound between two pictures is a new request each time."""
    picture = ("-f", "lavfi", "-i", "color=gray:size=640x480:rate=25")
    codecs = ("-c:v", "rawvideo", "-pix_fmt", "uyvy422", "-c:a", "pcm_s16le")
    film = make(tmp_path / "film.mov", *picture, *TONE, codecs=codecs, seconds=3)
    monkeypatch.setattr(server, "film", separated(film, tmp_path / "far.mov"))
    server.agents.clear()

    envelope_of(run(server.url, "--at", "1,2.8"))

    assert len(server.agents) <= FEW_REQUESTS


def test_many_frames_from_a_url_give_a_warning(server: MediaServer) -> None:
    """Each time in a large file at a URL can take many seconds."""
    envelope = envelope_of(run(server.url, "--every", "0.5"))

    [warning] = envelope["warnings"]
    assert warning.startswith("9 frames from a URL can take many minutes: download")


def test_the_list_of_many_frames_has_the_name_of_the_film(
    server: MediaServer,
) -> None:
    """The query of a URL can hold a signature, which is not part of a file name."""
    envelope = envelope_of(run(f"{server.url}&sig=a/b", "--every", "0.1"))

    [listing] = [path for path in envelope["files"] if not path.endswith(".png")]
    assert listing.endswith("-frame-the-film.json")


def test_a_url_that_does_not_exist_tells_the_agent_to_download_the_file(
    server: MediaServer,
) -> None:
    """A conversion with ffmpeg does not help here."""
    url = server.url.replace("Film", "Other")

    error = error_of(run(url, "--at", "1"), ServiceFailedError)

    assert error["code"] == "video_not_read"
    assert "404" in error["message"]
    assert error["next"].startswith("check the URL")


def test_a_server_that_limits_the_requests_gives_exit_code_5(
    server: MediaServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The agent must wait, and not send the request again at once."""
    monkeypatch.setattr(server, "refusal", HTTPStatus.TOO_MANY_REQUESTS)

    error = error_of(run(server.url, "--at", "1"), RateLimitedError)

    assert error["code"] == "rate_limited"
    assert error["not_done"] == "the command stopped before the next frame."
    assert "download the file" in error["next"]


def test_a_server_with_a_certificate_that_is_not_known_is_refused(
    secure_server: MediaServer,
) -> None:
    """The bundle of certifi does not have the certificate of the test server."""
    error = error_of(run(secure_server.url, "--at", "1"), ServiceFailedError)

    assert error["code"] == "video_not_read"


@pytest.mark.skipif(
    sys.platform != "linux", reason="Only PyAV on Linux reads a CA bundle."
)
def test_the_certificate_file_of_the_user_makes_https_work_through_a_proxy(
    secure_server: MediaServer, certificate: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A company network can need the two variables together."""
    proxy = LocalProxy(secure_server.port)
    monkeypatch.setenv("SSL_CERT_FILE", str(certificate))
    monkeypatch.setenv("HTTPS_PROXY", f"http://{proxy.address}")

    result = run(f"https://{FILM}", "--at", "1")
    proxy.close()

    assert shown(result) == [(1.0, 25)]
    assert set(proxy.targets) == {f"{NAME}:443"}


@pytest.mark.parametrize("name", ["HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"])
@pytest.mark.parametrize("scheme", ["http://", "HTTP://", ""])
def test_a_url_goes_through_the_proxy(
    proxy: LocalProxy, monkeypatch: pytest.MonkeyPatch, name: str, scheme: str
) -> None:
    """PyAV itself reads only `http_proxy`, and only an address with `http://`."""
    monkeypatch.setenv(name, f"{scheme}{proxy.address}")

    result = run(f"http://{FILM}", "--at", "1")

    assert shown(result) == [(1.0, 25)]
    assert set(proxy.targets) == {f"http://{NAME}:80/The%20Film.mkv?key=1"}


@pytest.mark.parametrize(
    ("direct", "url", "used"),
    [
        ("example.org", "http://example.org/a", ""),
        ("EXAMPLE.org", "http://www.example.org/a", ""),
        (".example.org", "http://www.example.org/a", ""),
        (".example.org", "http://example.org/a", PROXY),
        ("example.org", "http://myexample.org/a", PROXY),
        ("example.org:8080", "http://example.org:8080/a", ""),
        ("example.org:8080", "http://example.org/a", PROXY),
        ("other.org, *", "http://example.org/a", ""),
        ("other.org,", "http://example.org/a", PROXY),
        ("other.org", "http://127.0.0.1/a", ""),
        ("other.org", "https://example.org/a", ""),
    ],
)
def test_no_proxy_has_the_rules_of_the_http_client(
    monkeypatch: pytest.MonkeyPatch,
    options: list[dict[str, str]],
    direct: str,
    url: str,
    used: str,
) -> None:
    """An empty option stops PyAV from its own use of `http_proxy`."""
    monkeypatch.setenv("http_proxy", PROXY.removesuffix(":80"))
    monkeypatch.setenv("NO_PROXY", direct)

    error_of(run(url, "--at", "1"), ServiceFailedError)

    assert options[0]["http_proxy"] == (used)


@pytest.mark.parametrize("scheme", ["socks5h", "https"])
def test_a_proxy_that_pyav_cannot_use_stops_the_command(
    monkeypatch: pytest.MonkeyPatch, options: list[dict[str, str]], scheme: str
) -> None:
    """PyAV would ignore the proxy, and send the request directly."""
    monkeypatch.setenv("ALL_PROXY", f"{scheme}://127.0.0.1:1")

    error = error_of(run(f"http://{FILM}", "--at", "1"), SetupMissingError)

    assert options == []
    assert error["code"] == "proxy_not_supported"
    assert "ALL_PROXY" in error["message"]
    assert "download the file" in error["next"]


def test_a_proxy_that_does_not_answer_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """The error of PyAV is only an input/output error."""
    monkeypatch.setenv("HTTP_PROXY", f"http://127.0.0.1:{free_port()}")

    error = error_of(run(f"http://{FILM}", "--at", "1"), ServiceFailedError)

    assert error["code"] == "dead_proxy"
    assert "HTTP_PROXY" in error["message"]
