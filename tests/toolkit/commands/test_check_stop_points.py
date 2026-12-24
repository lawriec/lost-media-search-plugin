"""The points of `lmt check-stop` on forgotten steps, and the count for the report."""

from pathlib import Path

import pytest

from tests.toolkit.commands.stop_run import (
    DEPTH,
    change,
    check,
    long_run,
    new_file,
    told,
)

NO_BROWSER = (
    "U8 gives a page to the user, and its line `Tried` names no browser. Open the "
    "page in the browser of the harness, or with `lmt browser`, before the stop."
)
NO_TRIED = NO_BROWSER.replace(
    "its line `Tried` names no browser", "it has no line `Tried`"
)
NO_ENTRY = (
    "is open, and its line names no entry `U<n>`. "
    "Do its next action, or write the entry for the user."
)
FULL_FIND = "the full target is found and the find passed its checks"
PROBABLE_FIND = "only the user can confirm a probable find of the full target"
PAGE = "Read the catalogue of UCLA"


def entry(tried: str | None, what: str = PAGE, more: str = "") -> str:
    """Give an entry in the form of the template."""
    lines = [f"### U8: {what}\n", "- For: A10"]
    if tried is not None:
        lines.append(f"- Tried: {tried}")
    lines += [f"- Ready: https://example.org/ {more}", "- State: open on 2026-12-24"]
    return "\n".join(lines)


def with_leads(tmp_path: Path, *leads: str, depth: str = "all avenues") -> Path:
    """Write a file with these leads, with no entry, and with this depth."""
    path = long_run(tmp_path, entries="")
    change(path, "### Depth\n\nall avenues\n", f"### Depth\n\n{depth}\n")
    return change(path, "## Leads\n", "\n".join(["## Leads\n", *leads, ""]))


@pytest.mark.parametrize(
    "tried",
    [
        "a plain request, which gets HTTP 403",
        "a plain request: refused; an archived copy: none",
        "\n  - a plain request: 403\n  - the API: none",
        "nothing",
    ],
)
def test_a_page_that_nobody_opened_in_a_browser_is_a_point(
    tmp_path: Path, tried: str
) -> None:
    """The line `Tried` names each route, and it names no browser."""
    path = long_run(tmp_path, entries=entry(tried))
    [point] = check(path)["points"]

    text = path.read_text(encoding="utf-8").splitlines()
    assert text[point["line"] - 1] == f"### U8: {PAGE}"
    assert point["text"] == NO_BROWSER


@pytest.mark.parametrize(
    "tried",
    [
        "a plain request, 403; `lmt browser`: an empty page",
        "\n  - a plain request: 403\n  - the browser of the harness: refused",
        "a plain request (403)\n- Tried on 2026-12-24: Playwright, an empty page",
        "a plain request, 403, and then a captcha",
        "a plain request: the page shows a check for a person",
        "the search needs an account",
        "a plain request: the site asks for a sign-in",
    ],
)
def test_a_page_with_a_browser_or_a_step_of_a_person_is_no_point(
    tmp_path: Path, tried: str
) -> None:
    """The agent opened the page, or it must never do the step."""
    assert told(long_run(tmp_path, entries=entry(tried))) == []


@pytest.mark.parametrize(
    "more",
    [
        "The page refuses a script.",
        "The search needs JavaScript.",
        "The server gives HTTP 403.",
        "The site refuses each request, so open it in your browser.",
        "The page was refused by the server, and it needs no sign-in.",
    ],
)
def test_a_refusal_with_no_line_tried_is_a_point(tmp_path: Path, more: str) -> None:
    """The text shows that a program did not get the page."""
    assert told(long_run(tmp_path, entries=entry(None, more=more))) == [NO_TRIED]


def test_the_heading_can_tell_the_refusal(tmp_path: Path) -> None:
    """An agent wrote this heading for two pages that opened in a browser."""
    text = entry(None, "Search two catalogues that refuse the agent")

    assert told(long_run(tmp_path, entries=text)) == [NO_TRIED]


@pytest.mark.parametrize(
    ("what", "more"),
    [
        ("Open the script binders of Bob Perlman at the archive", ""),
        ("Read the manuscript", "It is in the original script, in box 403."),
        ("Visit the station", "The station refuses to lend a tape."),
        (PAGE, "It refuses a script, and `lmt browser` shows an empty page."),
        (PAGE, "It refuses a script and shows a captcha."),
    ],
)
def test_an_entry_with_no_line_tried_and_no_refusal_is_no_point(
    tmp_path: Path, what: str, more: str
) -> None:
    """A script is also a part of a film, and a person can also refuse."""
    assert told(long_run(tmp_path, entries=entry(None, what, more))) == []


@pytest.mark.parametrize("tried", ["none", "an e-mail on 2026-12-01, no answer"])
@pytest.mark.parametrize(
    "what", ["Write to CDCB2", "Possible breakthrough: send the letter to the lab"]
)
def test_a_message_is_no_page(tmp_path: Path, what: str, tried: str) -> None:
    """The entry gives a message to the user."""
    assert told(long_run(tmp_path, entries=entry(tried, what))) == []


def test_a_closed_entry_is_no_point(tmp_path: Path) -> None:
    """The user did the step."""
    text = entry("a plain request").replace("State: open", "State: done")

    assert told(long_run(tmp_path, entries=text)) == []


def test_an_entry_in_one_line_is_read(tmp_path: Path) -> None:
    """The next field ends the value of `Tried`."""
    line = "| U8 | Read the page | Tried: a request, 403 | Ready: open your browser |"

    assert told(long_run(tmp_path, entries=line)) == [NO_BROWSER]


def test_an_open_lead_with_no_entry_is_a_point(tmp_path: Path) -> None:
    """Each depth with leads counts a lead of high or medium priority."""
    leads = (
        "- L26 | high | a tape | F8 | compare it with the known recordings",
        "- L27 | medium | a station | F8 | ask in U2",
        "### L28: A film\n\n- Priority: medium\n- Next: read the catalogue\n",
        "- L29 | high | a reel | F9 | closed",
    )
    path = with_leads(tmp_path, *leads, depth="Plan and leads, approved")
    points = check(path)["points"]

    text = path.read_text(encoding="utf-8").splitlines()
    assert text[points[0]["line"] - 1].startswith("- L26 |")
    assert [point["text"] for point in points] == [
        f"L26 (high) {NO_ENTRY}",
        f"L28 (medium) {NO_ENTRY}",
    ]


@pytest.mark.parametrize(
    ("depth", "names"),
    [
        ("all avenues", ["L1", "L2"]),
        ("plan and leads", []),
        ("as you propose", []),
        ("Plan only.", []),
    ],
)
def test_the_depth_tells_which_leads_count(
    tmp_path: Path, depth: str, names: list[str]
) -> None:
    """A lead of low priority, or with no priority, is only in the full depth."""
    path = with_leads(
        tmp_path, "- L1 | low | a tape | F8 | read it", "- L2: high school", depth=depth
    )

    assert [point.split()[0] for point in told(path)] == names


def test_the_depth_plan_only_follows_no_lead(tmp_path: Path) -> None:
    """The agent records a new lead and does not follow it."""
    lead = "- L1 | high | a tape | F8 | read it"

    assert told(with_leads(tmp_path, lead, depth="plan only")) == []


def test_the_depth_can_stand_at_the_top_of_the_brief(tmp_path: Path) -> None:
    """The section of the depth is then empty."""
    path = with_leads(tmp_path, "- L1 | high | a tape | F8 | read it", depth="")
    change(path, "## Brief\n", "## Brief\n\nApproved on 2026-12-24, depth: plan only\n")

    assert told(path) == []


def test_an_open_entry_that_names_the_lead_is_its_entry(tmp_path: Path) -> None:
    """The form of an entry names the lead in its line `For`."""
    lead = "- L1 | high | a tape | F8 | wait for the answer"
    path = with_leads(tmp_path, lead)
    change(
        path,
        "## For the user\n",
        "## For the user\n\n### U3: Write to the lab\n\n- For: L1\n- State: open\n",
    )

    assert told(path) == []
    change(path, "- State: open\n", "- State: done\n")
    assert told(path) == [f"L1 (high) {NO_ENTRY}"]


@pytest.mark.parametrize("reason", [FULL_FIND, PROBABLE_FIND])
def test_a_find_of_the_full_target_agrees_with_open_steps(
    tmp_path: Path, reason: str
) -> None:
    """The stop rule permits this stop, so no step was forgotten."""
    path = long_run(tmp_path, reason=reason, entries=entry("a plain request"))
    change(path, "## Leads\n", "## Leads\n\n- L1 | high | a tape | F8 | read it\n")

    result = check(path)

    assert result["points"] == []
    assert len(result["open_leads"]) == len(result["open_entries"]) == 1


def with_results(tmp_path: Path, findings: str, dead_ends: str) -> Path:
    """Write a file with no point, and with these two sections."""
    path = long_run(tmp_path)
    change(path, "## Findings\n", f"## Findings\n\n{findings}\n")
    return change(path, "## Dead ends\n", f"## Dead ends\n\n{dead_ends}\n")


FINDINGS = "### F1: A tape\n\n- Method: a search\n\n### F2: A film\n\nF1 names it.\n"
BLIND = "- Discord, `clown`, 2026-12-24: blind spot, it needs an account\n"


@pytest.mark.parametrize(
    ("findings", "dead_ends", "counts"),
    [
        (
            FINDINGS,
            f"- YouTube: 0 results\n  - one more\n{BLIND}",
            "2 findings (F1 to F2) and 1 dead end",
        ),
        ("- F4 | a tape", "", "1 finding (F4)"),
        ("- F1 | a tape\n- F3 | a film", "- none", "2 findings"),
        ("", "1. YouTube: 0\n2. BNA: 0\n\n### Blind spots\n\n- Discord", "2 dead ends"),
        (
            "",
            "| Tool | Query |\n| --- | :-: |\n| BNA | x |\n| BBC | y |",
            "2 dead ends",
        ),
        (
            "",
            "### BNA\n\n- Method: x\n- Date: y\n\n### BBC\n\n- Method: z",
            "2 dead ends",
        ),
    ],
)
def test_the_next_step_counts_what_the_report_names(
    tmp_path: Path, findings: str, dead_ends: str, counts: str
) -> None:
    """The names of the findings come only when no number is missing."""
    result = check(with_results(tmp_path, findings, dead_ends))

    assert result["points"] == []
    assert result["next"].endswith(
        f" INVESTIGATION.md has {counts}. The report gives a line for each one, "
        "with its method, and the status word."
    )


def test_with_a_point_the_next_step_has_no_count(tmp_path: Path) -> None:
    """The report comes after the work that is left."""
    path = with_results(tmp_path, FINDINGS, "- YouTube: 0")
    change(path, "- Reason of the stop: the depth is done", "- Reason of the stop:")

    assert "The report" not in check(path)["next"]


def test_with_nothing_to_count_the_next_step_has_no_count(tmp_path: Path) -> None:
    """The sections can be empty, or they can be missing."""
    path = long_run(tmp_path)
    assert "The report" not in check(path)["next"]

    change(path, "## Findings\n", "## Results\n")
    change(path, "## Dead ends\n", "## Ends\n")
    assert "The report" not in check(path)["next"]


def test_with_no_approved_brief_no_message_comes(tmp_path: Path) -> None:
    """A short task has no depth, and its report follows the other text."""
    path = change(new_file(tmp_path), "## Leads\n", "## Leads\n\n- L1 | high | a\n")
    change(path, "## For the user\n", f"## For the user\n\n{entry('a request')}\n")
    change(path, "## Findings\n", f"## Findings\n\n{FINDINGS}\n")

    result = check(path)

    assert DEPTH in path.read_text(encoding="utf-8")
    assert result["points"] == []
    assert "The report" not in result["next"]
