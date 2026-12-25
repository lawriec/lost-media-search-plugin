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
    "its line `Tried` names no browser", "it has no line `Tried` with a route"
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
        "a plain request: 403; a browser: not tried",
        "a plain request: 403. Not opened in a browser yet",
        "a plain request: 403; no browser was tried",
        "curl with a browser User-Agent: 403",
        "a plain request, 403\n- Link: https://e.org, open it in your browser",
        "a plain request, 403\n- Not tried: the browser of the harness",
        "a plain request: 403. The page does not need an account or a sign-in",
        "a plain request: 403; not tried: a browser",
        "a plain request: 403. It needs no account or sign-in",
        "a plain request: 403. The Internet Archive opens it without an account",
        "a plain request: 403. The tape is logged in the register",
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
        "`lmt browser`: not opened, HTTP 403",
        "a plain request: page not opened, `lmt browser`: an empty page",
        "not read by curl, the browser shows an empty page",
        "a plain request: no answer, then a captcha",
        "a plain request: the scans cannot be read without an account",
        "a plain request: no result without a login",
        "a plain request (403)\n- Tried on 2026-12-24: Playwright, an empty page",
        "a plain request, 403, and then a captcha",
        "a plain request: the page shows a check for a person",
        "the search needs an account",
        "a plain request: the site asks for a sign-in",
        "a plain request: the page does not open without a sign-in",
        "a plain request: only members can read it",
        "a plain request: Verify you are human",
        "a plain request: a Cloudflare check",
        "a plain request: a Turnstile challenge",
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
    """The heading alone can tell that a page refused a program."""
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
        (PAGE, ""),
    ],
)
def test_an_entry_with_no_line_tried_and_no_refusal_is_no_point(
    tmp_path: Path, what: str, more: str
) -> None:
    """A script is also a part of a film, and a person can also refuse."""
    assert told(long_run(tmp_path, entries=entry(None, what, more))) == []


@pytest.mark.parametrize("tried", ["-", "none, because this is no page"])
def test_a_line_tried_with_no_route_is_the_same_as_no_line(
    tmp_path: Path, tried: str
) -> None:
    """Only the words of a refusal then make a point."""
    path = long_run(tmp_path, entries=entry(tried))
    assert told(path) == []

    change(path, "- For: A10", "- For: A10, whose page refuses a script")
    assert told(path) == [NO_TRIED]


@pytest.mark.parametrize("tried", ["none", "the online catalogue: no copy"])
@pytest.mark.parametrize(
    "what",
    [
        "Write to CDCB2",
        "Please write to the site",
        "Possible breakthrough: send the letter to the lab",
        "Fill in the request form on the site of the BFI",
        "Buy the tape on the site of eBay",
        "Visit the library of the BFI",
        "Raise the limit of the downloads",
        "Give the approval for a torrent download",
        "Listen to the clip, and confirm the title",
        "The tapes at the Paley Center",
        "Check your old VHS tapes for the episode",
        "Read the microfilm at the library",
        "Search the frame in Google Lens, Yandex Images and TinEye",
    ],
)
def test_a_step_that_is_no_page_is_no_point(
    tmp_path: Path, what: str, tried: str
) -> None:
    """The user sends a message, buys a thing, visits a place or decides."""
    text = entry(tried, what).replace("https://example.org/", "the list")
    assert told(long_run(tmp_path, entries=text)) == []


def test_a_page_that_came_from_a_picture_search_is_a_page(tmp_path: Path) -> None:
    """Only a heading that asks for such a search is a step of a person."""
    what = "Open the page https://example.org/a, found with a reverse image search"
    [point] = told(long_run(tmp_path, entries=entry("curl, HTTP 403", what)))
    assert "names no browser" in point


def test_a_step_with_an_address_is_a_page(tmp_path: Path) -> None:
    """The heading does not have to name a page."""
    text = entry("the Internet Archive: no copy", "Read the programme guides")

    assert told(long_run(tmp_path, entries=text)) == [NO_BROWSER]


def test_a_closed_entry_is_no_point(tmp_path: Path) -> None:
    """The user did the step."""
    text = entry("a plain request").replace("State: open", "State: done")

    assert told(long_run(tmp_path, entries=text)) == []


@pytest.mark.parametrize(
    "state", ["done (2026-12-24)", "done by the user on 2026-12-24", "Closed (no copy)"]
)
def test_an_entry_that_seems_closed_is_in_the_list_and_is_no_point(
    tmp_path: Path, state: str
) -> None:
    """A point must show a step that the agent forgot."""
    text = entry("a plain request").replace("open on 2026-12-24", state)

    result = check(long_run(tmp_path, entries=text))

    assert result["points"] == []
    assert len(result["open_entries"]) == 1


@pytest.mark.parametrize(
    "lead",
    [
        "- L1 | high | a tape | F8 | closed (no copy)",
        "- L1 | high | a tape | F8 | done (F2)",
        "- L1 | high | a tape | F8 | closed by F2",
        "### L1: a tape (closed)\n\n- Priority: high",
        "### Closed leads\n\n- L1 | high | a tape | F8 | read it",
    ],
)
def test_a_lead_that_seems_closed_is_no_point(tmp_path: Path, lead: str) -> None:
    """The form of the state is not clear, so only the list has the lead."""
    result = check(with_leads(tmp_path, lead))

    assert result["points"] == []
    assert len(result["open_leads"]) == 1


def test_a_closed_lead_closes_no_other_lead(tmp_path: Path) -> None:
    """The heading of the first lead is above the second one."""
    leads = ("### L1: a tape (closed)\n", "### L2: a film\n\n- Priority: high\n")

    assert told(with_leads(tmp_path, *leads)) == [f"L2 (high) {NO_ENTRY}"]


@pytest.mark.parametrize("state", ["done in part", "done (partly)", "closed captions"])
def test_a_lead_that_is_done_in_part_is_a_point(tmp_path: Path, state: str) -> None:
    """The work is not complete."""
    lead = f"- L1 | high | a tape | F8 | {state}"

    assert told(with_leads(tmp_path, lead)) == [f"L1 (high) {NO_ENTRY}"]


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
        "- L30 | high | done | a memo | F9 | the text is in F9",
        "- L31 | a book | medium | read it",
    )
    path = with_leads(tmp_path, *leads, depth="Plan and leads, approved")
    points = check(path)["points"]

    text = path.read_text(encoding="utf-8").splitlines()
    assert text[points[0]["line"] - 1].startswith("- L26 |")
    assert [point["text"] for point in points] == [
        f"L26 (high) {NO_ENTRY}",
        f"L28 (medium) {NO_ENTRY}",
        f"L31 (medium) {NO_ENTRY}",
    ]


@pytest.mark.parametrize(
    ("depth", "names"),
    [
        ("all avenues", ["L1", "L2"]),
        ("plan and leads", []),
        ("as you propose", []),
        ("Not all avenues: plan only", []),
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


@pytest.mark.parametrize("state", ["open", "done"])
@pytest.mark.parametrize("names", ["L2", "A4, L1 to L3", "L1-L2", "l2"])
def test_an_entry_that_names_the_lead_is_its_entry(
    tmp_path: Path, state: str, names: str
) -> None:
    """After the user sent the letter, the lead waits for the reply."""
    path = with_leads(tmp_path, "- L2 | high | a tape | F8 | wait for the answer")
    change(
        path,
        "## For the user\n",
        f"## For the user\n\n### U3: Write to the lab\n\n- For: {names}\n"
        f"- State: {state}\n",
    )

    assert told(path) == []
    change(path, f"- For: {names}\n", "- For: L1, L3\n")
    assert told(path) == [f"L2 (high) {NO_ENTRY}"]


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
        ("### F1: A tape\n\n- F7 of the old report agrees", "", "1 finding (F1)"),
        (
            "",
            "- YouTube: 0\n- Facebook is a blind spot\n- Discord — blind spot — no key",
            "1 dead end",
        ),
        ("", "1. YouTube: 0\n2. BNA: 0\n\n### Blind spots\n\n- Discord", "2 dead ends"),
        ("", " 9. YouTube: 0\n10. BNA: 0", "2 dead ends"),
        ("", "- YouTube: 0\n\n---\n\n- BNA: 0", "2 dead ends"),
        (
            "",
            "- YouTube: 0. Blind spot: the comments\n- Discord (blind spot)",
            "1 dead end",
        ),
        (
            "",
            "| Tool | Query |\n| --- | :-: |\n| BNA | x |\n| BBC | y |",
            "2 dead ends",
        ),
        (
            "",
            "### BNA\n\n- Query: x\n- Date: y\n\n### BBC\n\n- Method: z",
            "2 dead ends",
        ),
        ("", "### BNA\n\n- Method: x\n- Reasoning: y\n- Confidence: low", "1 dead end"),
        ("", "### BNA\n\n- Searched: x\n- Found: y", "1 dead end"),
        (
            "",
            "**Searches**\n\n- BNA: 0\n- BBC: 0\n\n**Blind spots**\n\n- Discord",
            "2 dead ends",
        ),
        ("", "- BNA: 0\n\nBlind spots:\n\n- Discord, private", "1 dead end"),
        ("", "1. BNA: 0\n2. Blind spot: Discord", "1 dead end"),
        (
            "",
            "### Papers\n\n- BNA: 0\n  - Method: x\n- BBC: 0\n\n### Shops\n\n- eBay: 0",
            "3 dead ends",
        ),
        (
            "",
            "### Searches\n\n#### BNA\n\n- Method: x\n\n#### BBC\n\n- Method: y",
            "2 dead ends",
        ),
        (
            "",
            "- BNA: 0\n\n### Blind spots\n\n#### Discord\n\n- Method: x",
            "1 dead end",
        ),
        (
            "",
            "- BNA: 0\n\n### Discord\n\n- Method: x\n- Kind: blind spot",
            "1 dead end",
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
    """The sections can be empty or missing, or their form can be unclear."""
    path = with_results(tmp_path, "Nothing.", "No copy in the papers.")
    assert "The report" not in check(path)["next"]

    change(path, "No copy in the papers.", "### BNA\n\nNo copy.\n\n### BBC\n\n- a")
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
