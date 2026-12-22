"""The request that the `harness links` command makes from a `curl` line."""

from pathlib import Path

import httpx
import pytest

from tests.harness.fake_sites import FakeSites, states, write


@pytest.fixture(autouse=True)
def _each_site_answers(sites: FakeSites) -> None:
    """Give each address the status 200."""
    sites.other = httpx.Response(200)


def of_line(tmp_path: Path, *lines: str) -> dict[str, tuple[str, str]]:
    """Write the lines as a code block, and give the state of each address."""
    skill = tmp_path / "search"
    write(skill, "SKILL.md", "\n".join(["```bash", *lines, "```", ""]))
    return states(skill)


@pytest.mark.parametrize(
    ("line", "url"),
    [
        (
            """curl -sG https://a.fake.net/api -d a=b --data-urlencode 'q="x y" & z'""",
            "https://a.fake.net/api?a=b&q=%22x%20y%22%20%26%20z",
        ),
        (
            'curl -s --get "https://a.fake.net/api?key=1" --data "b=/r/c"',
            "https://a.fake.net/api?key=1&b=/r/c",
        ),
        (
            "curl -sGL -o a.js --url https://a.fake.net/api -d a --data-urlencode b/",
            "https://a.fake.net/api?a&b%2F",
        ),
        (
            "curl -C - -e https://b.fake.net/ https://a.fake.net/x | jq '\"\\($q)\"'",
            "https://a.fake.net/x",
        ),
        ("curl -s a.fake.net/x", "http://a.fake.net/x"),
        (
            "curl -sG https://a.fake.net/x#t -d a@b --data-raw @c --data-urlencode =@",
            "https://a.fake.net/x?a@b&@c&%40",
        ),
        (
            "curl -sG https://a.fake.net/api --data-urlencode =x/y",
            "https://a.fake.net/api?x%2Fy",
        ),
        ("curl -sIL https://a.fake.net/x && echo ok", "https://a.fake.net/x"),
        (
            "curl -s https://a.fake.net/x -o 'files/<name>.html'",
            "https://a.fake.net/x",
        ),
    ],
)
def test_the_request_has_the_data_of_the_line(
    sites: FakeSites, tmp_path: Path, line: str, url: str
) -> None:
    """An interface with no query often gives an error, so the query is necessary."""
    assert of_line(tmp_path, line) == {url: ("answers", "200")}
    assert sites.urls == [url]


def test_a_line_can_continue_after_a_backslash(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The place is the first line of the command."""
    of_line(tmp_path, "curl -sG \\", "  https://a.fake.net/api \\", "  -d a=b", "ls")

    assert sites.urls == ["https://a.fake.net/api?a=b"]


@pytest.mark.parametrize(
    ("line", "url", "reason"),
    [
        (
            'curl -s -X POST --data-binary "@frame.jpg" "https://a.fake.net/api"',
            "https://a.fake.net/api",
            "the line sends data, and the check sends none",
        ),
        (
            "curl -s https://a.fake.net/api -F file=@frame.jpg",
            "https://a.fake.net/api",
            "the line sends data, and the check sends none",
        ),
        (
            "curl -s https://a.fake.net/api -X DELETE",
            "https://a.fake.net/api",
            "the line sends data, and the check sends none",
        ),
        (
            "curl -sG https://a.fake.net/api --data-urlencode q@query.txt",
            "https://a.fake.net/api",
            "the line sends data, and the check sends none",
        ),
        (
            "curl -sG https://a.fake.net/api --data-urlencode 'q=<title>'",
            "https://a.fake.net/api?q=<title>",
            "it has a placeholder",
        ),
        (
            'curl -s -H "Authorization: Bearer $API_KEY" https://a.fake.net/api',
            "https://a.fake.net/api",
            "it has a placeholder",
        ),
        (
            "curl -s 'https://a.fake.net/api",
            "https://a.fake.net/api",
            "the check cannot read the line",
        ),
        (
            "ID=$(curl -sG https://a.fake.net/api -d a=b)",
            "https://a.fake.net/api",
            "the check cannot read the line",
        ),
        (
            "curl -s https://a.fake.net/api --url-query a=b",
            "https://a.fake.net/api",
            "the check cannot read the line",
        ),
        (
            "curl -sG https://a.fake.net/api -d @query.txt",
            "https://a.fake.net/api",
            "the line sends data, and the check sends none",
        ),
        (
            "curl -s https://a.fake.net/api --data",
            "https://a.fake.net/api",
            "the check cannot read the line",
        ),
    ],
)
def test_a_line_that_the_check_cannot_repeat_is_not_checked(
    sites: FakeSites, tmp_path: Path, line: str, url: str, reason: str
) -> None:
    """A different request can get a different answer, so the check sends none."""
    assert of_line(tmp_path, line) == {url: ("not checked", reason)}
    assert sites.requests == []
