"""The command `lmt check-stop`: its output, and the avenues with their entries."""

import json
import re
import time
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services.stop_check import STATES

from tests.toolkit.commands.stop_run import (
    DEPTH,
    DONE,
    STATE,
    change,
    check,
    long_run,
    new_file,
    note_of,
    told,
)

SHORT_TIME = 1.0


def test_a_file_that_agrees_with_a_stop_gives_no_point(tmp_path: Path) -> None:
    """The result still names what the command does not check."""
    result = check(long_run(tmp_path))

    assert result["points"] == []
    assert result["not_read"] == []
    assert result["brief"] is True
    assert "each step of the plan" in result["next"]
    assert "each byte of a media file" in result["next"]
    assert "the reason is true" in result["next"]


def test_the_command_reads_each_state_of_the_template(tmp_path: Path) -> None:
    """The template gives the form of an avenue, with its five states."""
    form = next(
        line
        for line in note_of(new_file(tmp_path), "Avenues").splitlines()
        if line.startswith("- A<n> |")
    )
    named = form.split("|")[2].strip(" <>").replace(" or ", ", ").split(", ")
    (tmp_path / "case").rename(tmp_path / "form")
    lines = [
        re.sub(r"<[^>]+>", "U1", form.replace(form.split("|")[2], f" {state} "))
        .replace("AU1", f"A{number}", 1)
        .replace("| U1 |", "| high |", 1)
        for number, state in enumerate(named, 1)
    ]
    result = check(long_run(tmp_path, *lines))

    assert tuple(named) == STATES
    assert result["not_read"] == []
    assert [point["text"].split(",")[0] for point in result["points"]] == [
        "A1 (high) is `open`",
        "A2 (high) is `working`",
    ]


def test_the_new_file_has_each_part_that_the_command_reads(tmp_path: Path) -> None:
    """With only a depth and a state, the command finds each section and each line."""
    path = change(new_file(tmp_path), DEPTH, "plan and leads")
    result = check(change(path, STATE, STATE.replace("intake", "working")))

    assert [point["text"].partition("`: write")[0] for point in result["points"]] == [
        "The line `Reason of the stop` is empty.",
        "The line `Total of the downloads` is `0 MB, with no limit yet",
    ]
    assert [each["text"] for each in result["not_read"]] == [
        "The section `## Avenues` has no line in the form `A<n> | priority | state`."
    ]


@pytest.mark.parametrize("state", ["done in part", "high", "finished"])
def test_a_state_that_is_not_in_the_form_is_a_point(tmp_path: Path, state: str) -> None:
    """The result gives the line, the avenue and the text of the state."""
    path = long_run(tmp_path, DONE, f"- A2 | high | {state} | the tapes | none | U1")
    points = check(path)["points"]

    text = path.read_text(encoding="utf-8").splitlines()
    assert text[points[0]["line"] - 1].startswith("- A2 |")
    assert [point["text"] for point in points] == [
        (
            f"A2 (high) has the state `{state}`, which is not one of the five states: "
            "open, working, done, needs the user, left out."
        ),
    ]


def test_an_avenue_with_no_state_is_a_point(tmp_path: Path) -> None:
    """An empty field is not a state."""
    path = long_run(tmp_path, "- A1 | low | | the tapes | none | go on")

    assert told(path) == ["A1 (low) has no state."]


def test_an_open_part_of_an_avenue_that_is_done_is_a_point(tmp_path: Path) -> None:
    """The result gives the words, and says that a blind spot is no open part."""
    path = long_run(
        tmp_path,
        "- A1 | high | done | the tapes | none | Not measured in full: one file",
        "- A2 | low | done | newspapers | none | the site is down, try it again",
        "- A3 | low | done | shops | none | not\nyet opened",
        "- A4 | low | done | clubs | none | nothing, and they do not read letters",
        "- A5 | low | done | fans | none | the film was not finished, try later years",
        "- A6 | low | done | lists | none | page 2\nnot read: page 3",
    )
    points = told(path)

    assert [point.split(",")[0] for point in points] == [
        "A1 (high) is `done`",
        "A2 (low) is `done`",
        "A3 (low) is `done`",
        "A6 (low) is `done`",
    ]
    assert '"Not measured"' in points[0]
    assert '"try it again"' in points[1]
    assert '"not yet opened"' in points[2]
    assert all("`## Dead ends`" in point for point in points)


def test_an_avenue_for_the_user_names_its_entry(tmp_path: Path) -> None:
    """An entry can stand at each place of the line, also in a line below it."""
    path = long_run(
        tmp_path,
        "- A1 | high | needs the user | a library | a visit | write to them",
        "- A2 | high | needs the user | a collector | a letter, U1 | wait",
        "- A3 | high | needs the user | a museum | a letter | U1 and U7",
        "- A4 | high | needs the user | a club | a letter\n  | the draft is in U1",
        "- A5 | high | done | a shop | none | U9 was a mistake",
    )

    assert told(path) == [
        (
            "A1 (high) is `needs the user`, and its line names no entry `U<n>` "
            "of `## For the user`."
        ),
        "A3 (high) names `U7`, and `## For the user` has no such entry.",
    ]


@pytest.mark.parametrize(
    "words",
    ["not searched yet", "not fully read", "still unread", "not listened to"],
)
def test_the_usual_words_for_an_open_part_are_known(tmp_path: Path, words: str) -> None:
    """These words are the ones of a search."""
    path = long_run(tmp_path, f"- A1 | high | done | the web | none | 3 lists {words}")

    assert len(told(path)) == 1


@pytest.mark.parametrize(
    "entries",
    [
        "## U1: The letter",
        "**U1** The letter",
        "- U1 | the letter",
        "- [x] U1: the letter",
        "### 1. U1: the letter",
        "### Possible breakthrough: U1: the letter",
    ],
)
def test_an_entry_can_have_another_form(tmp_path: Path, entries: str) -> None:
    """The agent writes the entry freely, also with a heading of another level."""
    avenue = "- A1 | high | needs the user | a library | U1 | wait"

    assert told(long_run(tmp_path, avenue, entries=entries)) == []


@pytest.mark.parametrize(
    "line",
    [
        "A1 | high | open | the web | none | go on",
        "* **A1** | high | **Open** | the web | none | go on",
        "| A1 | high | `open` | the web | none | go on |",
        "1. A1 | high | open. | the web | none | go on",
        "| 1 | A1 | high | open | the web | none | go on |",
        "| ✅ | A1 | high | open | the web | none | go on |",
        "- [ ] A1 | high | open | the web | none | go on",
        "- [x] **A1** | high | open | the web | none | go on",
        "• [A1] | high | open | the web | none | go on",
        "- Avenue A1 | high | open | the web | none | go on",
        "### A1 | high | open | the web | none | go on",
    ],
)
def test_an_avenue_can_have_another_form(tmp_path: Path, line: str) -> None:
    """The markers of a list, a table and a strong text do not change the fields."""
    points = told(long_run(tmp_path, line))

    assert points == [
        "A1 (high) is `open`, so the work on it is not complete.",
    ]


def test_a_line_that_the_command_cannot_read_is_named(tmp_path: Path) -> None:
    """The command does not guess the state of an avenue in free text."""
    path = long_run(
        tmp_path,
        DONE,
        "A1 and A2. The same recording can occur many times.",
        "- A2: the tapes, still open",
        "- A3 | open",
        "### A4: The clubs\n\n- State: open",
    )
    result = check(path)

    text = path.read_text(encoding="utf-8").splitlines()
    assert result["points"] == []
    assert [text[each["line"] - 1][:4] for each in result["not_read"]] == [
        "- A2",
        "- A3",
        "### ",
    ]
    assert result["not_read"][0]["text"] == (
        "The line of A2 is not in the form `A<n> | priority | state`."
    )


def test_each_section_that_is_missing_is_named(tmp_path: Path) -> None:
    """A section with another name gives no point, as the command cannot read it."""
    avenue = "- A2 | high | needs the user | a club | a letter, U1 | wait"
    path = long_run(tmp_path, avenue, entries="- a letter")
    for heading in ("## State", "## For the user"):
        change(path, f"{heading}\n", f"{heading} of the work\n")
    result = check(path)

    assert result["points"] == []
    assert [each["text"] for each in result["not_read"]] == [
        "The file has no section `## State`.",
        "The file has no section `## For the user`.",
    ]
    assert [each["line"] for each in result["not_read"]] == [None, None]

    change(path, "## Avenues\n", "## Ways\n")
    assert "The file has no section `## Avenues`." in [
        each["text"] for each in check(path)["not_read"]
    ]


def test_the_plain_text_gives_the_points_the_unread_parts_and_the_next_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stop for a find is correct with an open avenue, and the agent decides."""
    path = long_run(
        tmp_path,
        "- A1 | high | open | the web | none | go on",
        "- A2: a tape",
        entries="",
    )
    monkeypatch.chdir(path.parent / "files")
    result = CliRunner().invoke(main, ["check-stop"])

    lines = result.stdout.splitlines()
    assert result.exit_code == 0
    assert result.stderr == ""
    assert lines[0] == f"1 point in {path} does not agree with a stop:"
    assert re.fullmatch(r"- line \d+: A1 \(high\) is `open`, .+", lines[1])
    assert lines[2] == "The command could not read these parts:"
    assert re.fullmatch(r"- line \d+: The line of A2 is not in the form .+", lines[3])
    assert lines[4] == "The search log:"
    assert lines[-1].startswith("next: ")
    assert "You decide" in lines[-1]
    assert "Do not change a line only to make this list empty." in lines[-1]
    assert "a probable find" in lines[-1]


def test_a_long_list_stays_on_stdout(tmp_path: Path) -> None:
    """The command writes no file, also with more points than a usual result shows."""
    avenues = [f"- A{n} | low | open | a shop | none | go on" for n in range(1, 41)]
    path = long_run(tmp_path, *avenues)

    assert len(told(path)) == len(avenues)
    args = ["check-stop", "--investigation", str(path.parent)]
    assert CliRunner().invoke(main, args).stdout.count("is `open`") == len(avenues)
    assert list((path.parent / "files").iterdir()) == []


def test_a_folder_with_no_entry_file_is_a_usage_error(tmp_path: Path) -> None:
    """The message names the file and the two ways to give the folder."""
    for args in ([], ["--investigation", str(tmp_path)]):
        result = CliRunner().invoke(main, ["check-stop", *args, "--json"])

        error = json.loads(result.stdout)["error"]
        assert result.exit_code == click.UsageError.exit_code
        assert error["code"] == "no_investigation"
        assert error["not_done"] == "the command checked nothing."


def test_the_last_line_of_the_file_can_have_a_second_line(tmp_path: Path) -> None:
    """The reader joins the two lines also with no text after them."""
    path = new_file(tmp_path)
    path.write_text(
        "### Depth\n\nall avenues\n\n## For the user\n\n### U1: A letter\n\n"
        "## Avenues\n\n- A1 | high | needs the user | a club\n  | U1",
        encoding="utf-8",
    )

    assert told(path) == []


def test_a_form_feed_ends_no_line(tmp_path: Path) -> None:
    """The number of a line is the one that an editor shows."""
    path = long_run(tmp_path, "- A1 | high | nearly | a \f book")
    text = path.read_text(encoding="utf-8").split("\n")

    [point] = check(path)["points"]

    assert text[point["line"] - 1].startswith("- A1")


@pytest.mark.parametrize("character", [" ", "-", "1. "])
def test_a_long_line_of_marks_does_not_stop_the_command(
    tmp_path: Path, character: str
) -> None:
    """A page that somebody copied into the file can have such a line."""
    path = long_run(tmp_path)
    change(path, "## Leads\n", f"## Leads\n\n{character * 20_000}\n")
    start = time.process_time()

    check(path)

    assert time.process_time() - start < SHORT_TIME


def test_a_byte_that_is_not_utf_8_does_not_stop_the_command(tmp_path: Path) -> None:
    """An editor on Windows can write another encoding, or a mark at the start."""
    path = long_run(tmp_path)
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes() + b"\r\nCaf\xe9\r\n")

    assert check(path)["points"] == []


def test_a_file_in_utf_16_is_read(tmp_path: Path) -> None:
    """The redirection of an old PowerShell writes this encoding."""
    path = long_run(tmp_path, "- A1 | high | open | the web | none | go on")
    path.write_bytes(path.read_text(encoding="utf-8").encode("utf-16"))

    assert len(told(path)) == 1
