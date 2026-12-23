"""`lmt wiki item`: the names and the IDs of a person or a work in Wikidata."""

from pathlib import Path

import httpx
import pytest

from tests.toolkit.commands.wiki_run import (
    LOST,
    WIKIDATA,
    WIKIPEDIA,
    add,
    failed,
    params,
    passed,
    read,
    run,
    text_of,
    wiki,
)
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorders.wiki import FILM

NO_NAME = "Jim Hensen puppeteer"
MOST = 5


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no network and no real wait."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def test_an_article_gives_the_names_and_the_ids_of_its_item(web: FakeWeb) -> None:
    """The first IDs are those of the large databases."""
    add(web, WIKIPEDIA)
    web.add(WIKIDATA, wiki("item"), wiki("item-properties"))

    code, envelope = run("item", FILM)

    assert code == 0
    first = web.to(WIKIDATA)[0].url.params
    assert (first["sites"], first["titles"]) == ("enwiki", FILM)
    assert (first["normalize"], first["maxlag"]) == ("1", "5")
    found = envelope["result"]
    assert (found["id"], found["label"]) == ("Q601237", FILM)
    assert found["url"] == "https://www.wikidata.org/wiki/Q601237"
    assert found["description"] == "1972 unreleased film directed by Jerry Lewis"
    assert found["external_ids"][0]["property"] == "P345"
    assert found["external_ids"][0]["name"] == "IMDb ID"
    assert found["matches"] == []
    assert found["wiki"] == "www.wikidata.org"
    original = {"language": "en", "value": FILM, "kind": "original"}
    assert found["names"][0] == original
    full = "".join(read(path) for path in envelope["files"]) or str(found)
    assert "alias" in full


def test_the_plain_text_gives_the_names_and_the_ids(web: FakeWeb) -> None:
    """A person sees the item, its address and its IDs."""
    add(web, WIKIPEDIA)
    web.add(WIKIDATA, wiki("item"), wiki("item-properties"))

    lines, _errors = text_of("item", FILM)

    text = "\n".join(lines)
    assert "Q601237" in lines[0]
    assert "IMDb ID" in text


def test_the_names_of_the_databases_stay_in_the_state_folder(web: FakeWeb) -> None:
    """A second item asks only for the new ones."""
    web.add(WIKIDATA, wiki("item"), wiki("item-properties"), wiki("item"))

    passed("item", "q601237")
    again = passed("item", "Q601237")

    assert params(web, 0)["ids"] == "Q601237"
    assert again["external_ids"][0]["name"] == "IMDb ID"
    assert len(web.requests) == MOST - 2


def test_an_error_for_the_names_of_the_databases_keeps_the_ids(web: FakeWeb) -> None:
    """The number of a property is sufficient to find its database."""
    web.add(WIKIDATA, wiki("item"), failed("internal_error"))

    code, envelope = run("item", "Q601237")

    assert code == 0
    assert envelope["result"]["external_ids"][0]["name"] is None
    assert "some IDs have no name" in envelope["warnings"][0]


def test_a_title_with_no_item_gives_the_items_with_that_name(web: FakeWeb) -> None:
    """The exit code is 0, and the agent selects one of the matches."""
    add(web, WIKIPEDIA)
    web.add(WIKIDATA, wiki("item-no-article"), wiki("item-matches"))

    result = passed("item", NO_NAME)

    assert params(web)["search"] == NO_NAME
    assert result["id"] is None
    assert 0 < len(result["matches"]) <= MOST
    match = result["matches"][0]
    assert match["url"] == f"https://www.wikidata.org/wiki/{match['id']}"


def test_the_plain_text_gives_the_matches(web: FakeWeb) -> None:
    """Each line has the number, for the next command."""
    add(web, WIKIPEDIA)
    web.add(WIKIDATA, wiki("item-no-article"), wiki("item-matches"))

    lines, _errors = text_of("item", NO_NAME)

    assert any("Q191037" in line for line in lines)


def test_a_number_that_does_not_exist_gives_no_item(web: FakeWeb) -> None:
    """Wikidata gives an error for it, and the search then finds nothing."""
    web.add(WIKIDATA, wiki("item-no-number"), json_answer({"search": []}))

    result = passed("item", "Q99999999999")

    assert (result["id"], result["matches"]) == (None, [])


def test_an_item_with_no_english_text_gives_the_text_of_its_wiki(web: FakeWeb) -> None:
    """The test makes the item by hand: a real one has almost always English."""
    claim = {"mainsnak": {"property": "P1", "datatype": "external-id"}}
    entity = {
        "id": "Q5",
        "labels": {"ja": {"language": "ja", "value": "映画"}},
        "aliases": {},
        "descriptions": {},
        "claims": {"P1": [claim]},
    }
    site = {"server": "//ja.wikipedia.org", "articlepath": "/wiki/$1"}
    facts = {"general": {**site, "wikiid": "jawiki", "lang": "ja"}}
    web.add("ja.wikipedia.org/w/api.php", json_answer({"query": facts}))
    web.add(WIKIDATA, json_answer({"entities": {"Q5": entity}}))

    result = passed("item", "映画", "--wiki", "ja.wikipedia.org")

    assert params(web)["sites"] == "jawiki"
    assert (result["label"], result["description"]) == ("映画", None)
    assert result["external_ids"] == []


def test_a_wiki_that_is_not_of_wikimedia_has_no_items(web: FakeWeb) -> None:
    """Wikidata knows only the articles of its own family."""
    add(web, LOST)

    code, envelope = run("item", FILM, "--wiki", LOST)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "ja.wikipedia.org" in envelope["error"]["next"]


def test_a_property_with_no_name_has_null(web: FakeWeb) -> None:
    """The test makes the answer by hand."""
    unnamed = {"entities": {"P345": {"labels": {}}}}
    web.add(WIKIDATA, wiki("item"), json_answer(unnamed))

    result = passed("item", "Q601237")

    assert result["external_ids"][0]["name"] is None


def test_a_rate_limit_of_wikidata_stops_the_command(web: FakeWeb) -> None:
    """The error tells how long to wait."""
    web.add(WIKIDATA, httpx.Response(429, headers={"Retry-After": "900"}))

    code, envelope = run("item", "Q601237")

    assert (code, envelope["error"]["code"]) == (5, "rate_limited")
