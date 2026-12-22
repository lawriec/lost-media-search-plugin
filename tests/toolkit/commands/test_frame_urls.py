"""The command `lmt frame` with a URL, on a local web server."""

from collections.abc import Callable, Iterator
from http import HTTPStatus
from pathlib import Path

import av
import pytest
from lost_media_toolkit.client.network import USER_AGENT
from lost_media_toolkit.models.errors import (
    NetworkBlockedError,
    RateLimitedError,
    ServiceFailedError,
)

from tests.toolkit.count_film import count_film, envelope_of, error_of, run, shown
from tests.toolkit.local_proxy import NAME, LocalProxy
from tests.toolkit.make_media import TONE, make
from tests.toolkit.media_server import MediaServer

FEW_REQUESTS = 6
FILM = f"{NAME}/The%20Film.mkv?key=1"

pytestmark = pytest.mark.usefixtures("no_network_variables")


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


def test_the_authority_of_the_user_makes_https_work(
    secure_server: MediaServer, certificate: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The variable has the same effect on each system."""
    monkeypatch.setenv("SSL_CERT_FILE", str(certificate))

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


def test_a_film_that_is_cut_off_gives_its_first_frames(
    server: MediaServer, film: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The index at the start of the film names places after its end."""
    data = film.read_bytes()
    cut = tmp_path / "cut.mkv"
    cut.write_bytes(data[: len(data) * 3 // 5])
    monkeypatch.setattr(server, "film", cut)

    assert shown(run(server.url, "--at", "1"))[0] == (1.0, 25)


def test_a_page_in_place_of_the_film_is_not_read(
    server: MediaServer, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A site can give a page with status 200 for a film that it does not have."""
    page = tmp_path / "page.html"
    page.write_text("<html>Not here</html>", encoding="utf-8")
    monkeypatch.setattr(server, "film", page)

    error = error_of(run(server.url, "--at", "1"), ServiceFailedError)

    assert error["code"] == "video_not_read"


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
    error = error_of(run(secure_server.url, "--at", "1"), NetworkBlockedError)

    assert error["code"] == "certificate_not_trusted"
    assert "SSL_CERT_FILE" in error["next"]


def test_a_redirect_to_https_goes_through_its_own_proxy(
    server: MediaServer,
    secure_server: MediaServer,
    certificate: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The first address goes directly, and the second one needs the proxy."""
    proxy = LocalProxy(secure_server.port)
    monkeypatch.setattr(server, "redirect", f"https://{FILM}")
    monkeypatch.setenv("SSL_CERT_FILE", str(certificate))
    monkeypatch.setenv("HTTPS_PROXY", f"http://{proxy.address}")

    result = run(server.url, "--at", "1")
    proxy.close()

    assert shown(result) == [(1.0, 25)]
    assert set(proxy.targets) == {f"{NAME}:443"}


@pytest.mark.parametrize("name", ["HTTP_PROXY", "http_proxy", "ALL_PROXY"])
def test_a_url_goes_through_the_proxy(
    proxy: LocalProxy, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """The client of ffmpeg reads `no_proxy` with other rules, so it is not in use."""
    monkeypatch.setenv(name, f"http://{proxy.address}")
    monkeypatch.setenv("no_proxy", f"x {NAME}")

    result = run(f"http://{FILM}", "--at", "1")

    assert shown(result) == [(1.0, 25)]
    assert set(proxy.targets) == {f"http://{FILM}"}


@pytest.fixture
def playlist(film: Path, tmp_path: Path) -> Callable[..., str]:
    """Give a function that writes a playlist of 4 parts next to the film."""

    def write(*options: str) -> str:
        codecs = ("-c:v", "libx264", "-qp", "4", "-g", "25", "-an")
        name = f"{tmp_path.name}.m3u8"
        parts = ("-hls_time", "1", "-hls_playlist_type", "vod", *options)
        make(film.with_name(name), "-i", str(film), codecs=(*codecs, *parts), seconds=4)
        return name

    return write


def test_a_playlist_goes_through_the_proxy_with_its_parts(
    playlist: Callable[..., str], proxy: LocalProxy, monkeypatch: pytest.MonkeyPatch
) -> None:
    """PyAV asks for each part of the film with its own address."""
    name = playlist()
    monkeypatch.setenv("HTTP_PROXY", f"http://{proxy.address}")

    assert shown(run(f"http://{NAME}/{name}", "--at", "1")) == [(1.0, 25)]
    assert f"http://{NAME}/{name.removesuffix('.m3u8')}0.ts" in proxy.targets


def test_a_playlist_can_have_its_parts_in_one_file(
    playlist: Callable[..., str], server: MediaServer
) -> None:
    """Each part is a range of the file, and each picture is the correct one."""
    url = f"http://127.0.0.1:{server.port}/{playlist('-hls_flags', 'single_file')}"

    assert shown(run(url, "--at", "0,1,2,3")) == [
        (0.0, 0),
        (1.0, 25),
        (2.0, 50),
        (3.0, 75),
    ]


def test_a_playlist_with_a_missing_part_gives_the_other_frames(
    playlist: Callable[..., str], server: MediaServer, film: Path
) -> None:
    """A playlist of an archive often has missing parts."""
    name = playlist()
    missing = name.replace(".m3u8", "1.ts")
    film.with_name(missing).unlink()

    result = run(f"http://127.0.0.1:{server.port}/{name}", "--at", "0,3")

    assert shown(result) == [(0.0, 0), (3.0, 75)]
    assert f"{missing} gave 404" in str(envelope_of(result)["warnings"])


def test_an_encrypted_playlist_is_refused(
    playlist: Callable[..., str], server: MediaServer, film: Path, tmp_path: Path
) -> None:
    """The toolkit does not decrypt the parts."""
    key = film.with_name("key")
    key.write_bytes(bytes(16))
    info = tmp_path / "info"
    info.write_text(f"http://127.0.0.1:{server.port}/key\n{key}\n", encoding="utf-8")
    name = playlist("-hls_key_info_file", str(info))

    url = f"http://127.0.0.1:{server.port}/{name}"
    error = error_of(run(url, "--at", "1"), ServiceFailedError)

    assert error["code"] == "video_not_read"
    assert "its playlist is encrypted" in error["message"]


def test_a_server_that_gives_only_the_full_file_can_give_the_first_frames(
    server: MediaServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command decodes forward, because it cannot go to a place in the file."""
    monkeypatch.setattr(server, "ranges", False)

    assert shown(run(server.url, "--at", "1,3")) == [(1.0, 25), (3.0, 75)]


@pytest.mark.parametrize("cut", [10, 3000])
def test_a_connection_that_ends_early_is_not_the_end_of_the_film(
    server: MediaServer, monkeypatch: pytest.MonkeyPatch, cut: int
) -> None:
    """PyAV itself takes a failed read as the end of the file."""
    monkeypatch.setattr(server, "cut", cut)

    error = error_of(run(server.url, "--at", "1,3"), ServiceFailedError)

    assert error["code"] == "video_not_read"
    assert "RemoteProtocolError" in error["message"]


def test_a_url_that_does_not_parse_is_refused() -> None:
    """The message gives the reason of the HTTP client."""
    error = error_of(run("http://a.org:x/", "--at", "1"), ServiceFailedError)

    assert error["code"] == "video_not_read"
    assert "InvalidURL" in error["message"]
