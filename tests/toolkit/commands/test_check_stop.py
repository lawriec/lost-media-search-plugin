"""The command `lmt check-stop`: what in INVESTIGATION.md does not agree with a stop."""

import json
import re
from pathlib import Path
from typing import Any

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services.stop_check import REASONS, STATES

DEPTH = "<!-- One of: plan only, plan and leads, all avenues. -->"
REASON = "- Reason of the stop:"
TOTAL = "- Total of the downloads: 0 MB, with no limit yet"
STATE = "- State of the investigation: intake"
DONE = "- A1 | high | done | the web archives | none | no copy in them"
ENTRY = "### U1: Send the letter\n\n- For: A2\n- State: open on 2026-12-24"


def new_file(tmp_path: Path) -> Path:
    """Make a new investigation, and give its entry file."""
    CliRunner().invoke(main, ["init", "case", "--in", str(tmp_path)])
    return tmp_path / "case" / "INVESTIGATION.md"


def long_run(
    tmp_path: Path,
    *avenues: str,
    reason: str = "the depth is done",
    total: str = "640 MB of 2 GB",
    entries: str = ENTRY,
) -> Path:
    """Write a file with an approved brief, from the template of the toolkit."""
    path = new_file(tmp_path)
    text = path.read_text(encoding="utf-8")
    lines = "\n".join(avenues or (DONE,))
    for old, new in (
        (STATE, STATE.replace("intake", "stopped")),
        (DEPTH, "all avenues"),
        (REASON, f"{REASON} {reason}"),
        (TOTAL, f"- Total of the downloads: {total}"),
        ("## Avenues\n", f"## Avenues\n\n{lines}\n"),
        ("## For the user\n", f"## For the user\n\n{entries}\n"),
    ):
        assert text.count(old) == 1
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    return path


def change(path: Path, old: str, new: str) -> Path:
    """Replace a text of the file that is there one time."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path


def check(path: Path) -> dict[str, Any]:
    """Run the command on the folder of the file, and give its result."""
    before = sorted(path.parent.rglob("*")), path.read_bytes()
    args = ["check-stop", "--investigation", str(path.parent), "--json"]
    result = CliRunner().invoke(main, args)
    assert result.exit_code == 0, result.output
    assert (sorted(path.parent.rglob("*")), path.read_bytes()) == before
    return json.loads(result.stdout)["result"]


def told(path: Path) -> list[str]:
    """Give the text of each point of the result."""
    return [point["text"] for point in check(path)["points"]]


def note_of(path: Path, section: str) -> str:
    """Give the comment of a section of the template."""
    text = path.read_text(encoding="utf-8")
    return (
        text.partition(f"\n## {section}\n")[2].partition("<!--")[2].partition("-->")[0]
    )


def test_a_file_that_agrees_with_a_stop_gives_no_point(tmp_path: Path) -> None:
    """The result still names what the command does not check."""
    result = check(long_run(tmp_path))

    assert result["points"] == []
    assert result["not_read"] == []
    assert result["brief"] is True
    assert "each open lead" in result["next"]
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


def test_the_command_reads_each_reason_of_the_template(tmp_path: Path) -> None:
    """The template gives the four reasons, and the command knows each one."""
    note = note_of(new_file(tmp_path), "State")
    (tmp_path / "case").rename(tmp_path / "form")
    reasons = re.findall(r"^- (.+)$", note, flags=re.MULTILINE)
    path = long_run(tmp_path, reason="REASON")

    assert tuple(reasons) == REASONS
    for reason in reasons:
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("REASON", reason), encoding="utf-8")
        assert told(path) == []
        path.write_text(text, encoding="utf-8")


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
    )
    points = told(path)

    assert [point.split(",")[0] for point in points] == [
        "A1 (high) is `done`",
        "A2 (low) is `done`",
        "A3 (low) is `done`",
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


@pytest.mark.parametrize(
    "reason",
    [
        "each open step needs the user",
        "the depth is done, or a service was down",
        "only messages remain",
    ],
)
def test_another_reason_is_a_point(tmp_path: Path, reason: str) -> None:
    """A part of a reason, or a reason with more text, is not one of the four."""
    assert told(long_run(tmp_path, reason=reason)) == [
        (
            f"The reason of the stop is `{reason}`, which is not one of the four "
            f"reasons: {'; '.join(REASONS)}."
        )
    ]


@pytest.mark.parametrize(
    "reason",
    [
        "The depth is done.",
        "**the depth is done**",
        "“the depth is done”",
        "\n  the depth\n  is done",
        "\n  - the depth is done",
        "the depth\nis done",
        "the depth is done\n  - 12 avenues are done",
    ],
)
def test_a_reason_can_have_another_form(tmp_path: Path, reason: str) -> None:
    """A capital letter, a full stop, a strong text or a new line changes nothing."""
    assert told(long_run(tmp_path, reason=reason)) == []


@pytest.mark.parametrize(
    "line",
    [
        "| Reason of the stop | the depth is done |",
        "- **Reason of the stop** (2026-12-24): the depth is done",
        "Reason for the stop: the depth is done",
    ],
)
def test_the_line_of_the_reason_can_have_another_form(
    tmp_path: Path, line: str
) -> None:
    """The agent can write the state as a table, or add a date."""
    assert told(change(long_run(tmp_path), f"{REASON} the depth is done", line)) == []


def test_a_state_with_no_line_for_the_reason_or_the_total(tmp_path: Path) -> None:
    """A missing line is the same as a missing reason or total."""
    path = change(long_run(tmp_path), f"{REASON} the depth is done\n", "")
    path = change(path, "- Total of the downloads: 640 MB of 2 GB\n", "")

    assert told(path) == [
        "The state has no line `Reason of the stop`.",
        "The state has no line `Total of the downloads`.",
    ]


@pytest.mark.parametrize(
    "total",
    [
        "2.3 GB of 2 GB",
        "2,3 GB of the 2 GB",
        "2100 MB / 2 GB",
        "2,100 MB, limit: 2 GB",
        "the limit is 2 GB, and the total is 2.1 GB",
        "about 0.1 TB of at most 2 GB",
        "2 GB limit, 3 GB used",
        "the limit of 2 GB, a total of 2.5 GB",
        "2 100 MB of 2 GB",
    ],
)
def test_a_total_above_the_limit_is_a_point(tmp_path: Path, total: str) -> None:
    """The units can be different, and the limit can stand first."""
    assert told(long_run(tmp_path, total=total)) == [
        f"The total of the downloads is above its limit: `{total}`."
    ]


@pytest.mark.parametrize(
    "total",
    [
        "2 GB of 2 GB",
        "1,900 MB of 2 GB",
        "a total of 640 MB of 2 GB",
        "2 GB limit, 640 MB used",
        "0 MB, with no limit",
        "900 MB, with no limit",
        "512 bytes of 1 kB",
    ],
)
def test_a_total_inside_the_limit_is_no_point(tmp_path: Path, total: str) -> None:
    """A small total needs no limit, and the user can give none."""
    result = check(long_run(tmp_path, total=total))

    assert result["points"] == []


@pytest.mark.parametrize("total", ["", "not measured", "640 of 2000", "limit 2 GB"])
def test_a_line_with_no_total_is_a_point(tmp_path: Path, total: str) -> None:
    """The agent must measure the downloads, so a word is no total."""
    assert told(long_run(tmp_path, total=total)) == [
        (
            "The line `Total of the downloads` gives no total with its unit, "
            "such as `640 MB of 2 GB`."
        ),
    ]


def test_the_total_of_the_template_is_a_point(tmp_path: Path) -> None:
    """An agent that never counts its downloads leaves this line."""
    total = TOTAL.partition(": ")[2]

    assert told(long_run(tmp_path, total=total)) == [
        (
            f"The line `Total of the downloads` is `{total}`: write the measured "
            "total and the limit of the brief."
        )
    ]


@pytest.mark.parametrize(
    "total",
    ["640 MB", "1.5 GB + 0.9 GB of 2 GB", "640 MB today, 2.5 GB in all", "1 GB, 2 GB"],
)
def test_a_total_with_no_clear_limit_is_named_as_not_read(
    tmp_path: Path, total: str
) -> None:
    """The command does not guess which size is the total and which one the limit."""
    result = check(long_run(tmp_path, total=total))

    assert result["points"] == []
    assert [each["text"] for each in result["not_read"]] == [
        (
            "The line `Total of the downloads` is not in the form `640 MB of 2 GB`, "
            "so the command did not compare the total with the limit."
        ),
    ]


def test_a_file_with_no_depth_is_no_long_run(tmp_path: Path) -> None:
    """A short task has no brief, so an open avenue is no point there."""
    path = change(new_file(tmp_path), STATE, STATE.replace("intake", "stopped"))
    result = check(change(path, "## Avenues\n", "## Avenues\n\n- A1 | high | open |\n"))

    assert result["brief"] is False
    assert result["points"] == result["not_read"] == []
    assert "approved a brief" in result["next"]


def test_a_brief_that_waits_for_its_approval_is_no_long_run(tmp_path: Path) -> None:
    """The state is `intake` until the user approves the brief."""
    result = check(change(new_file(tmp_path), DEPTH, "all avenues"))

    assert result["brief"] is False
    assert result["points"] == []


def test_a_run_with_more_text_after_intake_is_a_long_run(tmp_path: Path) -> None:
    """Only the state `intake` itself tells that the approval is not there."""
    path = long_run(tmp_path)
    change(path, STATE.replace("intake", "stopped"), f"{STATE} complete, working")

    assert check(path)["brief"] is True


def test_a_depth_at_another_place_of_the_brief_is_named(tmp_path: Path) -> None:
    """An approved brief with an empty depth is a long run."""
    path = change(
        long_run(tmp_path, reason=""), "### Depth\n\nall avenues\n", "### Depth\n"
    )
    change(path, "## Brief\n", "## Brief\n\n- Depth: all avenues\n")
    result = check(path)

    assert result["brief"] is True
    assert len(result["points"]) == 1
    assert [each["text"] for each in result["not_read"]] == [
        "The section `### Depth` is empty."
    ]


def test_a_file_with_no_brief_at_all_is_no_long_run(tmp_path: Path) -> None:
    """An agent can write a file of its own for a short task."""
    path = new_file(tmp_path)
    path.write_text("# A film\n\nIt is on the Internet Archive.\n", encoding="utf-8")

    assert check(path)["brief"] is False


def test_a_brief_with_no_heading_for_its_depth_is_named(tmp_path: Path) -> None:
    """The brief has a text, so the command does the other checks."""
    path = change(long_run(tmp_path, reason=""), "### Depth\n", "")
    result = check(path)

    assert result["brief"] is True
    assert [point["text"] for point in result["points"]] == [
        "The line `Reason of the stop` is empty."
    ]
    assert [each["text"] for each in result["not_read"]] == [
        "The file has no section `### Depth`."
    ]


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
        tmp_path, "- A1 | high | open | the web | none | go on", "- A2: a tape"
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
    assert lines[4].startswith("next: ")
    assert "You decide" in lines[4]
    assert "Do not change a line only to make this list empty." in lines[4]
    assert "a probable find" in lines[4]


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
