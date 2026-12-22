"""The regions of `lmt search`: the language, and the process with its proxy."""

import pytest
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)

from tests.toolkit.commands.test_search import (
    CONFIG,
    DEAD_PROXY,
    QUERY,
    SEARCH,
    changed,
    envelope_of,
    error_of,
    lmt,
    programs,
    refused,
    web,
)
from tests.toolkit.fake_searxng import FakePrograms, settings_of
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer

__all__ = ("programs", "web")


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


def test_a_region_adds_its_own_engines(web: FakeWeb) -> None:
    """They stand next to the engines that are on for each search."""
    web.add(CONFIG, answer("searxng/config"), answer("searxng/config"))
    web.add(SEARCH, *(answer("searxng/region") for _ in range(3)))

    lmt("둘리", "--region", "kr")
    lmt("둘리", "--region", "kr", "--category", "images")
    lmt("둘리", "--region", "kr", "--engines", "yahoo")

    general, images, named = (
        request.url.params["engines"].split(",") for request in web.to(SEARCH)
    )
    assert {"google cse", "yandex", "naver"} <= set(general)
    assert "naver images" not in general
    assert {"flickr", "naver images"} <= set(images)
    assert named == ["yahoo"]


def test_a_region_with_no_engine_for_the_category_adds_nothing(web: FakeWeb) -> None:
    """The region jp has an engine for images only."""
    web.add(SEARCH, answer("searxng/region"))

    lmt("大予言", "--region", "jp")

    assert "engines" not in web.to(SEARCH)[0].url.params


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


def test_a_proxy_that_gave_an_answer_is_not_the_cause(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The small index answered through the proxy, so the proxy works."""
    monkeypatch.setenv("LMT_PROXY_US", DEAD_PROXY)
    names = ("duckduckgo", "google cse", "qwant", "yahoo", "yandex")
    body = refused(*names, reason="HTTP connection error")
    web.add(SEARCH, changed(body, "wiby"))

    error = error_of(QUERY, "--region", "us", exit_code=ServiceFailedError.exit_code)

    assert error["code"] == "engines_failed"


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
