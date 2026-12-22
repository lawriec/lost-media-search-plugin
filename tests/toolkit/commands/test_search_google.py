"""The engine `google cse` of `lmt search`, which can stop with no error.

The engine uses the search of another site for the full web, and Google ends this
kind of search on 2027-01-01.
"""

from datetime import UTC, datetime

import httpx
import pytest
from lost_media_toolkit.client import files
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
    """Give an answer with no result, which these engines gave.

    The test makes it from a recorded answer, because no engine gives an empty answer
    each time.
    """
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


def test_the_other_engines_give_results_when_google_stopped(web: FakeWeb) -> None:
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


def test_an_empty_plain_search_is_a_failure_when_google_stopped(
    web: FakeWeb,
) -> None:
    """The other large indexes refused, and only Google seemed to answer."""
    body = refused("google", "yahoo", "yandex", reason="access denied")
    web.add(SEARCH, changed(body, "google cse", "wiby"), nothing_from("google cse"))

    error = error_of(QUERY, exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "engines_failed"
    assert f"google cse ({NOTHING})" in error["message"]


@pytest.mark.parametrize(
    "reason", ["HTTP error", "parsing error", "server API error", "unexpected crash"]
)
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
    assert "intitle:" not in envelope["warnings"][0]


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
    body = {**recorded("general"), "unresponsive_engines": []}
    body["results"] = [{**body["results"][0], "engines": ["yandex"]}]
    web.add(SEARCH, changed(body, "google cse", "yandex"))

    envelope = envelope_of(lmt(QUERY, "--page", "4", "--json"))

    assert "google cse" in envelope["result"]["empty_engines"]
    assert len(web.to(SEARCH)) == 1


def test_a_later_page_with_no_result_at_all_gets_the_second_query(web: FakeWeb) -> None:
    """The full search would give a false empty result when Google stopped."""
    web.add(SEARCH, nothing_from("google cse"), nothing_from("google cse"))

    result = lmt(QUERY, "--engines", "google cse", "--page", "2")

    assert result.exit_code == ServiceFailedError.exit_code
    assert LAST_DAY in result.stderr


def test_the_next_step_for_google_that_stopped_is_not_to_wait(web: FakeWeb) -> None:
    """The engine does not answer again in some minutes."""
    web.add(SEARCH, nothing_from("google cse"), nothing_from("google cse"))

    code = ServiceFailedError.exit_code
    error = error_of(QUERY, "--engines", "google cse", exit_code=code)

    assert "--engines yandex,yahoo" in error["next"]
    assert "minutes" not in error["next"]


def test_a_failure_of_the_second_query_keeps_the_results(web: FakeWeb) -> None:
    """The other engines already answered."""
    body = {**recorded("general"), "unresponsive_engines": []}
    body["results"] = [{**body["results"][0], "engines": ["yandex"]}]
    web.add(SEARCH, changed(body, "google cse", "yandex"), httpx.Response(404))

    given = envelope_of(lmt(QUERY, "--json"))["result"]

    assert len(given["results"]) == 1
    assert "google cse" not in given["answered_engines"]


def test_a_refusal_after_many_queries_does_not_name_the_last_day(web: FakeWeb) -> None:
    """The engine answers again after some minutes."""
    failed = [["google cse", "Suspended: too many requests"]]
    body = {**recorded("general"), "unresponsive_engines": failed}
    web.add(SEARCH, changed(body, "yandex"))

    assert envelope_of(lmt(QUERY, "--json"))["warnings"] == []


def test_from_the_last_day_each_refusal_of_google_names_it(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Google can also end the search with an answer that looks like a refusal."""
    monkeypatch.setattr(files, "now", lambda: datetime(2027, 1, 1, tzinfo=UTC))
    failed = [["google cse", "too many requests"]]
    body = {**recorded("general"), "unresponsive_engines": failed}
    web.add(SEARCH, changed(body, "yandex"))

    (warning,) = envelope_of(lmt(QUERY, "--json"))["warnings"]

    assert LAST_DAY in warning


def test_yandex_gets_no_query_that_removes_a_site(web: FakeWeb) -> None:
    """Yandex gives only the pages of that site, and they would come first."""
    web.add(SEARCH, changed(recorded("general"), "google cse"))

    query = "clockman -site:youtube.com"
    given = envelope_of(lmt(query, "--engines", "google cse,yandex", "--json"))

    (request,) = web.to(SEARCH)
    assert request.url.params["engines"] == "google cse"
    reason = {"name": "yandex", "reason": "it reads -site: as site:"}
    assert reason in given["result"]["unresponsive_engines"]


def test_an_empty_answer_is_not_true_when_google_refuses_the_second_query(
    web: FakeWeb,
) -> None:
    """The command does not know if the engine works, so it tells the refusal."""
    second = refused("google cse", reason="too many requests")
    web.add(SEARCH, nothing_from("google cse"), json_answer(second))

    code = ServiceFailedError.exit_code
    error = error_of(QUERY, "--engines", "google cse", exit_code=code)

    assert "google cse (too many requests)" in error["message"]
