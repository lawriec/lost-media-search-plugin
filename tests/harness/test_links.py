"""The `harness links` command: the state of each web address of a skill."""

import json
import socket
from collections.abc import Iterator
from pathlib import Path
from typing import override

import httpx
import pytest

from tests.harness.fake_sites import (
    FakeSites,
    links,
    states,
    write,
    write_addresses,
)


def test_an_address_in_the_text_and_one_in_a_program_line_get_one_request_each(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The report keeps each place, and tells a program line from the text."""
    skill = tmp_path / "search"
    write(skill, "SKILL.md", "# Search\n\nRead `https://a.fake.net/x`.\n")
    write(
        skill,
        "sources/web.md",
        "See [the site](https://a.fake.net/x).\n\n"
        "```bash\ncurl -s https://b.fake.net/api\n```\n",
    )
    sites.answers = {
        "https://a.fake.net/x": httpx.Response(200),
        "https://b.fake.net/api": httpx.Response(200),
    }
    output = tmp_path / "links.json"

    result = links(skill, "--json", output)

    assert result.exit_code == 0, result.output
    assert sorted(sites.urls) == sorted(sites.answers)
    assert {request.headers["User-Agent"] for request in sites.requests} == {
        "lost-media-toolkit"
    }
    assert json.loads(output.read_text(encoding="utf-8")) == {
        "counts": {
            "gone": 0,
            "error": 0,
            "refused": 0,
            "not checked": 0,
            "answers": 2,
        },
        "addresses": [
            {
                "address": "https://a.fake.net/x",
                "state": "answers",
                "detail": "200",
                "places": [
                    {"file": "SKILL.md", "line": 3, "group": "text"},
                    {"file": "sources/web.md", "line": 1, "group": "text"},
                ],
            },
            {
                "address": "https://b.fake.net/api",
                "state": "answers",
                "detail": "200",
                "places": [{"file": "sources/web.md", "line": 4, "group": "program"}],
            },
        ],
    }


@pytest.mark.parametrize(
    ("status", "state"),
    [
        (200, "answers"),
        (206, "answers"),
        (401, "refused"),
        (403, "refused"),
        (429, "refused"),
        (404, "gone"),
        (410, "gone"),
        (400, "error"),
        (500, "error"),
        (503, "error"),
        (999, "error"),
    ],
)
def test_the_status_gives_the_state(
    sites: FakeSites, tmp_path: Path, status: int, state: str
) -> None:
    """One request is sufficient: no refusal and no error gets a second one."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": httpx.Response(status)}

    assert states(tmp_path / "search") == {"https://a.fake.net/x": (state, str(status))}
    assert len(sites.requests) == 1


@pytest.mark.parametrize(
    "answer",
    [
        httpx.Response(403, headers={"cf-mitigated": "challenge"}),
        httpx.Response(503, headers={"cf-mitigated": "challenge"}),
        httpx.Response(202, headers={"x-amzn-waf-action": "challenge"}),
        httpx.Response(405, headers={"x-amzn-waf-action": "captcha"}),
    ],
)
def test_a_challenge_page_is_a_refusal(
    sites: FakeSites, tmp_path: Path, answer: httpx.Response
) -> None:
    """A challenge can come with any status, also with a success."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": answer}

    assert states(tmp_path / "search") == {
        "https://a.fake.net/x": ("refused", f"{answer.status_code}, a challenge")
    }


@pytest.mark.parametrize(
    ("failure", "state", "detail"),
    [
        (httpx.ReadTimeout("timed out"), "error", "timed out"),
        (httpx.ConnectTimeout(""), "error", "ConnectTimeout"),
        (httpx.InvalidURL("no host"), "error", "no host"),
    ],
)
def test_a_site_that_gives_no_answer_is_an_error(
    sites: FakeSites, tmp_path: Path, failure: Exception, state: str, detail: str
) -> None:
    """A site can answer on another day, so the address is not gone."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": failure}

    assert states(tmp_path / "search") == {"https://a.fake.net/x": (state, detail)}
    assert len(sites.requests) == 1


@pytest.mark.parametrize(
    ("code", "state", "detail"),
    [
        (socket.EAI_NONAME, "gone", "no such host"),
        (socket.EAI_NODATA, "gone", "no such host"),
        (socket.EAI_AGAIN, "error", f"[Errno {socket.EAI_AGAIN}] the text of DNS"),
    ],
)
def test_the_answer_of_dns_tells_if_the_host_exists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, code: int, state: str, detail: str
) -> None:
    """A temporary failure of DNS tells nothing about the host."""

    def resolve(*_args: object, **_options: object) -> None:
        raise socket.gaierror(code, "the text of DNS")

    monkeypatch.setattr(socket, "getaddrinfo", resolve)
    write_addresses(tmp_path / "search", "https://a.fake.net/x")

    assert states(tmp_path / "search") == {"https://a.fake.net/x": (state, detail)}


def test_the_exit_code_is_1_only_when_an_address_is_gone(
    sites: FakeSites, tmp_path: Path
) -> None:
    """A refusal and an error can be temporary, so they do not stop a release."""
    skill = tmp_path / "search"
    write_addresses(skill, "https://a.fake.net/x", "https://b.fake.net/x")
    sites.answers = {
        "https://a.fake.net/x": httpx.Response(403),
        "https://b.fake.net/x": httpx.Response(500),
    }
    assert links(skill).exit_code == 0

    sites.answers["https://b.fake.net/x"] = httpx.Response(404)
    assert links(skill).exit_code == 1


def test_the_table_starts_with_the_addresses_that_need_work(
    sites: FakeSites, tmp_path: Path
) -> None:
    """Each row gives the state, the detail, the group, the places and the address."""
    skill = tmp_path / "search"
    write_addresses(skill, "https://a.fake.net/x", "https://b.fake.net/x")
    write(skill, "media/tv.md", "# TV\n\n```bash\ncurl https://b.fake.net/x\n```\n")
    sites.answers = {
        "https://a.fake.net/x": httpx.Response(200),
        "https://b.fake.net/x": httpx.Response(404),
    }

    assert links(skill).output == (
        "gone     404  text+program  SKILL.md:4, media/tv.md:4  "
        "https://b.fake.net/x\n"
        "answers  200  text          SKILL.md:3                 "
        "https://a.fake.net/x\n"
        "\n"
        "gone: 1, error: 0, refused: 0, not checked: 0, answers: 1\n"
    )


def test_the_requests_to_one_host_wait_and_other_hosts_do_not(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The wait is 5 seconds, or the value of the option."""
    skill = tmp_path / "search"
    addresses = [
        "https://a.fake.net/1",
        "https://a.fake.net/2",
        "https://b.fake.net/1",
        "https://a.fake.net/3",
    ]
    write_addresses(skill, *addresses)
    sites.answers = {address: httpx.Response(200) for address in addresses}

    links(skill)
    assert sites.waits == [5.0, 5.0]
    first_host = [url for url in sites.urls if "//a." in url]
    assert first_host == [addresses[0], addresses[1], addresses[3]]

    sites.waits.clear()
    links(skill, "--wait", "0.5")
    assert sites.waits == [0.5, 0.5]


def test_a_redirect_is_followed_at_the_same_pace(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The detail names the new host when it is a different one."""
    skill = tmp_path / "search"
    write_addresses(skill, "http://A.fake.net/", "https://old.fake.net/")
    sites.answers = {
        "http://a.fake.net/": httpx.Response(
            301, headers={"Location": "https://a.fake.net/"}
        ),
        "https://a.fake.net/": httpx.Response(
            301, headers={"Location": "https://www.a.fake.net/home"}
        ),
        "https://www.a.fake.net/home": httpx.Response(200),
        "https://old.fake.net/": httpx.Response(
            302, headers={"Location": "https://new.fake.net/"}
        ),
        "https://new.fake.net/": httpx.Response(404),
    }

    assert states(skill) == {
        "http://A.fake.net/": ("answers", "200"),
        "https://old.fake.net/": ("gone", "404, at new.fake.net"),
    }
    assert sites.waits == [5.0]


def test_a_redirect_with_no_end_is_an_error(sites: FakeSites, tmp_path: Path) -> None:
    """The client stops after a fixed number of redirects."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {
        "https://a.fake.net/x": httpx.Response(302, headers={"Location": "/x"})
    }

    state, _detail = states(tmp_path / "search")["https://a.fake.net/x"]

    assert state == "error"


REDDIT = """<title>Reddit</title><script>document.addEventListener("DOMContentLoaded",
async function(){var e=document.forms[0];
e.elements.namedItem("solution").value=n,e.requestSubmit()},{once:!0});</script>"""
WIPO = """<div class="flex"><altcha-widget
challengeurl="https://api.gbd.globaldb.prd.web1.wipo.int/captcha", auto="onload">"""

ARCHIVE_PH = """<h1><span>One more step</span></h1><span>
        Please complete the security check to access
       </span>"""


@pytest.mark.parametrize("page", [REDDIT, WIPO, ARCHIVE_PH])
def test_a_challenge_page_with_a_success_status_is_a_refusal(
    sites: FakeSites, tmp_path: Path, page: str
) -> None:
    """The pages are made by hand from answers of Reddit, WIPO and archive.ph."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": httpx.Response(200, html=page)}

    assert states(tmp_path / "search") == {
        "https://a.fake.net/x": ("refused", "200, a challenge")
    }


def test_a_challenge_page_with_a_server_error_is_a_refusal(
    sites: FakeSites, tmp_path: Path
) -> None:
    """Some sites send their challenge with the status 503."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": httpx.Response(503, html=WIPO)}

    assert states(tmp_path / "search") == {
        "https://a.fake.net/x": ("refused", "503, a challenge")
    }


def test_a_host_name_that_cannot_exist_does_not_stop_the_run(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The encoding of a host name fails before DNS, and the report has the others."""

    def resolve(host: str, *_args: object, **_options: object) -> None:
        host.encode("idna")
        raise socket.gaierror(socket.EAI_NONAME, "the text of DNS")

    monkeypatch.setattr(socket, "getaddrinfo", resolve)
    long_name = f"https://{'a' * 64}.fake.net/"
    names = ("https://a..fake.net/", long_name, "https://xn--.fake.net/")
    write_addresses(tmp_path / "search", *names, "https://a.fake.net/")

    found = states(tmp_path / "search")

    assert {name: found[name][0] for name in names} == dict.fromkeys(names, "error")
    assert found["https://a.fake.net/"] == ("gone", "no such host")


def test_a_page_that_names_a_challenge_far_down_is_an_answer(
    sites: FakeSites, tmp_path: Path
) -> None:
    """A long page with content can have a form that uses the same tool."""
    page = "<p>content</p>" * 2000 + WIPO
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": httpx.Response(200, html=page)}

    assert states(tmp_path / "search") == {"https://a.fake.net/x": ("answers", "200")}


class BrokenBody(httpx.SyncByteStream):
    """A body that does not arrive."""

    @override
    def __iter__(self) -> Iterator[bytes]:
        """Stop with the error of the client."""
        message = "timed out"
        raise httpx.ReadTimeout(message)


def test_the_status_of_a_missing_page_needs_no_body(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The status 404 is sufficient, so a body that breaks changes nothing."""
    write_addresses(tmp_path / "search", "https://a.fake.net/x")
    sites.answers = {"https://a.fake.net/x": httpx.Response(404, stream=BrokenBody())}

    assert states(tmp_path / "search") == {"https://a.fake.net/x": ("gone", "404")}


class LargeFile(httpx.SyncByteStream):
    """A body that fails the test when somebody reads it to its end."""

    @override
    def __iter__(self) -> Iterator[bytes]:
        """Give the first part only."""
        yield bytes(1 << 16)
        pytest.fail("the check read the full body")


def test_the_body_of_a_file_is_not_downloaded(sites: FakeSites, tmp_path: Path) -> None:
    """An address can be a video of many gigabytes."""
    write_addresses(tmp_path / "search", "https://a.fake.net/film.mkv")
    sites.answers = {
        "https://a.fake.net/film.mkv": httpx.Response(200, stream=LargeFile())
    }

    assert states(tmp_path / "search") == {
        "https://a.fake.net/film.mkv": ("answers", "200")
    }
