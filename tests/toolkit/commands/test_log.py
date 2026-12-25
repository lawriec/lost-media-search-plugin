"""The commands `lmt log` and `lmt log add`."""

import json
import os
import sys
from pathlib import Path
from typing import Any

import click
import pytest
from lost_media_toolkit.commands.log import SHOWN_ENTRIES, START

from tests.toolkit.log_run import FILE, case, envelope, line, lines_of, run, write

USAGE = click.UsageError.exit_code
MANY = 30
FOUND = line("2026-12-20T10:00:00Z", files=["files/a", "files/b"])
EMPTY = line("2026-12-21T10:00:00Z", command="wiki search", input="a 'b c'", results=0)
FAILED = line(
    "2026-12-22T10:00:00Z", command="browser", results=None, error="page_failed"
)
DONE = line("2026-12-23T10:00:00Z", command="ask", results=None)
ONE = line("2026-12-23T10:00:01Z", results=1)
STEP = line(
    "2026-12-24T10:00:00Z",
    command="yt-dlp",
    results=None,
    note="nothing\nnew",
    by="agent",
)


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run in the folder of a new investigation."""
    made = case(tmp_path)
    monkeypatch.chdir(made)
    return made


def test_the_log_is_a_markdown_list_in_the_order_of_the_time(folder: Path) -> None:
    """A long command writes its line after a short one that started later."""
    write(folder, STEP, FOUND, EMPTY, ONE, FAILED, DONE)

    result = run("log")

    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "6 entries in the search log:",
        "- 2026-12-20T10:00:00Z | search | clockman | 3 results | files/a, files/b",
        "- 2026-12-21T10:00:00Z | wiki search | a 'b c' | no results | no file",
        "- 2026-12-22T10:00:00Z | browser | clockman | error: page_failed | no file",
        "- 2026-12-23T10:00:00Z | ask | clockman | done | no file",
        "- 2026-12-23T10:00:01Z | search | clockman | 1 result | no file",
        "- 2026-12-24T10:00:00Z | yt-dlp | clockman | nothing new | no file",
    ]


@pytest.mark.parametrize(
    ("options", "times"),
    [
        (("--errors",), [FAILED]),
        (("--empty",), [EMPTY]),
        (("--errors", "--empty"), [EMPTY, FAILED]),
        (("--from", "2026-12-24"), [STEP]),
        (("--to", "2026-12-20"), [FOUND]),
        (("--from", "2026-12-21", "--to", "2026-12-22", "--errors"), [FAILED]),
        (("--to", "2025"), []),
    ],
)
def test_the_filters_keep_the_entries_that_fit(
    folder: Path, options: tuple[str, ...], times: list[dict[str, Any]]
) -> None:
    """The dates are in UTC, and they include their full day or year."""
    write(folder, FOUND, EMPTY, FAILED, DONE, STEP)

    result = envelope("log", *options)["result"]

    assert result == {"count": len(times), "entries": times}


def test_a_filter_with_no_entry_says_so(folder: Path) -> None:
    """The log has entries, so it is not empty."""
    write(folder, FOUND)

    result = run("log", "--errors")

    assert result.stdout == "0 of 1 entry in the search log.\n"


def test_a_new_investigation_has_an_empty_log(folder: Path) -> None:
    """The first command makes the file."""
    result = run("log")

    assert result.stdout == "The search log is empty.\n"
    assert not (folder / FILE).exists()


def test_a_long_log_shows_its_end_and_a_file_has_all_of_it(folder: Path) -> None:
    """A later session needs the last searches first."""
    write(folder, *(line(input=f"word {number}") for number in range(MANY)))

    plain = run("log").stdout.splitlines()
    result = envelope("log")

    assert len(plain) == 1 + SHOWN_ENTRIES
    assert f"word {MANY - 1}" in plain[-1]
    path = Path(plain[0].partition(f"All {MANY} are in ")[2].rstrip("."))
    assert "word 0 " in path.read_text(encoding="utf-8")
    assert path.parent == folder / "files"
    assert len(result["result"]["entries"]) == SHOWN_ENTRIES
    assert result["result"]["entries"][-1]["input"] == f"word {MANY - 1}"
    full = json.loads(Path(result["files"][0]).read_text(encoding="utf-8"))
    assert len(full["entries"]) == full["count"] == MANY


@pytest.mark.parametrize(
    "damage",
    [
        "{",
        "[]",
        "{}",
        json.dumps(line("yesterday")),
        json.dumps(line("2026-12-24T10:00:00")),
        json.dumps(line(command=None)),
        json.dumps(line(files=[1])),
        json.dumps(line(files=None)),
        json.dumps(line(note=1)),
        json.dumps(line(results="3")),
        json.dumps(line(results=True)),
    ],
)
def test_a_damaged_line_is_a_warning_and_the_others_stay(
    folder: Path, damage: str
) -> None:
    """A person can edit the file, and the other lines are still true."""
    write(folder, FOUND, "", damage, EMPTY)

    result = envelope("log")

    assert result["result"]["entries"] == [FOUND, EMPTY]
    assert result["warnings"] == [f"These lines of {FILE} are damaged: 3."]


def test_a_line_that_is_not_utf_8_is_damaged(folder: Path) -> None:
    """The reader reads each line alone."""
    write(folder, FOUND)
    with (folder / FILE).open("ab") as file:
        file.write(b'{"time": "\xff"}\n')

    assert "damaged: 2." in run("log").stderr


def test_a_log_that_cannot_be_read_is_an_error(folder: Path) -> None:
    """An empty list would say that there was no search."""
    (folder / FILE).mkdir()

    error = envelope("log")["error"]

    assert (error["code"], error["exit"]) == ("no_file", USAGE)
    assert FILE in error["message"]


@pytest.mark.parametrize("args", [("log",), ("log", "add", "a", "b", "--result", "c")])
def test_the_log_needs_an_investigation(args: tuple[str, ...]) -> None:
    """There is no log outside an investigation."""
    assert envelope(*args)["error"]["code"] == "no_investigation"


def test_the_period_must_not_start_after_its_end(folder: Path) -> None:
    """The error has the code of each other period."""
    write(folder, FOUND)

    error = envelope("log", "--from", "2026", "--to", "2025")["error"]

    assert error["code"] == "bad_range"


@pytest.mark.parametrize("line", ["[" * 200_000, json.dumps(FOUND | {"files": "abc"})])
def test_an_odd_line_is_damaged(folder: Path, line: str) -> None:
    """Another program can write anything into the file."""
    write(folder, FOUND)
    with (folder / FILE).open("a", encoding="utf-8") as file:
        file.write(line)

    result = envelope("log")

    assert result["warnings"] == [f"These lines of {FILE} are damaged: 2."]
    assert result["result"]["count"] == 1


def test_out_never_names_the_log(folder: Path) -> None:
    """A Markdown file in the place of the log would damage it."""
    error = envelope("log", "--out", FILE)["error"]

    assert error["code"] == "not_writable"
    assert not (folder / FILE).exists()


def test_out_writes_the_log_and_can_write_it_again(folder: Path) -> None:
    """The second file has the later entries too."""
    write(folder, FOUND)
    first = run("log", "--out", "search-log.md")
    write(folder, FOUND, EMPTY)
    second = envelope("log", "--out", "search-log.md")

    path = folder / "search-log.md"
    assert first.stdout == f"1 entry in the search log: {path}\n"
    assert second["files"] == [str(path)]
    assert second["result"] == {"count": 2, "path": str(path)}
    text = path.read_text(encoding="utf-8")
    assert text.startswith(f"{START}\n- 2026-12-20")
    assert text.count("\n- ") == 1 + 1


def test_out_can_write_over_its_file_after_an_editor_of_windows(folder: Path) -> None:
    """The editor changes the line ends, and the file is still one of the command."""
    write(folder, FOUND)
    run("log", "--out", "search-log.md")
    path = folder / "search-log.md"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))

    assert run("log", "--out", "search-log.md").exit_code == 0
    assert b"\r" not in path.read_bytes()


@pytest.mark.parametrize("text", ["", "# Search log\n\n- my line\n", "- 2026 | a"])
def test_out_never_writes_over_a_file_of_another_writer(
    folder: Path, text: str
) -> None:
    """An older investigation has a log that the agent wrote by hand."""
    path = folder / "search-log.md"
    path.write_text(text, encoding="utf-8")
    write(folder, FOUND)

    error = envelope("log", "--out", "search-log.md")["error"]

    assert (error["code"], error["exit"]) == ("not_writable", USAGE)
    assert path.read_text(encoding="utf-8") == text


@pytest.mark.parametrize("out", ["files", "x" * 5000])
def test_out_that_is_no_file_has_the_usual_code(folder: Path, out: str) -> None:
    """The system refuses the path, and that is no defect."""
    write(folder, FOUND)

    error = envelope("log", "--out", out)["error"]

    assert (error["code"], error["exit"]) == ("not_writable", USAGE)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no such pipe")
def test_out_that_names_a_pipe_does_not_wait(folder: Path) -> None:
    """A read from a pipe with no writer has no end."""
    os.mkfifo(folder / "pipe")

    assert envelope("log", "--out", "pipe")["error"]["code"] == "not_writable"


def test_add_writes_a_line_of_the_agent(folder: Path) -> None:
    """The toolkit does not see a search in a browser."""
    saved = folder / "files" / "page, one.html"
    other = folder / "files" / "two.png"
    saved.touch()
    other.touch()

    result = envelope(
        *("log", "add", "YouTube", "ルパン三世 CM", "--result", "20 results"),
        *("--file", "files/page, one.html", "--file", "files/two.png,files/two.png"),
    )

    assert result["result"] == {"path": str(folder / FILE)}
    [written] = lines_of(folder)
    assert written.pop("time").endswith("Z")
    assert written == {
        "command": "YouTube",
        "input": "ルパン三世 CM",
        "results": None,
        "error": None,
        "files": ["files/page, one.html", "files/two.png"],
        "note": "20 results",
        "by": "agent",
    }


def test_add_can_name_the_investigation_and_a_folder(folder: Path) -> None:
    """A download of yt-dlp can be a folder."""
    run(
        *("log", "add", "yt-dlp", "x", "--result", "3 videos", "--file", "files"),
        *("--investigation", str(folder)),
    )

    assert lines_of(folder)[0]["files"] == ["files"]


def test_add_needs_a_file_that_exists(folder: Path) -> None:
    """A line that names no real file is no evidence."""
    error = envelope("log", "add", "a", "b", "--result", "c", "--file", "d")["error"]

    assert error["code"] == "no_file"
    assert not (folder / FILE).exists()


def test_add_takes_a_list_that_is_too_long_for_a_path(folder: Path) -> None:
    """The system does not examine a name of this length."""
    names = [f"image-{number}.png" for number in range(MANY)]
    for name in names:
        (folder / name).touch()

    result = run(
        *("log", "add", "a", "b", "--result", "c", "--file", ",".join(names * 20))
    )
    error = envelope("log", "add", "a", "b", "--result", "c", "--file", "x" * 5000)

    assert result.exit_code == 0, result.output
    assert lines_of(folder)[0]["files"] == names
    assert error["error"]["code"] == "no_file"


def test_add_takes_no_empty_path(folder: Path) -> None:
    """An empty path would be the current folder."""
    result = run("log", "add", "a", "b", "--result", "c", "--file", "")

    assert result.exit_code == USAGE
    assert not (folder / FILE).exists()


def test_add_needs_a_result(folder: Path) -> None:
    """Also a search that found nothing has a result."""
    result = run("log", "add", "YouTube", "clockman")

    assert result.exit_code == USAGE
    assert "--result" in result.stderr
    assert not (folder / FILE).exists()


def test_add_writes_no_secret(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The agent can copy an address with a password."""
    monkeypatch.setenv("KAGI_API_KEY", "s-1234")

    run(
        *("log", "add", "curl s-1234", "https://ann:word@example.org/a"),
        *("--result", "the page of ftp://ann:word@example.org has s-1234"),
    )

    [written] = lines_of(folder)
    assert written["command"] == "curl ***"
    assert written["input"] == "https://example.org/a"
    assert written["note"] == "the page of ftp://example.org has ***"


@pytest.mark.skipif(os.name != "posix", reason="the test uses a folder as the file")
def test_add_stops_when_the_log_cannot_be_written(folder: Path) -> None:
    """The one work of the command is the line, so a warning is not sufficient."""
    (folder / FILE).mkdir()

    error = envelope("log", "add", "a", "b", "--result", "c")["error"]

    assert (error["code"], error["exit"]) == ("not_writable", USAGE)
    assert "did not get this line" in error["not_done"]


def test_an_option_before_add_is_an_error(folder: Path) -> None:
    """It would have no effect, and the line would go to another folder."""
    result = run("log", "--investigation", "x", "add", "a", "b", "--result", "c")

    assert result.exit_code == USAGE
    assert "give --investigation after" in result.stderr
    assert not (folder / FILE).exists()


def test_the_help_of_the_log_gives_its_options_and_its_command() -> None:
    """`lmt log` is a command, and also a group."""
    text = " ".join(run("log", "--help").stdout.split())

    assert "--errors" in text
    assert "Add a step that `lmt` does not see" in text


@pytest.mark.parametrize(
    "case_of_use", ["a browser", "yt-dlp", "web search of the harness", "user opened"]
)
def test_the_help_of_add_names_the_steps(case_of_use: str) -> None:
    """The agent must know which steps the toolkit does not see."""
    assert case_of_use in " ".join(run("log", "add", "--help").stdout.split())


def test_out_writes_no_secret(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A person shares this file, and a line can be older than the key."""
    write(folder, line(input="film k-123456789"))
    monkeypatch.setenv("KAGI_API_KEY", "k-123456789")

    assert run("log", "--out", "log.md").exit_code == 0

    text = Path("log.md").read_text(encoding="utf-8")
    assert "film ***" in text
    assert "k-123456789" not in text
