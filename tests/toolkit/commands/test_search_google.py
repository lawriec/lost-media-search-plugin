"""The engine `google cse` of `lmt search`, which can stop with no error.

The engine uses the search of another site for the full web, and Google ends this
kind of search on 2027-01-01.
"""

import httpx
import pytest
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.toolkit.commands.test_search import (
    QUERY,
    SEARCH,
    changed,
    envelope_of,
    error_of,
    lmt,
    programs,
    recorded,
    refused,
    web,
)
from tests.toolkit.fake_web import FakeWeb, json_answer

__all__ = ("programs", "web")

LAST_DAY = "2027-01-01"
NOTHING = "it gives no result for any query"


def nothing_from(*engines: str) -> httpx.Response:
    """Give an answer with no result, which these engines gave."""
    return changed(refused(reason=""), *engines)


def test_an_empty_answer_of_google_is_true_when_google_works(web: FakeWeb) -> None:
    """The command sends a query that has results, to see that the engine works."""
    web.add(SEARCH, nothing_from("google cse"))
    web.add(SEARCH, changed(recorded("general"), "google cse"))

    envelope = envelope_of(lmt('"xq zv"', "--engines", "google cse", "--json"))

    assert envelope["result"]["results"] == []
    assert envelope["result"]["empty_engines"] == ["google cse"]
    assert envelope["warnings"] == []
    assert [request.url.params["engines"] for request in web.to(SEARCH)] == [
        "google cse",
        "google cse",
    ]


def test_google_that_has_no_result_for_any_query_did_not_answer(web: FakeWeb) -> None:
    """An empty result would be false, and the user must see the cause."""
    web.add(SEARCH, nothing_from("google cse"), nothing_from("google cse"))

    result = lmt(QUERY, "--engines", "google cse")

    assert result.exit_code == ServiceFailedError.exit_code
    assert f"google cse ({NOTHING})" in result.stderr
    assert LAST_DAY in result.stderr


def test_the_other_engines_give_results_when_google_has_stopped(web: FakeWeb) -> None:
    """No category needs one engine."""
    body = recorded("general")
    row = {**body["results"][0], "engines": ["yandex"], "positions": [1]}
    body = {**body, "results": [row], "unresponsive_engines": []}
    web.add(SEARCH, changed(body, "yandex", "google cse"), nothing_from("google cse"))

    envelope = envelope_of(lmt(QUERY, "--json"))

    given = envelope["result"]
    assert [result["engines"] for result in given["results"]] == [["yandex"]]
    assert given["answered_engines"] == ["yandex"]
    assert {"name": "google cse", "reason": NOTHING} in given["unresponsive_engines"]
    (warning,) = envelope["warnings"]
    assert LAST_DAY in warning


def test_an_empty_plain_search_is_a_failure_when_google_has_stopped(
    web: FakeWeb,
) -> None:
    """The other large indexes refused, and only Google seemed to answer."""
    body = refused("google", "yahoo", "yandex", reason="access denied")
    web.add(SEARCH, changed(body, "google cse", "wiby"), nothing_from("google cse"))

    error = error_of(QUERY, exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "engines_failed"
    assert f"google cse ({NOTHING})" in error["message"]


@pytest.mark.parametrize("reason", ["HTTP error", "access denied", "parsing error"])
def test_an_error_of_google_names_the_last_day(web: FakeWeb, reason: str) -> None:
    """Google does not tell what the engine gives after that day."""
    body = {**recorded("general"), "unresponsive_engines": [["google cse", reason]]}
    web.add(SEARCH, changed(body, "yandex"))

    (warning,) = envelope_of(lmt(QUERY, "--json"))["warnings"]

    assert f"google cse gave no answer ({reason})" in warning
    assert LAST_DAY in warning


def test_the_images_of_google_have_the_same_last_day(web: FakeWeb) -> None:
    """The two engines use the search of the same site."""
    body = {**recorded("general"), "results": [], "unresponsive_engines": []}
    web.add(SEARCH, changed(body, "google cse images", "flickr"))
    web.add(SEARCH, json_answer(refused("google cse images", reason="HTTP error")))

    envelope = envelope_of(lmt(QUERY, "--category", "images", "--json"))

    assert envelope["result"]["answered_engines"] == ["flickr"]
    assert LAST_DAY in envelope["warnings"][0]


def test_the_second_query_has_no_option_of_the_search(web: FakeWeb) -> None:
    """An option can make the answer empty, for example the last day."""
    web.add(SEARCH, nothing_from("google cse"))
    web.add(SEARCH, changed(recorded("general"), "google cse"))

    lmt(QUERY, "--engines", "google cse", "--region", "jp", "--time-range", "day")

    first, second = (dict(request.url.params) for request in web.to(SEARCH))
    assert (first["language"], first["time_range"]) == ("ja-JP", "day")
    assert (second["language"], "time_range" in second) == ("all", False)


def test_an_empty_later_page_of_google_is_the_end_of_the_list(web: FakeWeb) -> None:
    """Google gives few pages, so the command sends no second query."""
    web.add(SEARCH, nothing_from("google cse"))

    envelope = envelope_of(
        lmt(QUERY, "--engines", "google cse", "--page", "4", "--json")
    )

    assert envelope["result"]["empty_engines"] == ["google cse"]
    assert len(web.to(SEARCH)) == 1


def test_a_refusal_after_many_queries_does_not_name_the_last_day(web: FakeWeb) -> None:
    """The engine answers again after some minutes."""
    failed = [["google cse", "Suspended: too many requests"]]
    body = {**recorded("general"), "unresponsive_engines": failed}
    web.add(SEARCH, changed(body, "yandex"))

    assert envelope_of(lmt(QUERY, "--json"))["warnings"] == []
