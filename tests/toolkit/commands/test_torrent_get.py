"""The command `lmt torrent get`: selected files, a resume, and no seeding."""

from __future__ import annotations

import json
import os
import signal
import stat
import sys
from typing import TYPE_CHECKING

import libtorrent as lt
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import bittorrent, state
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.models.torrent_files import FileRow
from lost_media_toolkit.services import torrent

from tests.toolkit import swarm
from tests.toolkit.swarm import (
    ARCHIVE_SEED,
    DEAD_PEER,
    Seeder,
    Tracker,
    is_removal,
    is_resume,
    late,
    make_torrent,
    stopped_by_sigterm,
    with_disk_error,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from tests.toolkit.swarm import Clock

pytestmark = pytest.mark.usefixtures("local_network")

EXECUTE_BITS = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
FILES = {"a.txt": b"a" * 40000, "b.ogv": b"b" * 30000, "c.txt": b"c" * 20000}


def run_get(source: str, files: str, dest: Path, *args: str) -> Result:
    """Run `lmt torrent get` with --json."""
    return CliRunner().invoke(
        main,
        [
            "torrent",
            "get",
            source,
            "--files",
            files,
            "--dest",
            str(dest),
            *args,
            "--json",
        ],
    )


def envelope_of(result: Result) -> dict:
    """Give the JSON envelope of a run."""
    return json.loads(result.stdout)


def record_of(dest: Path) -> dict:
    """Give the state file of a download folder."""
    return json.loads((dest / torrent.STATE_FILE).read_text(encoding="utf-8"))


@pytest.fixture
def unhandled_sigterm() -> Iterator[Callable[..., None]]:
    """Give SIGTERM a handler that fails the test, so SIGTERM never stops pytest."""

    def unhandled(*_: object) -> None:
        message = "the toolkit did not handle SIGTERM"
        raise AssertionError(message)

    previous = signal.signal(signal.SIGTERM, unhandled)
    yield unhandled
    signal.signal(signal.SIGTERM, previous)


def test_get_downloads_only_the_selected_file(tmp_path: Path) -> None:
    """The neighbour bytes of the edge pieces do not stay in the folder."""
    made = make_torrent(tmp_path, FILES)
    seeder = Seeder(made)
    dest = tmp_path / "dest"

    result = run_get(seeder.magnet, "1", dest)

    assert result.exit_code == 0, result.output
    data = envelope_of(result)["result"]
    assert data["files"] == [
        {"index": 1, "path": "Item/b.ogv", "size": 30000, "done": 30000}
    ]
    assert (data["complete"], data["progress"], data["stopped_reason"]) == (
        True,
        1.0,
        "complete",
    )
    assert (dest / "Item" / "b.ogv").read_bytes() == FILES["b.ogv"]
    assert sorted(path.name for path in dest.rglob("*")) == [
        torrent.STATE_FILE,
        "Item",
        "b.ogv",
    ]


def test_get_from_a_torrent_file_finds_the_seeder_through_the_tracker(
    tmp_path: Path, tracker: Tracker
) -> None:
    """A .torrent file has no peer address, so the tracker gives it."""
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    seeder = Seeder(made)
    tracker.seeder_port = seeder.port

    result = run_get(str(made.path), "0,2", tmp_path / "dest")

    assert result.exit_code == 0, result.output
    assert [row["done"] for row in envelope_of(result)["result"]["files"]] == [
        40000,
        20000,
    ]


def test_a_downloaded_file_is_never_executable_or_extracted(tmp_path: Path) -> None:
    """A torrent can mark a file as executable, and libtorrent then sets the bit."""
    files = {"run.mp4.exe": b"x" * 5000, "tapes.zip": b"z" * 5000}
    made = make_torrent(tmp_path, files, attributes={"run.mp4.exe": b"x"})
    dest = tmp_path / "dest"

    seeder = Seeder(made)

    result = run_get(seeder.magnet, "0,1", dest)

    assert result.exit_code == 0, result.output
    for name, data in files.items():
        path = dest / "Item" / name
        assert path.read_bytes() == data
        if os.name == "posix":
            assert not path.stat().st_mode & EXECUTE_BITS


def test_on_windows_the_end_of_a_download_changes_no_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows has no execute bit, and Python can refuse the long path of a file."""
    monkeypatch.setattr(sys, "platform", "win32")
    row = FileRow(index=0, path="Item/too-long.ogv", size=1, flag=None)
    part = tmp_path / ".x.parts"
    part.touch()

    torrent.finish(tmp_path, [row], (0,))

    assert not part.exists()


def test_with_no_peers_the_download_stops_and_a_new_attempt_resumes(
    tmp_path: Path, tracker: Tracker
) -> None:
    """The resume data and the date of each attempt stay in the folder."""
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    dest = tmp_path / "dest"

    first = run_get(str(made.path), "1", dest, "--idle-timeout", "1")

    assert first.exit_code == ServiceFailedError.exit_code
    error = envelope_of(first)["error"]
    assert error["code"] == "no_peers"
    assert "try again later with the same --dest" in error["next"]
    assert "attempts over 7 days" in error["next"]
    assert (dest / bittorrent.RESUME_FILE).is_file()
    first_attempts = record_of(dest)["attempts"]
    assert len(first_attempts) == 1

    seeder = Seeder(made)
    tracker.seeder_port = seeder.port
    second = run_get(str(made.path), "1", dest)

    assert second.exit_code == 0, second.output
    attempts = envelope_of(second)["result"]["attempts"]
    assert (attempts[0], len(attempts)) == (first_attempts[0], len(first_attempts) + 1)
    assert not (dest / bittorrent.RESUME_FILE).exists()


def test_a_damaged_resume_file_is_ignored(tmp_path: Path) -> None:
    """Libtorrent then checks the folder again."""
    made = make_torrent(tmp_path, FILES)
    dest = tmp_path / "dest"
    dest.mkdir()
    record = {"infohash": made.infohash, "files": [0], "attempts": ["2026-12-14"]}
    (dest / torrent.STATE_FILE).write_text(json.dumps(record), encoding="utf-8")
    (dest / bittorrent.RESUME_FILE).write_bytes(b"damaged")

    seeder = Seeder(made)

    result = run_get(seeder.magnet, "0", dest)

    assert result.exit_code == 0, result.output
    assert envelope_of(result)["result"]["attempts"][0] == "2026-12-14"


def test_a_resume_that_is_not_saved_in_time_leaves_no_file(
    tmp_path: Path, tracker: Tracker, clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command still stops, and the next attempt checks the folder again."""
    monkeypatch.setattr(lt, "session", late(clock, is_resume))
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    dest = tmp_path / "dest"

    result = run_get(str(made.path), "1", dest, "--idle-timeout", "1")

    assert result.exit_code == ServiceFailedError.exit_code
    assert not (dest / bittorrent.RESUME_FILE).exists()


def test_a_magnet_with_no_metadata_stops_and_records_the_attempt(
    tmp_path: Path,
) -> None:
    """The agent calls a torrent dead only after attempts over 7 days."""
    dest = tmp_path / "dest"
    magnet = f"magnet:?xt=urn:btih:{'ab' * 20}&x.pe={DEAD_PEER}"

    result = run_get(magnet, "0", dest, "--idle-timeout", "1")

    envelope = envelope_of(result)
    assert envelope["error"]["code"] == "no_metadata"
    assert envelope["error"]["message"] == "no metadata arrived in 1 s."
    assert (envelope["result"]["files"], envelope["result"]["progress"]) == ([], 0.0)
    assert len(record_of(dest)["attempts"]) == 1


def test_the_progress_goes_to_stderr(
    tmp_path: Path, tracker: Tracker, clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A long download shows its progress, the size and the peers.

    Each wait for the alerts takes one progress interval of the clock.
    """

    class Slow(lt.session):
        def pop_alerts(self) -> list[lt.alert]:
            clock.advance(bittorrent.PROGRESS_INTERVAL)
            return super().pop_alerts()

    monkeypatch.setattr(lt, "session", Slow)
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])

    result = run_get(str(made.path), "1", tmp_path / "dest", "--idle-timeout", "15")

    assert result.stderr.count("0% of 30.0 kB, 0 peers connected.") == 1


def test_the_plain_text_gives_each_file_and_the_folder(tmp_path: Path) -> None:
    """A person sees each file and the folder."""
    seeder = Seeder(make_torrent(tmp_path, FILES))
    dest = tmp_path / "dest"

    result = CliRunner().invoke(
        main, ["torrent", "get", seeder.magnet, "--files", "2", "--dest", str(dest)]
    )

    lines = result.stdout.splitlines()
    assert lines[0] == "done  Item/c.txt (20.0 kB of 20.0 kB)"
    assert lines[1].startswith(f"Folder: {dest.resolve()}. Attempts: ['")


def test_a_folder_with_other_files_is_refused(tmp_path: Path) -> None:
    """A download never mixes two torrents, or a torrent and files of the user."""
    made = make_torrent(tmp_path, FILES)
    dest = tmp_path / "dest"
    dest.mkdir()
    (dest / "notes.md").write_text("mine", encoding="utf-8")

    result = run_get(str(made.path), "0", dest)

    assert envelope_of(result)["error"]["code"] == "dest_in_use"
    assert result.exit_code == InvalidInputError.exit_code


def test_the_folder_of_another_torrent_is_refused(tmp_path: Path) -> None:
    """The state file names the torrent of each earlier attempt."""
    made = make_torrent(tmp_path, FILES)
    dest = tmp_path / "dest"
    dest.mkdir()
    record = {"infohash": "ab" * 20, "files": [0], "attempts": ["2026-12-14"]}
    (dest / torrent.STATE_FILE).write_text(json.dumps(record), encoding="utf-8")

    result = run_get(str(made.path), "0", dest)

    assert envelope_of(result)["error"]["code"] == "dest_in_use"


@pytest.mark.parametrize(
    ("files", "args", "code"),
    [
        ("3", (), "invalid_index"),
        ("1", (), "invalid_index"),
        ("0", ("--max-size", "0.00001"), "too_large"),
    ],
    ids=["no such index", "pad file", "too large"],
)
@pytest.mark.usefixtures("no_swarm")
def test_a_selection_that_is_not_possible_stops_before_the_swarm(
    tmp_path: Path,
    files: str,
    args: tuple[str, ...],
    code: str,
) -> None:
    """A .torrent file gives the file list, so the check needs no swarm."""
    made = make_torrent(
        tmp_path,
        {"a.txt": b"a" * 20000, ".pad/1": b"\0", "c.txt": b"c" * 20000},
        attributes={".pad/1": b"p"},
    )
    dest = tmp_path / "dest"

    result = run_get(str(made.path), files, dest, *args)

    assert envelope_of(result)["error"]["code"] == code
    assert result.exit_code == InvalidInputError.exit_code
    assert not dest.exists()


@pytest.mark.usefixtures("no_swarm")
def test_an_archive_torrent_gives_the_http_url_of_each_file(tmp_path: Path) -> None:
    """The web seeds of the Internet Archive stall a download of selected files."""
    made = make_torrent(tmp_path, FILES, web_seeds=[ARCHIVE_SEED])

    result = run_get(str(made.path), "1", tmp_path / "dest")

    error = envelope_of(result)["error"]
    assert error["code"] == "use_http"
    assert error["next"].endswith("https://archive.org/download/Item/b.ogv")


def test_the_selection_of_a_magnet_is_checked_after_the_metadata(
    tmp_path: Path,
) -> None:
    """A magnet gives the file list only from the swarm."""
    seeder = Seeder(make_torrent(tmp_path, FILES))
    dest = tmp_path / "dest"

    result = run_get(seeder.magnet, "0", dest, "--max-size", "0.00001")

    assert envelope_of(result)["error"]["code"] == "too_large"
    assert seeder.blocks_sent() == 0
    assert not dest.exists()


def test_an_index_given_two_times_is_one_selection(tmp_path: Path) -> None:
    """The list of files in the result has each file one time."""
    seeder = Seeder(make_torrent(tmp_path, FILES))

    result = run_get(seeder.magnet, "2,2", tmp_path / "dest")

    assert [row["index"] for row in envelope_of(result)["result"]["files"]] == [2]


def test_a_complete_download_removes_the_torrent_and_keeps_no_resume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A seed also closes a peer that has its pieces, so only the session tells."""
    seeder = Seeder(make_torrent(tmp_path, FILES))
    sessions: list[lt.session] = []
    make_session = lt.session

    def kept_session(settings: lt.settings_pack) -> lt.session:
        sessions.append(make_session(settings))
        return sessions[-1]

    def no_resume(*_: object) -> None:
        message = "the toolkit asked for the resume data"
        raise AssertionError(message)

    monkeypatch.setattr(lt, "session", kept_session)
    monkeypatch.setattr(lt.torrent_handle, "save_resume_data", no_resume)

    result = run_get(seeder.magnet, "0", tmp_path / "dest")

    assert result.exit_code == 0, result.output
    assert [session.get_torrents() for session in sessions] == [[]]


def test_a_slow_piece_does_not_count_as_no_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One piece takes longer than the idle time, but its blocks keep arriving."""
    monkeypatch.setattr(swarm, "PIECE_LENGTH", 4 * 16384)
    made = make_torrent(tmp_path, {"slow.bin": b"s" * 4 * 16384})
    seeder = Seeder(made, upload_rate=16384)

    result = run_get(seeder.magnet, "0", tmp_path / "dest", "--idle-timeout", "2")

    assert result.exit_code == 0, result.output


def test_a_magnet_leaves_no_file_that_was_not_selected(tmp_path: Path) -> None:
    """The metadata step makes each empty file, so it uses another folder."""
    files = {"a.txt": b"a" * 20000, "empty.txt": b"", "c.txt": b"c" * 20000}
    seeder = Seeder(make_torrent(tmp_path, files))
    dest = tmp_path / "dest"

    result = run_get(seeder.magnet, "0", dest)

    assert result.exit_code == 0, result.output
    assert envelope_of(result)["files"] == [str(dest / "Item" / "a.txt")]
    assert sorted(path.name for path in dest.rglob("*")) == [
        torrent.STATE_FILE,
        "Item",
        "a.txt",
    ]


def test_an_archive_magnet_gives_the_http_url_after_the_metadata(
    tmp_path: Path,
) -> None:
    """A magnet gets its file list from the swarm, but no content."""
    seeder = Seeder(make_torrent(tmp_path, FILES))

    result = run_get(f"{seeder.magnet}&ws={ARCHIVE_SEED}", "1", tmp_path / "dest")

    assert envelope_of(result)["error"]["code"] == "use_http"
    assert seeder.blocks_sent() == 0


def test_a_folder_that_cannot_be_made_is_refused(tmp_path: Path) -> None:
    """A folder that cannot be made is a problem of the input."""
    seeder = Seeder(make_torrent(tmp_path, FILES))
    in_the_way = tmp_path / "file"
    in_the_way.touch()

    result = run_get(seeder.magnet, "0", in_the_way / "dest")

    assert envelope_of(result)["error"]["code"] == "dest_not_writable"
    assert result.exit_code == InvalidInputError.exit_code


def test_a_file_that_cannot_be_written_stops_with_the_cause(
    tmp_path: Path, tracker: Tracker
) -> None:
    """A disk error pauses the torrent, and it must not look like a dead swarm."""
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    seeder = Seeder(made)
    tracker.seeder_port = seeder.port
    dest = tmp_path / "dest"
    dest.mkdir()
    record = {"infohash": made.infohash, "files": [0], "attempts": []}
    (dest / torrent.STATE_FILE).write_text(json.dumps(record), encoding="utf-8")
    (dest / "Item").write_text("a file where the folder must be", encoding="utf-8")

    result = run_get(str(made.path), "0", dest, "--idle-timeout", "5")

    assert envelope_of(result)["error"]["code"] == "dest_not_writable"
    assert result.exit_code == InvalidInputError.exit_code


def test_a_disk_error_after_the_last_piece_is_not_a_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A piece can be complete in memory before the system refuses to write it."""
    seeder = Seeder(make_torrent(tmp_path, FILES))
    monkeypatch.setattr(lt, "session", with_disk_error(seeder, tmp_path / "broken"))

    result = run_get(seeder.magnet, "0", tmp_path / "dest")

    assert result.exit_code == InvalidInputError.exit_code
    assert envelope_of(result)["error"]["code"] == "dest_not_writable"


@pytest.mark.usefixtures("no_swarm")
def test_a_second_run_for_the_same_torrent_is_refused(tmp_path: Path) -> None:
    """Two runs would write the same files and lose a date of an attempt."""
    made = make_torrent(tmp_path, FILES)
    other_run = state.lock(f"torrent-{made.infohash}")
    other_run.acquire()

    result = run_get(str(made.path), "0", tmp_path / "dest")

    other_run.release()
    assert envelope_of(result)["error"]["code"] == "torrent_busy"
    assert result.exit_code == InvalidInputError.exit_code


def test_an_interrupted_download_keeps_its_resume_data(
    tmp_path: Path,
    tracker: Tracker,
    monkeypatch: pytest.MonkeyPatch,
    unhandled_sigterm: Callable[..., None],
) -> None:
    """SIGTERM ends the download as Ctrl-C does, so the resume data is saved.

    After the command, SIGTERM has its earlier handler again.
    """
    monkeypatch.setattr(lt, "session", stopped_by_sigterm())
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    dest = tmp_path / "dest"

    result = run_get(str(made.path), "1", dest)

    assert result.exit_code != 0
    assert (dest / bittorrent.RESUME_FILE).exists()
    assert signal.getsignal(signal.SIGTERM) is unhandled_sigterm


def test_a_metadata_step_that_does_not_end_stops_with_a_clear_error(
    tmp_path: Path, clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no confirmation of the removal, a new add of the torrent can fail."""
    monkeypatch.setattr(lt, "session", late(clock, is_removal))
    seeder = Seeder(make_torrent(tmp_path, FILES))

    result = run_get(seeder.magnet, "0", tmp_path / "dest")

    assert envelope_of(result)["error"]["code"] == "session_stuck"
    assert result.exit_code == ServiceFailedError.exit_code


def test_a_complete_download_is_on_the_disk_before_the_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A verified piece can wait in the disk cache, so the command flushes it.

    The wait ends at the alert of the flush, and then the torrent leaves the session.
    """
    events: list[bool | bytes | None] = []
    path = tmp_path / "dest" / "Item" / "b.ogv"

    class Watched(lt.session):
        def pop_alerts(self) -> list[lt.alert]:
            alerts = super().pop_alerts()
            events.append(
                any(isinstance(alert, lt.cache_flushed_alert) for alert in alerts)
            )
            return alerts

        def remove_torrent(self, _handle: lt.torrent_handle, option: int = 0) -> None:
            events.append(path.read_bytes() if path.exists() else None)
            super().remove_torrent(_handle, option)

    seeder = Seeder(make_torrent(tmp_path, FILES))
    monkeypatch.setattr(lt, "session", Watched)

    result = run_get(seeder.magnet, "1", tmp_path / "dest")

    assert result.exit_code == 0, result.output
    assert events[-2:] == [True, FILES["b.ogv"]]


def test_the_resume_data_can_come_later_and_after_other_alerts(
    tmp_path: Path,
    tracker: Tracker,
    monkeypatch: pytest.MonkeyPatch,
    unhandled_sigterm: Callable[..., None],
) -> None:
    """The wait continues after a batch with no resume data, and after each other alert.

    SIGTERM comes at the first wait, so the alerts from before it stay in the queue.
    The session then gives an empty batch, and keeps the alerts in its queue.
    Thus each alert from before the stop comes before the resume data.
    libtorrent frees each alert at the next pop, so the test keeps only their kinds.
    Another alert can come after the resume data in its batch.
    """
    given: list[list[bool]] = []

    class LateResume(lt.session):
        stopped = False

        def wait_for_alert(self, _ms: int) -> bool:
            if not self.stopped:
                self.stopped = True
                signal.raise_signal(signal.SIGTERM)
            return super().wait_for_alert(_ms)

        def pop_alerts(self) -> list[lt.alert]:
            alerts = super().pop_alerts() if given else []
            given.append([is_resume(alert) for alert in alerts])
            return alerts

    monkeypatch.setattr(lt, "session", LateResume)
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    dest = tmp_path / "dest"

    run_get(str(made.path), "1", dest)

    assert given[0] == []
    assert given[1][0] is False
    assert True in given[-1]
    assert (dest / bittorrent.RESUME_FILE).exists()
    assert signal.getsignal(signal.SIGTERM) is unhandled_sigterm


def test_each_test_has_its_own_state_folder(tmp_path: Path) -> None:
    """No test uses the state folder of the user, so parallel runs share no lock."""
    assert state.state_dir().is_relative_to(tmp_path)
