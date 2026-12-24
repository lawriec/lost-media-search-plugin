"""The command `lmt init`: the folder of a new investigation."""

import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import files
from lost_media_toolkit.commands.cli import main

NOW = datetime(2026, 12, 21, 23, 59, 59, tzinfo=UTC)
SKILL = (
    Path(__file__)
    .parents[3]
    .joinpath("plugins", "lost-media-toolkit", "skills", "lost-media-search")
)

SECTIONS = [
    "## State",
    "## Brief",
    "### Target",
    "### Depth",
    "### Cost limit",
    "### Stop rule",
    "### Standing approvals",
    "### Plan",
    "### Known facts",
    "### What other people tried",
    "## Forms of the target",
    "## Avenues",
    "## For the user",
    "## Dead ends",
    "## Leads",
    "## Findings",
    "## Contacts",
    "## Timeline",
]

REASONS = [
    "the full target is found and the find passed its checks",
    "the depth is done",
    "each open step of the depth needs the user",
    "only the user can confirm a probable find of the full target",
]


def headings(entry: str) -> list[str]:
    """Give the headings of an entry file, without the forms in its comments."""
    shown = re.sub(r"<!--.*?-->", "", entry, flags=re.DOTALL)
    return [line for line in shown.splitlines() if line.startswith("##")]


def test_init_makes_the_folder_with_the_entry_file(tmp_path: Path) -> None:
    """The folder holds INVESTIGATION.md, a search log and three folders."""
    result = CliRunner().invoke(main, ["init", "test-case", "--in", str(tmp_path)])

    folder = tmp_path / "test-case"
    assert result.exit_code == 0, result.output
    assert sorted(path.name for path in folder.iterdir()) == [
        "INVESTIGATION.md",
        "contacts",
        "files",
        "posts",
        "search-log.md",
    ]
    assert all((folder / name).is_dir() for name in ("contacts", "posts", "files"))


def test_the_entry_file_has_the_title_the_date_and_each_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The template gives the sections of the entry file."""
    monkeypatch.setattr(files, "now", lambda: NOW)
    CliRunner().invoke(main, ["init", "The Lost Pilot", "--in", str(tmp_path)])

    text = (tmp_path / "the-lost-pilot" / "INVESTIGATION.md").read_text(
        encoding="utf-8"
    )
    lines = text.splitlines()
    assert lines[0] == "# The Lost Pilot"
    assert "- Last session: 2026-12-21" in lines
    assert "- Skill: lost-media-search" in lines
    assert headings(text) == SECTIONS


def test_the_entry_file_tells_the_agent_to_keep_its_form(tmp_path: Path) -> None:
    """An agent that writes the file again must keep the headings and the state."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    text = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    before_the_state = text.partition("## State")[0]
    assert "Keep each heading, also of an empty section" in before_the_state
    assert "each line of the state" in before_the_state


def test_the_entry_file_holds_the_stop_rule_of_the_skill(tmp_path: Path) -> None:
    """The brief is the anchor of a long run, so it has the full rule as text."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    text = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    rule = text.partition("### Stop rule\n\n")[2].partition("\n\n")[0]
    assert rule.startswith("After the approval, the agent stops for four reasons only.")
    assert f"\n\n{rule}\n\n" in (SKILL / "SKILL.md").read_text(encoding="utf-8")


def test_the_state_has_an_empty_line_for_the_reason_of_the_stop(
    tmp_path: Path,
) -> None:
    """A stop with no reason is visible, and each reason has the words of the rule."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    text = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    state = text.partition("## State\n")[2].partition("## Brief")[0]
    shown, _, note = state.partition("<!--")
    assert "\n- Reason of the stop:\n" in shown
    assert "\n- Total of the downloads: 0 MB, with no limit yet\n" in shown
    reasons = re.findall(r"^- (.+)$", note, flags=re.MULTILINE)
    rule = text.partition("### Stop rule\n\n")[2].partition("\n\n")[0].casefold()
    assert reasons == REASONS
    assert all(reason in rule for reason in reasons)
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    assert "`Reason of the stop`" in (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "\n- `Reason of the stop`" in records
    assert "\n- `Total of the downloads`" in records


def test_the_entry_file_gives_the_mark_of_a_possible_breakthrough(
    tmp_path: Path,
) -> None:
    """The template has the condition of the skill, and the mark of the records."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    entry = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    note = entry.partition("## For the user\n\n<!--")[2].partition("-->")[0]
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    condition = skill.partition("A possible breakthrough is ")[2].partition(".\n")[0]
    assert condition.startswith("evidence that a named person or place")
    assert condition in note
    assert "Possible breakthrough:" in note
    assert "Possible breakthrough:" in records


def test_the_entry_file_tells_when_an_avenue_is_not_done(tmp_path: Path) -> None:
    """The line of an avenue shows open work also to an agent that lost the skill."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    entry = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    note = entry.partition("## Avenues\n\n<!--")[2].partition("-->")[0]
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    condition = skill.partition("No avenue is `done` while ")[2].partition(".\n")[0]
    assert condition.startswith("its line names a part")
    assert f"No avenue is done while {condition}.\n" in note


def test_the_entry_file_asks_for_the_approval_of_the_brief_itself(
    tmp_path: Path,
) -> None:
    """An agent can take the answers at the alignment as the approval of a brief."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    text = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    note = text.partition("## Brief\n\n<!--")[2].partition("-->")[0]
    assert "one message with the full text of each part" in note
    assert "An answer at the alignment is not the approval." in note


def test_the_entry_file_gives_the_states_that_the_skill_gives(tmp_path: Path) -> None:
    """A later session looks for one of these states, so the two lists agree."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    entry = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    start = "The state of the investigation is one of these:"
    described = records.partition(f"{start}\n\n")[2].partition("\n\n")[0]
    states = [
        line.removeprefix("- ").partition(":")[0] for line in described.splitlines()
    ]
    assert f"{start} {', '.join(states)}." in entry


def test_the_alignment_asks_for_each_depth_of_the_skill() -> None:
    """The user selects one of the depths, so the form has each one."""
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    table = skill.partition("| Depth |")[2].partition("\n\n")[0]
    depths = [row.split("`")[1] for row in table.splitlines() if row.startswith("| `")]
    form = records.partition("**Depth:**")[2].partition("```")[0].casefold()
    assert len(depths) == form.count("\n- ")
    assert all(f"\n- {depth}" in form for depth in depths)


def test_the_brief_has_the_headings_that_the_skill_gives() -> None:
    """The agent writes the brief in the form of the file about the records."""
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    form = records[records.index("```markdown\n## Brief") :].partition("\n```\n")[0]
    brief = SECTIONS[
        SECTIONS.index("## Brief") : SECTIONS.index("## Forms of the target")
    ]
    assert headings(form) == brief


@pytest.mark.parametrize("start", ["- <form> |", "- A<n> |", "### U<n>:", "### F<n>:"])
def test_the_entry_file_shows_the_forms_that_the_skill_gives(
    tmp_path: Path, start: str
) -> None:
    """A later session can write an entry with no other file, and the forms agree."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    entry = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    form = records[records.index(start) :].partition("\n```")[0]
    assert f"{form}\n-->" in entry


def test_the_entry_file_names_the_sections_of_a_contact_record(tmp_path: Path) -> None:
    """An agent can write the record from the note, and the names agree."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    entry = (tmp_path / "case" / "INVESTIGATION.md").read_text(encoding="utf-8")
    note = entry.partition("## Contacts\n\n<!--")[2].partition("-->")[0]
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    form = records[records.index("# <name or organisation>") :].partition("\n```")[0]
    names = [line.removeprefix("## ") for line in headings(form)]
    assert f"the sections {', '.join(names[:-1])} and {names[-1]}." in note
    assert "draft, not approved, not sent" in note
    assert "draft, not approved, not sent" in form


def test_init_uses_the_current_folder_by_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no --in, the folder goes into the current folder."""
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(main, ["init", "case", "--json"])

    envelope = json.loads(result.stdout)
    result_fields = envelope["result"]
    assert result_fields["path"] == str(tmp_path / "case")
    assert result_fields["slug"] == "case"
    assert envelope["files"] == [str(tmp_path / "case" / "INVESTIGATION.md")]


def test_the_plain_text_gives_the_path_and_the_next_step(tmp_path: Path) -> None:
    """A person sees where the folder is and what to do next."""
    result = CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    assert str(tmp_path / "case") in result.stdout
    assert "INVESTIGATION.md" in result.stdout


def test_the_search_log_shows_the_form_of_a_line(tmp_path: Path) -> None:
    """The new log has no search, and a note gives the form that the skill gives."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])

    log = (tmp_path / "case" / "search-log.md").read_text(encoding="utf-8")
    records = (SKILL / "techniques" / "intake-and-records.md").read_text("utf-8")
    form = next(line for line in records.splitlines() if line.startswith("- <date> |"))
    assert log.startswith("<!-- Write one line for each search")
    assert "Give the full query or address in each line" in log
    assert form in log
    assert log.rstrip().endswith("-->")


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_the_result_tells_the_agent_to_read_the_entry_file_first(
    tmp_path: Path, options: tuple[str, ...]
) -> None:
    """An agent that does not read the file cannot see the form that it must keep."""
    result = CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path), *options])

    assert "Read that file before you write in it" in result.stdout
    assert "keep its headings and the lines of its state" in result.stdout


def test_the_result_asks_for_the_records_of_a_task_with_no_brief(
    tmp_path: Path,
) -> None:
    """An agent with a short task writes no brief, and it must still keep records."""
    result = CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path), "--json"])

    next_step = json.loads(result.stdout)["result"]["next"]
    assert "Keep records also when there is no brief." in next_step
    assert "one line into search-log.md for each search" in next_step
    form = next_step.splitlines()[-1]
    assert form.startswith("- <date> |")
    assert form in (tmp_path / "case" / "search-log.md").read_text(encoding="utf-8")
    assert f"Run each lmt command in {tmp_path / 'case'}." in next_step


@pytest.mark.parametrize(
    ("name", "slug"),
    [
        ("Ninja Turtles (1987) pilot!", "ninja-turtles-1987-pilot"),
        ("ルパン三世 CM", "ルパン三世-cm"),
        ("  --a--b--  ", "a-b"),
    ],
)
def test_the_folder_name_is_a_slug_of_the_name(
    tmp_path: Path, name: str, slug: str
) -> None:
    """The slug keeps letters and digits of each script, in lower case."""
    result = CliRunner().invoke(main, ["init", name, "--in", str(tmp_path), "--json"])

    assert json.loads(result.stdout)["result"]["slug"] == slug


def test_a_name_with_no_letters_or_digits_is_a_usage_error(tmp_path: Path) -> None:
    """The folder needs a name."""
    result = CliRunner().invoke(main, ["init", "?!", "--in", str(tmp_path), "--json"])

    assert result.exit_code == click.UsageError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "invalid_name"


def test_a_folder_that_exists_is_not_written_over(tmp_path: Path) -> None:
    """The command never writes over a file."""
    (tmp_path / "case").mkdir()
    (tmp_path / "case" / "notes.md").write_text("mine", encoding="utf-8")

    result = CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path), "--json"])

    assert result.exit_code == click.UsageError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "folder_exists"
    assert (tmp_path / "case" / "notes.md").read_text(encoding="utf-8") == "mine"
    assert sorted(p.name for p in (tmp_path / "case").iterdir()) == ["notes.md"]


def test_a_folder_that_cannot_be_made_is_a_usage_error(tmp_path: Path) -> None:
    """A parent that is read-only gives the error, and not a defect."""
    if os.name != "posix" or os.geteuid() == 0:
        pytest.skip("the test uses POSIX modes, and root can write each folder")
    parent = tmp_path / "read-only"
    parent.mkdir()
    parent.chmod(0o500)
    try:
        result = CliRunner().invoke(
            main, ["init", "case", "--in", str(parent), "--json"]
        )
    finally:
        parent.chmod(0o700)

    assert result.exit_code == click.UsageError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "folder_not_made"
