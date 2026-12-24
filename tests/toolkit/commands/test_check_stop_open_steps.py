"""The command `lmt check-stop`: the list of the open leads and the open entries."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.commands.stop_run import (
    ENTRY,
    change,
    check,
    long_run,
    new_file,
    note_of,
)


def with_leads(tmp_path: Path, leads: str, entries: str = ENTRY) -> Path:
    """Write a file with an approved brief and these leads."""
    path = long_run(tmp_path, entries=entries)
    return change(path, "## Leads\n", f"## Leads\n\n{leads}\n")


def names(path: Path, kind: str) -> list[str]:
    """Give the names of the open leads or of the open entries."""
    return [each["text"].partition(" |")[0] for each in check(path)[kind]]


def test_the_open_leads_and_entries_are_a_list_and_no_point(tmp_path: Path) -> None:
    """Each line has its number, the start of the item and its next action."""
    path = with_leads(
        tmp_path, f"- L1 | high | a tape {'x' * 200} | a forum | read the catalogue"
    )
    result = check(path)

    text = path.read_text(encoding="utf-8").splitlines()
    lead, entry = result["open_leads"][0], result["open_entries"][0]
    assert result["points"] == result["not_read"] == []
    assert text[lead["line"] - 1].startswith("- L1 |")
    assert lead["text"] == "L1 | high | a tape ... | read the catalogue"
    assert text[entry["line"] - 1] == "### U1: Send the letter"
    assert entry["text"] == "U1 | Send the letter"


def test_the_plain_text_shows_the_list_after_the_points(tmp_path: Path) -> None:
    """One sentence tells what the agent does with the list."""
    path = with_leads(tmp_path, "- L1 | high | a tape | a forum | read the catalogue")
    args = ["check-stop", "--investigation", str(path.parent)]
    lines = CliRunner().invoke(main, args).stdout.splitlines()

    assert lines[1].startswith(
        "For each open lead and each open entry below, make sure"
    )
    assert "alone by another route" in lines[1]
    assert "no point" in lines[1]
    assert lines[2].endswith(": L1 | high | a tape | a forum | read the catalogue")
    assert lines[3].endswith(": U1 | Send the letter")
    assert lines[4] == "The search log:"


def test_a_file_with_no_open_lead_and_no_open_entry_shows_no_list(
    tmp_path: Path,
) -> None:
    """The new file has only the notes of its sections."""
    path = long_run(tmp_path, entries="")
    args = ["check-stop", "--investigation", str(path.parent)]

    assert check(path)["open_leads"] == check(path)["open_entries"] == []
    assert "open lead" not in CliRunner().invoke(main, args).stdout


def test_the_form_of_the_template_is_read(tmp_path: Path) -> None:
    """The template gives the three states of an entry, and only one is open."""
    note = note_of(new_file(tmp_path), "For the user")
    (tmp_path / "case").rename(tmp_path / "form")
    form = note[note.index("### U<n>:") :].replace("<n>", "1")
    choice = form.partition("- State: ")[2].partition(" on <date>")[0]
    states = choice.strip("<>").replace(" or ", ", ").split(", ")
    entries = [
        form.replace("U1", f"U{number}").replace(choice, state)
        for number, state in enumerate(states, 1)
    ]
    path = long_run(tmp_path, entries="\n".join(entries))

    assert states == ["open", "done", "refused"]
    assert names(path, "open_entries") == ["U1"]


@pytest.mark.parametrize(
    "lead",
    [
        "- L1 | closed | the tape is online | F8 | none",
        "- L1 | closed, see L22 | the tape | F8 | none",
        "- L1 | high | the tape | F8 | **done** on 2026-12-24",
        "- L1 | high | the tape | F8 | done: it is online",
        "- [x] L1 | high | the tape | F8 | read it",
        "- L1 | high | the tape | F8 | done 2026-12-24",
        "- L1: the tape\n  State: closed",
        "### L1: The tape\n\n- Source: F8\n- **State:** done, no copy",
        "| L1 | high | the tape | F8 | dead end |",
    ],
)
def test_a_closed_lead_is_not_in_the_list(tmp_path: Path, lead: str) -> None:
    """The form of a lead has no state, so an agent writes the end at each place."""
    assert names(with_leads(tmp_path, lead), "open_leads") == []


@pytest.mark.parametrize(
    "lead",
    [
        "- L1 | high | closed captions of the tape | F8 | read them",
        "- L1 | high | the tape | F8 | done in part",
        "- L1 | high | refused letters of the station | F8 | read them",
        "- L1 | high | the tape | F8 | in progress",
        "- L1 | high | Dropped by the network in 1983, see F8 | F8 | read the memo",
        "- L1 | high | Finished, and sold abroad | F8 | ask the lab",
        "- L1 | high | Dead End (1937), the trailer | F8 | search the collectors",
        "- L1: Dead End (1937), the trailer",
        "- L1 | high | the station | Closed, but it has an archive | search it",
        "### L1: Withdrawn, and never sold\n\n- Next: ask the lab",
        "- L1 | high | the catalogue | refused by the site (HTTP 403) | search it",
        "- L1 | high | the inventory | F9 | refused: HTTP 400, U12",
        "- L1 | high | the comments | done with 47 of 61 videos | read the rest",
        "* **L1**: the tape",
        "L1",
        "| 1 | L1 | high | the tape | F8 | read it |",
        "- Lead L1 | high | the tape | F8 | read it",
        "### L1: The tape\n\nL1 is the best one.\n\n- State: open, and U1 is done",
    ],
)
def test_a_lead_with_no_clear_end_is_in_the_list(tmp_path: Path, lead: str) -> None:
    """A lead that the reader leaves out costs more than one line too many."""
    assert names(with_leads(tmp_path, lead), "open_leads") == ["L1"]


def test_headings_and_lines_can_stand_in_one_section(tmp_path: Path) -> None:
    """A line that names an item with its own heading is no second item."""
    leads = "### L1: A tape\n\n- L2 has the same source\n\n### L2: A film\n\n- L3 | low"
    path = with_leads(tmp_path, leads)

    assert names(path, "open_leads") == ["L1", "L2", "L3"]
    assert [each["text"] for each in check(path)["open_leads"]] == [
        "L1 | A tape",
        "L2 | A film",
        "L3 | low",
    ]


def test_a_section_with_no_item_that_the_command_knows_is_named(
    tmp_path: Path,
) -> None:
    """The empty list does not tell that no lead is open."""
    path = with_leads(tmp_path, "The tape of the forum.", entries="Send a letter.")

    assert [each["text"] for each in check(path)["not_read"]] == [
        "The section `## Leads` has no line that starts with `L<n>`.",
        "The section `## For the user` has no line that starts with `U<n>`.",
    ]
    change(path, "## Leads\n", "## Clues\n")
    assert "The file has no section `## Leads`." in [
        each["text"] for each in check(path)["not_read"]
    ]
