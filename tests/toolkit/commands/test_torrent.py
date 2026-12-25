"""The command `lmt torrent info`, the import of libtorrent, and the doctor check."""

import errno
import importlib
import importlib.abc
import json
import socket
import sys
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, override

import libtorrent as lt
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import bittorrent
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models import torrent_files
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import torrent

from tests.toolkit.swarm import (
    ARCHIVE_SEED,
    DEAD_PEER,
    HOUR,
    Clock,
    Seeder,
    SilentTracker,
    Tracker,
    make_torrent,
)

pytestmark = pytest.mark.usefixtures("local_network")

NODES = {
    "dht.libtorrent.org:25401",
    "router.bittorrent.com:6881",
    "router.utorrent.com:6881",
    "dht.transmissionbt.com:6881",
}


def invoke(*args: str) -> Result:
    """Run `lmt torrent` with its arguments."""
    return CliRunner().invoke(main, ["torrent", *args])


def run_info(*args: str) -> dict[str, Any]:
    """Run `lmt torrent info` with --json, and give the envelope."""
    return json.loads(invoke("info", *args, "--json").stdout)


def test_info_of_a_torrent_file_gives_each_file_with_its_index(tmp_path: Path) -> None:
    """The indexes start at 0, as in libtorrent, and each path has the torrent name."""
    files = {"a.txt": b"a" * 40000, "b/c.ogv": b"c" * 9000}
    made = make_torrent(tmp_path, files)

    envelope = run_info(str(made.path))

    assert envelope["ok"], envelope
    result = envelope["result"]
    assert result["name"] == "Item"
    assert result["infohash"] == made.infohash
    assert result["metadata"] is True
    assert result["private"] is False
    assert result["total_size"] == sum(len(data) for data in files.values())
    assert result["files"] == [
        {"index": 0, "path": "Item/a.txt", "size": 40000, "flag": None},
        {"index": 1, "path": "Item/b/c.ogv", "size": 9000, "flag": None},
    ]


def test_info_of_a_magnet_gets_the_metadata_and_no_content(
    tmp_path: Path, tracker: Tracker
) -> None:
    """With the flag upload_mode, the seeder sends the metadata and no block.

    The slow scrape keeps the torrent in the swarm, as a real tracker does.
    """
    tracker.scrape_delay = 2
    made = make_torrent(tmp_path, {"film.ogv": b"f" * 70000})
    seeder = Seeder(made)

    envelope = run_info(f"{seeder.magnet}&tr={tracker.url}")

    assert envelope["ok"], envelope
    assert envelope["result"]["files"][0]["path"] == "Item/film.ogv"
    assert envelope["result"]["downloaded"] == 0
    assert seeder.blocks_sent() == 0


def test_a_dead_magnet_gives_a_time_out_with_what_is_known() -> None:
    """A dead magnet gives no error, so the time limit is the only end."""
    magnet = f"magnet:?xt=urn:btih:{'ab' * 20}&dn=Lost+Film&x.pe={DEAD_PEER}"

    envelope = run_info(magnet, "--timeout", "1")

    assert envelope["error"]["code"] == "no_metadata"
    assert envelope["error"]["exit"] == ServiceFailedError.exit_code
    assert "try again later" in envelope["error"]["next"]
    result = envelope["result"]
    assert (result["name"], result["infohash"]) == ("Lost Film", "ab" * 20)
    assert (result["metadata"], result["files"]) == (False, [])


def test_a_magnet_with_only_a_version_2_hash_gives_its_short_form() -> None:
    """Libtorrent names a version 2 torrent by the first 20 bytes of its hash."""
    magnet = f"magnet:?xt=urn:btmh:1220{'cd' * 32}&x.pe={DEAD_PEER}"

    envelope = run_info(magnet, "--timeout", "1")

    assert envelope["result"]["infohash"] == "cd" * 20


def test_the_scrape_gives_the_seeds_and_the_leechers_of_each_tracker(
    tmp_path: Path, tracker: Tracker
) -> None:
    """A scrape is advice only, so the plain text says so."""
    made = make_torrent(tmp_path, {"a.txt": b"a" * 100}, trackers=[tracker.url])

    result = invoke("info", str(made.path))

    assert result.exit_code == 0, result.output
    assert f"Scrape of {tracker.url}: 3 seeders, 2 leechers." in result.stdout
    assert "only metadata proves that a torrent lives" in result.stdout


def test_a_failed_scrape_is_an_answer_and_not_an_error(
    tmp_path: Path, tracker: Tracker, clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The file list is still the result when a tracker refuses the scrape.

    Only a reply ends the wait, so the clock jumps past the wait after the refusal.
    """

    class RefusalThenTimeOut(lt.session):
        @override
        def pop_alerts(self) -> list[lt.alert]:
            alerts = super().pop_alerts()
            if any(isinstance(alert, lt.scrape_failed_alert) for alert in alerts):
                clock.advance(HOUR)
            return alerts

    monkeypatch.setattr(lt, "session", RefusalThenTimeOut)
    tracker.scrape_works = False
    made = make_torrent(tmp_path, {"a.txt": b"a" * 100}, trackers=[tracker.url])

    envelope = run_info(str(made.path))

    [answer] = envelope["result"]["scrape"]
    assert answer["tracker"] == tracker.url
    assert not answer["error"].startswith("no answer")


def test_a_tracker_with_no_answer_in_time_is_named(
    tmp_path: Path,
    silent_tracker: SilentTracker,
    clock: Clock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The scrape waits a fixed time, and then gives the trackers with no answer."""

    class SlowAlerts(lt.session):
        @override
        def pop_alerts(self) -> list[lt.alert]:
            clock.advance(HOUR)
            return super().pop_alerts()

    monkeypatch.setattr(lt, "session", SlowAlerts)
    url = silent_tracker.url
    made = make_torrent(tmp_path, {"a.txt": b"a" * 100}, trackers=[url])

    envelope = run_info(str(made.path))

    assert envelope["result"]["scrape"] == [
        {"tracker": url, "error": "no answer in 10 s"}
    ]


@pytest.mark.usefixtures("no_swarm")
def test_an_archive_torrent_gives_the_item_and_does_not_reach_the_swarm(
    tmp_path: Path,
) -> None:
    """A scrape of an Internet Archive torrent says "dead", so HTTP is the way."""
    made = make_torrent(tmp_path, {"a.ogv": b"a" * 100}, web_seeds=[ARCHIVE_SEED])

    result = invoke("info", str(made.path))

    assert result.exit_code == 0, result.output
    assert "Internet Archive item https://archive.org/details/Item" in result.stdout
    assert "get the files over HTTP" in result.stdout


def test_an_archive_magnet_gets_no_scrape(tmp_path: Path, tracker: Tracker) -> None:
    """The metadata of a magnet shows the item, and the scrape does not run."""
    made = make_torrent(tmp_path, {"a.ogv": b"a" * 100})
    seeder = Seeder(made)
    magnet = f"{seeder.magnet}&ws={ARCHIVE_SEED}&tr={tracker.url}"

    envelope = run_info(magnet)

    result = envelope["result"]
    assert result["archive_item"] == "https://archive.org/details/Item"
    assert result["scrape"] == []


@pytest.mark.parametrize(
    "command",
    [["info"], ["get", "--files", "0", "--out", "dest"]],
    ids=["info", "get"],
)
def test_the_metadata_step_asks_no_web_seed(
    command: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A web seed gives only content, and this step downloads none."""
    monkeypatch.chdir(tmp_path)
    asked: list[str] = []
    add_torrent = lt.session.add_torrent

    def keep(session: lt.session, params: lt.add_torrent_params) -> lt.torrent_handle:
        asked.extend(params.url_seeds)
        return add_torrent(session, params)

    seeder = Seeder(make_torrent(tmp_path, {"a.txt": b"a" * 10}))
    monkeypatch.setattr(lt.session, "add_torrent", keep)

    result = invoke(*command, f"{seeder.magnet}&ws={ARCHIVE_SEED}")

    assert "https://archive.org/" in result.output
    assert asked == []


def test_a_web_seed_that_a_magnet_gives_two_times_is_in_the_result_one_time(
    tmp_path: Path,
) -> None:
    """The result gives each web seed of the source."""
    seeder = Seeder(make_torrent(tmp_path, {"a.txt": b"a" * 10}))

    result = run_info(f"{seeder.magnet}&ws={ARCHIVE_SEED}&ws={ARCHIVE_SEED}")["result"]

    assert result["web_seeds"] == [ARCHIVE_SEED]


def test_the_plain_text_gives_one_line_for_each_file(tmp_path: Path) -> None:
    """Each line has the index, the size, the path and the flag."""
    made = make_torrent(tmp_path, {"a.txt": b"a" * 1500, "setup.exe": b"x" * 10})

    result = invoke("info", str(made.path))

    lines = result.stdout.splitlines()
    assert lines[0] == f"Item: 2 files, 1.5 kB, infohash {made.infohash}."
    assert lines[-2:] == [
        "    0     1.5 kB  Item/a.txt",
        "    1       10 B  Item/setup.exe  [executable]",
    ]


@pytest.mark.parametrize(
    "source", ["https://example.com/a.torrent", "magnet:?xt=urn:btih:zz"]
)
def test_a_source_that_is_not_a_torrent_is_a_usage_error(source: str) -> None:
    """A web address or a damaged magnet stops before the swarm."""
    envelope = run_info(source)

    assert envelope["error"]["code"] == "invalid_source"
    assert envelope["error"]["exit"] == InvalidInputError.exit_code


def test_libtorrent_makes_a_path_with_two_dots_safe(tmp_path: Path) -> None:
    """A torrent cannot put a file outside its folder."""
    made = make_torrent(tmp_path, {"../evil.txt": b"e" * 10})

    envelope = run_info(str(made.path))

    assert envelope["result"]["files"][0]["path"] == "Item/_/evil.txt"


@pytest.mark.parametrize(
    ("path", "pad", "expected"),
    [
        ("Item/film.mp4", False, None),
        ("Item/.pad/100", True, "pad"),
        ("Item/../x.txt", False, "unsafe path"),
        ("/etc/passwd", False, "unsafe path"),
        ("Item/film.mp4.exe", False, "double extension"),
        ("Item/SETUP.EXE", False, "executable"),
        ("Item/note.lnk", False, "executable"),
        ("Item/Setup v1.2.exe", False, "executable"),
        ("Item/Player 2.0.exe", False, "executable"),
        ("Item/episodes.rar", False, "archive"),
        ("Item/tape.tar.gz", False, "archive"),
        ("Item/README", False, None),
    ],
)
def test_the_flag_marks_each_file_that_needs_care(
    path: str, *, pad: bool, expected: str | None
) -> None:
    """Executables, archives, double extensions, pad files and unsafe paths."""
    assert torrent_files.flag(path, pad=pad) == expected


def test_the_flag_of_a_pad_file_comes_from_the_torrent(tmp_path: Path) -> None:
    """BEP 47 marks a pad file with the attribute p."""
    made = make_torrent(
        tmp_path, {"a.txt": b"a" * 10, ".pad/6": b"\0" * 6}, attributes={".pad/6": b"p"}
    )

    envelope = run_info(str(made.path))

    assert [row["flag"] for row in envelope["result"]["files"]] == [None, "pad"]


def test_the_settings_turn_on_the_dht() -> None:
    """The settings avoid the traps of a magnet and of the metadata."""
    settings = bittorrent.SETTINGS

    assert settings["enable_dht"] is True
    assert set(str(settings["dht_bootstrap_nodes"]).split(",")) == NODES
    assert "unchoke_slots_limit" not in settings


def test_the_session_gets_a_port_that_is_free(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the port 0, libtorrent can end with no port, and then it asks no tracker."""
    kept: list[dict[str, object]] = []

    class Kept(lt.session):
        def __init__(self, settings: dict[str, object]) -> None:
            kept.append(settings)
            super().__init__({**settings})

    seeder = Seeder(make_torrent(tmp_path, {"a.txt": b"a" * 10}))
    monkeypatch.setattr(lt, "session", Kept)

    run_info(seeder.magnet)
    first = int(str(kept[0]["listen_interfaces"]).rpartition(":")[2])
    with socket.socket(type=socket.SOCK_DGRAM) as other:
        other.bind(("", first))
        run_info(seeder.magnet)
    second = int(str(kept[1]["listen_interfaces"]).rpartition(":")[2])

    assert kept[0]["listen_interfaces"] == f"0.0.0.0:{first},[::]:{first}"
    assert 0 not in {first, second}
    assert first != second


BROKEN = "DLL load failed while importing libtorrent: MSVCP140.dll is missing"


class BrokenLibrary(importlib.abc.MetaPathFinder):
    """A finder that fails as a libtorrent with a missing system library fails."""

    @override
    def find_spec(self, name: str, *_: object) -> None:
        """Fail for libtorrent, and let the other finders find each other module."""
        if name == "libtorrent":
            raise ImportError(BROKEN)


def no_libtorrent(monkeypatch: pytest.MonkeyPatch) -> None:
    """Import the toolkit again as the base install does, with no libtorrent."""
    monkeypatch.setitem(sys.modules, "libtorrent", None)
    importlib.reload(bittorrent)


def broken_libtorrent(monkeypatch: pytest.MonkeyPatch) -> None:
    """Import the toolkit again with a libtorrent that does not load."""
    monkeypatch.delitem(sys.modules, "libtorrent")
    monkeypatch.setattr(sys, "meta_path", [BrokenLibrary(), *sys.meta_path])
    importlib.reload(bittorrent)


@pytest.fixture
def import_again(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Import the module again after the test changes how libtorrent loads."""
    yield
    monkeypatch.undo()
    importlib.reload(bittorrent)


@pytest.mark.usefixtures("import_again")
@pytest.mark.parametrize(
    ("system", "remedy"),
    [("win32", "vc_redist.x64.exe"), ("linux", "the maintainer")],
)
def test_a_libtorrent_that_does_not_load_gives_the_remedy_of_the_system(
    monkeypatch: pytest.MonkeyPatch, system: str, remedy: str
) -> None:
    """A new Windows does not have MSVCP140.dll, which libtorrent needs."""
    broken_libtorrent(monkeypatch)
    monkeypatch.setattr(sys, "platform", system)

    error = json.loads(invoke("info", "x.torrent", "--json").stdout)["error"]

    assert remedy in error["next"]
    assert "the maintainer" in error["next"]
    assert remedy in torrent.check_torrent().remedy


@pytest.mark.usefixtures("import_again")
@pytest.mark.parametrize(
    ("load", "code"),
    [(no_libtorrent, "extra_missing"), (broken_libtorrent, "libtorrent_not_loaded")],
    ids=["missing", "broken"],
)
@pytest.mark.parametrize(
    "args",
    [("info", "x.torrent"), ("get", "x.torrent", "--files", "0", "--out", "out")],
    ids=["info", "get"],
)
def test_with_no_libtorrent_each_command_stops_with_exit_code_3(
    monkeypatch: pytest.MonkeyPatch,
    load: Callable[[pytest.MonkeyPatch], None],
    code: str,
    args: tuple[str, ...],
) -> None:
    """The base install has no libtorrent, and the error tells what to do."""
    load(monkeypatch)

    result = invoke(*args, "--json")

    assert result.exit_code == SetupMissingError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == code


def test_the_torrent_check_gives_the_libtorrent_version() -> None:
    """With the extra, the check names the version of libtorrent."""
    assert torrent.check_torrent() == Check(
        "torrent", "ok", f"libtorrent {lt.__version__}"
    )


@pytest.mark.usefixtures("import_again")
def test_the_torrent_check_skips_with_no_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    """The base install has no libtorrent, and that is not a failure."""
    no_libtorrent(monkeypatch)

    check = torrent.check_torrent()

    assert isinstance(bittorrent.LOAD_ERROR, ModuleNotFoundError)
    assert (check.state, check.remedy) == (
        "skip",
        "Start `lmt torrent info` and `get` with toolkit[torrent].",
    )


@pytest.mark.usefixtures("import_again")
def test_a_libtorrent_that_does_not_load_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """On Windows, libtorrent can need a library that is missing.

    The other commands still import the toolkit.
    """
    broken_libtorrent(monkeypatch)

    check = torrent.check_torrent()

    assert type(bittorrent.LOAD_ERROR) is ImportError
    assert check.state == "fail"
    assert BROKEN in check.detail


def test_with_no_temporary_folder_the_error_tells_what_to_set(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The metadata of a magnet goes to a temporary folder."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "none"))

    error = run_info(f"magnet:?xt=urn:btih:{'a' * 40}")["error"]

    assert (error["code"], error["exit"]) == ("not_writable", 2)


def test_a_file_in_place_of_the_folder_of_a_download_is_refused(tmp_path: Path) -> None:
    """The download needs a folder, and it keeps the file of the user."""
    made = make_torrent(tmp_path, {"a.txt": b"a" * 100})
    out = tmp_path / "out"
    out.write_text("mine", encoding="utf-8")
    args = ["torrent", "get", str(made.path), "--files", "0", "--out", str(out)]

    result = CliRunner().invoke(main, [*args, "--json"])

    assert json.loads(result.stdout)["error"]["code"] == "not_writable"
    assert out.read_text(encoding="utf-8") == "mine"


def test_a_folder_of_a_download_that_cannot_be_made_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first file in the folder is the one with the attempts."""
    made = make_torrent(tmp_path, {"a.txt": b"a" * 100})
    out = tmp_path / "out"

    def refuse(**_options: object) -> None:
        raise PermissionError(errno.EACCES, "Permission denied")

    monkeypatch.setattr(tempfile, "mkstemp", refuse)
    args = ["torrent", "get", str(made.path), "--files", "0", "--out", str(out)]

    result = CliRunner().invoke(main, [*args, "--json"])

    error = json.loads(result.stdout)["error"]
    assert error["code"] == "not_writable"
    assert "Permission denied" in error["message"]
