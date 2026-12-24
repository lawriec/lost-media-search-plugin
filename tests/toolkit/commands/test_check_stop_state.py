"""The command `lmt check-stop`: the lines of the state, and the brief."""

import re
from pathlib import Path

import pytest
from lost_media_toolkit.services.stop_check import REASONS

from tests.toolkit.commands.stop_run import (
    DEPTH,
    REASON,
    STATE,
    TOTAL,
    change,
    check,
    long_run,
    new_file,
    note_of,
    told,
)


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
        "the depth is done\nAll 12 avenues are done.",
        "the depth is done\nNext step (for the user): send the letter",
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
        "3 GB limit 2 GB",
        "about 8 GB of 2 GB, most of it samples that ffmpeg read",
    ],
)
def test_a_total_above_the_limit_is_a_point(tmp_path: Path, total: str) -> None:
    """The units can be different, and the limit can stand first."""
    assert told(long_run(tmp_path, total=total)) == [
        (
            f"The total of the downloads is above its limit: `{total}`. "
            "Keep the true total, and write an entry for the user about it."
        )
    ]


@pytest.mark.parametrize(
    "total",
    [
        "2 GB of 2 GB",
        "1,900 MB of 2 GB",
        "a total of 640 MB of 2 GB",
        "640 MB limit 2 GB",
        "2 GB limit, 640 MB used",
        "0 MB, with no limit",
        "900 MB, with no limit",
        "512 bytes of 1 kB",
        "415 MB of 2 GB, with the streamed samples",
        "415 MB of 2 GB, 300 MB of it are samples",
        "about 415 MB of 2 GB (the browser of the toolkit has 330 MB)",
        "415 MB of the limit of 2 GB. The user can permit 5 GB",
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
    [
        "640 MB",
        "1.5 GB + 0.9 GB of 2 GB",
        "640 MB today, 2.5 GB in all",
        "a total of 640 MB; the brief permits 2 GB",
        "640 MB of 2 GB, plus 1.9 GB of streams",
        "640 MB / 2 GB (+ 1.9 GB streamed)",
        "640 MB of 2 GB. Correction: 2.6 GB",
        "200 MB of 2.4 GB are samples, limit 2 GB",
    ],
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
            "so the command did not compare the total with the limit. "
            "Add each part to the total first, and write a note after the limit."
        ),
    ]


def test_a_file_with_no_depth_is_no_long_run(tmp_path: Path) -> None:
    """A short task has no brief, so an open avenue is no point there."""
    path = change(new_file(tmp_path), STATE, STATE.replace("intake", "stopped"))
    result = check(change(path, "## Avenues\n", "## Avenues\n\n- A1 | high | open |\n"))

    assert result["brief"] is False
    assert result["points"] == result["not_read"] == []
    assert "approved a brief" in result["next"]


@pytest.mark.parametrize("more", ["", ", waiting for the approval", " (the brief)"])
def test_a_brief_that_waits_for_its_approval_is_no_long_run(
    tmp_path: Path, more: str
) -> None:
    """The state is `intake` until the user approves the brief."""
    path = change(new_file(tmp_path), DEPTH, "all avenues")
    result = check(change(path, STATE, STATE + more))

    assert result["brief"] is False
    assert result["points"] == []


def test_a_run_with_more_text_after_intake_is_a_long_run(tmp_path: Path) -> None:
    """Only the state `intake` itself tells that the approval is not there."""
    path = long_run(tmp_path)
    change(path, STATE.replace("intake", "stopped"), f"{STATE} complete, working")

    assert check(path)["brief"] is True


@pytest.mark.parametrize(
    ("text", "brief"),
    [
        ("- Depth: all avenues", True),
        ("Approved: 2026-12-24", True),
        ("Not approved yet, sent on 2026-12-24", False),
    ],
)
def test_a_brief_with_an_empty_depth_can_be_approved(
    tmp_path: Path, text: str, *, brief: bool
) -> None:
    """An approved brief with an empty depth is a long run."""
    path = change(
        long_run(tmp_path, reason=""), "### Depth\n\nall avenues\n", "### Depth\n"
    )
    change(path, "## Brief\n", f"## Brief\n\n{text}\n")
    result = check(path)

    unread = [each["text"] for each in result["not_read"]]
    assert result["brief"] is brief
    assert unread == (["The section `### Depth` is empty."] if brief else [])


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
