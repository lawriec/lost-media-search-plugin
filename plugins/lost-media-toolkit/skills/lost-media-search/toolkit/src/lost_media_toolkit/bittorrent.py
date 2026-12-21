"""The layer over libtorrent: the session, the metadata, the scrape and the download.

libtorrent comes from the extra `torrent`, so the base install does not have it.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePath
from typing import TYPE_CHECKING, TypedDict
from urllib.parse import quote, urlsplit

from lost_media_toolkit import output
from lost_media_toolkit.errors import InvalidInputError, Partial, ServiceFailedError

if TYPE_CHECKING:
    from collections.abc import Callable

try:
    import libtorrent as lt
except ImportError as error:
    LOAD_ERROR: ImportError | None = error
else:
    LOAD_ERROR = None

SETTINGS: dict[str, object] = {
    # Port 0 gives a free port, so that two runs at the same time do not collide.
    "listen_interfaces": "0.0.0.0:0,[::]:0",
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
EXECUTABLE = frozenset(
    {".exe", ".scr", ".bat", ".lnk", ".js", ".cmd", ".com", ".msi", ".ps1", ".vbs"}
)
ARCHIVES = frozenset(
    {".zip", ".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".zst", ".cab"}
)
ARCHIVE_ORG = "archive.org"
RESUME_FILE = ".lmt-torrent.resume"
SIZE_UNITS = (("GB", 10**9), ("MB", 10**6), ("kB", 10**3))


class FileRow(TypedDict):
    """One file of a torrent. The index starts at 0, as in libtorrent."""

    index: int
    path: str
    size: int
    flag: str | None


@dataclass
class Facts:
    """The file list and the health of a torrent, for `lmt torrent info`."""

    name: str
    infohash: str
    metadata: bool = False
    private: bool | None = None
    total_size: int | None = None
    files: list[FileRow] = field(default_factory=list)
    trackers: list[str] = field(default_factory=list)
    web_seeds: list[str] = field(default_factory=list)
    scrape: list[dict[str, object]] = field(default_factory=list)
    archive_item: str | None = None
    downloaded: int = 0


@dataclass
class Attempt:
    """The end of one attempt of `lmt torrent get`.

    The reason is "complete", "no metadata" or "no peers".
    """

    reason: str
    files: list[FileRow] = field(default_factory=list)
    progress: list[int] = field(default_factory=list)


def size_text(count: int) -> str:
    """Give a size in bytes as text with a decimal unit, for example 1.5 MB."""
    for unit, scale in SIZE_UNITS:
        if count >= scale:
            return f"{count / scale:.1f} {unit}"
    return f"{count} B"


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


def flag(path: str, *, pad: bool) -> str | None:
    """Give the mark of a file that needs care before a download, or None."""
    if pad:
        return "pad"
    pure = PurePath(path)
    if pure.is_absolute() or ".." in pure.parts:
        return "unsafe path"
    suffixes = [suffix.lower() for suffix in pure.suffixes]
    last = suffixes[-1] if suffixes else ""
    if last in EXECUTABLE:
        return "double extension" if len(suffixes) > 1 else "executable"
    return "archive" if last in ARCHIVES else None


def files_of(info: lt.torrent_info) -> list[FileRow]:
    """Give each file of the torrent, with its flag."""
    layout = info.layout()
    rows: list[FileRow] = []
    for index in range(layout.num_files()):
        path = layout.file_path(index)
        pad = bool(layout.file_flags(index) & lt.file_storage.flag_pad_file)
        size = layout.file_size(index)
        rows.append(
            FileRow(index=index, path=path, size=size, flag=flag(path, pad=pad))
        )
    return rows


def archive_item(name: str, urls: list[str]) -> str | None:
    """Give the Internet Archive item when a tracker or a web seed is there."""
    for url in urls:
        host = urlsplit(url).hostname or ""
        if host == ARCHIVE_ORG or host.endswith(f".{ARCHIVE_ORG}"):
            return f"https://archive.org/details/{quote(name)}"
    return None


def archive_url(row: FileRow) -> str:
    """Give the HTTP URL of one file of an Internet Archive item."""
    return f"https://archive.org/download/{quote(PurePath(row['path']).as_posix())}"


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
    return lt.session({**SETTINGS, "alert_mask": mask})


def _alerts(session: lt.session) -> list[lt.alert]:
    session.wait_for_alert(int(WAIT_STEP * 1000))
    return session.pop_alerts()


def _metadata(
    session: lt.session, handle: lt.torrent_handle, limit: int
) -> lt.torrent_info | None:
    output.progress(f"Waiting up to {limit} s for the metadata.")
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
                    "seeds": alert.complete,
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


def examine(source: str, scratch: Path, timeout: int) -> Facts:
    """Get the facts of a torrent with no download of content.

    The flag upload_mode stops the download of content, and `scratch` stays empty.
    A torrent of the Internet Archive gets no scrape, because each scrape says "dead".
    """
    params = load(source)
    facts = Facts(
        name=params.name,
        infohash=infohash(params),
        trackers=list(params.trackers),
        web_seeds=list(params.url_seeds),
    )
    if params.ti is not None:
        _describe(facts, params.ti)
        if facts.archive_item:
            return facts
    params.save_path = str(scratch)
    params.flags |= lt.torrent_flags.upload_mode
    session = _session()
    handle = session.add_torrent(params)
    try:
        info = _metadata(session, handle, timeout)
        facts.trackers = [entry["url"] for entry in handle.trackers()]
        facts.web_seeds = list(handle.url_seeds())
        if info is None:
            message = f"no metadata arrived in {timeout} s."
            raise ServiceFailedError(
                message,
                not_done="the file list is not known.",
                next_step="no peers now, try again later. A dead magnet gives "
                "only this time-out, and only metadata proves that a torrent lives.",
                code="no_metadata",
                partial=Partial(result=asdict(facts)),
            )
        _describe(facts, info)
        if not facts.archive_item:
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


def _transfer(
    session: lt.session,
    handle: lt.torrent_handle,
    sizes: dict[int, int],
    idle_timeout: int,
) -> list[int]:
    wanted = sum(sizes.values())
    best = -1
    last_change = last_line = time.monotonic()
    while True:
        progress = handle.file_progress(lt.torrent_handle.piece_granularity)
        done = sum(progress[index] for index in sizes)
        now = time.monotonic()
        if done > best:
            best, last_change = done, now
        if done >= wanted or now - last_change >= idle_timeout:
            return progress
        if now - last_line >= PROGRESS_INTERVAL:
            peers = len(handle.get_peer_info())
            output.progress(
                f"{done / wanted:.0%} of {size_text(wanted)}, {peers} peers connected."
            )
            last_line = now
        _alerts(session)


def _save(session: lt.session, handle: lt.torrent_handle) -> bytes | None:
    flags = lt.torrent_handle.flush_disk_cache | lt.torrent_handle.save_info_dict
    handle.save_resume_data(flags)
    end = time.monotonic() + SAVE_WAIT
    while time.monotonic() < end:
        for alert in _alerts(session):
            if isinstance(alert, lt.save_resume_data_alert):
                return lt.write_resume_data_buf(alert.params)
    return None


def _fetch_metadata(
    session: lt.session, params: lt.add_torrent_params, scratch: Path, limit: int
) -> lt.torrent_info | None:
    params.save_path = str(scratch)
    params.flags |= lt.torrent_flags.upload_mode
    handle = session.add_torrent(params)
    info = _metadata(session, handle, limit)
    session.remove_torrent(handle)
    end = time.monotonic() + SAVE_WAIT
    removed = False
    while not removed and time.monotonic() < end:
        removed = any(
            isinstance(alert, lt.torrent_removed_alert) for alert in _alerts(session)
        )
    params.flags &= ~lt.torrent_flags.upload_mode
    return info


def download(
    params: lt.add_torrent_params,
    dest: Path,
    chosen: tuple[int, ...],
    idle_timeout: int,
    check: Callable[[list[FileRow], str | None], None],
) -> Attempt:
    """Download the chosen files into `dest`, then leave the swarm.

    A magnet first gets its metadata in a torrent with the flag upload_mode, so
    that no content arrives before the check of the selection.
    The download is then a new torrent with the priorities set from the start:
    a seed closes the connection to a peer that wants no data, so neither
    upload_mode nor the flag default_dont_download can stay during the download.
    Each end removes the torrent from the session, so it never seeds.
    The file RESUME_FILE in `dest` keeps the resume data of an attempt that stopped.
    """
    resume = dest / RESUME_FILE
    params = _resumed(params, resume)
    session = _session()
    info = params.ti or _fetch_metadata(session, params, dest, idle_timeout)
    if info is None:
        return Attempt("no metadata")
    files = files_of(info)
    check(files, archive_item(info.name(), [*params.trackers, *params.url_seeds]))
    params.ti = info
    params.save_path = str(dest)
    params.file_priorities = [
        WANTED if index in chosen else 0 for index in range(len(files))
    ]
    handle = session.add_torrent(params)
    try:
        sizes = {index: files[index]["size"] for index in chosen}
        progress = _transfer(session, handle, sizes, idle_timeout)
        complete = all(progress[index] == size for index, size in sizes.items())
        saved = _save(session, handle)
        if not complete and saved is not None:
            resume.write_bytes(saved)
        return Attempt("complete" if complete else "no peers", files, progress)
    finally:
        session.remove_torrent(handle)
