"""The ledger of the paid calls, the cost limit, and the command `lmt cost`."""

import hashlib
import json
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from multiprocessing import get_context
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner, Result
from filelock import FileLock
from lost_media_toolkit.client import state
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models import prices
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.services import ledger as ledgers

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.make_media import PICTURE, TONE, make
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
from tests.toolkit.recorded import answer, json_of

USAGE, SETUP, LIMIT = 2, 3, 5
RANGE = ("--start", "10", "--end", "20")
TWENTY_MINUTES = ("--end", "20:00")
WRITERS, LINES = 4, 25
MOST_SELECTED = 85_000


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


def spend(ledger: Path, usd: float) -> None:
    """Put a paid call of this cost into the ledger."""
    with ledger.open("a", encoding="utf-8") as file:
        file.write(json.dumps({"type": "call", "usd": usd}) + "\n")


def used(name: str) -> dict[str, int]:
    """Give the tokens of a recorded answer in the form of the ledger."""
    recorded = json_of(name)
    assert isinstance(recorded, dict)
    usage = recorded["usage"]
    return {
        "input": usage["total_input_tokens"] + usage["total_tool_use_tokens"],
        "cached": usage["total_cached_tokens"],
        "output": usage["total_output_tokens"] + usage["total_thought_tokens"],
    }


def test_ask_writes_its_line_with_the_tokens_of_the_answer(
    web: FakeWeb, ledger: Path
) -> None:
    """The thought tokens have the price of the output."""
    web.add(ASK, answer("model-service/ask-video"))
    before = datetime.now(UTC).replace(microsecond=0)

    result_of(run("ask", VIDEO, "What?", *RANGE))

    [line] = lines_of(ledger)
    assert before <= datetime.fromisoformat(line.pop("time")) <= datetime.now(UTC)
    tokens = used("model-service/ask-video")
    cost = (tokens["input"] * 1.5 + tokens["output"] * 7.5) / 1e6
    assert line == {
        "type": "call",
        "command": "ask",
        "service": "gemini",
        "model": "gemini-helium",
        "tokens": tokens,
        "price": {"input": 1.5, "cached": 0.075, "output": 7.5},
        "usd": pytest.approx(cost, abs=1e-6),
    }


def test_transcribe_writes_one_line_for_each_part(web: FakeWeb, ledger: Path) -> None:
    """Each part is one paid call."""
    web.add(ASK, *(answer("model-service/transcribe-video") for _ in range(2)))

    result_of(run("transcribe", VIDEO, *TWENTY_MINUTES))

    lines = lines_of(ledger)
    assert [line["command"] for line in lines] == ["transcribe"] * 2
    assert lines[0]["tokens"] == used("model-service/transcribe-video")


@pytest.mark.parametrize("text", ["", "The film"])
def test_an_answer_that_is_empty_or_cut_also_counts(
    web: FakeWeb, ledger: Path, text: str
) -> None:
    """The service takes money for it (answers made by hand)."""
    web.add(ASK, answer_with(text, "incomplete"))

    run("ask", VIDEO, "What?")

    assert lines_of(ledger)[0]["usd"] > 0


class LateFailure(httpx.SyncByteStream):
    """The bytes of an answer, and a ledger that fails while they arrive."""

    def __init__(self, ledger: Path, content: bytes) -> None:
        """Keep the ledger and the bytes."""
        self.ledger = ledger
        self.content = content

    def __iter__(self) -> Iterator[bytes]:
        """Put a folder in the place of the ledger, and give the bytes."""
        self.ledger.unlink()
        self.ledger.mkdir()
        yield self.content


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
    content = answer_with("[00:05] A: One.").content
    header = {"Content-Type": "application/json"}
    stream = LateFailure(ledger, content)
    web.add(ASK, httpx.Response(200, headers=header, stream=stream))

    stopped = run(*args)

    error = error_of(stopped)
    assert (error["code"], error["exit"]) == ("bad_ledger", SETUP)
    assert "the service answered" in error["not_done"]
    partial = json.loads(stopped.stdout)["result"]
    if kept is not None:
        assert partial == kept
        return
    assert partial["parts_done"] == 1
    ledger.rmdir()
    web.add(ASK, answer_with("[10:30] A: Two."))
    path = result_of(run(*args))["path"]
    assert "One." in Path(path).read_text(encoding="utf-8")


def test_a_request_with_an_error_writes_no_line(web: FakeWeb, ledger: Path) -> None:
    """The error holds no tokens, so the ledger has no cost for it."""
    web.add(ASK, answer("model-service/after-the-end"))

    error_of(run("ask", VIDEO, "What?", "--start", "99999"))

    assert not lines_of(ledger)


@pytest.mark.parametrize(
    ("model", "price"),
    [
        ("gemini-3.5-flash-lite", {"input": 0.3, "cached": 0.03, "output": 2.5}),
        ("gemini-9-neon", {"input": 4, "cached": 0.2, "output": 20}),
    ],
)
def test_a_model_with_no_known_price_counts_at_the_highest_one(
    web: FakeWeb, ledger: Path, model: str, price: dict[str, float]
) -> None:
    """The user can select a model that is newer than the toolkit."""
    web.add(ASK, answer("model-service/ask-video"))

    done = run("ask", VIDEO, "What?", "--model", model)

    result_of(done)
    [line] = lines_of(ledger)
    assert (line["model"], line["price"]) == (model, price)
    told = " ".join(json.loads(done.stdout)["warnings"])
    assert ("does not know the price of gemini-9-neon" in told) is (
        model == "gemini-9-neon"
    )
    assert "USD" not in told


def test_a_cached_token_has_its_own_price() -> None:
    """The input includes the cached tokens, so they count one time."""
    charge = prices.gemini("gemini-helium", Tokens(1_000_000, 400_000, 0))

    assert charge.usd == pytest.approx(0.6 * 1.5 + 0.4 * 0.075)


def test_at_the_limit_ask_sends_nothing_and_gives_the_numbers(
    web: FakeWeb, ledger: Path, tmp_path: Path
) -> None:
    """The check comes before the upload, and a sound counts 1,500 output tokens."""
    sound = make(tmp_path / "tone.wav", *TONE, seconds=10)
    spend(ledger, 4.99)

    result = CliRunner().invoke(main, ["ask", str(sound), "What?"])

    assert result.exit_code == LIMIT
    assert result.stderr == (
        "error: the cost limit of this investigation stops this call: the paid calls "
        "cost 4.99 USD, the limit is 5.00 USD, and this call costs about 0.012 USD.\n"
        "not done: nothing went to the service.\n"
        "next: ask the user for a higher limit, then run `lmt cost limit <USD>`. When "
        'the user is away, put the question into "## For the user" of '
        "INVESTIGATION.md, and continue with the work that costs nothing.\n"
    )
    assert not web.requests
    assert len(lines_of(ledger)) == 1


@pytest.mark.parametrize(
    ("args", "usd"),
    [
        (("ask", VIDEO, "x"), "0.17"),
        (("ask", VIDEO, "x", "--high-detail"), "1.61"),
        (("ask", VIDEO, "x", "--start", "10"), "1.61"),
        (("ask", VIDEO, "x", *RANGE), "0.041"),
        (("ask", VIDEO, "x", *RANGE, "--high-detail"), "0.044"),
        (("ask", "film.mp4", "x"), "0.043"),
        (("transcribe", VIDEO, *TWENTY_MINUTES), "0.14"),
    ],
)
def test_a_limit_of_0_permits_no_paid_call(
    web: FakeWeb, tmp_path: Path, ledger: Path, args: tuple[str, ...], usd: str
) -> None:
    """With no known length, a video counts the most tokens that the model can load."""
    make(tmp_path / "film.mp4", *PICTURE, seconds=20)
    result_of(run("cost", "limit", "0"))

    error = error_of(run(*args))

    assert (error["code"], error["exit"]) == ("cost_limit", LIMIT)
    assert f"this call costs about {usd} USD." in error["message"]
    assert "cost 0.00 USD, the limit is 0.00 USD" in error["message"]
    assert not web.requests
    assert len(lines_of(ledger)) == 1


def test_a_long_film_counts_only_what_the_model_selects(tmp_path: Path) -> None:
    """With no range the model picks the parts, and high detail loads all of them."""
    film = make(tmp_path / "film.mp4", *PICTURE, seconds=900, codecs=("-r", "1"))

    found = result_of(run("ask", str(film), "x", "--dry-run"))
    static = result_of(run("ask", str(film), "x", "--dry-run", "--start", "0"))

    assert found["estimated_input_tokens"] == MOST_SELECTED
    assert found["estimated_usd"] == pytest.approx(0.16725)
    assert static["estimated_input_tokens"] == pytest.approx(90_000, rel=0.01)


def test_a_call_can_use_the_limit_to_its_last_cent(web: FakeWeb, ledger: Path) -> None:
    """The sum of the parts has no noise of the calculation."""
    web.add(ASK, answer("model-service/ask-video"))
    usd = result_of(run("ask", VIDEO, "x", *RANGE, "--dry-run"))["estimated_usd"]
    spend(ledger, 0.1)
    spend(ledger, 0.2)

    result_of(run("cost", "limit", str(round(0.3 + usd, 6))))

    result_of(run("ask", VIDEO, "x", *RANGE))


def test_a_stop_between_two_parts_keeps_the_first_and_can_continue(
    web: FakeWeb, ledger: Path
) -> None:
    """Another command can spend money while the first part runs."""
    first = answer_with("[00:05] A: One.")
    data = json.loads(first.content)
    data["usage"]["total_output_tokens"] = 1_000_000
    web.add(ASK, json_answer(data))

    stopped = run("transcribe", VIDEO, *TWENTY_MINUTES)

    error = error_of(stopped)
    assert error["code"] == "cost_limit"
    assert error["not_done"].startswith("part 2 and the parts after it")
    partial = json.loads(stopped.stdout)["result"]
    assert (partial["parts_done"], partial["parts_total"]) == (1, 2)
    assert len(web.to(ASK)) == 1

    result_of(run("cost", "limit", "20"))
    web.add(ASK, answer_with("[10:30] A: Two."))
    result = result_of(run("transcribe", VIDEO, *TWENTY_MINUTES))

    assert result["complete"] is True
    assert result["path"] == partial["path"]
    assert [line["type"] for line in lines_of(ledger)] == ["call", "limit", "call"]


def test_the_check_of_a_transcript_counts_only_the_parts_that_remain(
    web: FakeWeb, ledger: Path
) -> None:
    """A finished part is paid, so it does not count again (refusal made by hand)."""
    daily = json_answer({"error": {"code": "quota_exceeded"}}, 429)
    web.add(ASK, answer_with("[00:05] A: One."), daily)
    error_of(run("transcribe", VIDEO, *TWENTY_MINUTES))
    # Two parts cost about 14 cents, and one costs about 7 cents.
    spend(ledger, 4.9)
    web.add(ASK, answer_with("[10:30] A: Two."))

    assert result_of(run("transcribe", VIDEO, *TWENTY_MINUTES))["complete"] is True


def test_a_transcript_with_all_parts_paid_needs_no_more_money(
    web: FakeWeb, ledger: Path, tmp_path: Path
) -> None:
    """Only its file is missing, so the limit does not stop the command."""
    web.add(ASK, answer_with("[00:05] A: One."))
    blocker = tmp_path / "file"
    blocker.write_text("", encoding="utf-8")
    args = ("transcribe", VIDEO, "--end", "60")
    error_of(run(*args, "--out", str(blocker / "x.txt")))
    spend(ledger, 9)

    assert result_of(run(*args))["complete"] is True


@pytest.mark.parametrize(
    "args",
    [
        ("ask", VIDEO, "What?"),
        ("transcribe", VIDEO, "--end", "60"),
        ("cost", "limit", "5"),
        ("cost", "total"),
    ],
)
def test_outside_an_investigation_nothing_is_paid(
    web: FakeWeb, tmp_path: Path, args: tuple[str, ...]
) -> None:
    """A second ledger would have a second limit."""
    other = tmp_path / "other"
    other.mkdir()

    for more in ((), ("--investigation", str(other))):
        error = error_of(run(*args, *more))
        assert (error["code"], error["exit"]) == ("no_investigation", USAGE)
        assert "--investigation DIR" in error["next"]

    assert not web.requests
    assert not list(tmp_path.rglob("ledger.jsonl"))


def test_the_option_names_the_folder_of_the_ledger_and_the_files(
    web: FakeWeb, ledger: Path, tmp_path: Path
) -> None:
    """The shell of a subagent can start each command in another folder."""
    case = tmp_path / "case"
    chosen = investigation(case)
    web.add(ASK, answer_with("[00:05] A: One."), answer_with("word " * 1000))
    option = ("--investigation", "case")

    made = result_of(run("transcribe", VIDEO, "--end", "60", *option))
    long = CliRunner().invoke(main, ["ask", VIDEO, "What?", *option])

    assert Path(made["path"]).parent == case / "files"
    assert str(case / "files") in long.stdout
    assert len(lines_of(chosen)) == 1 + 1
    assert not ledger.exists()


def test_a_transcript_that_continues_in_another_folder_has_its_file_there(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The finished part is paid, so the second command pays only for the other one."""
    first, second = tmp_path / "a", tmp_path / "b"
    investigation(first)
    ledger = investigation(second)
    daily = json_answer({"error": {"code": "quota_exceeded"}}, 429)
    web.add(ASK, answer_with("[00:05] A: One."), daily)
    args = ("transcribe", VIDEO, *TWENTY_MINUTES, "--investigation")
    error_of(run(*args, str(first)))
    web.add(ASK, answer_with("[10:30] A: Two."))

    path = Path(result_of(run(*args, str(second)))["path"])

    assert path.parent == second / "files"
    assert "One." in path.read_text(encoding="utf-8")
    assert len(lines_of(ledger)) == 1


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


def test_a_command_below_the_folder_finds_the_ledger(
    web: FakeWeb, ledger: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The nearest folder upward with the entry file is the investigation."""
    below = tmp_path / "files" / "deep"
    below.mkdir(parents=True)
    monkeypatch.chdir(below)
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run("ask", VIDEO, "What?"))

    assert len(lines_of(ledger)) == 1


def test_a_missing_key_stops_before_the_folder(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A user with no key cannot use the command in any folder."""
    monkeypatch.delenv("GEMINI_API_KEY")

    for args in (("ask", VIDEO, "x"), ("transcribe", VIDEO, "--end", "60")):
        assert error_of(run(*args))["code"] == "no_key"
    assert not web.requests


def test_an_estimate_needs_no_key_and_no_folder(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The agent uses it for the plan."""
    monkeypatch.delenv("GEMINI_API_KEY")

    ask = result_of(run("ask", VIDEO, "x", *RANGE, "--dry-run"))
    text = result_of(run("transcribe", VIDEO, "--end", "10:00", "--dry-run"))

    assert ask["estimated_usd"] == pytest.approx((1000 * 1.5 + 5300 * 7.5) / 1e6)
    assert text["estimated_usd"] == pytest.approx((18000 * 1.5 + 6000 * 7.5) / 1e6)
    assert not web.requests


def test_the_last_limit_is_in_force(web: FakeWeb, ledger: Path) -> None:
    """A lower limit also takes the place of a higher one."""
    web.add(ASK, answer("model-service/ask-video"))
    spend(ledger, 6)

    result = run("cost", "limit", "20")
    result_of(run("ask", VIDEO, "x"))
    result_of(run("cost", "limit", "2.5"))

    assert result_of(result) == {"limit_usd": 20}
    assert "6.00" not in result.stdout
    assert "the limit is 2.50 USD" in error_of(run("ask", VIDEO, "x"))["message"]
    kept = lines_of(ledger)[1]
    assert (kept["type"], kept["usd"]) == ("limit", 20)
    assert set(kept) == {"time", "type", "usd"}


@pytest.mark.parametrize("amount", ["five", "nan", "inf", "-1"])
def test_a_limit_that_is_not_an_amount_is_a_usage_error(
    ledger: Path, amount: str
) -> None:
    """A limit that is not a number stops no call."""
    result = CliRunner().invoke(main, ["cost", "limit", "--", amount])

    assert result.exit_code == USAGE
    assert not ledger.exists()


def test_the_total_is_the_sum_of_the_calls(ledger: Path) -> None:
    """A limit is no cost, and a new investigation has none."""
    assert result_of(run("cost", "total")) == {"total_usd": 0}
    assert not ledger.exists()
    result_of(run("cost", "limit", "9"))
    spend(ledger, 0.1)
    spend(ledger, 0.2)

    total = CliRunner().invoke(main, ["cost", "total"])

    assert total.stdout == "the paid calls of this investigation cost 0.30 USD.\n"
    assert result_of(run("cost", "total")) == {"total_usd": 0.3}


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
    spend(ledger, 1)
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
    assert error["not_done"] == "nothing went to the service."
    assert not web.requests


def test_an_editor_can_change_the_end_of_the_last_line(
    web: FakeWeb, ledger: Path
) -> None:
    """The next line starts on its own line, and an empty line is no damage."""
    web.add(ASK, *(answer("model-service/ask-video") for _ in range(2)))
    result_of(run("ask", VIDEO, "x"))
    ledger.write_text(ledger.read_text(encoding="utf-8").strip(), encoding="utf-8")
    result_of(run("ask", VIDEO, "x"))
    assert len(lines_of(ledger)) == 1 + 1

    with ledger.open("a", encoding="utf-8") as file:
        file.write("\n")

    assert result_of(run("cost", "total"))["total_usd"] > 0


def write_lines(folder: Path) -> None:
    """Write some calls of 1 cent, as one of the processes of the test."""
    book = ledgers.of_investigation("ask", folder)
    for _ in range(LINES):
        book.add(prices.Charge("gemini", 0.01))


def test_processes_that_write_at_the_same_time_keep_each_line(ledger: Path) -> None:
    """Subagents can send paid calls at the same time."""
    with ProcessPoolExecutor(WRITERS, mp_context=get_context("spawn")) as pool:
        list(pool.map(write_lines, [ledger.parent] * WRITERS))

    assert len(lines_of(ledger)) == WRITERS * LINES
    assert result_of(run("cost", "total")) == {"total_usd": WRITERS * LINES / 100}


def test_the_help_gives_the_default_limit_and_who_decides() -> None:
    """The agent changes the limit only after the word of the user."""
    group, limit = (
        " ".join(CliRunner().invoke(main, [*args, "--help"]).output.split())
        for args in (["cost"], ["cost", "limit"])
    )

    assert f"The cost limit is {prices.DEFAULT_LIMIT:.0f} USD" in group
    assert "only after the word of the user" in limit
