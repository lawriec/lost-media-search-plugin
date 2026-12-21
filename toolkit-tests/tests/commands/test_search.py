"""The command `lmt search`, with recorded answers of the local SearXNG."""

import json
import re
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import state
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)
from lost_media_toolkit.services import searxng_server

from tests.fake_searxng import FakePrograms, settings_of
from tests.fake_web import FakeWeb, json_answer
from tests.recorded import answer, json_of
from tests.services.test_searxng_server import ARCHIVE, source_archive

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
        "engines": first["engines"],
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
    web.add(SEARCH, answer("searxng/files"))

    result = lmt(QUERY, "--category", "files", "--page", "2", "--time-range", "year")

    assert result.exit_code == 0, result.output
    assert dict(web.to(SEARCH)[0].url.params) == {
        "q": QUERY,
        "format": "json",
        "language": "all",
        "pageno": "2",
        "categories": "files",
        "time_range": "year",
    }
    assert ("127.0.0.1", 2) in web.paced


def test_a_search_for_a_region_sends_its_language(web: FakeWeb) -> None:
    """With no proxy, the region uses the default process."""
    web.add(SEARCH, answer("searxng/region"))

    result = lmt("ノストラダムスの大予言 1974", "--region", "jp", "--json")

    assert result.exit_code == 0, result.output
    assert web.to(SEARCH)[0].url.params["language"] == "ja-JP"
    given = envelope_of(result)["result"]
    assert (given["region"], given["language"]) == ("jp", "ja-JP")
    assert given["proxy"] is None
    assert settings_of("default")


def test_a_region_with_a_proxy_uses_its_own_process(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The result names the proxy with no password."""
    monkeypatch.setenv("LMT_PROXY_JP", DEAD_PROXY)
    web.add(SEARCH, answer("searxng/region"))

    result = lmt("ノストラダムスの大予言 1974", "--region", "jp", "--json")

    assert result.exit_code == 0, result.output
    port = settings_of("jp")["server"]["port"]
    assert {request.url.port for request in web.to(SEARCH)} == {port}
    given = envelope_of(result)["result"]
    assert given["proxy"] == "socks5h://me:***@127.0.0.1:1080"
    assert "s3cret" not in result.output
    proxies = settings_of("jp")["outgoing"]["proxies"]
    assert proxies == {"all://": ["socks5h://me:s3cret@127.0.0.1:1080"]}


def test_a_dead_proxy_stops_the_command_before_the_search(
    web: FakeWeb, programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No request goes out, because the user asked for the address of the proxy."""
    monkeypatch.setenv("LMT_PROXY_US", DEAD_PROXY)
    programs.dead_ports[1080] = "Connection refused"

    result = lmt(QUERY, "--region", "us")

    assert result.exit_code == ServiceFailedError.exit_code
    assert result.stderr == (
        "error: the proxy for region 'us' (socks5h://me:***@127.0.0.1:1080) "
        "does not answer: Connection refused.\n"
        "not done: no search was sent.\n"
        "next: start the proxy, remove LMT_PROXY_US, or search with no region.\n"
    )
    assert web.requests == []
    assert programs.started == []


@pytest.mark.parametrize(
    "value",
    [
        "127.0.0.1:1080",
        "socks5://host",
        "http://h:x",
        "socks5://me:12#s3cret@host:1080",
        "socks5://me:12/s3cret@host:1080",
        "socks5://me:12?s3cret@host:1080",
        "socks5://me:s3cret@[::1:1080",
    ],
)
def test_a_value_that_is_no_proxy_address_is_a_set_up_error(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """The message names the variable and its form, and not the value."""
    monkeypatch.setenv("LMT_PROXY_US", value)

    error = error_of(QUERY, "--region", "us", exit_code=SetupMissingError.exit_code)

    assert error["code"] == "bad_proxy"
    assert "LMT_PROXY_US" in error["message"]
    assert value not in str(error)
    assert "s3cret" not in str(error)
    assert web.requests == []


@pytest.mark.parametrize(
    "reason",
    ["HTTP connection error", "proxy error", "Suspended: HTTP connection error"],
)
def test_a_proxy_that_fails_in_the_search_is_named(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    """The log of SearXNG does not name the proxy, so the command does."""
    monkeypatch.setenv("LMT_PROXY_US", DEAD_PROXY)
    names = ("duckduckgo", "google cse", "yahoo")
    web.add(SEARCH, json_answer(refused(*names, reason=reason)))

    error = error_of(QUERY, "--region", "us", exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "proxy_failed"
    assert "socks5h://me:***@127.0.0.1:1080" in error["message"]
    assert "no request went out directly" in error["not_done"]


def test_an_engine_with_no_second_page_does_not_hide_the_proxy_failure(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SearXNG did not ask this engine, so it tells nothing about the proxy."""
    monkeypatch.setenv("LMT_PROXY_US", DEAD_PROXY)
    web.add(SEARCH, json_answer(refused("yahoo", reason="HTTP connection error")))

    error = error_of(
        QUERY,
        *("--region", "us", "--engines", "piratebay,yahoo", "--page", "2"),
        exit_code=ServiceFailedError.exit_code,
    )

    assert error["code"] == "proxy_failed"


def test_a_search_that_fails_through_a_proxy_names_the_proxy(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A port that is no proxy gives time-outs, and the proxy is then the cause."""
    monkeypatch.setenv("LMT_PROXY_US", DEAD_PROXY)
    names = ("duckduckgo", "google cse", "yahoo")
    web.add(SEARCH, json_answer(refused(*names, reason="timeout")))

    error = error_of(QUERY, "--region", "us", exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "engines_failed"
    assert "the proxy socks5h://me:***@127.0.0.1:1080" in error["message"]


def test_bing_is_refused_for_a_region(web: FakeWeb) -> None:
    """Bing gives an empty page when a request names another country."""
    error = error_of(
        QUERY,
        "--region",
        "jp",
        "--engines",
        "bing,yahoo",
        exit_code=InvalidInputError.exit_code,
    )

    assert error["code"] == "engine_without_region"
    assert "bing" in error["message"]
    assert web.requests == []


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

    assert "duckduckgo, google cse, yahoo" in error["next"]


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
        "year",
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
    """An engine that does not load is still in the list of engines."""
    web.add(SEARCH, answer("searxng/empty"))

    engines = "wikicommons.files,radio browser"
    given = envelope_of(lmt("x", "--engines", engines, "--json"))["result"]

    assert given["unresponsive_engines"] == [
        {"name": "radio browser", "reason": "SearXNG did not ask it"}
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


def test_an_empty_result_with_one_failed_engine_names_the_engine(web: FakeWeb) -> None:
    """One engine answered, so the empty result is true for that engine only."""
    body = refused("duckduckgo", "yahoo", reason="CAPTCHA")
    web.add(SEARCH, changed(body, "google cse"))

    result = lmt(QUERY)

    assert result.exit_code == 0
    assert result.stdout == (
        "no results for 'Doctor Who missing episodes'.\n"
        "No answer from: duckduckgo (CAPTCHA), yahoo (CAPTCHA).\n"
    )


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


def test_limit_gives_the_first_results(web: FakeWeb) -> None:
    """The first results have the best score of SearXNG."""
    web.add(SEARCH, answer("searxng/general"))

    given = envelope_of(lmt(QUERY, "--limit", "2", "--json"))["result"]["results"]

    rows = recorded("general")["results"][:2]
    assert [row["url"] for row in given] == [row["url"] for row in rows]


def test_the_plain_text_gives_one_line_for_each_result(web: FakeWeb) -> None:
    """The text names the region, the failed engines and the suggestions."""
    body = recorded("region")
    body["unresponsive_engines"] = [["duckduckgo", "access denied"]]
    web.add(SEARCH, changed(body, "google cse", "yahoo"))

    lines = lmt("大予言", "--region", "jp", "--limit", "2").stdout.splitlines()

    first = body["results"][0]
    assert lines[0] == "2 results for '大予言' in the region jp (ja-JP):"
    assert lines[1] == "No answer from: duckduckgo (access denied)."
    assert lines[2] == f"Suggestions: {' | '.join(body['suggestions'])}"
    engines = ", ".join(first["engines"])
    assert lines[3] == f"{first['title']} | {first['url']} | {engines}"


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
