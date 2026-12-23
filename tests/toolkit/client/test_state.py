"""The state folder: its place, the pacing across processes, private files and cache."""

import os
import stat
from pathlib import Path

import pytest
from lost_media_toolkit.client import state
from lost_media_toolkit.models.errors import SetupMissingError


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put the state folder in a temporary folder."""
    folder = tmp_path / "state"
    monkeypatch.setenv("LMT_HOME", str(folder))
    return folder


def test_the_state_folder_is_lmt_home(home: Path) -> None:
    """LMT_HOME selects the state folder."""
    assert state.state_dir() == home


def test_with_no_lmt_home_the_state_folder_is_the_platform_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With no LMT_HOME, the folder comes from platformdirs."""
    monkeypatch.delenv("LMT_HOME")

    assert state.state_dir().name == "lost-media-toolkit"


def test_an_empty_lmt_home_is_the_same_as_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty variable does not select the current folder."""
    monkeypatch.setenv("LMT_HOME", "")

    assert state.state_dir().name == "lost-media-toolkit"


def test_ensure_makes_the_folder_and_its_parents(home: Path) -> None:
    """A part of the state folder is made when a command needs it."""
    folder = state.ensure("transcripts", "parts")

    assert folder == home / "transcripts" / "parts"
    assert folder.is_dir()


def test_a_state_folder_that_cannot_be_made_is_missing_set_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A state folder that is not writable stops the command with exit code 3."""
    blocker = tmp_path / "file"
    blocker.write_text("", encoding="utf-8")
    monkeypatch.setenv("LMT_HOME", str(blocker / "state"))

    with pytest.raises(SetupMissingError) as caught:
        state.ensure()

    assert caught.value.code == "state_not_writable"
    assert "LMT_HOME" in caught.value.next_step


def test_check_writable_writes_and_deletes_a_file(home: Path) -> None:
    """The doctor check leaves no file behind."""
    assert state.check_writable() == home
    assert list(home.iterdir()) == []


@pytest.mark.parametrize("name", ["locks/pace-example.org.lock", "pace/example.org"])
def test_a_file_of_the_state_that_cannot_be_written_names_the_folder(
    home: Path, name: str
) -> None:
    """The folder exists, but its files are read-only or of another user."""
    (home / name).mkdir(parents=True)

    with pytest.raises(SetupMissingError) as caught:
        state.pace("example.org", 1.0, sleep=lambda _: None)

    assert caught.value.code == "state_not_writable"
    assert "LMT_HOME" in caught.value.next_step


@pytest.mark.usefixtures("home")
def test_pace_waits_for_the_rest_of_the_interval() -> None:
    """A second request to a host waits until the interval is over."""
    now = [100.0]
    waits: list[float] = []

    def sleep(seconds: float) -> None:
        waits.append(seconds)
        now[0] += seconds

    state.pace("web.archive.org", 2.5, clock=lambda: now[0], sleep=sleep)
    now[0] += 1.0
    state.pace("web.archive.org", 2.5, clock=lambda: now[0], sleep=sleep)

    assert waits == [pytest.approx(1.5)]


@pytest.mark.usefixtures("home")
def test_pace_does_not_wait_after_the_interval() -> None:
    """A request after the interval goes at once."""
    now = [100.0]
    waits: list[float] = []
    state.pace("example.org", 1.0, clock=lambda: now[0], sleep=waits.append)
    now[0] += 5.0

    state.pace("example.org", 1.0, clock=lambda: now[0], sleep=waits.append)

    assert waits == []


def test_pace_keeps_one_file_for_each_host(home: Path) -> None:
    """Each host has its own time, and a port in the key is safe in a file name."""
    state.pace("127.0.0.1:8888", 1.0, clock=lambda: 5.0, sleep=lambda _: None)

    assert [path.name for path in (home / "pace").iterdir()] == ["127.0.0.1_8888"]


def test_pace_reads_a_damaged_file_as_no_earlier_request(home: Path) -> None:
    """A pace file with no number does not stop the command."""
    (home / "pace").mkdir(parents=True)
    (home / "pace" / "example.org").write_text("x", encoding="utf-8")
    waits: list[float] = []

    state.pace("example.org", 1.0, clock=lambda: 5.0, sleep=waits.append)

    assert waits == []


def test_write_private_makes_a_file_that_only_the_user_can_read(
    tmp_path: Path,
) -> None:
    """A file with a private value has mode 0600."""
    path = tmp_path / "a" / "settings.yml"

    state.write_private(path, "secret: x\n")

    assert path.read_text(encoding="utf-8") == "secret: x\n"
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == stat.S_IRUSR | stat.S_IWUSR


def test_write_private_replaces_the_file(tmp_path: Path) -> None:
    """A second write replaces the text, and leaves no temporary file."""
    path = tmp_path / "settings.yml"
    state.write_private(path, "one")

    state.write_private(path, "two")

    assert path.read_text(encoding="utf-8") == "two"
    assert [p.name for p in tmp_path.iterdir()] == ["settings.yml"]


def test_json_records_go_back_and_forth(tmp_path: Path) -> None:
    """A process record is a JSON file."""
    path = tmp_path / "default.json"

    state.write_json(path, {"pid": 12, "port": 8888})

    assert state.read_json(path) == {"pid": 12, "port": 8888}


@pytest.mark.parametrize("text", [None, "{not json"])
def test_a_missing_or_damaged_record_is_none(tmp_path: Path, text: str | None) -> None:
    """A record that does not exist or does not parse gives None."""
    path = tmp_path / "default.json"
    if text is not None:
        path.write_text(text, encoding="utf-8")

    assert state.read_json(path) is None


@pytest.mark.usefixtures("home")
def test_a_cached_file_is_read_until_it_is_too_old() -> None:
    """The cache gives the data while it is newer than the age limit."""
    state.write_cache("collinfo.json", b"[]", clock=lambda: 1000.0)

    assert state.read_cache("collinfo.json", 60, clock=lambda: 1059.0) == b"[]"
    assert state.read_cache("collinfo.json", 60, clock=lambda: 1061.0) is None


@pytest.mark.usefixtures("home")
def test_a_missing_cached_file_is_none() -> None:
    """There is no cached file before the first write."""
    assert state.read_cache("collinfo.json", 60) is None


@pytest.mark.skipif(os.name != "posix", reason="the test uses POSIX modes")
def test_a_state_folder_that_is_read_only_fails_the_write_check(home: Path) -> None:
    """The folder exists, but the user cannot write a file in it."""
    home.mkdir()
    home.chmod(0o500)
    try:
        with pytest.raises(SetupMissingError) as caught:
            state.check_writable()
    finally:
        home.chmod(0o700)

    assert caught.value.code == "state_not_writable"


@pytest.mark.parametrize("value", ["   ", ""])
def test_lmt_home_with_only_spaces_is_the_same_as_none(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """A variable with only spaces does not select a relative folder."""
    monkeypatch.setenv("LMT_HOME", value)

    assert state.state_dir().name == "lost-media-toolkit"


def test_lmt_home_expands_the_home_folder_and_is_absolute(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A settings file gives ~ with no shell, so the toolkit expands it."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("LMT_HOME", "~/lmt")

    assert state.state_dir() == tmp_path / "lmt"


def test_a_relative_lmt_home_is_made_absolute(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The folder does not change with the current folder of a later call."""
    monkeypatch.setenv("LMT_HOME", "rel")

    assert state.state_dir() == tmp_path / "rel"


def test_a_cache_name_is_safe_in_a_file_name(home: Path) -> None:
    """A name with a slash stays inside the cache folder."""
    path = state.write_cache("../x/collinfo.json", b"[]")

    assert path.parent == home / "cache"


def test_the_cache_write_leaves_no_temporary_file(home: Path) -> None:
    """The cache file is replaced in one step, so a reader never sees a part."""
    state.write_cache("collinfo.json", b"[1]")
    state.write_cache("collinfo.json", b"[2]")

    assert [p.name for p in (home / "cache").iterdir()] == ["collinfo.json"]
    assert state.read_cache("collinfo.json", 60) == b"[2]"


@pytest.mark.usefixtures("home")
def test_a_lock_that_another_process_keeps_stops_the_command(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A lock that does not come free gives a clear error, not a defect."""
    monkeypatch.setattr(state, "LOCK_TIMEOUT", 0.01)
    held = state.lock("pace-example.org")
    held.acquire()
    try:
        with pytest.raises(SetupMissingError) as caught:
            state.pace("example.org", 1.0, sleep=lambda _: None)
    finally:
        held.release()

    assert caught.value.code == "state_locked"


def test_a_file_that_another_process_reads_is_replaced_a_moment_later(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows refuses to replace a file that another process has open."""
    replace = Path.replace
    refusals = [PermissionError("in use"), PermissionError("in use")]

    def busy(source: Path, target: Path) -> Path:
        if refusals:
            raise refusals.pop()
        return replace(source, target)

    monkeypatch.setattr(Path, "replace", busy)

    state.write_private(tmp_path / "record.json", "x")

    assert (tmp_path / "record.json").read_text(encoding="utf-8") == "x"


def test_a_file_that_stays_open_stops_the_replace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The wait has an end, and the error of the system goes to the caller."""

    def refuse(_source: Path, _target: Path) -> Path:
        message = "in use"
        raise PermissionError(message)

    monkeypatch.setattr(Path, "replace", refuse)

    with pytest.raises(PermissionError):
        state.write_private(tmp_path / "record.json", "x")

    assert list(tmp_path.iterdir()) == []


def test_a_failed_private_write_leaves_no_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the write fails, the temporary file goes."""

    def broken(*_: object, **__: object) -> None:
        message = "disk full"
        raise OSError(message)

    monkeypatch.setattr(state.Path, "replace", broken)

    with pytest.raises(OSError, match="disk full"):
        state.write_private(tmp_path / "a" / "settings.yml", "x")

    assert list((tmp_path / "a").iterdir()) == []


def add_file(folder: Path, name: str, size: int, changed: float) -> Path:
    """Write a file with a size and a time."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_bytes(b"x" * size)
    os.utime(path, (changed, changed))
    return path


def test_the_oldest_files_go_when_a_folder_is_too_large(home: Path) -> None:
    """The newest files stay, and a file of another type stays too."""
    old, middle, new = (add_file(home, f"{n}.json", 40, n) for n in (1, 2, 3))
    lock = add_file(home, "x.lock", 400, 0)

    state.drop_oldest(home, 100)

    assert not old.exists()
    assert all(path.exists() for path in (middle, new, lock))


def test_the_files_that_are_too_old_go(home: Path) -> None:
    """The age is the time since the last write."""
    old, new = (add_file(home, f"{changed}.json", 1, changed) for changed in (10, 20))

    state.drop_older(home, 15, clock=lambda: 30.0)

    assert not old.exists()
    assert new.exists()


def test_a_file_that_another_command_deleted_is_not_an_error(home: Path) -> None:
    """A link with no target stands for a file that goes during the read."""
    home.mkdir()
    (home / "gone.json").symlink_to(home / "nothing")

    state.drop_older(home, 0)
    state.drop_oldest(home, 0)
