"""The output contract: progress, secrets, large results and partial results."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner
from click.testing import Result as Invocation
from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.models.config import VERSION
from lost_media_toolkit.models.errors import Partial, RateLimitedError
from lost_media_toolkit.models.results import Check, Result

NOW = datetime(2026, 12, 21, 9, 5, 7, tzinfo=UTC)


@pytest.fixture(autouse=True)
def in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run each test in a temporary current folder, with a fixed time."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(files, "now", lambda: NOW)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return tmp_path


def run(result: Result, *args: str) -> Invocation:
    """Run a command that gives `result`."""

    @output.command("demo")
    def demo() -> Result:
        return result

    return CliRunner().invoke(demo, list(args))


def test_progress_goes_to_stderr_and_not_to_the_warnings() -> None:
    """A progress line is for a person, and the envelope does not keep it."""

    @output.command("demo")
    def demo() -> Result:
        terminal.progress("download 23 s")
        return Result(summary="done")

    result = CliRunner().invoke(demo, ["--json"])

    assert result.stderr == "download 23 s\n"
    assert json.loads(result.stdout)["warnings"] == []


def test_no_output_shows_a_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each secret of the environment shows as ***, on stdout and on stderr."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-secret-123")

    @output.command("demo")
    def demo() -> Result:
        terminal.warn("the key k-secret-123 failed")
        return Result(summary="k-secret-123", text="key k-secret-123")

    plain = CliRunner().invoke(demo, [])
    envelope = CliRunner().invoke(demo, ["--json"])

    assert "k-secret-123" not in plain.output + envelope.output
    assert plain.stdout == "key ***\n"
    assert json.loads(envelope.stdout)["summary"] == "***"


def items(count: int) -> Result:
    """Give a result with `count` items."""
    rows = [{"n": n} for n in range(count)]
    return Result(
        summary=f"{count} results",
        text=f"{count} results for q:",
        data={"query": "q", "results": rows},
        items=[f"- item {n}" for n in range(count)],
        items_field="results",
        subject="q",
    )


def test_a_small_result_shows_each_item() -> None:
    """At 25 items or fewer, stdout has all of them."""
    result = run(items(25))

    assert result.stdout.splitlines() == ["25 results for q:"] + [
        f"- item {n}" for n in range(25)
    ]


def test_a_result_with_more_than_25_items_goes_to_a_file(in_tmp: Path) -> None:
    """The first line gives the count and the path, and the first 5 items follow."""
    result = run(items(26))

    path = in_tmp / "files" / "20261221-090507-demo-q.txt"
    assert path.read_text(encoding="utf-8").splitlines()[-1] == "- item 25"
    assert result.stdout.splitlines() == [
        f"26 results. The first 5 are here, and all 26 are in {path}.",
        "26 results for q:",
        *[f"- item {n}" for n in range(5)],
    ]


def test_the_first_line_takes_the_place_of_the_heading() -> None:
    """The count is there one time, and the other lines of the heading stay."""
    large = items(26)
    large.text = "26 results:\nA note."

    lines = run(large).stdout.splitlines()

    assert lines[0].startswith("26 results. The first 5 are here, and all 26 are in ")
    assert lines[1:3] == ["A note.", "- item 0"]


def test_a_few_long_items_are_all_on_stdout() -> None:
    """The file has no more rows, so the first line does not tell of more."""
    rows = ["x" * 1500] * 3

    lines = run(Result("3 rows", items=rows, items_field="rows")).stdout.splitlines()

    assert lines[0].startswith("3 rows. The full text is in ")
    assert lines[1:] == rows


def test_a_result_with_more_than_4000_characters_goes_to_a_file(in_tmp: Path) -> None:
    """A long text also goes to a file, with its first 5 lines on stdout."""
    long = Result(summary="long", text="\n".join("x" * 100 for _ in range(41)))

    result = run(long)

    assert (in_tmp / "files" / "20261221-090507-demo.txt").exists()
    first, *lines = result.stdout.splitlines()
    assert first.startswith("The first 5 lines are here, and all 41 are in ")
    assert lines == ["x" * 100] * 5


def test_a_large_json_result_keeps_5_items_and_names_the_file(in_tmp: Path) -> None:
    """With --json, the file holds the full result, and the envelope the first 5."""
    result = run(items(30), "--json")

    envelope = json.loads(result.stdout)
    path = in_tmp / "files" / "20261221-090507-demo-q.json"
    assert envelope["result"]["results"] == [{"n": n} for n in range(5)]
    assert envelope["files"] == [str(path)]
    assert (
        envelope["summary"]
        == f"30 results. The first 5 are here, and all 30 are in {path}."
    )
    assert json.loads(path.read_text(encoding="utf-8")) == items(30).data


def test_the_files_of_a_result_are_absolute_paths(in_tmp: Path) -> None:
    """A file that a command wrote is in `files` with its absolute path."""
    result = run(Result(summary="one", files=[Path("files/a.png")]), "--json")

    assert json.loads(result.stdout)["files"] == [str(in_tmp / "files" / "a.png")]


def test_an_error_can_keep_a_partial_result(in_tmp: Path) -> None:
    """At a daily limit, the command gives what it saved, and exit code 5."""

    @output.command("demo")
    def demo() -> Result:
        message = "the daily limit is reached."
        raise RateLimitedError(
            message,
            not_done="parts 3 to 6.",
            next_step="run the same command tomorrow.",
            code="daily_limit",
            partial=Partial(
                result={"parts_done": 2},
                files=[Path("files/t.txt")],
                text="2 of 6 parts are done.",
            ),
        )

    plain = CliRunner().invoke(demo, [])
    envelope = json.loads(CliRunner().invoke(demo, ["--json"]).stdout)

    assert plain.exit_code == RateLimitedError.exit_code
    assert plain.stdout == "2 of 6 parts are done.\n"
    assert envelope["result"] == {"parts_done": 2}
    assert envelope["files"] == [str(in_tmp / "files" / "t.txt")]


def test_a_check_has_a_name_a_state_a_detail_and_a_remedy() -> None:
    """The doctor gives one check for each tool and service."""
    check = Check("uv", "fail", "uv is not on PATH.", "Install uv.")

    assert check.as_dict() == {
        "name": "uv",
        "state": "fail",
        "detail": "uv is not on PATH.",
        "remedy": "Install uv.",
    }


def test_a_secret_that_json_escapes_is_not_shown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The output removes a secret before it encodes the JSON."""
    monkeypatch.setenv("HTTPS_PROXY", 'http://u:a"b@host:1')

    result = run(Result(summary='the password a"b', data={"text": 'a"b'}), "--json")

    assert 'a\\"b' not in result.stdout
    assert json.loads(result.stdout)["result"] == {"text": "***"}


def test_a_short_secret_does_not_change_the_json_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the text values change, so numbers and names stay valid."""
    monkeypatch.setenv("HTTPS_PROXY", "http://u:1@host:1")

    envelope = json.loads(run(Result(summary="1 item", data={"n": 1}), "--json").stdout)

    assert envelope["summary"] == "*** item"
    assert envelope["result"] == {"n": 1}
    assert envelope["version"] == VERSION


def test_a_result_file_holds_no_secret(
    in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A large result goes to a file, and the file also hides each secret."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-secret-123")
    secret = Result(summary="s", items=["k-secret-123"] * 30, subject="q")

    run(secret)

    text = (in_tmp / "files" / "20261221-090507-demo-q.txt").read_text(encoding="utf-8")
    assert "k-secret-123" not in text


def test_a_large_result_in_a_read_only_folder_goes_to_stdout(in_tmp: Path) -> None:
    """When no file can be written, the full result goes to stdout with a warning."""
    if os.name != "posix" or os.geteuid() == 0:
        pytest.skip("the test uses POSIX modes, and root can write each folder")
    in_tmp.chmod(0o500)
    try:
        result = run(items(30))
    finally:
        in_tmp.chmod(0o700)

    assert result.exit_code == 0
    assert result.stdout.splitlines()[-1] == "- item 29"
    assert result.stderr.startswith("warning: the result file cannot be written")


def test_the_json_summary_counts_the_list_of_the_data() -> None:
    """With no plain items, the summary counts the items of the data."""
    rows = [{"n": n} for n in range(30)]
    large = Result(summary="30 rows", data={"rows": rows}, items_field="rows")

    envelope = json.loads(run(large, "--json").stdout)

    assert envelope["summary"].startswith(
        "30 rows. The first 5 are here, and all 30 are in "
    )
    assert len(envelope["result"]["rows"]) == output.SHOWN_ITEMS


def test_a_large_json_result_in_a_read_only_folder_stays_whole(in_tmp: Path) -> None:
    """With --json and no file, the envelope holds the full result."""
    if os.name != "posix" or os.geteuid() == 0:
        pytest.skip("the test uses POSIX modes, and root can write each folder")
    in_tmp.chmod(0o500)
    try:
        result = run(items(30), "--json")
    finally:
        in_tmp.chmod(0o700)

    envelope = json.loads(result.stdout)
    assert envelope["result"] == items(30).data
    assert envelope["warnings"][0].startswith("the result file cannot be written")


def stopped(rows: Result, *args: str) -> Invocation:
    """Run a command that a service stops after it has these rows."""

    @output.command("demo")
    def demo() -> Result:
        message = "the service stopped."
        raise RateLimitedError(
            message,
            not_done="the other rows.",
            next_step="wait.",
            code="rate_limited",
            partial=output.partial("demo", rows),
        )

    return CliRunner().invoke(demo, list(args))


def test_a_large_partial_result_names_its_file(in_tmp: Path) -> None:
    """An agent that sees 5 rows must know that there are more.

    Each form of the output writes only the file that it names.
    """
    envelope = json.loads(stopped(items(30), "--json").stdout)
    names = [path.name for path in in_tmp.rglob("*") if path.is_file()]
    shown = stopped(items(30)).stdout

    [path] = envelope["files"]
    assert names == [Path(path).name]
    assert envelope["summary"].startswith("the service stopped. ")
    assert "The first 5 are here, and all 30 are in" in envelope["summary"]
    assert "The first 5 are here, and all 30 are in" in shown


def test_a_control_character_of_a_site_does_not_reach_the_terminal() -> None:
    """A terminal reads such a character as a command. JSON gives it as its code."""
    word = "a\x1b]0;b\x07\u202ec\td"
    result = Result(summary="one", text=word, data={"word": word})

    plain, given = run(result).stdout, run(result, "--json").stdout

    assert plain == "a]0;bc\td\n"
    assert "\x1b" not in given
    assert "\u202e" not in given
    assert json.loads(given)["result"] == {"word": word}
