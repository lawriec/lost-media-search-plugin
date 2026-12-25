"""`lmt wiki page` with many titles: the file of --titles-file, and the errors."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import NetworkBlockedError

from tests.toolkit.commands.wiki_run import (
    LOST,
    add,
    answer_of,
    failed,
    params,
    passed,
    read,
    run,
    text_of,
)
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorders.wiki import DELETED, OLD_TITLE

IN_ONE_REQUEST = 50
SHOWN = 25


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def page_names(number: int) -> list[str]:
    """Give the titles of so many pages."""
    return [f"Page {each}" for each in range(number)]


def file_of(titles: list[str]) -> str:
    """Write a file of titles, and give its path."""
    path = Path("titles.txt")
    path.write_text("\n".join(titles), encoding="utf-8")
    return str(path)


def codes(result: dict[str, Any]) -> dict[str, str]:
    """Give the code of each title in not_read."""
    return {each["title"]: each["code"] for each in result["not_read"]}


def limit() -> httpx.Response:
    """Give a rate limit that asks for a long wait."""
    return httpx.Response(429, headers={"Retry-After": "900"})


def test_a_file_gives_its_titles_after_the_arguments(web: FakeWeb) -> None:
    """A mark at the start, CR LF, spaces, an empty line and a repeated title go out."""
    add(web, LOST, "pages")
    content = f"\ufeff{DELETED}  \r\n\r\n {OLD_TITLE}\r\n  \r\nThird\r\n"
    Path("titles.txt").write_bytes(content.encode())

    result = passed("page", LOST, OLD_TITLE, "--titles-file", "titles.txt")

    assert params(web)["titles"].split("|") == [OLD_TITLE, DELETED, "Third"]
    assert [row["missing"] for row in result["pages"]] == [False, True, True]
    assert result["not_read"] == []


def test_a_line_sends_the_titles_through_the_standard_input(web: FakeWeb) -> None:
    """The name of the file is then a hyphen."""
    add(web, LOST, answer_of("A", "B"))

    code, envelope = run(
        "page", LOST, "--titles-file", "-", stdin=b"\xef\xbb\xbfA\r\nB\r\n"
    )

    assert code == 0
    assert params(web)["titles"] == "A|B"
    assert "===== B |" in read(envelope["result"]["path"])


def test_one_title_from_a_file_gives_the_lists_of_the_page(web: FakeWeb) -> None:
    """The number of titles decides the form, also when a title comes again."""
    add(web, LOST, "page-redirected")

    result = passed("page", LOST, OLD_TITLE, "--titles-file", file_of([OLD_TITLE]))

    assert params(web)["action"] == "parse"
    assert result["pages"][0]["sections"]
    assert result["not_read"] == []


@pytest.mark.parametrize("args", [(), ("",), ("--titles-file", "empty.txt")])
def test_no_title_stops_before_a_request(web: FakeWeb, args: tuple[str, ...]) -> None:
    """An empty file has no title, and also an empty argument."""
    Path("empty.txt").write_text(" \n\n", encoding="utf-8")

    code, envelope = run("page", LOST, *args)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "has no title" in envelope["error"]["message"]
    assert web.requests == []


def test_a_file_that_is_not_there_stops_before_a_request(web: FakeWeb) -> None:
    """The path is wrong."""
    code, envelope = run("page", LOST, "--titles-file", "other.txt")

    assert (code, envelope["error"]["code"]) == (2, "no_file")
    assert web.requests == []


@pytest.mark.parametrize("name", ["titles.txt", "-"])
def test_titles_that_are_not_utf_8_stop_before_a_request(
    web: FakeWeb, name: str
) -> None:
    """The sign > of Windows PowerShell writes UTF-16."""
    data = "Pok\u00e9mon\r\n".encode("utf-16")
    Path("titles.txt").write_bytes(data)

    code, envelope = run("page", LOST, "--titles-file", name, stdin=data)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "is not text in UTF-8" in envelope["error"]["message"]
    assert web.requests == []


def test_a_line_of_a_list_is_not_a_title(web: FakeWeb) -> None:
    """The API would read it as two titles."""
    path = file_of(["A", "B | https://lostmediawiki.com/B"])

    code, envelope = run("page", LOST, "--titles-file", path)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "'B | https://lostmediawiki.com/B'" in envelope["error"]["message"]
    assert web.requests == []


def test_a_request_that_fails_does_not_stop_the_next_titles(web: FakeWeb) -> None:
    """The result names each title with no answer, and the error is the last one."""
    names = page_names(3 * IN_ONE_REQUEST + 1)
    refused = httpx.Response(404)
    add(
        web,
        LOST,
        refused,
        answer_of(*names[50:100]),
        failed("internal_api_error"),
        answer_of(*names[150:]),
    )

    code, envelope = run("page", LOST, "--titles-file", file_of(names))

    assert (code, envelope["error"]["code"]) == (4, "wiki_error")
    result = envelope["result"]
    text = read(result["path"])
    assert "===== Page 50 |" in text
    assert "===== Page 150 |" in text
    [full] = [each for each in envelope["files"] if each.endswith(".json")]
    every = json.loads(read(full))
    assert [row["title"] for row in every["pages"]] == [*names[50:100], names[150]]
    assert codes(every) == {
        **dict.fromkeys(names[:50], "http_status"),
        **dict.fromkeys(names[100:150], "wiki_error"),
    }
    assert result["not_read"] == every["not_read"][:SHOWN]
    assert result["path"] == every["path"]
    assert envelope["error"]["next"].endswith(
        "Then give the command only the titles in not_read, also with --titles-file."
    )


@pytest.mark.parametrize(
    ("answer", "exit_code", "error"),
    [(limit(), 5, "rate_limited"), (httpx.Response(403), 4, "http_status")],
)
def test_a_wiki_that_refuses_gets_no_more_requests(
    web: FakeWeb, answer: httpx.Response, exit_code: int, error: str
) -> None:
    """Each title after the refusal is in not_read with its code."""
    names = page_names(3 * IN_ONE_REQUEST)
    add(web, LOST, answer_of(*names[:50]), answer)

    code, envelope = run("page", LOST, *names)

    assert (code, envelope["error"]["code"]) == (exit_code, error)
    assert params(web)["titles"].startswith("Page 50|")
    [full] = [each for each in envelope["files"] if each.endswith(".json")]
    assert codes(json.loads(read(full))) == dict.fromkeys(names[50:], error)
    assert "only the titles in not_read" in envelope["error"]["next"]


def test_a_certificate_that_is_not_trusted_gets_no_more_requests(
    web: FakeWeb,
) -> None:
    """Each later request would get the same error."""
    names = page_names(3 * IN_ONE_REQUEST)
    blocked = NetworkBlockedError(
        "x.",
        not_done="x.",
        next_step="set the certificate.",
        code="certificate_not_trusted",
    )
    add(web, LOST, answer_of(*names[:50]), blocked)

    code, envelope = run("page", LOST, *names)

    assert (code, envelope["error"]["code"]) == (4, "certificate_not_trusted")
    assert params(web)["titles"].startswith("Page 50|")


def test_three_errors_in_a_row_stop_the_command(web: FakeWeb) -> None:
    """A wiki that is down gets no request for each title of a long file."""
    names = page_names(7 * IN_ONE_REQUEST)
    down = [httpx.Response(404) for _ in range(5)]
    add(web, LOST, *down[:2], answer_of(*names[100:150]), *down[2:])

    code, envelope = run("page", LOST, *names)

    assert (code, envelope["error"]["code"]) == (4, "http_status")
    assert params(web)["titles"].startswith("Page 250|")
    [full] = [each for each in envelope["files"] if each.endswith(".json")]
    assert list(codes(json.loads(read(full)))) == [*names[:100], *names[150:]]


@pytest.mark.parametrize(
    ("answers", "exit_code"),
    [([limit()], 5), ([failed("a"), httpx.Response(404)], 4)],
)
def test_a_command_that_read_no_page_has_no_partial_result(
    web: FakeWeb, answers: list[httpx.Response], exit_code: int
) -> None:
    """The same command starts again."""
    add(web, LOST, *answers)

    code, envelope = run("page", LOST, *page_names(IN_ONE_REQUEST + 1))

    assert code == exit_code
    assert envelope["result"] is None
    assert "not_read" not in envelope["error"]["next"]


def test_the_plain_text_names_the_titles_with_no_answer_first(web: FakeWeb) -> None:
    """A short list is all on stdout, and the error is on stderr."""
    names = page_names(IN_ONE_REQUEST + 1)
    add(web, LOST, httpx.Response(404), answer_of(*names[50:]))

    result = CliRunner().invoke(main, ["wiki", "page", LOST, *names])

    lines = result.stdout.splitlines()
    assert lines[0].startswith(f"1 page of {LOST}, and 50 titles not read. ")
    assert lines[1].startswith("The text: ")
    assert lines[2] == "not read (http_status): Page 0"
    assert len(lines) == SHOWN + len(["heading", "path"])
    path = lines[0].rpartition(" ")[2].removesuffix(".")
    assert "Page 50 | https://" in read(path)
    assert "next: check the URL, or try again later. Then give" in result.stderr


def test_a_warning_names_only_some_of_many_missing_pages(web: FakeWeb) -> None:
    """The rows have all of them."""
    names = page_names(SHOWN + 2)
    add(web, LOST, json_answer({"query": {}}))

    lines, errors = text_of("page", LOST, *names)

    assert lines[0].startswith(f"0 pages of {LOST}. ")
    assert "Page 24 and 2 more. lmt wiki log" in errors
