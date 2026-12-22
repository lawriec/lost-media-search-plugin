"""The task that asks each search engine of SearXNG one time."""

from datetime import date
from pathlib import Path

import httpx
import pytest

from tests.toolkit import survey
from tests.toolkit.fake_searxng import FakePrograms
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer, json_of
from tests.toolkit.services.test_searxng_server import ARCHIVE, source_archive

CONFIG = "127.0.0.1/config"
SEARCH = "127.0.0.1/search"
DAY = date(2026, 12, 22)
SETTINGS = """
engines:
  - {name: yahoo, engine: yahoo}
  - {name: qwant, engine: qwant, disabled: true}
  - {name: old web, engine: xpath, inactive: true}
  - {name: mojeek, engine: mojeek, inactive: true}
  - {name: paid, engine: paid, inactive: true}
  - {name: paid too, engine: xpath, about: {require_api_key: true}}
  - {name: torznab eztv, engine: torznab, inactive: true}
  - {name: ina, engine: ina, inactive: true}
"""
MODULES = {"paid": 'about = {\n    "require_api_key": True,\n}\n'}


def engines(**categories: list[str]) -> httpx.Response:
    """Give the list of engines of SearXNG, with only these engines.

    The test makes the list from the recorded one, so that it stays short.
    """
    body = json_of("searxng/config")
    assert isinstance(body, dict)
    form = body["engines"][0]
    names = {name.replace("_", " "): value for name, value in categories.items()}
    rows = [
        {**form, "name": name, "categories": value, "enabled": name == "yahoo"}
        for name, value in names.items()
    ]
    return json_answer({**body, "engines": rows})


@pytest.fixture(autouse=True)
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with a small SearXNG of three engines and the map."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    files = {f"searx/engines/{name}.py": text for name, text in MODULES.items()}
    web.add(ARCHIVE, source_archive(**{"searx/settings.yml": SETTINGS, **files}))
    listed = {"yahoo": ["general", "web"], "qwant": ["general"]}
    web.add(CONFIG, engines(**listed))
    web.add(CONFIG, engines(**listed, old_web=["blogs", "videos"], map=["map"]))
    return web


def test_the_survey_asks_each_engine_one_time(
    web: FakeWeb, programs: FakePrograms
) -> None:
    """Each engine gets one query alone, and an engine of the map gets none."""
    names = ("general", "refused", "empty")
    web.add(SEARCH, *(answer(f"searxng/{name}") for name in names))

    survey.main([], today=DAY)

    sent = [dict(request.url.params) for request in web.to(SEARCH)]
    assert [each["engines"] for each in sent] == ["yahoo", "qwant", "old web"]
    assert all("categories" not in each for each in sent)
    assert programs.alive == set()


def test_the_survey_loads_each_engine_that_it_can_ask(
    web: FakeWeb, programs: FakePrograms
) -> None:
    """An engine with a key, a captcha or a server of its own stays off."""
    names = ("general", "refused", "empty")
    web.add(SEARCH, *(answer(f"searxng/{name}") for name in names))

    survey.main([], today=DAY)

    asked = programs.settings[-1]
    assert {each["name"]: each["inactive"] for each in asked["engines"]} == {
        "yahoo": False,
        "qwant": False,
        "old web": False,
        "mojeek": True,
        "paid": True,
        "paid too": True,
        "torznab eztv": True,
        "ina": False,
    }
    limits = {each["timeout"] for each in asked["engines"]}
    assert limits == {survey.TIME_LIMIT}
    assert asked["outgoing"]["max_request_timeout"] == survey.TIME_LIMIT


def test_the_survey_asks_an_engine_with_the_settings_of_the_search(
    web: FakeWeb, programs: FakePrograms
) -> None:
    """The search replaces the engine of SearXNG for INA with its own."""
    web.add(SEARCH, *(answer("searxng/empty") for _ in range(3)))

    survey.main([], today=DAY)

    engines = {engine["name"]: engine for engine in programs.settings[1]["engines"]}
    assert engines["ina"]["engine"] == "xpath"
    assert engines["ina"]["inactive"] is False


def test_the_table_gives_the_regions_of_an_engine(web: FakeWeb) -> None:
    """Such an engine is on only with `--region`."""
    web.routes[CONFIG] = [engines(naver=["general"], baidu=["general"])] * 2
    web.add(SEARCH, *(answer("searxng/empty") for _ in range(2)))

    survey.main(["survey.md"], today=DAY)

    text = Path("survey.md").read_text(encoding="utf-8")
    assert "| naver | general | kr |" in text
    assert "| baidu | general | cn, hk, tw |" in text


def test_the_table_tells_what_each_engine_did(
    web: FakeWeb, capsys: pytest.CaptureFixture[str]
) -> None:
    """The file has the results, the refusals and the engines with no request.

    The test makes the answer with the error by hand, because an engine fails
    only at times.
    """
    refused = json_of("searxng/refused")
    assert isinstance(refused, dict)
    failed = {**refused, "unresponsive_engines": [["old web", "timeout"]]}
    web.add(SEARCH, answer("searxng/general"), answer("searxng/refused"))
    web.add(SEARCH, json_answer(failed))

    survey.main(["survey.md"], today=DAY)

    text = Path("survey.md").read_text(encoding="utf-8")
    lines = [[cell.strip() for cell in line.split("|")] for line in text.splitlines()]
    rows = {line[1]: line[2:-1] for line in lines if len(line) > len("| - |")}
    general = json_of("searxng/general")
    assert isinstance(general, dict)
    count = str(len(general["results"]))
    yahoo = rows["yahoo"]
    assert yahoo[:4] == ["general", "yes", "answers", count]
    assert 0 < int(yahoo[4]) <= int(count)
    assert yahoo[6] == general["results"][0]["title"].replace("|", "/")
    assert rows["qwant"][:3] == ["general", "no", "refuses: access denied"]
    assert rows["old web"][:3] == ["videos", "no", "error: timeout"]
    assert "2026-12-22" in text
    assert "survey.md" in capsys.readouterr().out


def test_an_engine_of_no_category_of_the_search_is_not_on(web: FakeWeb) -> None:
    """SearXNG asks the engine in a category that `lmt search` does not have."""
    web.routes[CONFIG] = [engines(yahoo=["social media"])] * 2
    web.add(SEARCH, answer("searxng/empty"))

    survey.main(["survey.md"], today=DAY)

    text = Path("survey.md").read_text(encoding="utf-8")
    assert "| yahoo | social media | no |" in text


def test_a_failure_does_not_lose_the_other_rows(web: FakeWeb) -> None:
    """The survey takes minutes, so one bad answer must not end it."""
    web.add(SEARCH, answer("searxng/general"), httpx.Response(404))
    web.add(SEARCH, answer("searxng/empty"))

    survey.main(["survey.md"], today=DAY)

    text = Path("survey.md").read_text(encoding="utf-8")
    assert "| yahoo | general | yes | answers |" in text
    assert "| qwant | general | no | error: " in text
    assert "| old web | videos | no |" in text


def test_an_engine_that_searxng_did_not_ask_is_in_the_table(web: FakeWeb) -> None:
    """The engine tineye needs the address of a picture, so SearXNG leaves it out."""
    web.add(SEARCH, *(answer("searxng/left_out") for _ in range(3)))

    survey.main([], today=DAY)

    (path,) = Path().glob("*.md")
    assert path.name == "survey-search-engines-2026-12-22.md"
    assert "| qwant | general | no | not asked |" in path.read_text(encoding="utf-8")
