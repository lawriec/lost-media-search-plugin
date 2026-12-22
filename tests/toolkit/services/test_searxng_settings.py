"""The settings of SearXNG for lost media, in the file that its process reads."""

from pathlib import Path

import pytest
from lost_media_toolkit.services import searxng_server

from tests.toolkit.fake_searxng import FakePrograms, settings_of
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.services.test_searxng_server import ARCHIVE, PROXY, source_archive


@pytest.fixture(autouse=True)
def searxng(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Give a fake SearXNG, with no real process and no real download."""
    FakePrograms.install(monkeypatch)
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())


def test_the_settings_turn_on_the_engines_for_lost_media() -> None:
    """An engine that SearXNG does not load by default also gets `inactive`."""
    searxng_server.ensure("default", None)

    engines = {engine["name"]: engine for engine in settings_of("default")["engines"]}
    for name in ("yandex", "xprivo", "wiby", "bilibili", "nyaa", "flickr", "keenable"):
        assert (engines[name]["disabled"], engines[name]["inactive"]) == (False, False)
    for name in ("naver", "seznam", "sina"):
        assert (engines[name]["disabled"], engines[name]["inactive"]) == (True, False)


def test_an_engine_that_solves_a_captcha_does_not_load() -> None:
    """A captcha is a refusal, and SearXNG has code that solves some of them."""
    searxng_server.ensure("default", None)

    engines = {engine["name"]: engine for engine in settings_of("default")["engines"]}
    for name in ("startpage", "mojeek", "duckduckgo web", "magnific"):
        assert engines[name] == {"name": name, "inactive": True}


def test_a_slow_engine_gets_more_time_and_no_engine_gets_more() -> None:
    """A search waits for its slowest engine, so one limit holds for all."""
    searxng_server.ensure("default", None)
    searxng_server.ensure("jp", PROXY)

    limits = {"request_timeout": 8.0, "max_request_timeout": 8.0}
    assert settings_of("default")["outgoing"] == limits
    proxies = {"proxies": {"all://": [PROXY]}}
    assert settings_of("jp")["outgoing"] == {**limits, **proxies}


def test_no_plugin_loads() -> None:
    """One plugin removes a part of the address of an old forum.

    The list of the settings replaces the list of SearXNG.
    """
    searxng_server.ensure("default", None)

    assert settings_of("default")["plugins"] == {}
