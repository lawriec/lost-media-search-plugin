"""The output contract: progress, secrets, the investigation folder and result files."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner
from click.testing import Result as Invocation
from lost_media_toolkit import output
from lost_media_toolkit.errors import Partial, RateLimitedError
from lost_media_toolkit.output import Result

NOW = datetime(2026, 12, 21, 9, 5, 7, tzinfo=UTC)


@pytest.fixture(autouse=True)
def in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run each test in a temporary current folder, with a fixed time."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(output, "now", lambda: NOW)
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
        output.progress("download 23 s")
        return Result(summary="done")

    result = CliRunner().invoke(demo, ["--json"])

    assert result.stderr == "download 23 s\n"
    assert json.loads(result.stdout)["warnings"] == []


def test_no_output_shows_a_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each secret of the environment shows as ***, on stdout and on stderr."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-secret-123")

    @output.command("demo")
    def demo() -> Result:
        output.warn("the key k-secret-123 failed")
        return Result(summary="k-secret-123", text="key k-secret-123")

    plain = CliRunner().invoke(demo, [])
    envelope = CliRunner().invoke(demo, ["--json"])

    assert "k-secret-123" not in plain.output + envelope.output
    assert plain.stdout == "key ***\n"
    assert json.loads(envelope.stdout)["summary"] == "***"


def test_the_investigation_folder_is_the_nearest_with_the_entry_file(
    in_tmp: Path,
) -> None:
    """A command in a subfolder of an investigation writes to that investigation."""
    (in_tmp / "case" / "files" / "deep").mkdir(parents=True)
    (in_tmp / "case" / "INVESTIGATION.md").write_text("# Case\n", encoding="utf-8")

    found = output.investigation_folder(in_tmp / "case" / "files" / "deep")

    assert found == in_tmp / "case"


def test_with_no_entry_file_the_investigation_folder_is_the_current_folder() -> None:
    """Outside an investigation, results go under the current folder."""
    assert output.investigation_folder() == Path.cwd()


def test_result_path_names_the_time_the_command_and_a_slug(in_tmp: Path) -> None:
    """A result file goes to files/ with a name that sorts by time."""
    path = output.result_path("wayback", "https://Example.org/a?b=1", "json")

    assert (
        path
        == in_tmp / "files" / "20261221-090507-wayback-https-example-org-a-b-1.json"
    )
    assert path.parent.is_dir()


def test_result_path_never_gives_a_file_that_exists() -> None:
    """Two results in one second get two files."""
    first = output.result_path("search", "q", "txt")
    first.write_text("", encoding="utf-8")

    second = output.result_path("search", "q", "txt")

    assert second.name == "20261221-090507-search-q-2.txt"


def test_result_path_uses_out_when_the_user_gives_it(in_tmp: Path) -> None:
    """--out PATH replaces the default name, and its folder is made."""
    path = output.result_path("captions", "x", "txt", out=Path("a/b.txt"))

    assert path == in_tmp / "a" / "b.txt"
    assert path.parent.is_dir()


@pytest.mark.parametrize(
    ("text", "slug"),
    [
        ("The Lost Pilot!", "the-lost-pilot"),
        ("ルパン三世 CM ペプシ", "ルパン三世-cm-ペプシ"),
        ("--", ""),
        ("a" * 80, "a" * 60),
        ("a" * 59 + " b", "a" * 59),
        ("हिन्दी फ़िल्म", "हिन्दी-फ़िल्म"),
        ("ルパン" * 30, "ルパン" * 13 + "ル"),
        ("CON", "con-1"),
        ("lpt9", "lpt9-1"),
    ],
)
def test_slugify_keeps_letters_and_digits_of_each_script(text: str, slug: str) -> None:
    """A slug is safe in a file name on each operating system."""
    assert output.slugify(text) == slug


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
    """Stdout gives the path, the count and the first 5 items."""
    result = run(items(26))

    path = in_tmp / "files" / "20261221-090507-demo-q.txt"
    assert path.read_text(encoding="utf-8").splitlines()[-1] == "- item 25"
    assert result.stdout.splitlines() == [
        "26 results for q:",
        *[f"- item {n}" for n in range(5)],
        f"These are 5 of 26 items. All of them are in {path}.",
    ]


def test_a_result_with_more_than_4000_characters_goes_to_a_file(in_tmp: Path) -> None:
    """A long text also goes to a file, with its first 5 lines on stdout."""
    long = Result(summary="long", text="\n".join("x" * 100 for _ in range(41)))

    result = run(long)

    assert (in_tmp / "files" / "20261221-090507-demo.txt").exists()
    assert result.stdout.splitlines()[:5] == ["x" * 100] * 5
    assert "These are 5 of 41 lines." in result.stdout


def test_a_large_json_result_keeps_5_items_and_names_the_file(in_tmp: Path) -> None:
    """With --json, the file holds the full result, and the envelope the first 5."""
    result = run(items(30), "--json")

    envelope = json.loads(result.stdout)
    path = in_tmp / "files" / "20261221-090507-demo-q.json"
    assert envelope["result"]["results"] == [{"n": n} for n in range(5)]
    assert envelope["files"] == [str(path)]
    assert (
        envelope["summary"]
        == f"30 results. These are 5 of 30 items. All of them are in {path}."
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
    check = output.Check("uv", "fail", "uv is not on PATH.", "Install uv.")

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
    monkeypatch.setenv("LMT_PROXY_JP", 'http://u:a"b@host:1')

    result = run(Result(summary='the password a"b', data={"text": 'a"b'}), "--json")

    assert 'a\\"b' not in result.stdout
    assert json.loads(result.stdout)["result"] == {"text": "***"}


def test_a_short_secret_does_not_change_the_json_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the text values change, so numbers and names stay valid."""
    monkeypatch.setenv("LMT_PROXY_JP", "http://u:1@host:1")

    envelope = json.loads(run(Result(summary="1 item", data={"n": 1}), "--json").stdout)

    assert envelope["summary"] == "*** item"
    assert envelope["result"] == {"n": 1}
    assert envelope["version"] == output.VERSION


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

    assert envelope["summary"].startswith("30 rows. These are 5 of 30 items.")
    assert len(envelope["result"]["rows"]) == output.SHOWN_ITEMS


def test_result_path_reserves_the_file() -> None:
    """The path exists at once, so a second process gets another name."""
    first = output.result_path("search", "q", "txt")

    assert first.exists()
    assert output.result_path("search", "q", "txt") != first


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
