"""The warning of the paid commands for many paid calls with no change of the record."""

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.kagi_web import SEARCH, group, groups
from tests.toolkit.model_web import (
    ASK,
    KEY,
    VIDEO,
    investigation,
    lines_of,
    model_web,
)
from tests.toolkit.recorded import answer

NOW = datetime.now(UTC).replace(microsecond=0)
CHANGE = NOW - timedelta(hours=1)
WARNING = (
    "INVESTIGATION.md did not change in the last {} paid calls. Write the findings, "
    "the leads and the dead ends now, because a later session reads only the files."
)


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake services, with a key for each one."""
    monkeypatch.setenv("KAGI_API_KEY", KEY)
    return model_web(monkeypatch, tmp_path / "state")


@pytest.fixture
def ledger(tmp_path: Path) -> Path:
    """Give the ledger of an investigation whose file changed one hour ago."""
    path = investigation(tmp_path)
    os.utime(tmp_path / "INVESTIGATION.md", (CHANGE.timestamp(), CHANGE.timestamp()))
    return path


def add_calls(ledger: Path, count: int, time: datetime, kind: str = "call") -> None:
    """Put paid calls of this time into the ledger."""
    line = {"time": time.isoformat(), "type": kind, "usd": 0.01}
    with ledger.open("a", encoding="utf-8") as file:
        file.write(f"{json.dumps(line)}\n" * count)


def warnings(web: FakeWeb, *args: str) -> list[str]:
    """Run one paid command, a search by default, and give its warnings."""
    web.add(SEARCH, groups(search=group("web", "search")))
    result = CliRunner().invoke(main, [*(args or ("search", "x")), "--json"])
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)["warnings"]


@pytest.mark.parametrize("count", [10, 20, 30])
def test_a_warning_comes_at_each_of_the_three_counts(
    web: FakeWeb, ledger: Path, count: int
) -> None:
    """The next call gives no warning, because a message at each call is noise."""
    add_calls(ledger, count - 2, NOW)

    assert warnings(web) == []
    assert warnings(web) == [WARNING.format(count)]
    assert warnings(web) == []


def test_a_change_of_the_file_starts_the_count_again(
    web: FakeWeb, ledger: Path
) -> None:
    """The calls before the change have their record."""
    add_calls(ledger, 50, CHANGE - timedelta(minutes=1))
    add_calls(ledger, 8, NOW)

    assert warnings(web) == []
    assert warnings(web) == [WARNING.format(10)]


def test_a_new_cost_limit_is_no_paid_call(web: FakeWeb, ledger: Path) -> None:
    """The ledger also holds the limits."""
    add_calls(ledger, 9, NOW, kind="limit")
    CliRunner().invoke(main, ["cost", "limit", "5"])

    assert warnings(web) == []


def test_each_paid_command_has_the_warning(web: FakeWeb, ledger: Path) -> None:
    """The check is in the ledger, which each paid command uses."""
    add_calls(ledger, 9, NOW)
    web.add(ASK, answer("model-service/ask-video"))

    assert warnings(web, "ask", VIDEO, "What?") == [WARNING.format(10)]


def test_a_line_with_no_time_does_not_count(web: FakeWeb, ledger: Path) -> None:
    """The call is paid, so such a line stops nothing here."""
    ledger.write_text('{"type": "call", "usd": 0.01}\n' * 9, encoding="utf-8")

    assert warnings(web) == []


def test_a_closed_stderr_does_not_lose_the_paid_answer(
    web: FakeWeb, ledger: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The warning is then only in the JSON output."""
    add_calls(ledger, 9, NOW)
    echo = click.echo

    def closed(message: str, *, err: bool = False) -> None:
        if err:
            raise BrokenPipeError
        echo(message)

    monkeypatch.setattr(click, "echo", closed)

    assert warnings(web) == [WARNING.format(10)]


def test_a_file_that_goes_away_during_the_call_gives_no_warning(
    web: FakeWeb, ledger: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The answer is paid, so the check must not lose it."""
    add_calls(ledger, 9, NOW)
    before = len(lines_of(ledger))
    entry = ledger.parent / "INVESTIGATION.md"
    real = Path.stat

    def stat(self: Path, *, follow_symlinks: bool = True) -> os.stat_result:
        if self == entry and len(lines_of(ledger)) > before:
            raise FileNotFoundError(self)
        return real(self, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", stat)

    assert warnings(web) == []
