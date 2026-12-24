"""The section "The search log" of `lmt check-stop`."""

import os
from datetime import UTC, datetime
from pathlib import Path

import pytest

from tests.toolkit.commands.stop_run import check, long_run, new_file
from tests.toolkit.log_run import FILE, line, run, write

REMINDER = (
    "Compare the search log with INVESTIGATION.md, and update the file before you "
    "stop: each result that you used, each dead end, and each place that gave an error."
)
COUNT_END = "after the last change of INVESTIGATION.md. `lmt log` gives the full list."
MOST_CHARACTERS = 300
CHANGE = datetime(2026, 12, 22, 12, tzinfo=UTC).timestamp()
BEFORE, AFTER = "2026-12-22T11:59:59Z", "2026-12-22T12:00:01Z"


def section(path: Path) -> list[str]:
    """Give the lines of the section, which ends before the next step."""
    lines = run("check-stop", "--investigation", str(path.parent)).stdout.splitlines()
    assert lines[-1].startswith("next: ")
    return lines[lines.index("The search log:") + 1 : -1]


@pytest.fixture
def path(tmp_path: Path) -> Path:
    """Give the entry file of a long run, with its last change."""
    made = long_run(tmp_path)
    os.utime(made, (CHANGE, CHANGE))
    return made


def test_an_empty_log_has_one_sentence(path: Path) -> None:
    """There is nothing to compare."""
    [sentence] = section(path)

    assert sentence.startswith("The search log is empty")
    assert "`lmt log add`" in sentence


def test_the_section_gives_the_numbers_and_the_reminder(path: Path) -> None:
    """The reminder comes also when no entry has an error."""
    write(path.parent, line(BEFORE), line(AFTER), line(AFTER))

    assert section(path) == [
        f"3 entries, and 2 {COUNT_END}",
        REMINDER,
    ]
    assert check(path)["search_log"] == {
        "entry_count": 3,
        "after_last_change": 2,
        "error_count": 0,
        "errors": [],
        "empty_count": 0,
        "empty": [],
        "problems": [],
        "reminder": REMINDER,
    }


def test_the_section_shows_the_errors_and_the_empty_results(path: Path) -> None:
    """These are the entries that an agent forgets first."""
    failed = line(BEFORE, command="browser", results=None, error="page_failed")
    empty = line(BEFORE, results=0)
    write(path.parent, failed, line(BEFORE), empty)

    assert section(path)[1:] == [
        "1 entry with an error:",
        f"- {BEFORE} | browser | clockman | error: page_failed | no file",
        "1 entry with no result:",
        f"- {BEFORE} | search | clockman | no results | no file",
        REMINDER,
    ]
    found = check(path)["search_log"]
    assert (found["errors"], found["empty"]) == ([failed], [empty])


def test_the_section_shows_the_last_10_entries_of_a_kind(path: Path) -> None:
    """`lmt log` gives the others."""
    rows = [line(BEFORE, input=f"word {n}", results=0) for n in range(12)]
    write(path.parent, *rows)

    lines = section(path)

    assert lines[1] == "12 entries with no result, and these are the last 10:"
    assert [each.split(" | ")[2] for each in lines[2:-1]] == [
        f"word {n}" for n in range(2, 12)
    ]
    found = check(path)["search_log"]
    assert (found["empty_count"], len(found["empty"])) == (12, 10)


def test_a_long_line_is_cut(path: Path) -> None:
    """One command can have 50 titles, and the section stays short."""
    write(path.parent, line(BEFORE, input="title " * 200, results=0))

    shown = section(path)[2]

    assert len(shown) == MOST_CHARACTERS
    assert shown.endswith("…")


def test_the_section_is_no_point_and_keeps_the_exit_code(path: Path) -> None:
    """The command cannot tell if the file has each result."""
    write(path.parent, line(AFTER, results=None, error="no_answer"))

    result = run("check-stop", "--investigation", str(path.parent))

    assert result.exit_code == 0
    assert check(path)["points"] == []


def test_a_task_with_no_brief_also_has_the_section(tmp_path: Path) -> None:
    """A short task keeps the same records."""
    path = new_file(tmp_path)
    write(path.parent, line())

    assert section(path)[-1] == REMINDER


def test_a_damaged_line_has_its_number_in_the_section(path: Path) -> None:
    """The agent must know that the numbers are not complete."""
    write(path.parent, "{")

    assert section(path) == [
        f"0 entries, and 0 {COUNT_END}",
        f"These lines of {FILE} are damaged: 1.",
        REMINDER,
    ]


def test_a_log_that_cannot_be_read_does_not_stop_the_check(path: Path) -> None:
    """The points do not depend on the log."""
    (path.parent / FILE).mkdir()

    lines = section(path)

    assert lines[1].startswith(f"{FILE} cannot be read: ")
    assert lines[-1] == REMINDER
