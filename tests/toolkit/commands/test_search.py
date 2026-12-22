"""The command `lmt search`, with recorded answers of the local SearXNG."""

import json
import re
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import state
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
)
from lost_media_toolkit.services import searxng_server

from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer, json_of
from tests.toolkit.services.test_searxng_server import ARCHIVE, source_archive

CONFIG = "127.0.0.1/config"
SEARCH = "127.0.0.1/search"
QUERY = "Doctor Who missing episodes"
DEAD_PROXY = "socks5://me:s3cret@127.0.0.1:1080"


@pytest.fixture(autouse=True)
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture(autouse=True)
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web that has the source of SearXNG and its list of engines."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())
    web.add(CONFIG, answer("searxng/config"))
    return web


def lmt(*args: str) -> Result:
    """Run `lmt search`."""
    return CliRunner().invoke(main, ["search", *args])


def envelope_of(result: Result) -> dict:
    """Give the JSON envelope of a run with --json."""
    return json.loads(result.stdout)


def error_of(*args: str, exit_code: int) -> dict:
    """Run a search that fails, and give its error."""
    result = lmt(*args, "--json")
    assert result.exit_code == exit_code, result.output
    return envelope_of(result)["error"]


def recorded(name: str) -> dict:
    """Give the JSON body of a recorded answer."""
    body = json_of(f"searxng/{name}")
    assert isinstance(body, dict)
    return body


def answered(name: str) -> list[str]:
    """Give the engines that answered, which SearXNG names in `Server-Timing`."""
    timing = answer(f"searxng/{name}").headers["server-timing"]
    return sorted(re.findall(r"total_\d+_([^;]+);", timing))


def refused(*engines: str, reason: str) -> dict:
    """Give an answer with no result, where each engine gives one reason.

    The test makes the answer by hand, because an engine fails only at times.
    The form is the one of the recorded answer `refused`.
    """
    failed = [[engine, reason] for engine in engines]
    return {**recorded("refused"), "unresponsive_engines": failed}


def changed(body: dict, *engines: str) -> httpx.Response:
    """Give an answer with a body that the test changed, from these engines."""
    names = (f"total_{at}_{engine};dur=8.2" for at, engine in enumerate(engines))
    return httpx.Response(200, json=body, headers={"server-timing": ", ".join(names)})


def test_a_search_gives_each_result_with_its_engines(web: FakeWeb) -> None:
    """The result has the fields that the agent needs, and no other field."""
    web.add(SEARCH, answer("searxng/general"))

    result = lmt(QUERY, "--json")

    assert result.exit_code == 0, result.output
    given = envelope_of(result)["result"]
    first = recorded("general")["results"][0]
    assert given["query"] == QUERY
    assert (given["region"], given["language"], given["proxy"]) == (None, "all", None)
    assert given["results"][0] == {
        "title": first["title"],
        "url": first["url"],
        "content": first["content"],
        "engines": sorted(first["engines"]),
        "published": first["publishedDate"],
        "magnet": None,
    }
    assert given["answered_engines"] == answered("general")
    assert given["answered_engines"]
    assert given["suggestions"] == recorded("general")["suggestions"]
    assert given["unresponsive_engines"] == [
        {"name": name, "reason": reason}
        for name, reason in recorded("general")["unresponsive_engines"]
    ]


def test_a_search_sends_the_query_the_category_and_the_page(web: FakeWeb) -> None:
    """Each option goes to SearXNG, and each search waits for its interval."""
    web.add(CONFIG, answer("searxng/config"))
    web.add(SEARCH, answer("searxng/general"), answer("searxng/general"))

    result = lmt(QUERY, "--category", "general")
    lmt(QUERY, "--engines", "yahoo", "--page", "2", "--time-range", "month")

    assert result.exit_code == 0, result.output
    sent = {"q": QUERY, "format": "json", "language": "all"}
    assert [dict(request.url.params) for request in web.to(SEARCH)] == [
        {**sent, "pageno": "1", "categories": "general"},
        {**sent, "pageno": "2", "engines": "yahoo", "time_range": "month"},
    ]
    assert ("127.0.0.1", 2) in web.paced


def test_named_engines_go_out_with_no_category(web: FakeWeb) -> None:
    """With a category, SearXNG adds the engines of the category."""
    web.add(SEARCH, answer("searxng/empty"))

    result = lmt("lmt-no-result-9f3b1c7d2a", "--engines", "wikicommons.files", "--json")

    assert result.exit_code == 0, result.output
    sent = web.to(SEARCH)[0].url.params
    assert sent["engines"] == "wikicommons.files"
    assert "categories" not in sent
    given = envelope_of(result)
    assert given["result"]["results"] == []
    assert given["result"]["answered_engines"] == ["wikicommons.files"]
    assert given["result"]["empty_engines"] == ["wikicommons.files"]
    assert given["summary"] == "no results for 'lmt-no-result-9f3b1c7d2a'"


def test_an_unknown_engine_stops_the_command(web: FakeWeb) -> None:
    """SearXNG gives the results of its default engines for an unknown name."""
    error = error_of(
        QUERY, "--engines", "yahooo,yandex", exit_code=InvalidInputError.exit_code
    )

    assert error["code"] == "unknown_engine"
    assert "'yahooo'" in error["message"]
    assert "yandex" not in error["message"]
    assert "yahoo" in error["next"]
    assert web.to(SEARCH) == []


def test_an_unknown_engine_with_no_near_name_gives_the_engines_that_are_on() -> None:
    """The agent then selects one of the engines of the category."""
    error = error_of(QUERY, "--engines", "zzz", exit_code=InvalidInputError.exit_code)

    assert "duckduckgo, encyclosearch, fynd, google cse, keenable" in error["next"]


def test_an_engine_with_no_pages_is_named_with_its_reason(web: FakeWeb) -> None:
    """SearXNG leaves such an engine out and says nothing."""
    web.add(SEARCH, answer("searxng/general"))

    result = lmt(
        QUERY,
        "--engines",
        "bing,piratebay,yahoo",
        "--page",
        "2",
        "--time-range",
        "month",
        "--json",
    )

    failed = envelope_of(result)["result"]["unresponsive_engines"]
    assert {"name": "bing", "reason": "it has no second page"} in failed
    assert {"name": "piratebay", "reason": "it has no second page"} in failed


def test_an_engine_with_no_time_range_cannot_answer(web: FakeWeb) -> None:
    """When no engine can do the search, the command sends no search."""
    error = error_of(
        QUERY,
        "--engines",
        "bing",
        "--time-range",
        "year",
        exit_code=InvalidInputError.exit_code,
    )

    assert error["code"] == "option_without_engine"
    assert "bing (it has no time range)" in error["message"]
    assert error["not_done"] == "no search was sent."
    assert web.to(SEARCH) == []


def test_yahoo_has_no_filter_for_a_year(web: FakeWeb) -> None:
    """SearXNG lists a time range for Yahoo, but its engine leaves out the year."""
    error = error_of(
        *(QUERY, "--engines", "yahoo", "--time-range", "year"),
        exit_code=InvalidInputError.exit_code,
    )

    assert "yahoo (it has no filter for a year)" in error["message"]
    assert web.to(SEARCH) == []


def test_an_engine_that_cannot_do_the_search_is_not_asked(web: FakeWeb) -> None:
    """The results of Yahoo would have any date."""
    web.add(SEARCH, answer("searxng/general"))

    result = lmt(QUERY, "--time-range", "year", "--json")

    sent = web.to(SEARCH)[0].url.params
    assert {"duckduckgo", "google cse"} <= set(sent["engines"].split(","))
    assert not {"yahoo", "wiby"} & set(sent["engines"].split(","))
    assert "categories" not in sent
    failed = envelope_of(result)["result"]["unresponsive_engines"]
    assert {"name": "wiby", "reason": "it has no time range"} in failed
    assert {"name": "yahoo", "reason": "it has no filter for a year"} in failed


def test_the_help_gives_each_region_code() -> None:
    """The check of a proxy variable sends the user to this list."""
    words = lmt("--help").stdout.replace(",", " ").replace(".", " ").split()

    assert set(config.REGIONS) <= set(words)


def test_a_page_after_the_last_page_of_an_engine_is_an_error(web: FakeWeb) -> None:
    """The list of engines does not give this limit, and SearXNG says nothing."""
    web.add(SEARCH, answer("searxng/left_out"))

    error = error_of(
        QUERY,
        "--engines",
        "google cse",
        "--page",
        "6",
        exit_code=InvalidInputError.exit_code,
    )

    assert error["code"] == "option_without_engine"
    assert "google cse (SearXNG did not ask it for page 6)" in error["message"]


def test_an_engine_that_searxng_left_out_is_named(web: FakeWeb) -> None:
    """An engine that does not load can still be in the list of engines."""
    web.add(SEARCH, answer("searxng/empty"))

    engines = "wikicommons.files,yahoo"
    given = envelope_of(lmt("x", "--engines", engines, "--json"))["result"]

    assert given["unresponsive_engines"] == [
        {"name": "yahoo", "reason": "SearXNG did not ask it"}
    ]


def test_no_answer_from_an_engine_that_searxng_left_out_is_a_failure(
    web: FakeWeb,
) -> None:
    """An empty result would be false, because no engine did the search."""
    web.add(SEARCH, answer("searxng/left_out"))

    error = error_of(
        QUERY, "--engines", "google cse", exit_code=ServiceFailedError.exit_code
    )

    assert error["code"] == "engines_failed"
    assert "google cse (SearXNG did not ask it)" in error["message"]


def test_each_engine_that_fails_gives_exit_code_4(web: FakeWeb) -> None:
    """No result from engines that refused is not an empty result."""
    web.add(SEARCH, answer("searxng/refused"))

    error = error_of(
        QUERY, "--engines", "qwant", exit_code=ServiceFailedError.exit_code
    )

    assert error["code"] == "engines_failed"
    reason = recorded("refused")["unresponsive_engines"][0][1]
    assert f"qwant ({reason})" in error["message"]


def test_an_empty_result_names_the_engines_behind_it(web: FakeWeb) -> None:
    """One engine answered, so the empty result is true for that engine only.

    The engines with one reason stand together.
    """
    body = refused("duckduckgo", "yahoo", reason="CAPTCHA")
    body["unresponsive_engines"].append(["qwant", "access denied"])
    web.add(SEARCH, changed(body, "yandex"))

    result = lmt(QUERY, "--engines", "duckduckgo,yahoo,qwant,yandex")

    assert result.exit_code == 0
    assert result.stdout == (
        "no results for 'Doctor Who missing episodes'.\n"
        "No answer from: duckduckgo, yahoo (CAPTCHA); qwant (access denied).\n"
        "An answer with no result from: yandex.\n"
    )


def test_an_empty_answer_of_the_small_indexes_is_not_an_empty_result(
    web: FakeWeb,
) -> None:
    """A small index has few pages, so its empty answer tells nothing of the web."""
    body = refused("duckduckgo", "google cse", "qwant", reason="access denied")
    web.add(SEARCH, changed(body, "wiby", "neocities"))

    error = error_of(QUERY, exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "engines_failed"
    assert error["message"] == (
        "each large index of the web failed: duckduckgo, google cse, qwant "
        "(access denied); yahoo, yandex (SearXNG did not ask it)."
    )


def test_an_empty_answer_of_one_large_index_is_an_empty_result(web: FakeWeb) -> None:
    """The result names the large indexes that refused."""
    body = refused("duckduckgo", "yahoo", reason="access denied")
    web.add(SEARCH, changed(body, "wiby", "yandex"))

    given = envelope_of(lmt(QUERY, "--json"))["result"]

    assert given["results"] == []
    assert given["empty_engines"] == ["wiby", "yandex"]
    assert {"name": "yahoo", "reason": "access denied"} in given["unresponsive_engines"]


def test_a_page_after_the_last_page_of_the_large_indexes_is_an_error(
    web: FakeWeb,
) -> None:
    """The refusal of a small index does not change this cause."""
    body = refused("unobtanium", reason="HTTP error")
    web.add(SEARCH, changed(body, "wiby", "neocities"))

    error = error_of(QUERY, "--page", "6", exit_code=InvalidInputError.exit_code)

    assert error["code"] == "option_without_engine"
    assert error["message"].startswith("no large index of the web can do this search")
    assert "unobtanium" not in error["message"]
    assert error["not_done"] == "there are no results from this search."


def test_a_query_that_searxng_computes_is_refused(web: FakeWeb) -> None:
    """SearXNG gives the sum of the numbers, and asks no engine."""
    web.add(SEARCH, answer("searxng/computed"))

    error = error_of("sum 41", exit_code=InvalidInputError.exit_code)

    assert error["code"] == "query_is_a_command"
    assert "quotation marks" in error["next"]


def test_a_result_with_no_host_is_left_out_with_a_warning(web: FakeWeb) -> None:
    """The engine brave gives addresses that start with `http:///`."""
    web.add(SEARCH, answer("searxng/brave"))

    envelope = envelope_of(lmt(QUERY, "--engines", "brave", "--json"))

    broken = sum("http:///" in row["url"] for row in recorded("brave")["results"])
    assert broken
    count = len(recorded("brave")["results"]) - broken
    assert len(envelope["result"]["results"]) == count
    (warning,) = envelope["warnings"]
    assert warning == (
        "The list leaves out each result that has no host in its address: "
        f"{broken} from brave."
    )


def test_a_torrent_result_has_its_magnet_link(web: FakeWeb) -> None:
    """`lmt torrent info` reads the magnet link, and the page can refuse a reader."""
    body = recorded("files")
    row = next(row for row in body["results"] if row.get("magnetlink"))
    web.add(SEARCH, changed({**body, "results": [row]}, *row["engines"]))

    given = envelope_of(lmt(QUERY, "--category", "files", "--json"))["result"]

    assert given["results"][0]["magnet"] == row["magnetlink"]
    assert row["magnetlink"].startswith("magnet:?")


def found(*pages: tuple[str, dict[str, int]], **fields: object) -> httpx.Response:
    """Give an answer with these addresses, each with its engines and positions.

    The test makes the rows from one recorded row, because the order must be known.
    `fields` go into the last row.
    """
    body = recorded("general")
    rows = [
        {
            **body["results"][0],
            "url": url,
            "engines": list(places),
            "positions": list(places.values()),
            "publishedDate": None,
        }
        for url, places in pages
    ]
    rows[-1] |= fields
    names = {name for _, places in pages for name in places}
    return changed({**body, "results": rows}, *names)


def addresses(*args: str) -> list[str]:
    """Give the address of each result, in its order."""
    given = envelope_of(lmt(QUERY, *args, "--json"))["result"]["results"]
    return [row["url"] for row in given]


def test_limit_gives_the_best_results(web: FakeWeb) -> None:
    """SearXNG puts the results of one kind together, so the best is not the first."""
    third, second, first = (f"https://{name}.example.org/" for name in "abc")
    web.add(
        SEARCH,
        found((third, {"yahoo": 9}), (second, {"yahoo": 2}), (first, {"yahoo": 1})),
    )

    assert addresses("--limit", "2") == [first, second]


def test_a_page_of_a_large_index_comes_before_a_page_of_a_small_one(
    web: FakeWeb,
) -> None:
    """A small index also gives pages that have only one word of the query."""
    small, normal, large = (f"https://{name}.example.org/" for name in "abc")
    web.add(
        SEARCH,
        found((small, {"wiby": 1}), (normal, {"keenable": 1}), (large, {"yahoo": 1})),
    )

    assert addresses() == [large, normal, small]


def test_a_page_that_a_small_index_also_found_does_not_go_down(web: FakeWeb) -> None:
    """The second engine confirms the page."""
    alone, confirmed = "https://a.example.org/", "https://b.example.org/"
    web.add(
        SEARCH,
        found((alone, {"yahoo": 1}), (confirmed, {"google cse": 1, "wiby": 30})),
    )

    assert addresses() == [confirmed, alone]


def test_one_page_with_two_forms_of_its_address_is_one_result(web: FakeWeb) -> None:
    """The result has the engines of the two rows, and a date that only one has."""
    web.add(
        SEARCH,
        found(
            ("https://b.example.org/show?id=1", {"yahoo": 1}),
            ("https://www.a.example.org/show/", {"yahoo": 2}),
            ("https://b.example.org/show?id=2", {"yahoo": 5}),
            ("http://a.example.org/show", {"google cse": 2}),
            publishedDate="1980-01-02T00:00:00",
        ),
    )

    given = envelope_of(lmt(QUERY, "--json"))["result"]["results"]

    assert [(row["url"], row["engines"]) for row in given] == [
        ("https://www.a.example.org/show/", ["google cse", "yahoo"]),
        ("https://b.example.org/show?id=1", ["yahoo"]),
        ("https://b.example.org/show?id=2", ["yahoo"]),
    ]
    assert given[0]["published"] == "1980-01-02T00:00:00"


def test_the_plain_text_gives_one_line_for_each_result(web: FakeWeb) -> None:
    """The text names the region, the failed engines and the suggestions."""
    body = recorded("region")
    body["unresponsive_engines"] = [["duckduckgo", "access denied"]]
    first = body["results"][0]
    body["results"] = [first]
    web.add(SEARCH, changed(body, *first["engines"]))

    asked = ",".join([*first["engines"], "duckduckgo"])
    lines = lmt("大予言", "--region", "jp", "--engines", asked).stdout.splitlines()

    engines = ", ".join(sorted(first["engines"]))
    assert lines == [
        "1 result for '大予言' in the region jp (ja-JP):",
        "No answer from: duckduckgo (access denied).",
        f"Suggestions: {' | '.join(body['suggestions'])}",
        f"{first['title']} | {first['url']} | {engines}",
    ]


def test_a_date_and_a_magnet_link_are_in_the_line_of_a_result(web: FakeWeb) -> None:
    """The date helps to select a result."""
    body = recorded("files")
    row = next(row for row in body["results"] if row.get("magnetlink"))
    web.add(SEARCH, json_answer({**body, "results": [row]}))

    lines = lmt(QUERY, "--category", "files").stdout.splitlines()

    assert row["publishedDate"][:10] in lines[-1]
    assert lines[-1].endswith(row["magnetlink"])


@pytest.mark.parametrize("word", ["!!w", "!!", "!bing", ":fr", ":english", "<3"])
def test_a_command_of_searxng_in_the_query_is_refused(web: FakeWeb, word: str) -> None:
    """Such a word changes the site, the engines, the language or the time limit."""
    error = error_of(f"Doctor {word} Who", exit_code=InvalidInputError.exit_code)

    assert error["code"] == "query_is_a_command"
    assert f"'{word}'" in error["message"]
    assert web.requests == []


@pytest.mark.parametrize("query", ['"!bing" x', "a:b wow! 3<5", "x : y ! <a"])
def test_a_mark_that_is_no_command_goes_to_searxng(web: FakeWeb, query: str) -> None:
    """SearXNG reads only the start of a word, and quotation marks change it."""
    web.add(SEARCH, answer("searxng/general"))

    assert lmt(query).exit_code == 0
    assert web.to(SEARCH)[0].url.params["q"] == query


@pytest.mark.parametrize("body", [["a list"], {"results": "none"}])
def test_an_answer_with_another_form_is_a_failure(web: FakeWeb, body: object) -> None:
    """Another program can use the port. The test makes the answer by hand."""
    web.add(SEARCH, json_answer(body))

    error = error_of(QUERY, exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "bad_answer"
    assert "`lmt search --stop`" in error["next"]


@pytest.mark.parametrize("args", [(), ("  ",)])
def test_a_search_needs_a_query(args: tuple[str, ...]) -> None:
    """An empty query is a usage error."""
    error = error_of(*args, exit_code=InvalidInputError.exit_code)

    assert error["message"] == "the query is missing."


def test_engines_and_a_category_do_not_go_together() -> None:
    """The engines replace the category."""
    error = error_of(
        QUERY,
        "--engines",
        "yahoo",
        "--category",
        "news",
        exit_code=InvalidInputError.exit_code,
    )

    assert error["message"] == "--category cannot go with --engines."


def test_stop_names_each_process_that_it_ended(web: FakeWeb) -> None:
    """The command ends the processes, and a second run finds none."""
    web.add(SEARCH, answer("searxng/general"))
    lmt(QUERY)

    first, second = lmt("--stop"), lmt("--stop", "--json")

    assert first.stdout == "Stopped each SearXNG process: default.\n"
    assert envelope_of(second)["result"] == {"stopped": []}
    assert envelope_of(second)["summary"] == "no SearXNG process ran"


def test_stop_takes_no_query_and_no_other_option() -> None:
    """A search and a stop in one command is an error."""
    error = error_of("--stop", "--page", "2", exit_code=InvalidInputError.exit_code)
    assert error["message"] == "--page cannot go with --stop."

    error = error_of(QUERY, "--stop", exit_code=InvalidInputError.exit_code)
    assert "query cannot go with --stop" in error["message"]


def test_the_state_of_searxng_is_in_the_state_folder(web: FakeWeb) -> None:
    """The command writes nothing into the current folder for a small result."""
    web.add(SEARCH, answer("searxng/empty"))

    lmt("x", "--engines", "wikicommons.files")

    source = state.state_dir() / "searxng" / "src" / searxng_server.COMMIT
    assert source.is_dir()
