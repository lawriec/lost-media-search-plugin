"""The command `lmt torrent get`: selected files, a resume, and no seeding."""

import json
import stat
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit import bittorrent, torrent
from lost_media_toolkit.cli import main
from lost_media_toolkit.errors import InvalidInputError, ServiceFailedError

from tests.swarm import Seeder, Tracker, make_torrent
from tests.test_torrent import ARCHIVE_SEED, DEAD_PEER, no_swarm

pytestmark = pytest.mark.usefixtures("local_network")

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


def test_get_leaves_the_swarm_at_completion(tmp_path: Path) -> None:
    """The command removes the torrent at once, so it does not seed."""
    seeder = Seeder(make_torrent(tmp_path, FILES))

    result = run_get(seeder.magnet, "0", tmp_path / "dest")

    assert result.exit_code == 0, result.output
    assert seeder.wait_for_no_peers() == 0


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
        assert not path.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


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
    tmp_path: Path, tracker: Tracker, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command still stops, and the next attempt checks the folder again."""
    monkeypatch.setattr(bittorrent, "SAVE_WAIT", 0)
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])
    dest = tmp_path / "dest"

    result = run_get(str(made.path), "1", dest, "--idle-timeout", "1")

    assert result.exit_code == ServiceFailedError.exit_code
    assert not (dest / bittorrent.RESUME_FILE).exists()


def test_a_magnet_with_no_metadata_stops_and_records_the_attempt(
    tmp_path: Path,
) -> None:
    """The attempt counts for the seven-day rule."""
    dest = tmp_path / "dest"
    magnet = f"magnet:?xt=urn:btih:{'ab' * 20}&x.pe={DEAD_PEER}"

    result = run_get(magnet, "0", dest, "--idle-timeout", "1")

    envelope = envelope_of(result)
    assert envelope["error"]["code"] == "no_metadata"
    assert envelope["error"]["message"] == "no metadata arrived in 1 s."
    assert (envelope["result"]["files"], envelope["result"]["progress"]) == ([], 0.0)
    assert len(record_of(dest)["attempts"]) == 1


def test_the_progress_goes_to_stderr(
    tmp_path: Path, tracker: Tracker, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A long download shows its progress, the size and the peers."""
    monkeypatch.setattr(bittorrent, "PROGRESS_INTERVAL", 0)
    made = make_torrent(tmp_path, FILES, trackers=[tracker.url])

    result = run_get(str(made.path), "1", tmp_path / "dest", "--idle-timeout", "1")

    assert "0% of 30.0 kB, 0 peers connected." in result.stderr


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
def test_a_selection_that_is_not_possible_stops_before_the_swarm(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    files: str,
    args: tuple[str, ...],
    code: str,
) -> None:
    """A .torrent file gives the file list, so the check needs no swarm."""
    monkeypatch.setattr(bittorrent, "_session", no_swarm)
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


def test_an_archive_torrent_gives_the_http_url_of_each_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The web seeds of the Internet Archive stall a download of selected files."""
    monkeypatch.setattr(bittorrent, "_session", no_swarm)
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
    assert not (dest / "Item").exists()


def test_an_index_given_two_times_is_one_selection(tmp_path: Path) -> None:
    """The list of files in the result has each file one time."""
    seeder = Seeder(make_torrent(tmp_path, FILES))

    result = run_get(seeder.magnet, "2,2", tmp_path / "dest")

    assert [row["index"] for row in envelope_of(result)["result"]["files"]] == [2]
