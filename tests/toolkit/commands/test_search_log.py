"""The line that each command writes into the search log of an investigation."""

import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import files, state
from lost_media_toolkit.commands import log_rules, output
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import search_log
from lost_media_toolkit.services.search_log import Entry

from tests.toolkit.command_lines import NAMES, found
from tests.toolkit.commands.wiki_run import LOST, WIKIDATA, add, wiki
from tests.toolkit.count_film import count_film
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.kagi_web import KEY as KAGI_KEY
from tests.toolkit.kagi_web import SEARCH, groups
from tests.toolkit.log_run import FILE, case, envelope, lines_of, run
from tests.toolkit.media_server import MediaServer
from tests.toolkit.model_web import ASK, KEY, VIDEO, answer_with, model_web
from tests.toolkit.recorded import answer, json_of
from tests.toolkit.recorders.wiki import DELETED, OLD_TITLE

CDX = "web.archive.org/cdx/search/cdx"
ONE = ("archive", "list", "example.com", "--in", "wayback")
SIGNED = "https://ann:pass-1@example.org/a"
WRITERS, LINES = 4, 25


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web, and the keys of the two paid services."""
    monkeypatch.setenv("KAGI_API_KEY", KAGI_KEY)
    return model_web(monkeypatch, tmp_path / "state")


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run in the folder of a new investigation."""
    made = case(tmp_path)
    monkeypatch.chdir(made)
    return made


@pytest.mark.parametrize("name", NAMES)
def test_each_command_is_in_the_table_of_the_log(name: str) -> None:
    """A new command decides if it writes a line, with one entry in the table."""
    assert name in log_rules.RULES or name.split(maxsplit=1)[0] in log_rules.RULES


def test_the_table_names_only_commands() -> None:
    """An entry for a command that is gone tells nothing."""
    groups_of_names = {name.split()[0] for name in NAMES}

    assert set(log_rules.RULES) <= groups_of_names | set(NAMES)


@pytest.mark.parametrize("name", NAMES)
def test_each_command_that_writes_a_line_names_its_folder(name: str) -> None:
    """The shell of a subagent can start each command in another folder."""
    options = [param.name for param in found(name).params]

    if log_rules.rule_of(name) is not None:
        assert options.count("investigation") == 1


@pytest.mark.parametrize("name", NAMES)
def test_no_command_has_an_option_for_a_secret(name: str) -> None:
    """The log holds the options, so a secret comes only from the environment."""
    secret = re.compile(r"key|password|secret|token")
    options = [option for param in found(name).params for option in param.opts]

    assert not [option for option in options if secret.search(option)]


def test_a_new_command_gets_its_line_with_no_code(folder: Path) -> None:
    """The entry of its group in the table is all that the command needs."""

    @output.command("wiki club")
    @click.argument("word")
    def club(*, word: str) -> Result:
        return Result("two", data={"rows": [word, word]}, items_field="rows")

    result = CliRunner().invoke(club, ["old tapes"])

    assert result.exit_code == 0, result.output
    [written] = lines_of(folder)
    assert (written["command"], written["results"]) == ("wiki club", 2)


def test_a_line_has_each_field(web: FakeWeb, folder: Path) -> None:
    """The time is the start in UTC, and the input is what the agent gave."""
    web.add(CDX, answer("wayback-machine/cdx-one"))
    before = datetime.now(UTC).replace(microsecond=0)

    count = envelope(*ONE, "--from", "2005")["result"]["count"]

    [written] = lines_of(folder)
    time = datetime.fromisoformat(written.pop("time"))
    assert before <= time <= datetime.now(UTC)
    assert written == {
        "command": "archive list",
        "input": "example.com --in wayback --from 2005 --json",
        "results": count,
        "error": None,
        "files": [],
        "note": None,
        "by": "lmt",
    }


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_a_line_names_the_result_file_from_the_folder(
    web: FakeWeb, folder: Path, options: tuple[str, ...]
) -> None:
    """The folder can move, or go to another person."""
    web.add(SEARCH, answer("kagi/web"))

    result = run("search", "Doctor Who missing episodes", *options)

    assert result.exit_code == 0, result.output
    [written] = lines_of(folder)
    [name] = written["files"]
    assert name.startswith("files/")
    assert (folder / name).is_file()
    assert written["input"].startswith("'Doctor Who missing episodes'")


def test_a_file_outside_the_folder_has_a_path_from_it(
    web: FakeWeb, folder: Path, tmp_path: Path
) -> None:
    """--out can name each place."""
    add(web, LOST, "page-redirected")
    out = tmp_path / "other" / "page.txt"

    result = run("wiki", "page", LOST, OLD_TITLE, "--out", str(out))

    assert result.exit_code == 0, result.output
    assert lines_of(folder)[0]["files"] == ["../other/page.txt"]


@pytest.mark.parametrize("rows", [[], [{"title": "A", "url": "https://a.org"}]])
def test_a_search_counts_each_kind_of_result(
    web: FakeWeb, folder: Path, rows: list[dict[str, Any]]
) -> None:
    """A search that found only videos did not find nothing."""
    web.add(SEARCH, groups(search=[], video=rows))

    run("search", "clockman")

    assert lines_of(folder)[0]["results"] == len(rows)


def test_a_capture_that_no_archive_has_is_no_result(web: FakeWeb, folder: Path) -> None:
    """`lmt archive get` gives no list, and it can also find nothing."""
    web.add("archive.org/wayback/available", answer("wayback-machine/available-none"))
    web.add(CDX, answer("wayback-machine/cdx-empty"))

    envelope("archive", "get", "example.com/none", "--in", "wayback")

    assert lines_of(folder)[0]["results"] == 0


def test_a_wiki_page_that_does_not_exist_is_no_result(
    web: FakeWeb, folder: Path
) -> None:
    """The result has a row for the page, and the row says that it is missing."""
    add(web, LOST, "page-missing")

    run("wiki", "page", LOST, DELETED)

    assert lines_of(folder)[0]["results"] == 0


def test_an_item_of_wikidata_is_one_result(web: FakeWeb, folder: Path) -> None:
    """The number is not the number of the records that the item names."""
    web.add(WIKIDATA, wiki("item"), wiki("item-properties"))

    run("wiki", "item", "q601237")

    assert lines_of(folder)[0]["results"] == 1


def test_a_command_with_no_list_has_no_number(web: FakeWeb, folder: Path) -> None:
    """The answer of the model is a text."""
    web.add(ASK, answer_with("A man."))

    run("ask", VIDEO, "Who speaks?")

    [written] = lines_of(folder)
    assert (written["results"], written["error"]) == (None, None)


def test_a_transcript_with_no_speech_is_no_result(web: FakeWeb, folder: Path) -> None:
    """The file is there, and it is empty."""
    web.add(ASK, answer_with("NO SPEECH"), answer_with("[00:05] A: One."))

    run("transcribe", VIDEO, "--end", "60")
    run("transcribe", VIDEO, "--end", "61")

    assert [each["results"] for each in lines_of(folder)] == [0, None]


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_an_error_has_its_code_in_the_line(
    web: FakeWeb, folder: Path, options: tuple[str, ...]
) -> None:
    """A service that refused is a place to try again."""
    web.add(CDX, *(html_answer(429) for _ in range(9)))

    result = run(*ONE, *options)

    assert result.exit_code != 0
    [written] = lines_of(folder)
    assert (written["error"], written["results"]) == ("rate_limited", None)


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_a_service_that_failed_next_to_an_empty_one_has_its_code_in_the_line(
    web: FakeWeb, folder: Path, options: tuple[str, ...]
) -> None:
    """The exit code is 0, but nobody proved that there is no torrent."""
    web.add("apibay.org/q.php", html_answer(403))
    web.add("nyaa.si/", answer("torrent-indexes/nyaa-nothing"))

    args = ("torrent", "search", "clockman", "--index", "piratebay,nyaa")
    result = run(*args, *options)

    assert result.exit_code == 0, result.output
    [written] = lines_of(folder)
    assert (written["error"], written["results"]) == ("http_status", 0)
    assert "| no results, error: http_status |" in run("log", "--errors").stdout


@pytest.mark.parametrize("board", [(), ("https://forums.lostmediawiki.com/",)])
def test_the_main_boards_of_the_forum_are_no_search(
    web: FakeWeb, folder: Path, board: tuple[str, ...]
) -> None:
    """The list of the boards is in the toolkit, so the command sends no request."""
    run("forum", "list", *board)

    assert not web.requests
    assert not (folder / FILE).exists()


def test_a_part_of_a_result_has_its_files_in_the_line(
    web: FakeWeb, folder: Path
) -> None:
    """The service stopped the second part, and the first one is in a file."""
    web.add(ASK, answer_with("[00:05] A: One."), html_answer(400))

    run("transcribe", VIDEO, "--end", "20:00")

    [written] = lines_of(folder)
    assert written["error"] is not None
    [name] = written["files"]
    assert "One." in (folder / name).read_text(encoding="utf-8")


def test_a_command_that_did_not_start_writes_no_line(
    web: FakeWeb, folder: Path
) -> None:
    """Click refuses the command line, so there was no search."""
    result = run("search", "clockman", "--no-such-option")

    assert result.exit_code == click.UsageError.exit_code
    assert not (folder / FILE).exists()
    assert not web.requests


@pytest.mark.parametrize("options", [("--dry-run",), ("--dry-run", "--json")])
@pytest.mark.parametrize("command", [("ask", VIDEO, "Who?"), ("transcribe", VIDEO)])
def test_an_estimate_writes_no_line(
    folder: Path, command: tuple[str, ...], options: tuple[str, ...]
) -> None:
    """Nothing went to the service."""
    assert run(*command, "--end", "60", *options).exit_code == 0

    assert not (folder / FILE).exists()


@pytest.mark.usefixtures("no_network_variables")
def test_a_frame_writes_a_line_only_for_an_address(folder: Path) -> None:
    """A file of this computer is no search."""
    film = count_film(folder / "film.mkv")
    server = MediaServer(film)
    try:
        address = f"http://127.0.0.1:{server.port}/film.mkv"
        local = run("frame", str(film), "--at", "1")
        there = (folder / FILE).exists()
        remote = run("frame", address, "--at", "1,2")
    finally:
        server.close()

    assert (local.exit_code, remote.exit_code) == (0, 0), remote.output
    assert not there
    [written] = lines_of(folder)
    assert (written["command"], written["results"]) == ("frame", 2)
    assert len(written["files"]) == 1 + 1


def test_with_no_investigation_there_is_no_line_and_no_warning(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A person can use a free command with no investigation."""
    web.add(CDX, answer("wayback-machine/cdx-one"))

    result = run(*ONE)

    assert (result.exit_code, result.stderr) == (0, "")
    assert not list(tmp_path.rglob(FILE))


def test_the_option_names_the_folder_of_the_log_and_the_files(
    web: FakeWeb, folder: Path, tmp_path: Path
) -> None:
    """The option is for each file of the command, also when another folder is near."""
    other = case(tmp_path, "other")
    web.add(CDX, answer("wayback-machine/cdx-one"))

    result = run(
        "archive",
        "summary",
        "example.com",
        *("--in", "wayback", "--investigation", "../other"),
    )

    assert result.exit_code == 0, result.output
    assert not (folder / FILE).exists()
    assert not list((folder / "files").iterdir())
    [written] = lines_of(other)
    assert (other / written["files"][0]).is_file()


def test_a_folder_that_is_no_investigation_stops_before_the_request(
    web: FakeWeb, folder: Path
) -> None:
    """The line would go to no log, or to a wrong one."""
    error = envelope(*ONE, "--investigation", "files")["error"]

    assert error["code"] == "no_investigation"
    assert not web.requests
    assert not (folder / FILE).exists()


def test_the_next_part_of_a_list_can_name_the_folder(
    web: FakeWeb, tmp_path: Path
) -> None:
    """--resume refuses each filter, and the folder is no filter."""
    folder = case(tmp_path)
    rows = json_of("wayback-machine/cdx-one")
    assert isinstance(rows, list)
    web.add(CDX, json_answer([*rows, [], ["next"]]))
    place = ("--investigation", str(folder))

    key = envelope(*ONE, "--limit", "1", *place)["result"]["resume_key"]
    web.add(CDX, answer("wayback-machine/cdx-one"))
    second = run("archive", "list", "--resume", key, *place)

    assert second.exit_code == 0, second.output
    assert len(lines_of(folder)) == 1 + 1


def test_no_line_and_no_name_of_a_file_holds_a_key(
    web: FakeWeb, folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A key can be in an argument, in an option, in the environment or in a field."""
    monkeypatch.setenv("HTTPS_PROXY", "http://me:proxy-word@127.0.0.1:9")
    web.add(SEARCH, *(answer("kagi/web") for _ in range(2)))
    web.add(CDX, answer("wayback-machine/cdx-one"))

    run("search", f"{KAGI_KEY} it's {KEY}")
    run("search", "a proxy-word", "--site", "a.org")
    run("ask", VIDEO, "Who?", "--model", KEY)
    run("browser", SIGNED)
    field = "https://example.org/a?api_key=field-1&b=2"
    run("archive", "list", field, "--in", "wayback")

    raw = (folder / FILE).read_text(encoding="utf-8")
    names = " ".join(path.name for path in (folder / "files").iterdir())
    for secret in (KAGI_KEY, KEY, "proxy-word", "ann", "pass-1", "field-1"):
        assert secret not in raw
        assert secret not in names
    inputs = [each["input"] for each in lines_of(folder)]
    assert inputs[2].endswith("--model '***'")
    assert inputs[3] == "https://example.org/a"
    hidden = "'https://example.org/a?api_key=***&b=2'"
    assert inputs[4] == f"{hidden} --in wayback"


def test_a_word_of_another_script_is_readable_in_the_file(
    web: FakeWeb, folder: Path
) -> None:
    """The user can search the file with a tool of the system."""
    web.add(SEARCH, groups(search=[]))

    run("search", "ルパン三世\u2028\udcff")

    raw = (folder / FILE).read_bytes()
    assert "ルパン三世".encode() in raw
    assert lines_of(folder)[0]["input"] == "'ルパン三世\u2028\udcff'"


@pytest.mark.parametrize("options", [(), ("--json",)])
def test_a_log_that_cannot_be_written_is_only_a_warning(
    web: FakeWeb, folder: Path, options: tuple[str, ...]
) -> None:
    """The answer can be paid, so the command gives it."""
    (folder / FILE).mkdir()
    web.add(CDX, answer("wayback-machine/cdx-one"))

    result = run(*ONE, *options)

    assert result.exit_code == 0
    assert "example.com" in result.stdout
    assert "warning: the search log has no line for this command" in result.stderr
    if options:
        [warning] = json.loads(result.stdout)["warnings"]
        assert "`lmt log add`" in warning


def test_a_lock_that_stays_busy_is_only_a_warning(
    web: FakeWeb, folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command has its result, so it does not wait for a long time."""
    monkeypatch.setattr(search_log, "LOCK_SECONDS", 0.1)
    web.add(CDX, answer("wayback-machine/cdx-one"))

    with state.held(files.lock_name("search-log", folder.resolve() / FILE)):
        result = run(*ONE)

    assert result.exit_code == 0
    assert "stayed busy" in result.stderr
    assert not (folder / FILE).exists()


@pytest.mark.skipif(sys.platform != "linux", reason="Only Linux permits these folders")
def test_a_folder_that_is_gone_or_has_an_odd_name_keeps_the_result(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The log is not the work of the command."""
    odd = tmp_path / os.fsdecode(b"clock-\xff")
    gone = tmp_path / "gone"
    gone.mkdir()
    odd.mkdir()
    (odd / "INVESTIGATION.md").touch()
    for _ in range(2):
        web.add(CDX, answer("wayback-machine/cdx-one"))

    in_odd = run(*ONE, "--investigation", str(odd))
    monkeypatch.chdir(gone)
    gone.rmdir()
    in_gone = run(*ONE)

    assert (in_odd.exit_code, in_gone.exit_code) == (0, 0)
    assert len(lines_of(odd)) == 1


def write_lines(folder: Path) -> None:
    """Write some lines, as one of the processes of the test."""
    for number in range(LINES):
        search_log.add(folder, Entry(search_log.now(), "search", str(number)))


def test_processes_that_write_at_the_same_time_keep_each_line(folder: Path) -> None:
    """Subagents can search at the same time."""
    with ProcessPoolExecutor(WRITERS, mp_context=get_context("spawn")) as pool:
        list(pool.map(write_lines, [folder] * WRITERS))

    assert len(lines_of(folder)) == WRITERS * LINES


def test_a_file_with_no_path_from_the_folder_keeps_its_full_path(
    tmp_path: Path,
) -> None:
    """On Windows, no relative path goes to another drive."""
    path = tmp_path / "page.txt"

    assert search_log.paths_from(Path("another-drive"), [path]) == (str(path),)


def test_a_file_name_with_a_key_is_hidden_in_the_log(
    folder: Path, web: FakeWeb
) -> None:
    """The user can give each name with --out."""
    web.add("example.org/", html_answer(200, "<p>x</p>"))
    entry = Entry("2026-12-20T10:00:00Z", "text", "a", files=(f"files/{KAGI_KEY}.txt",))

    search_log.add(folder, entry)

    assert lines_of(folder)[0]["files"] == ["files/***.txt"]
