"""`lmt archive crawls`, and the sources of the list of crawls."""

import os
import time
from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.archive_run import passed, run, text_of
from tests.toolkit.fake_crawls import COLLINFO, FakeCrawls
from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.recorded import json_of

OLD = "CC-MAIN-2008-2009"
EIGHT_DAYS = 8 * 24 * 3600


@pytest.fixture
def crawls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeCrawls:
    """Give a fake data host, and the recorded list of crawls."""
    return FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state"))


def every_crawl() -> list[dict[str, str]]:
    """Give the recorded list of crawls, the oldest first."""
    crawls = json_of("common-crawl/collinfo")
    assert isinstance(crawls, list)
    return sorted(crawls, key=lambda crawl: crawl["from"])


def test_crawls_gives_each_crawl_with_its_period(crawls: FakeCrawls) -> None:
    """The oldest one comes first, and the command reads no index."""
    result = passed("crawls")
    lines, _errors = text_of("crawls")

    assert result["count"] == len(every_crawl())
    assert result["crawls"][0]["id"] == OLD
    assert result["crawls"][0]["first"].startswith("2008")
    count = f"{len(every_crawl())} crawls of Common Crawl, from {OLD} to "
    assert lines[0].startswith(count)
    assert ". The first 5 are here, and all are in " in lines[0]
    assert lines[1].startswith(f"{OLD}  2008-")
    assert crawls.parts == []


def test_the_list_of_crawls_is_kept_for_7_days(
    crawls: FakeCrawls, tmp_path: Path
) -> None:
    """A new crawl comes out one time in a month."""
    for _ in range(2):
        passed("crawls")
    assert len(crawls.web.to(COLLINFO)) == 1
    [kept] = (tmp_path / "state").rglob("collinfo.json")
    old = time.time() - EIGHT_DAYS
    os.utime(kept, (old, old))

    passed("crawls")

    assert len(crawls.web.to(COLLINFO)) == 1 + 1


def test_an_old_list_of_crawls_is_better_than_no_list(
    crawls: FakeCrawls, tmp_path: Path
) -> None:
    """A warning gives the newest crawl of the list, with its date.

    The test makes the refusal by hand, because the service gives it rarely.
    """
    passed("crawls")
    [kept] = (tmp_path / "state").rglob("collinfo.json")
    old = time.time() - EIGHT_DAYS
    os.utime(kept, (old, old))
    crawls.web.routes[COLLINFO] = [html_answer(403)]

    code, envelope = run("crawls")

    assert code == 0
    newest = every_crawl()[-1]
    [warning] = envelope["warnings"]
    assert "comes from an old cached file" in warning
    assert f"{newest['id']} of {newest['to'][:10]}" in warning


@pytest.mark.parametrize(
    "answered",
    [
        html_answer(403),
        html_answer(200, "<html>"),
        json_answer([]),
        json_answer({"crawls": []}),
        json_answer(["CC-MAIN-2008-2009"]),
        json_answer([{"id": "CC-MAIN-2008-2009"}]),
        json_answer([{"id": 1, "from": "2008-05-09T00:00:00", "to": "2009-01-01"}]),
    ],
)
def test_with_no_other_list_the_toolkit_has_a_copy(
    crawls: FakeCrawls, answered: httpx.Response, tmp_path: Path
) -> None:
    """A bad answer is not kept, so the next call asks the server again.

    The test makes the answers by hand, because the service does not give them.
    """
    crawls.web.routes[COLLINFO] = [answered]

    code, envelope = run("crawls")

    assert code == 0
    assert envelope["result"]["crawls"][0]["id"] == OLD
    assert "comes from the copy in the toolkit" in envelope["warnings"][0]
    assert list((tmp_path / "state").rglob("collinfo.json")) == []


@pytest.mark.parametrize("age", [0, EIGHT_DAYS])
def test_a_damaged_cached_list_is_not_used(
    crawls: FakeCrawls, tmp_path: Path, age: int
) -> None:
    """The server gives the list again, and the damaged file goes."""
    passed("crawls")
    [kept] = (tmp_path / "state").rglob("collinfo.json")
    kept.write_text("[", encoding="utf-8")
    then = time.time() - age
    os.utime(kept, (then, then))

    code, envelope = run("crawls")

    assert code == 0
    assert envelope["warnings"] == []
    assert len(crawls.web.to(COLLINFO)) == 1 + 1


def test_a_damaged_cached_list_and_no_server_gives_the_copy(
    crawls: FakeCrawls, tmp_path: Path
) -> None:
    """The toolkit always has a list.

    The test makes the refusal by hand, because the service gives it rarely.
    """
    passed("crawls")
    [kept] = (tmp_path / "state").rglob("collinfo.json")
    kept.write_text("[", encoding="utf-8")
    crawls.web.routes[COLLINFO] = [html_answer(403)]

    _code, envelope = run("crawls")

    assert "comes from the copy in the toolkit" in envelope["warnings"][0]
