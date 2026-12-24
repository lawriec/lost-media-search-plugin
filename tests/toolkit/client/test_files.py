"""The investigation folder, and the names of the result files in it."""

import errno
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest
from lost_media_toolkit.client import files
from lost_media_toolkit.models.errors import InvalidInputError

NOW = datetime(2026, 12, 21, 9, 5, 7, tzinfo=UTC)
LOCAL_NOW = files.now


@pytest.fixture(autouse=True)
def in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run each test in a temporary current folder, with a fixed time."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(files, "now", lambda: NOW)
    return tmp_path


def test_the_investigation_folder_is_the_nearest_with_the_entry_file(
    in_tmp: Path,
) -> None:
    """A command in a subfolder of an investigation writes to that investigation."""
    (in_tmp / "case" / "files" / "deep").mkdir(parents=True)
    (in_tmp / "case" / "INVESTIGATION.md").write_text("# Case\n", encoding="utf-8")

    found = files.investigation_folder(in_tmp / "case" / "files" / "deep")

    assert found == in_tmp / "case"


def test_with_no_entry_file_the_investigation_folder_is_the_current_folder() -> None:
    """Outside an investigation, results go under the current folder."""
    assert files.investigation_folder() == Path.cwd()


def test_result_path_names_the_time_the_command_and_a_slug(in_tmp: Path) -> None:
    """A result file goes to files/ with a name that sorts by time."""
    path = files.result_path("archive-get", "https://Example.org/a?b=1", "json")

    assert (
        path
        == in_tmp / "files" / "20261221-090507-archive-get-https-example-org-a-b-1.json"
    )
    assert path.parent.is_dir()


def test_result_path_never_gives_a_file_that_exists() -> None:
    """Two results in one second get two files."""
    first = files.result_path("search", "q", "txt")
    first.write_text("", encoding="utf-8")

    second = files.result_path("search", "q", "txt")

    assert second.name == "20261221-090507-search-q-2.txt"


def test_result_path_uses_out_when_the_user_gives_it(in_tmp: Path) -> None:
    """--out PATH replaces the default name, and its folder is made."""
    path = files.result_path("captions", "x", "txt", out=Path("a/b.txt"))

    assert path == in_tmp / "a" / "b.txt"
    assert path.parent.is_dir()


@pytest.mark.parametrize(
    ("text", "slug"),
    [
        ("The Lost Pilot!", "the-lost-pilot"),
        ("ルパン三世 CM ペプシ", "ルパン三世-cm-ペプシ"),
        ("--", ""),
        ("a" * 80, "a" * 60),
        ("a" * 59 + " b", "a" * 59),
        ("हिन्दी फ़िल्म", "हिन्दी-फ़िल्म"),
        ("ルパン" * 30, "ルパン" * 13 + "ル"),
        ("CON", "con-1"),
        ("lpt9", "lpt9-1"),
    ],
)
def test_slugify_keeps_letters_and_digits_of_each_script(text: str, slug: str) -> None:
    """A slug is safe in a file name on each operating system."""
    assert files.slugify(text) == slug


def test_result_path_reserves_the_file() -> None:
    """The path exists at once, so a second process gets another name."""
    first = files.result_path("search", "q", "txt")

    assert first.exists()
    assert files.result_path("search", "q", "txt") != first


def test_now_is_the_local_time_with_its_zone() -> None:
    """The name of a result file uses the local time of the user."""
    assert LOCAL_NOW().tzinfo is not None


def test_a_result_file_gets_its_name_after_its_data_is_complete(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """While the data goes to the disk, the only file has the extension `.part`."""
    seen: list[str] = []
    write_bytes = Path.write_bytes

    def watched(path: Path, data: bytes) -> int:
        written = write_bytes(path, data)
        seen.extend(entry.name for entry in path.parent.iterdir())
        return written

    monkeypatch.setattr(Path, "write_bytes", watched)

    path = files.write_result("frame", "film", "png", b"picture")

    assert [name.endswith(".part") for name in seen] == [True]
    assert path.read_bytes() == b"picture"
    assert list((tmp_path / "files").iterdir()) == [path]


def test_a_link_gets_its_new_data_in_the_folder_of_its_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The target can be on another disk, and a rename works only on one disk."""
    target = tmp_path / "disk" / "real.txt"
    target.parent.mkdir()
    (tmp_path / "link.txt").symlink_to(target)
    folders: list[Path] = []
    write = Path.write_bytes

    def watched(path: Path, data: bytes) -> int:
        folders.append(path.parent)
        return write(path, data)

    monkeypatch.setattr(Path, "write_bytes", watched)

    files.write_result("captions", "x", "txt", b"new", out=tmp_path / "link.txt")

    assert folders == [target.parent]
    assert target.read_bytes() == b"new"


def test_a_write_that_fails_leaves_no_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A full disk can stop a write in the middle of the data."""

    def full(path: Path, data: bytes) -> int:
        with path.open("wb") as file:
            file.write(data[:3])
        raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))

    monkeypatch.setattr(Path, "write_bytes", full)

    with pytest.raises(InvalidInputError) as caught:
        files.write_result("frame", "film", "png", b"picture")

    assert caught.value.code == "not_writable"
    assert "No space left on device" in caught.value.message
    assert list((tmp_path / "files").iterdir()) == []


def test_a_result_path_below_a_file_cannot_be_written(tmp_path: Path) -> None:
    """The option --out can name a folder that cannot exist."""
    (tmp_path / "film.mp4").touch()

    with pytest.raises(InvalidInputError):
        files.write_result(
            "frame", "film", "png", b"", out=tmp_path / "film.mp4" / "a.png"
        )


def test_a_selected_folder_is_the_investigation_for_a_block(tmp_path: Path) -> None:
    """The option --investigation is for each file that the command writes."""
    before = files.investigation_folder()

    with files.selected(tmp_path / "other"):
        assert files.investigation_folder() == tmp_path / "other"
        assert files.result_path("a", "b", "txt").parent == tmp_path / "other/files"

    assert files.investigation_folder() == before
