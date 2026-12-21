"""The investigation folder, and the names of the result files in it."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from lost_media_toolkit.client import files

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
    path = files.result_path("wayback", "https://Example.org/a?b=1", "json")

    assert (
        path
        == in_tmp / "files" / "20261221-090507-wayback-https-example-org-a-b-1.json"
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
