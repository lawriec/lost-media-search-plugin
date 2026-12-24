"""`lmt wiki page`: the text of one page or of many pages."""

from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.wiki_run import (
    FANDOM,
    LOST,
    WIKIPEDIA,
    add,
    params,
    passed,
    read,
    run,
    text_of,
)
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorders.wiki import (
    DELETED,
    FANDOM_PAGE,
    FILM,
    OLD_TITLE,
    RENAMED_TWICE,
)

SHOWN = 25
CURRENT = 318851
OLD = 20954246
LINKS = 57


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def test_a_page_gives_its_text_its_sections_and_its_links(web: FakeWeb) -> None:
    """The command follows a redirect and names the old title."""
    add(web, LOST, "page-redirected")

    code, envelope = run("page", LOST, OLD_TITLE)

    assert code == 0
    result = envelope["result"]
    [row] = result["pages"]
    assert row["redirected_from"] == OLD_TITLE
    assert row["title"].endswith("Jerry Lewis drama film; 1972)")
    assert row["missing"] is False
    assert row["revision"] == CURRENT
    assert row["sections"][0] == {"number": "1", "level": 2, "title": "Synopsis"}
    assert "https://youtu.be/LgaTyuBBU7E" in row["external_links"]
    assert row["languages"] == []
    text = read(result["text_path"])
    assert text.startswith("{{InfoboxLost")
    assert row["characters"] == len(text)
    assert envelope["files"] == [result["text_path"]]


def test_a_page_with_many_links_shows_the_start_of_each_list(web: FakeWeb) -> None:
    """A file has the full lists, and the text of the page has its own file."""
    add(web, WIKIPEDIA, "page-many-links")

    code, envelope = run("page", WIKIPEDIA, FILM)

    assert code == 0
    [row] = envelope["result"]["pages"]
    assert len(row["external_links"]) == SHOWN
    assert {"language", "title", "url"} == set(row["languages"][0])
    text_path, full = envelope["files"]
    assert envelope["result"]["text_path"] == text_path
    assert "The full lists are in" in envelope["summary"]
    assert read(full).count('"http') > LINKS


def test_the_plain_text_shows_the_start_of_each_list(web: FakeWeb) -> None:
    """A person sees how many rows are only in the file."""
    add(web, WIKIPEDIA, "page-many-links")

    lines, _errors = text_of("page", WIKIPEDIA, FILM)

    assert f"External links ({LINKS}):" in lines
    assert f"  and {LINKS - SHOWN} more" in lines
    assert "  1 Plot" in lines
    assert lines[1].startswith("The text: ")
    path = lines[-1].rpartition(" ")[2].removesuffix(".")
    assert len(read(path).splitlines()) > len(lines)


def test_a_section_and_an_old_revision_are_parts_of_a_page(web: FakeWeb) -> None:
    """An old revision can hold names and links that later edits removed."""
    add(web, WIKIPEDIA, "page-section", "page-revision")

    section = passed("page", WIKIPEDIA, FILM, "--section", "3")
    old = passed("page", WIKIPEDIA, FILM, "--revision", "20954246", "--out", "old.txt")

    assert params(web, 1)["section"] == "3"
    assert params(web)["oldid"] == "20954246"
    assert "page" not in params(web)
    first = section["pages"][0]["sections"][0]
    assert (first["number"], first["title"]) == ("3", "Production")
    assert old["pages"][0]["revision"] == OLD
    assert old["text_path"] == str(Path("old.txt").resolve())


def test_a_revision_of_another_page_gives_a_warning(web: FakeWeb) -> None:
    """The wiki finds a revision from its number alone."""
    add(web, WIKIPEDIA, "page-revision")

    code, envelope = run("page", WIKIPEDIA, "Jim Henson", "--revision", str(OLD))

    assert code == 0
    assert envelope["warnings"] == [
        f"revision {OLD} is a text of the page The Day the Clown Cried."
    ]


def test_a_long_text_shows_the_path_of_the_page(web: FakeWeb) -> None:
    """The start of the lines on stdout has it. The test makes the page by hand."""
    link = "https://example.org/" + "a" * 300
    parts = {"sections": [], "externallinks": [link] * 20, "langlinks": []}
    page = {"title": "A", "wikitext": "The text.", "revid": 1, **parts}
    add(web, LOST, json_answer({"parse": page}))

    lines, _errors = text_of("page", LOST, "A")

    assert lines[1].startswith("The text: ")
    assert "These are 5 of" in lines[-1]


def test_plain_gives_the_text_with_no_markup(web: FakeWeb) -> None:
    """The sections and the links stay in the result."""
    add(web, WIKIPEDIA, "page-many-links", "page-plain")

    code, envelope = run("page", WIKIPEDIA, FILM, "--plain")

    assert code == 0
    assert params(web)["explaintext"] == "1"
    assert read(envelope["files"][0]).startswith("The Day the Clown Cried is an")
    assert envelope["warnings"] == []


def test_a_wiki_with_no_plain_text_gives_wikitext_and_a_warning(web: FakeWeb) -> None:
    """Fandom does not have it."""
    add(web, FANDOM, "page-fandom", "page-no-plain")

    code, envelope = run("page", FANDOM, FANDOM_PAGE, "--plain")

    assert code == 0
    assert "gives no plain text" in envelope["warnings"][0]
    assert read(envelope["files"][0]).startswith("[[File:Chuckles")


def test_an_empty_plain_text_gives_wikitext_and_a_warning(web: FakeWeb) -> None:
    """The test makes the answer by hand: a page can have only tables."""
    empty = {"query": {"pages": [{"title": FILM, "extract": ""}]}}
    add(web, WIKIPEDIA, "page-many-links", json_answer(empty))

    code, envelope = run("page", WIKIPEDIA, FILM, "--plain")

    assert code == 0
    assert "no plain text" in envelope["warnings"][0]
    assert "{{" in read(envelope["files"][0])


def test_a_page_that_does_not_exist_names_the_log(web: FakeWeb) -> None:
    """The exit code is 0, and the result says that the page is missing."""
    add(web, WIKIPEDIA, "page-missing")

    code, envelope = run("page", WIKIPEDIA, DELETED)

    assert code == 0
    [row] = envelope["result"]["pages"]
    assert (row["title"], row["missing"]) == (DELETED, True)
    assert envelope["result"]["text_path"] is None
    assert envelope["files"] == []
    assert "lmt wiki log" in envelope["warnings"][0]


def test_many_pages_go_in_one_request(web: FakeWeb) -> None:
    """The result has one row for each page, and one file has all texts."""
    add(web, LOST, "pages")

    code, envelope = run("page", LOST, OLD_TITLE, DELETED, "Lost Media Wiki:About")

    assert code == 0
    assert params(web)["titles"].split("|")[1] == DELETED
    rows = {row["title"]: row for row in envelope["result"]["pages"]}
    assert rows[DELETED]["missing"] is True
    [found] = [row for row in rows.values() if not row["missing"]]
    assert found["redirected_from"] == OLD_TITLE
    assert found["sections"] is None
    text = read(envelope["result"]["text_path"])
    assert text.startswith(f"===== {found['title']} | https://lostmediawiki.com/")
    assert "{{InfoboxLost" in text


def test_the_plain_text_of_many_pages_has_one_line_for_each(web: FakeWeb) -> None:
    """A missing page has a line too."""
    add(web, LOST, "pages")

    lines, _errors = text_of("page", LOST, OLD_TITLE, DELETED)

    assert lines[0] == f"1 page of {LOST}"
    assert f"missing: {DELETED}" in lines
    assert any(f"redirected from {OLD_TITLE}" in line for line in lines)


def test_two_titles_of_one_page_give_a_row_each(web: FakeWeb) -> None:
    """The file has the text one time."""
    add(web, LOST, "pages")
    current = OLD_TITLE.replace("Lewis film", "Lewis drama film")

    result = passed("page", LOST, OLD_TITLE, current)

    rows = result["pages"]
    assert [row["title"] for row in rows] == [current, current]
    assert [row["redirected_from"] for row in rows] == [OLD_TITLE, None]
    assert read(result["text_path"]).count("=====\n") == 1


def test_a_page_with_two_old_titles_names_the_typed_one(web: FakeWeb) -> None:
    """A redirect can go to another redirect."""
    add(web, LOST, "pages-renamed-twice")

    row = passed("page", LOST, RENAMED_TWICE, "Heat Melts Cube")["pages"][0]

    assert row["title"].startswith("Fire Emblem: Ankoku no Miko (")
    assert row["redirected_from"] == RENAMED_TWICE


def test_two_redirects_that_go_to_each_other_stop(web: FakeWeb) -> None:
    """The test makes the answer by hand."""
    loop = [{"from": "A", "to": "B"}, {"from": "B", "to": "A"}]
    add(web, LOST, json_answer({"query": {"redirects": loop}}))

    rows = passed("page", LOST, "A", "B")["pages"]

    assert [row["missing"] for row in rows] == [True, True]


def test_a_title_of_another_wiki_is_missing(web: FakeWeb) -> None:
    """The answer has no page for it."""
    add(web, WIKIPEDIA, "pages-of-another-wiki")

    code, envelope = run("page", WIKIPEDIA, "fr:Paris", "de:Berlin")

    assert code == 0
    assert [row["missing"] for row in envelope["result"]["pages"]] == [True, True]
    assert "does not have fr:Paris, de:Berlin" in envelope["warnings"][0]


def answer_of(*titles: str, more: str | None = None) -> httpx.Response:
    """Give the answer for these pages. With `more`, the last one has no text yet.

    The test makes it by hand, because a real one with so many pages is large.
    """
    pages: list[dict[str, object]] = [
        {
            "title": title,
            "revisions": [{"revid": 1, "slots": {"main": {"content": title}}}],
        }
        for title in titles
    ]
    data: dict[str, object] = {"query": {"pages": pages}}
    if more is not None:
        pages.append({"title": more})
        data["continue"] = {"rvcontinue": "7", "continue": "||"}
    return json_answer(data)


def test_an_answer_that_is_too_long_comes_in_parts(web: FakeWeb) -> None:
    """The wiki leaves out the text of some pages, and gives a place for the rest."""
    add(web, LOST, answer_of("A", more="B"), answer_of("B"))

    result = passed("page", LOST, "A", "B")

    assert params(web)["rvcontinue"] == "7"
    assert [row["missing"] for row in result["pages"]] == [False, False]
    assert read(result["text_path"]).endswith("=====\nB")


def test_long_titles_go_in_more_requests(web: FakeWeb) -> None:
    """A server refuses an address that is too long."""
    long = [letter * 250 for letter in "ありがと"]
    add(web, LOST, answer_of(*long[:2]), answer_of(*long[2:]))

    result = passed("page", LOST, *long)

    assert [params(web, at)["titles"].count("|") for at in (1, 2)] == [1, 1]
    assert len(result["pages"]) == len(long)


def test_a_rate_limit_keeps_the_pages_so_far(web: FakeWeb) -> None:
    """The first request of a command has nothing to keep."""
    titles = [f"Page {number}" for number in range(51)]
    waiting = httpx.Response(429, headers={"Retry-After": "900"})
    add(web, LOST, answer_of(*titles[:50]), waiting, waiting)

    code, envelope = run("page", LOST, *titles)
    other, nothing = run("page", LOST, "A", "B")

    assert (code, other) == (5, 5)
    text_path = envelope["result"]["text_path"]
    assert text_path in envelope["files"]
    assert "Page 49" in read(text_path)
    assert nothing["result"] is None
    assert envelope["result"]["not_read"] == ["Page 50"]
    assert "with the titles in not_read" in envelope["error"]["next"]
    assert "run the same command again" in nothing["error"]["next"]


@pytest.mark.parametrize(
    "args",
    [
        ("A", "B", "--plain"),
        ("A", "B", "--section", "1"),
        ("A", "--revision", "5", "--plain"),
    ],
)
def test_options_that_do_not_go_together_send_nothing(
    web: FakeWeb, args: tuple[str, ...]
) -> None:
    """The wiki has no plain text of a section or of an old revision."""
    code, envelope = run("page", LOST, *args)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert web.requests == []
