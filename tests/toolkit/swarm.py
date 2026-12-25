"""A local swarm for the torrent tests: a seeder and a tracker on 127.0.0.1.

The tests reach no peer and no tracker outside the machine.
The module also holds the clock that a test moves forward,
and the subclasses of lt.session that give their alerts late or send SIGTERM.
"""

import hashlib
import signal
import socket
import sys
import threading
import time
import urllib.parse
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import override

import libtorrent as lt
from lost_media_toolkit.client import ports

NAME = "Item"
PIECE_LENGTH = 16384
ARCHIVE_SEED = "https://archive.org/download/"
DEAD_PEER = "127.0.0.1:9"
START_LIMIT = 10
HOUR = 3600
LOCAL_SETTINGS: dict[str, object] = {
    "enable_dht": False,
    "dht_bootstrap_nodes": "",
    "enable_lsd": False,
    "enable_upnp": False,
    "enable_natpmp": False,
    # libtorrent refuses a scrape of a tracker on 127.0.0.1 without this.
    "ssrf_mitigation": False,
    "stop_tracker_timeout": 1,
}
# A test can put another class in place of lt.session for the toolkit,
# and the seeder must keep the session of libtorrent.
SESSION = lt.session


def local_settings() -> dict[str, object]:
    """Give the settings of a session on 127.0.0.1, with a port that is free."""
    return {
        **LOCAL_SETTINGS,
        "listen_interfaces": f"{ports.LOCAL}:{ports.free_port()}",
    }


type Bencoded = bytes | int | list[Bencoded] | dict[bytes, Bencoded]


def bencode(value: Bencoded) -> bytes:
    """Encode a value in the form of BEP 3, with the keys of a dictionary in order."""
    if isinstance(value, bytes):
        return str(len(value)).encode() + b":" + value
    if isinstance(value, int):
        return b"i" + str(value).encode() + b"e"
    if isinstance(value, list):
        return b"l" + b"".join(bencode(item) for item in value) + b"e"
    pairs = (bencode(key) + bencode(value[key]) for key in sorted(value))
    return b"d" + b"".join(pairs) + b"e"


def sha1(data: bytes) -> bytes:
    """Give the SHA-1 digest, which BitTorrent version 1 uses for pieces and names."""
    return hashlib.sha1(data, usedforsecurity=False).digest()


def no_swarm(*_: object) -> lt.session:
    """Stand in for lt.session in a test that must not reach the swarm."""
    message = "the test reached the swarm"
    raise AssertionError(message)


@dataclass(frozen=True)
class Torrent:
    """A .torrent file, the folder that holds its content, and its infohash."""

    path: Path
    content: Path
    infohash: str


def make_torrent(
    folder: Path,
    files: dict[str, bytes],
    *,
    trackers: Sequence[str] = (),
    web_seeds: Sequence[str] = (),
    attributes: dict[str, bytes] | None = None,
) -> Torrent:
    """Write the files and a version 1 torrent of them.

    `attributes` gives the BEP 47 attribute of a file: b"x" for an executable,
    b"p" for a pad file.
    """
    content = folder / "content"
    for relative, data in files.items():
        target = content / NAME / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    blob = b"".join(files.values())
    pieces = b"".join(
        sha1(blob[start : start + PIECE_LENGTH])
        for start in range(0, len(blob), PIECE_LENGTH)
    )
    entries: list[Bencoded] = []
    for relative, data in files.items():
        entry: dict[bytes, Bencoded] = {
            b"length": len(data),
            b"path": [part.encode() for part in relative.split("/")],
        }
        if attributes is not None and relative in attributes:
            entry[b"attr"] = attributes[relative]
        entries.append(entry)
    info: dict[bytes, Bencoded] = {
        b"name": NAME.encode(),
        b"piece length": PIECE_LENGTH,
        b"pieces": pieces,
        b"files": entries,
    }
    torrent: dict[bytes, Bencoded] = {b"info": info}
    if trackers:
        torrent[b"announce-list"] = [[url.encode()] for url in trackers]
    if web_seeds:
        torrent[b"url-list"] = [url.encode() for url in web_seeds]
    path = folder / f"{NAME}.torrent"
    path.write_bytes(bencode(torrent))
    infohash = sha1(bencode(info)).hex()
    return Torrent(path, content, infohash)


class QuietServer(ThreadingHTTPServer):
    """An HTTP server that accepts a client that closes the connection early.

    libtorrent closes the connection of a "stopped" announce when its session ends.
    """

    @override
    def handle_error(
        self,
        request: socket.socket | tuple[bytes, socket.socket],
        client_address: tuple[str, int],
    ) -> None:
        """Show each error, apart from a connection that the client closed."""
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


class Tracker:
    """An HTTP tracker that gives the address of the seeder, and scrape counts."""

    def __init__(self) -> None:
        """Start the tracker on a free port of 127.0.0.1."""
        self.seeder_port: int | None = None
        self.gives_peers = True
        self.scrape_works = True
        self.scrape_delay = 0.0
        self.counts: dict[bytes, Bencoded] = {
            b"complete": 3,
            b"incomplete": 2,
            b"downloaded": 9,
        }
        tracker = self

        class Handler(BaseHTTPRequestHandler):
            @override
            def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
                """Keep the test output clean. An error still shows."""

            def do_GET(self) -> None:
                """Answer an announce or a scrape."""
                body = tracker.answer(self.path)
                if body is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)

        self.server = QuietServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        """Give the announce URL."""
        return f"http://127.0.0.1:{self.server.server_port}/announce"

    def answer(self, request: str) -> bytes | None:
        """Give the bencoded body for one request, or None for a 404."""
        parts = urllib.parse.urlsplit(request)
        query = urllib.parse.parse_qs(parts.query, encoding="latin-1")
        if parts.path == "/announce":
            mine = query["port"][0] == str(self.seeder_port)
            peers: list[Bencoded] = (
                [{b"ip": b"127.0.0.1", b"port": self.seeder_port}]
                if self.gives_peers and self.seeder_port is not None and not mine
                else []
            )
            return bencode({b"interval": 1800, b"peers": peers})
        if parts.path == "/scrape" and self.scrape_works:
            time.sleep(self.scrape_delay)
            infohash = query["info_hash"][0].encode("latin-1")
            return bencode({b"files": {infohash: self.counts}})
        return None

    def close(self) -> None:
        """Stop the tracker."""
        self.server.shutdown()
        self.server.server_close()


class Clock:
    """The monotonic clock of the process, which a test moves forward.

    A jump of the clock stands in for a long wait, so the test does not wait.
    """

    def __init__(self) -> None:
        """Start with the real time."""
        self.real = time.monotonic
        self.offset = 0.0

    def __call__(self) -> float:
        """Give the real time, plus each jump until now."""
        return self.real() + self.offset

    def advance(self, seconds: float) -> None:
        """Move the clock forward."""
        self.offset += seconds


def late(clock: Clock, is_late: Callable[[lt.alert], bool]) -> type[lt.session]:
    """Give a session class that gives each late alert after the wait of the toolkit.

    The session keeps the alert back, and the clock jumps an hour.
    """

    class Late(lt.session):
        @override
        def pop_alerts(self) -> list[lt.alert]:
            alerts = super().pop_alerts()
            if any(is_late(alert) for alert in alerts):
                clock.advance(HOUR)
            return [alert for alert in alerts if not is_late(alert)]

    return Late


def is_resume(alert: lt.alert) -> bool:
    """Tell if the alert holds the resume data."""
    return isinstance(alert, lt.save_resume_data_alert)


def is_removal(alert: lt.alert) -> bool:
    """Tell if the alert confirms the removal of a torrent."""
    return isinstance(alert, lt.torrent_removed_alert)


def with_disk_error(seeder: "Seeder", folder: Path) -> type[lt.session]:
    """Give a session class that tells a disk error only after the flush starts.

    The error is a real one: another session cannot write the files, because a file
    is in the place of their folder. An alert is good until the next pop_alerts, so
    that session stays as it is.
    """
    folder.mkdir()
    (folder / NAME).write_text("a file where the folder must be", encoding="utf-8")
    broken = SESSION({**local_settings(), "alert_mask": lt.alert_category.all})
    params = lt.parse_magnet_uri(seeder.magnet)
    params.save_path = str(folder)
    broken.add_torrent(params)
    errors: list[lt.alert] = []
    end = time.monotonic() + START_LIMIT
    while not errors and time.monotonic() < end:
        broken.wait_for_alert(500)
        errors = [
            alert
            for alert in broken.pop_alerts()
            if isinstance(alert, lt.file_error_alert)
        ]

    class Broken(lt.session):
        other = broken

        @override
        def pop_alerts(self) -> list[lt.alert]:
            alerts = super().pop_alerts()
            flushed = any(isinstance(alert, lt.cache_flushed_alert) for alert in alerts)
            return [*(errors if flushed else []), *alerts]

    return Broken


def stopped_by_sigterm() -> type[lt.session]:
    """Give a session class that gets SIGTERM when the toolkit first waits for an alert.

    With a .torrent file, the first wait is in the download.
    Make the class after the fixture local_network, so it keeps the local settings.
    """

    class Stopped(lt.session):
        stopped = False

        @override
        def wait_for_alert(self, _ms: int) -> bool:
            if not self.stopped:
                self.stopped = True
                signal.raise_signal(signal.SIGTERM)
            return super().wait_for_alert(_ms)

    return Stopped


class SilentTracker:
    """A tracker on 127.0.0.1 that accepts each connection and never answers."""

    def __init__(self) -> None:
        """Listen on a free port. The system accepts each connection for us."""
        self.socket = socket.create_server(("127.0.0.1", 0))

    @property
    def url(self) -> str:
        """Give the announce URL."""
        return f"http://127.0.0.1:{self.socket.getsockname()[1]}/announce"

    def close(self) -> None:
        """Stop the tracker."""
        self.socket.close()


class Seeder:
    """A libtorrent session that seeds one torrent on 127.0.0.1."""

    def __init__(self, torrent: Torrent, upload_rate: int = 0) -> None:
        """Start the session and wait for its port. A rate of 0 has no limit."""
        self.torrent = torrent
        self.sent_blocks = 0
        self.session = SESSION(
            {
                **local_settings(),
                "alert_mask": lt.alert_category.upload,
                "upload_rate_limit": upload_rate,
                "ignore_limits_on_local_network": False,
            }
        )
        params = lt.add_torrent_params()
        params.ti = lt.torrent_info(str(torrent.path))
        params.save_path = str(torrent.content)
        params.flags |= lt.torrent_flags.seed_mode
        self.handle = self.session.add_torrent(params)
        end = time.monotonic() + START_LIMIT
        while not self.session.listen_port() and time.monotonic() < end:
            time.sleep(0.05)
        assert self.port, "the seeder has no port, so no peer can reach it"

    @property
    def port(self) -> int:
        """Give the port where the seeder listens."""
        return self.session.listen_port()

    @property
    def magnet(self) -> str:
        """Give a magnet link with the address of the seeder as its only peer."""
        return f"magnet:?xt=urn:btih:{self.torrent.infohash}&x.pe=127.0.0.1:{self.port}"

    def blocks_sent(self) -> int:
        """Give the number of blocks of content that the seeder sent until now."""
        for alert in self.session.pop_alerts():
            if isinstance(alert, lt.block_uploaded_alert):
                self.sent_blocks += 1
        return self.sent_blocks

    def peers(self) -> int:
        """Give the number of peers that the seeder has now."""
        return len(self.handle.get_peer_info())
