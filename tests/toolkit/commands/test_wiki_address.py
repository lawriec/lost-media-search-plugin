"""How `lmt wiki` finds the API of a wiki from its host."""

import json
import time
from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.wiki_run import (
    FANDOM,
    LOST,
    WIKIPEDIA,
    add,
    failed,
    params,
    passed,
    run,
    wiki,
)
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorders.wiki import DELETED

DAY = 24 * 3600
PACE = 5


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


@pytest.mark.parametrize(
    "typed",
    [
        LOST,
        "https://lostmediawiki.com/",
        "https://lostmediawiki.com/w/api.php",
    ],
)
def test_each_form_of_the_address_finds_the_api(web: FakeWeb, typed: str) -> None:
    """The request has the pace of the wikis."""
    add(web, LOST, "search-text")

    result = passed("search", typed, "clown cried", "--limit", "3")

    assert result["wiki"] == LOST
    assert params(web, 0)["meta"] == "siteinfo"
    assert web.paced == [(LOST, PACE)] * 2


def test_the_path_of_fandom_goes_first_for_its_wikis(web: FakeWeb) -> None:
    """An old address redirects, and the result names the host that answered."""
    web.add("lostmedia.fandom.com/api.php", wiki("site-moved"))
    add(web, FANDOM, "search-fandom")

    result = passed("search", "lostmedia.fandom.com", "clown", "--limit", "3")

    assert result["wiki"] == FANDOM
    assert [request.url.host for request in web.requests] == [
        "lostmedia.fandom.com",
        FANDOM,
        FANDOM,
    ]


def test_a_wiki_in_another_language_keeps_its_part(web: FakeWeb) -> None:
    """The facts of the site are in the form of a real answer."""
    server = "https://lostmedia.fandom.com"
    facts = {"server": server, "articlepath": "/es/wiki/$1", "wikiid": "", "lang": "es"}
    web.add(
        "lostmedia.fandom.com/es/api.php",
        json_answer({"query": {"general": facts}}),
        wiki("search-prefix"),
        json_answer({"query": {"pages": []}}),
    )

    result = passed("search", "lostmedia.fandom.com/es", "Chuckles", "--prefix")

    assert result["wiki"] == "lostmedia.fandom.com/es"
    assert result["pages"][0]["url"] == f"{server}/es/wiki/Chuckles_The_Clown"


def test_the_other_path_is_the_second_try(web: FakeWeb) -> None:
    """A wrong path can give a page, a refusal or an answer of another kind."""
    host = "wiki.example.org"
    web.add(f"{host}/w/api.php", wiki("site-wrong-path"))
    web.add(f"{host}/api.php", wiki("site-lost-media"), wiki("log"))

    assert passed("log", host, DELETED)["entries"]


def test_the_state_folder_keeps_the_address_for_30_days(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The second command does not look for the API again."""
    add(web, WIKIPEDIA, "log", "log")
    web.add("en.wikipedia.org/w/api.php", wiki("site-wikipedia"), wiki("log"))

    passed("log", WIKIPEDIA, DELETED)
    passed("log", WIKIPEDIA, DELETED)
    assert len(web.requests) == 1 + 2
    path = tmp_path / "state" / "cache" / "wikis.json"
    kept = json.loads(path.read_text(encoding="utf-8"))
    kept["https://en.wikipedia.org"]["at"] = time.time() - 31 * DAY
    path.write_text(json.dumps(kept), encoding="utf-8")
    passed("log", WIKIPEDIA, DELETED)

    assert len(web.requests) == 1 + 2 + 2


def test_a_kept_address_of_another_version_is_not_used(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The record of another version can have other fields."""
    path = tmp_path / "state" / "cache" / "wikis.json"
    path.parent.mkdir(parents=True)
    old = {f"https://{LOST}": {"at": time.time(), "wiki": {"name": LOST}}}
    path.write_text(json.dumps(old), encoding="utf-8")
    add(web, LOST, "search-text")

    assert passed("search", LOST, "clown cried", "--limit", "3")["pages"]


def test_a_kept_address_that_does_not_answer_is_forgotten(web: FakeWeb) -> None:
    """A wiki can move, and the next command then looks for it again."""
    add(web, LOST, httpx.Response(404), "site-lost-media", "search-text")

    code, envelope = run("search", LOST, "clown cried")
    result = passed("search", LOST, "clown cried", "--limit", "3")

    assert (code, envelope["error"]["code"]) == (4, "http_status")
    assert result["pages"]


def test_a_service_that_is_down_is_not_a_wrong_address(web: FakeWeb) -> None:
    """The second path cannot help, and the kept address stays."""
    web.add("example.org/w/api.php", *[httpx.Response(503)] * 5)
    add(web, LOST, *[httpx.Response(503)] * 5, "search-text")

    code, envelope = run("log", "example.org", "A")
    other, _ = run("search", LOST, "clown cried")
    result = passed("search", LOST, "clown cried", "--limit", "3")

    assert (code, other) == (4, 4)
    assert envelope["error"]["code"] == "http_status"
    assert result["pages"]


def test_an_address_with_no_wiki_names_the_paths_that_it_tried(web: FakeWeb) -> None:
    """An answer that is JSON but not of a wiki does not count."""
    web.add("example.org/w/api.php", json_answer([]))
    web.add("example.org/api.php", json_answer({"query": "x"}))

    code, envelope = run("log", "example.org", "A")

    assert (code, envelope["error"]["code"]) == (2, "no_wiki_api")
    assert "/w/api.php or /api.php" in envelope["error"]["message"]
    assert "api.php" in envelope["error"]["next"]


def test_a_full_address_has_no_second_path(web: FakeWeb) -> None:
    """The user knows where the API is."""
    web.add("example.org/x/api.php", html_answer(200))

    code, envelope = run("log", "https://example.org/x/api.php", "A")

    assert (code, envelope["error"]["code"]) == (2, "no_wiki_api")
    assert len(web.requests) == 1


def test_a_refusal_of_the_wiki_is_not_a_wrong_address(web: FakeWeb) -> None:
    """The test makes the challenge by hand, as Cloudflare gives it."""
    challenge = {"cf-mitigated": "challenge"}
    for path in ("w/api.php", "api.php"):
        web.add(f"example.org/{path}", httpx.Response(403, headers=challenge))

    code, envelope = run("log", "example.org", "A")

    assert (code, envelope["error"]["code"]) == (4, "http_status")
    assert "403" in envelope["error"]["message"]


def test_an_error_of_the_api_shows_that_a_wiki_is_there(web: FakeWeb) -> None:
    """A private wiki gives this error, and the second path cannot help."""
    web.add("example.org/w/api.php", failed("readapidenied"))

    code, envelope = run("log", "example.org", "A")

    assert (code, envelope["error"]["code"]) == (4, "wiki_error")


@pytest.mark.parametrize("typed", ["", "a wiki", "ftp://a.org", "https://a.org:b"])
def test_text_that_is_not_an_address_sends_nothing(web: FakeWeb, typed: str) -> None:
    """The error gives the forms that the command accepts."""
    code, envelope = run("log", typed, "A")

    assert (code, envelope["error"]["code"]) == (2, "no_wiki_api")
    assert "lostmedia.fandom.com/es" in envelope["error"]["next"]
    assert web.requests == []
