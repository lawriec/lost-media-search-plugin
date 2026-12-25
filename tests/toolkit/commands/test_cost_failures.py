"""The ledger of the paid calls when a file fails: no call goes out with no line."""

import hashlib
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any, override

import httpx
import pytest
from click.testing import CliRunner, Result
from filelock import FileLock
from lost_media_toolkit.client import state
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.model_web import (
    ASK,
    VIDEO,
    answer_with,
    error_of,
    investigation,
    lines_of,
    model_web,
    result_of,
)

SETUP = 3
TWENTY_MINUTES = ("--end", "20:00")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service."""
    return model_web(monkeypatch, tmp_path / "state")


@pytest.fixture
def ledger(tmp_path: Path) -> Path:
    """Make the current folder an investigation folder, and give its ledger."""
    return investigation(tmp_path)


def run(*args: str) -> Result:
    """Run a command with --json."""
    return CliRunner().invoke(main, [*args, "--json"])


class LateFailure(httpx.SyncByteStream):
    """The bytes of an answer, and a path that fails while they arrive."""

    def __init__(self, path: Path, content: bytes) -> None:
        """Keep the path and the bytes."""
        self.path = path
        self.content = content

    @override
    def __iter__(self) -> Iterator[bytes]:
        """Put a folder in the place of a file, or a file in the place of a folder."""
        if self.path.is_dir():
            self.path.rmdir()
            self.path.touch()
        else:
            self.path.unlink()
            self.path.mkdir()
        yield self.content


def late_failure(path: Path, text: str) -> httpx.Response:
    """Give an answer with this text, and let the path fail while it arrives."""
    stream = LateFailure(path, answer_with(text).content)
    header = {"Content-Type": "application/json"}
    return httpx.Response(200, headers=header, stream=stream)


@pytest.mark.parametrize(
    ("args", "kept"),
    [
        (("ask", VIDEO, "What?"), {"answer": "[00:05] A: One."}),
        (("transcribe", VIDEO, *TWENTY_MINUTES), None),
    ],
)
def test_a_ledger_that_fails_after_the_answer_loses_no_paid_text(
    web: FakeWeb, ledger: Path, args: tuple[str, ...], kept: dict[str, str] | None
) -> None:
    """The disk can be full, and the answer is already paid."""
    web.add(ASK, late_failure(ledger, "[00:05] A: One."))

    stopped = run(*args)

    error = error_of(stopped)
    assert (error["code"], error["exit"]) == ("not_writable", 2)
    assert "the service answered" in error["not_done"]
    partial = json.loads(stopped.stdout)["result"]
    if kept is not None:
        assert partial == kept
        return
    assert partial["parts_done"] == 1
    assert "One." in Path(partial["path"]).read_text(encoding="utf-8")
    ledger.rmdir()
    web.add(ASK, answer_with("[10:30] A: Two."))
    assert result_of(run(*args))["path"] == partial["path"]


@pytest.mark.parametrize(("part", "minutes"), [("10:00", "10"), ("1:30", "1.5")])
def test_the_name_of_a_record_holds_the_part_in_minutes(
    web: FakeWeb, tmp_path: Path, ledger: Path, part: str, minutes: str
) -> None:
    """A record with another name is lost, and the user pays again for its parts."""
    web.add(ASK, late_failure(ledger, "[00:05] A: One."))

    run("transcribe", VIDEO, *TWENTY_MINUTES, "--part", part, "--model", "some-model")

    facts = f'["{VIDEO}", null, 1200.0, {minutes}, "some-model"]'
    name = hashlib.sha256(facts.encode()).hexdigest()[:32]
    records = tmp_path / "state" / "transcripts"
    assert [path.stem for path in records.glob("*.json")] == [name]


def test_a_state_folder_that_fails_still_counts_the_part(
    web: FakeWeb, tmp_path: Path, ledger: Path
) -> None:
    """With no line, each new run would pay again, and no limit would stop it."""
    records = tmp_path / "state" / "transcripts"
    web.add(ASK, late_failure(records, "[00:05] A: One."))

    stopped = run("transcribe", VIDEO, "--end", "60")

    assert error_of(stopped)["code"] == "not_writable"
    partial = json.loads(stopped.stdout)["result"]
    assert "One." in Path(partial["path"]).read_text(encoding="utf-8")
    assert "The same command continues" not in stopped.stderr
    assert lines_of(ledger)[0]["usd"] > 0


def test_a_busy_ledger_tells_that_nothing_went_out(
    web: FakeWeb, ledger: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Another process keeps the lock for too long."""
    monkeypatch.setattr(state, "LOCK_TIMEOUT", 0)
    name = hashlib.sha256(str(ledger).encode()).hexdigest()[:32]

    with FileLock(state.ensure("locks") / f"ledger-{name}.lock"):
        error = error_of(run("ask", VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("state_locked", SETUP)
    assert error["not_done"] == "nothing went to the service."
    assert not web.requests


@pytest.mark.parametrize(
    "line",
    [
        "{",
        "7",
        "null",
        '{"type": "call"}',
        '{"type": "note", "usd": 1}',
        '{"type": "call", "usd": "1"}',
        '{"type": "call", "usd": true}',
        '{"type": "call", "usd": -1}',
        '{"type": "call", "usd": NaN}',
        '{"type": "limit", "usd": Infinity}',
    ],
)
def test_a_damaged_line_stops_each_paid_command(
    web: FakeWeb, ledger: Path, line: str
) -> None:
    """A total that leaves out a line would permit too much."""
    ledger.write_text('{"type": "call", "usd": 1}\n', encoding="utf-8")
    with ledger.open("a", encoding="utf-8") as file:
        file.write(f"{line}\n")
    text = ledger.read_text(encoding="utf-8")

    for args in (
        ("ask", VIDEO, "x"),
        ("transcribe", VIDEO, "--end", "60"),
        ("cost", "total"),
        ("cost", "limit", "9"),
    ):
        error = error_of(run(*args))
        assert (error["code"], error["exit"]) == ("bad_ledger", SETUP)
        assert "line 2" in error["message"]
        assert str(ledger) in error["message"]

    assert not web.requests
    assert ledger.read_text(encoding="utf-8") == text


def test_a_ledger_that_cannot_be_used_stops_before_the_service(
    web: FakeWeb, ledger: Path
) -> None:
    """A paid call with no line would not count."""
    ledger.mkdir()

    error = error_of(run("ask", VIDEO, "x"))

    assert (error["code"], error["exit"]) == ("bad_ledger", SETUP)
    assert error["next"] == "make this file a file that you can read and write."
    assert error["not_done"] == "nothing went to the service."
    assert not web.requests


@pytest.mark.parametrize("usage", [None, {}, {"total_input_tokens": None}])
@pytest.mark.parametrize("command", [("ask", VIDEO, "What?"), ("transcribe", VIDEO)])
def test_an_answer_with_no_count_of_the_tokens_gets_the_estimate(
    web: FakeWeb, ledger: Path, usage: dict[str, Any] | None, command: tuple[str, ...]
) -> None:
    """A line of 0 USD would let the next call go above the limit."""
    data = json.loads(answer_with("[00:05] A: One.").content)
    web.add(ASK, json_answer({**data, "usage": usage}))

    result = run(*command, "--end", "60")

    assert result_of(result)
    assert lines_of(ledger)[0]["usd"] > 0
    assert "gave no count of the tokens" in json.loads(result.stdout)["warnings"][0]
