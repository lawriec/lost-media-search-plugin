"""The options --from and --to of `lmt wiki history` and `lmt wiki log`."""

import json
from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.models.errors import InvalidInputError

from tests.toolkit.commands.wiki_run import (
    WIKIPEDIA,
    add,
    params,
    passed,
    run,
    text_of,
)
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorded import RECORDINGS
from tests.toolkit.recorders.wiki import DELETED, FILM

HISTORY = ("history", WIKIPEDIA, FILM, "--limit", "3")
LOG = ("log", WIKIPEDIA, DELETED)
EDGES = ("rvstart", "rvend", "lestart", "leend")
FIRST_SECOND = "2006-01-01T00:00:00Z"
LAST_SECOND = "2006-12-31T23:59:59Z"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def recorded_params(name: str) -> dict[str, str]:
    """Give the parameters of the request that the recorder sent."""
    path = RECORDINGS / "wiki" / f"{name}.json"
    url = json.loads(path.read_text(encoding="utf-8"))["request"]["url"]
    return dict(httpx.URL(url).params)


def sent(web: FakeWeb) -> dict[str, str]:
    """Give the parameters of the last request, without the one for a busy server."""
    return {name: value for name, value in params(web).items() if name != "maxlag"}


def test_the_history_of_one_year_with_the_newest_revision_first(web: FakeWeb) -> None:
    """The API then takes the end of the period as its start."""
    add(web, WIKIPEDIA, "history-period")

    result = passed(*HISTORY, "--newest", "--from", "2006", "--to", "2006")

    assert sent(web) == recorded_params("history-period")
    assert (result["since"], result["until"]) == ("2006", "2006")
    times = [row["timestamp"] for row in result["revisions"]]
    assert times == sorted(times, reverse=True)
    assert {time[:4] for time in times} == {"2006"}


def test_a_period_with_no_revision_is_empty_and_the_page_exists(web: FakeWeb) -> None:
    """Trap: the wiki leaves out the list, as it does for a page that is missing."""
    add(web, WIKIPEDIA, "history-empty-period")

    lines, errors = text_of(*HISTORY, "--from", "1990-01", "--to", "1990-06")

    assert sent(web) == recorded_params("history-empty-period")
    assert lines == [
        f"0 revisions from 1990-01 up to 1990-06 of {FILM}, on {WIKIPEDIA}."
    ]
    assert errors == ""


def test_the_log_of_one_day(web: FakeWeb) -> None:
    """A log starts with the newest entry, so the end of the day is the start."""
    add(web, WIKIPEDIA, "log-period")

    result = passed(*LOG, "--from", "2024-11-01", "--to", "20241101")

    assert sent(web) == recorded_params("log-period")
    assert [row["type"] for row in result["entries"]] == [
        "pagetriage-curation",
        "patrol",
    ]
    assert (result["since"], result["until"]) == ("2024-11-01", "2024-11-01")


@pytest.mark.parametrize(
    ("args", "edges"),
    [
        ((*HISTORY,), {}),
        ((*HISTORY, "--from", "2006"), {"rvstart": FIRST_SECOND}),
        ((*HISTORY, "--to", "2006"), {"rvend": LAST_SECOND}),
        ((*HISTORY, "--newest", "--from", "2006"), {"rvend": FIRST_SECOND}),
        ((*HISTORY, "--newest", "--to", "2006"), {"rvstart": LAST_SECOND}),
        (LOG, {}),
        ((*LOG, "--from", "2006"), {"leend": FIRST_SECOND}),
        ((*LOG, "--to", "2006"), {"lestart": LAST_SECOND}),
        ((*LOG, "--to", "20060203040506"), {"lestart": "2006-02-03T04:05:06Z"}),
    ],
)
def test_one_end_of_a_period_is_enough(
    web: FakeWeb, args: tuple[str, ...], edges: dict[str, str]
) -> None:
    """The start of a list depends on its order."""
    add(web, WIKIPEDIA, "history" if args[0] == "history" else "log")

    passed(*args)

    assert {name: sent(web)[name] for name in EDGES if name in sent(web)} == edges


@pytest.mark.parametrize(
    ("args", "words"),
    [
        (("--from", "2006"), "3 revisions from 2006 of "),
        (("--to", "2006"), "3 revisions up to 2006 of "),
    ],
)
def test_the_summary_names_the_period(
    web: FakeWeb, args: tuple[str, ...], words: str
) -> None:
    """It gives the one end of the period that the command line has."""
    add(web, WIKIPEDIA, "history")

    lines, _errors = text_of(*HISTORY, *args)

    assert lines[0].startswith(words)


def test_the_next_part_keeps_the_period(web: FakeWeb) -> None:
    """The key continues only the list of the same period."""
    add(web, WIKIPEDIA, "history", "history")
    key = passed(*HISTORY, "--from", "20050101000000")["resume_key"]

    passed(*HISTORY, "--from", "20050101000000", "--resume", key)

    assert sent(web)["rvstart"] == "2005-01-01T00:00:00Z"
    assert "rvcontinue" in sent(web)
    code, envelope = run(*HISTORY, "--to", "20050101000000", "--resume", key)
    assert (code, envelope["error"]["code"]) == (2, "resume_not_found")


@pytest.mark.parametrize("args", [HISTORY, LOG])
def test_a_period_that_starts_after_its_end_sends_no_request(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The error is the same one as in the archive commands."""
    code, envelope = run(*args, "--from", "2007", "--to", "2006-12")

    assert code == InvalidInputError.exit_code
    assert envelope["error"]["code"] == "bad_range"
    assert (
        "the first time 2007 is after the last time 2006-12"
        in (envelope["error"]["message"])
    )
    assert web.requests == []
