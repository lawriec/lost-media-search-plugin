"""The layer over libtorrent: the session, the metadata, the scrape and the download.

libtorrent comes from the extra `torrent`, so the base install does not have it.
"""

from __future__ import annotations

import signal
import time
from dataclasses import asdict, dataclass, field
from pathlib import PurePath
from typing import TYPE_CHECKING, Literal

from lost_media_toolkit.client import ports, process, terminal
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    ServiceFailedError,
)
from lost_media_toolkit.models.torrent_files import (
    Facts,
    FileRow,
    archive_item,
    flag,
    size_text,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

try:
    import libtorrent as lt
except ImportError as error:
    LOAD_ERROR: ImportError | None = error
else:
    LOAD_ERROR = None

SETTINGS: dict[str, object] = {
    "enable_dht": True,
    # With no bootstrap nodes, the DHT stays empty and a magnet gets no metadata.
    "dht_bootstrap_nodes": "dht.libtorrent.org:25401,router.bittorrent.com:6881,"
    "router.utorrent.com:6881,dht.transmissionbt.com:6881",
    "enable_lsd": False,
    "enable_upnp": False,
    "enable_natpmp": False,
}
WAIT_STEP = 0.5
SCRAPE_WAIT = 10.0
SAVE_WAIT = 10.0
PROGRESS_INTERVAL = 10.0
WANTED = 4
RESUME_FILE = ".lmt-torrent.resume"


@dataclass
class Attempt:
    """The end of one attempt of `lmt torrent get`.

    The reason is "complete", or the code of the error.
    """

    reason: Literal["complete", "no_metadata", "no_peers"]
    files: list[FileRow] = field(default_factory=list)
    progress: list[int] = field(default_factory=list)


def version() -> str:
    """Give the version of libtorrent."""
    return lt.__version__


def load(source: str) -> lt.add_torrent_params:
    """Read a .torrent file or a magnet link into the parameters of libtorrent."""
    try:
        if source.startswith("magnet:"):
            return lt.parse_magnet_uri(source)
        return lt.load_torrent_file(source)
    except RuntimeError as error:
        message = f"'{source}' is not a torrent file or a magnet link: {error}."
        raise InvalidInputError(
            message,
            not_done="nothing was read from the swarm.",
            next_step="give the path of a .torrent file, "
            "or a magnet link that starts with 'magnet:'.",
            code="invalid_source",
        ) from error


def infohash(params: lt.add_torrent_params) -> str:
    """Give the version 1 infohash, or else the short version 2 infohash."""
    hashes = params.info_hashes
    v1 = hashes.has_v1()
    best = hashes.get(lt.protocol_version.V1) if v1 else hashes.get_best()
    return str(best)


def files_of(info: lt.torrent_info) -> list[FileRow]:
    """Give each file of the torrent, with its flag."""
    layout = info.layout()
    rows: list[FileRow] = []
    for index in range(layout.num_files()):
        # libtorrent gives the separator of the system.
        path = PurePath(layout.file_path(index)).as_posix()
        pad = bool(layout.file_flags(index) & lt.file_storage.flag_pad_file)
        size = layout.file_size(index)
        rows.append(
            FileRow(index=index, path=path, size=size, flag=flag(path, pad=pad))
        )
    return rows


def known_files(
    params: lt.add_torrent_params,
) -> tuple[list[FileRow], str | None] | None:
    """Give the files and the archive item of a .torrent file, or None for a magnet."""
    if params.ti is None:
        return None
    urls = [*params.trackers, *params.url_seeds]
    return files_of(params.ti), archive_item(params.ti.name(), urls)


def _session() -> lt.session:
    mask = (
        lt.alert_category.error
        | lt.alert_category.status
        | lt.alert_category.tracker
        | lt.alert_category.storage
    )
    # With port 0, the system gives a port that is free for TCP. When its number is
    # not free for UDP, libtorrent listens on no port, and then it asks no tracker.
    port = ports.free_port()
    listen = f"0.0.0.0:{port},[::]:{port}"
    return lt.session({**SETTINGS, "listen_interfaces": listen, "alert_mask": mask})


def _alerts(session: lt.session) -> list[lt.alert]:
    session.wait_for_alert(int(WAIT_STEP * 1000))
    return session.pop_alerts()


def _metadata(
    session: lt.session, handle: lt.torrent_handle, limit: float
) -> lt.torrent_info | None:
    terminal.progress(f"Waiting up to {limit:g} s for the metadata.")
    end = time.monotonic() + limit
    while (info := handle.torrent_file()) is None and time.monotonic() < end:
        _alerts(session)
    return info


def _scrape(
    session: lt.session, handle: lt.torrent_handle, trackers: list[str]
) -> list[dict[str, object]]:
    # A tracker gives one answer for each local address, and one address can
    # fail while another works, so only a reply ends the wait for a tracker.
    replies: dict[str, dict[str, object]] = {}
    failures: dict[str, dict[str, object]] = {}
    for index in range(len(trackers)):
        handle.scrape_tracker(index)
    end = time.monotonic() + SCRAPE_WAIT
    while not set(trackers) <= replies.keys() and time.monotonic() < end:
        for alert in _alerts(session):
            url = alert.tracker_url() if isinstance(alert, lt.tracker_alert) else ""
            if isinstance(alert, lt.scrape_reply_alert):
                replies[url] = {
                    "tracker": url,
                    "seeders": alert.complete,
                    "leechers": alert.incomplete,
                }
            elif isinstance(alert, lt.scrape_failed_alert):
                failures[url] = {"tracker": url, "error": alert.error.message()}
    late = {"error": f"no answer in {SCRAPE_WAIT:g} s"}
    return [
        replies.get(url) or failures.get(url) or {"tracker": url, **late}
        for url in trackers
    ]


def _describe(facts: Facts, info: lt.torrent_info) -> None:
    facts.name = info.name()
    facts.metadata = True
    facts.private = info.priv()
    facts.total_size = info.total_size()
    facts.files = files_of(info)
    facts.archive_item = archive_item(facts.name, [*facts.trackers, *facts.web_seeds])


def examine(source: str, scratch: Path, timeout: float) -> Facts:
    """Get the facts of a torrent with no download of content.

    The flag upload_mode stops the download of content, and `scratch` stays empty.
    A web seed gives only content, so the session gets none of them.
    A torrent of the Internet Archive gets no scrape, because each scrape says "dead".
    """
    params = load(source)
    facts = Facts(
        name=params.name,
        infohash=infohash(params),
        trackers=list(params.trackers),
        web_seeds=list(dict.fromkeys(params.url_seeds)),
    )
    if params.ti is not None:
        _describe(facts, params.ti)
        if facts.archive_item is not None:
            return facts
    params.save_path = str(scratch)
    params.flags |= lt.torrent_flags.upload_mode
    params.url_seeds = []
    session = _session()
    handle = session.add_torrent(params)
    try:
        info = _metadata(session, handle, timeout)
        facts.trackers = [entry["url"] for entry in handle.trackers()]
        if info is None:
            message = f"no metadata arrived in {timeout:g} s."
            raise ServiceFailedError(
                message,
                not_done="the file list is not known.",
                next_step="no peers now, try again later. A dead magnet gives "
                "only this time-out, and only metadata proves that a torrent lives.",
                code="no_metadata",
                partial=Partial(result=asdict(facts)),
            )
        _describe(facts, info)
        if facts.archive_item is None:
            facts.scrape = _scrape(session, handle, facts.trackers)
        facts.downloaded = sum(handle.file_progress())
    finally:
        session.remove_torrent(handle)
    return facts


def _resumed(params: lt.add_torrent_params, resume: Path) -> lt.add_torrent_params:
    try:
        saved = lt.read_resume_data(resume.read_bytes())
    except (OSError, RuntimeError):
        return params
    saved.trackers = list(dict.fromkeys([*saved.trackers, *params.trackers]))
    saved.url_seeds = list(dict.fromkeys([*saved.url_seeds, *params.url_seeds]))
    saved.peers = [*saved.peers, *params.peers]
    return saved


def _check_disk(alerts: list[lt.alert]) -> None:
    for alert in alerts:
        if isinstance(alert, lt.file_error_alert | lt.torrent_error_alert):
            message = f"the files cannot be written: {alert.message()}."
            raise InvalidInputError(
                message,
                not_done="the download stopped.",
                next_step="give an --out that you can write, "
                "on a disk with free space for the files.",
                code="not_writable",
            )


def _transfer(
    session: lt.session,
    handle: lt.torrent_handle,
    sizes: dict[int, int],
    idle_timeout: float,
) -> list[int]:
    # A piece counts only after its hash check, and a large piece can take
    # longer than the idle time, so the idle time counts the bytes that arrive.
    wanted = sum(sizes.values())
    received = -1
    last_change = last_line = time.monotonic()
    while True:
        verified = handle.file_progress(lt.torrent_handle.piece_granularity)
        arrived = sum(handle.file_progress()[index] for index in sizes)
        now = time.monotonic()
        if arrived > received:
            received, last_change = arrived, now
        done = all(verified[index] == size for index, size in sizes.items())
        if done or now - last_change >= idle_timeout:
            return verified
        if now - last_line >= PROGRESS_INTERVAL:
            peers = len(handle.get_peer_info())
            terminal.progress(
                f"{arrived / wanted:.0%} of {size_text(wanted)}, "
                f"{peers} peers connected."
            )
            last_line = now
        _check_disk(_alerts(session))


def _flush(session: lt.session, handle: lt.torrent_handle) -> None:
    # A verified piece can still wait in the disk cache, and the system can refuse to
    # write it. The command changes the files on disk at once after the download.
    handle.flush_cache()
    end = time.monotonic() + SAVE_WAIT
    flushed = False
    while not flushed and time.monotonic() < end:
        alerts = _alerts(session)
        _check_disk(alerts)
        flushed = any(isinstance(alert, lt.cache_flushed_alert) for alert in alerts)


def _keep_resume(session: lt.session, handle: lt.torrent_handle, resume: Path) -> None:
    handle.save_resume_data(
        lt.torrent_handle.flush_disk_cache | lt.torrent_handle.save_info_dict
    )
    end = time.monotonic() + SAVE_WAIT
    while time.monotonic() < end:
        for alert in _alerts(session):
            if isinstance(alert, lt.save_resume_data_alert):
                part = resume.with_name(f"{resume.name}.new")
                part.write_bytes(lt.write_resume_data_buf(alert.params))
                part.replace(resume)
                return


def _fetch_metadata(
    session: lt.session, params: lt.add_torrent_params, limit: float
) -> lt.torrent_info | None:
    web_seeds, params.url_seeds = params.url_seeds, []
    with process.temporary_folder() as scratch:
        params.save_path = scratch
        params.flags |= lt.torrent_flags.upload_mode
        handle = session.add_torrent(params)
        try:
            info = _metadata(session, handle, limit)
        finally:
            session.remove_torrent(handle)
        end = time.monotonic() + SAVE_WAIT
        removed = False
        while not removed and time.monotonic() < end:
            alerts = _alerts(session)
            removed = any(
                isinstance(alert, lt.torrent_removed_alert) for alert in alerts
            )
    params.flags &= ~lt.torrent_flags.upload_mode
    params.url_seeds = web_seeds
    if not removed:
        message = f"libtorrent did not end the metadata step in {SAVE_WAIT:g} s."
        raise ServiceFailedError(
            message,
            not_done="nothing was downloaded.",
            next_step="run the command again.",
            code="session_stuck",
        )
    return info


def download(
    params: lt.add_torrent_params,
    dest: Path,
    chosen: tuple[int, ...],
    idle_timeout: float,
    ready: Callable[[list[FileRow], str | None], None],
) -> Attempt:
    """Download the chosen files into `dest`, then leave the swarm.

    `ready` gets the file list and the archive item before the download starts.
    A magnet first gets its metadata in a temporary folder, with the flag
    upload_mode, so that no content arrives before `ready`.
    The download is then a new torrent with the priorities set from the start.
    A seed closes the connection to a peer that wants no data.
    Thus upload_mode and default_dont_download cannot stay during the download.
    Each end removes the torrent from the session, so it never seeds.
    An attempt that stops, also with Ctrl-C or SIGTERM, keeps its resume data.
    """
    resume = dest / RESUME_FILE
    params = _resumed(params, resume)
    session = _session()
    info = params.ti or _fetch_metadata(session, params, idle_timeout)
    if info is None:
        return Attempt("no_metadata")
    files = files_of(info)
    ready(files, archive_item(info.name(), [*params.trackers, *params.url_seeds]))
    params.ti = info
    params.save_path = str(dest)
    params.file_priorities = [
        WANTED if index in chosen else 0 for index in range(len(files))
    ]
    handle = session.add_torrent(params)
    previous = signal.signal(signal.SIGTERM, signal.default_int_handler)
    try:
        sizes = {index: files[index]["size"] for index in chosen}
        progress = _transfer(session, handle, sizes, idle_timeout)
        complete = all(progress[index] == size for index, size in sizes.items())
        if complete:
            _flush(session, handle)
        else:
            _keep_resume(session, handle, resume)
        return Attempt("complete" if complete else "no_peers", files, progress)
    except KeyboardInterrupt:
        _keep_resume(session, handle, resume)
        raise
    finally:
        signal.signal(signal.SIGTERM, previous)
        session.remove_torrent(handle)
