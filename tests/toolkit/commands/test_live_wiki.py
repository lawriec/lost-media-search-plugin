"""The commands `lmt wiki` with the real wikis."""

import pytest

from tests.toolkit.commands.wiki_run import FANDOM, LOST, WIKIPEDIA, passed, read
from tests.toolkit.recorders.wiki import DELETED, FANDOM_PAGE, FILM, OLD_TITLE

pytestmark = pytest.mark.live


def test_a_page_of_the_lost_media_wiki_comes_through_its_api() -> None:
    """The HTML page of the same article gives a challenge."""
    result = passed("page", LOST, OLD_TITLE)

    [page] = result["pages"]
    assert page["missing"] is False
    assert page["redirected_from"] == OLD_TITLE
    assert FILM in read(result["text_path"])


def test_a_page_of_a_fandom_wiki_comes_through_its_old_address() -> None:
    """The result names the host that answered."""
    result = passed("page", "lostmedia.fandom.com", FANDOM_PAGE)

    assert result["wiki"] == FANDOM
    assert read(result["text_path"])


def test_the_history_and_the_log_of_one_period() -> None:
    """Old revisions and old entries of a log do not change."""
    period = ("--from", "2005-08", "--to", "2005-08-31")
    revisions = passed("history", WIKIPEDIA, FILM, *period)["revisions"]
    period = ("--from", "2024-11-01", "--to", "2024-11-01")
    entries = passed("log", WIKIPEDIA, DELETED, *period)["entries"]

    assert revisions[0]["timestamp"] == "2005-08-13T23:09:48Z"
    assert {row["timestamp"][:7] for row in revisions} == {"2005-08"}
    assert {row["timestamp"][:10] for row in entries} == {"2024-11-01"}


def test_an_item_of_wikidata_has_its_databases() -> None:
    """The IMDb ID of the film does not change."""
    result = passed("item", FILM)

    imdb = [row for row in result["external_ids"] if row["name"] == "IMDb ID"]
    assert [row["value"] for row in imdb] == ["tt0068451"]
