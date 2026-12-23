"""The command `lmt search`: the request, the result, the output and the errors."""

import json
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.commands.search import SHORT_SNIPPET, SHOWN_ROWS
from lost_media_toolkit.models.site_sets import SITE_SETS

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.model_web import error_of, investigation, lines_of, result_of
from tests.toolkit.recorded import answer, json_of

SEARCH = "kagi.com/api/v1/search"
KEY = "s-123456789"
QUERY = "Doctor Who missing episodes"
PRICE = 0.012
USAGE, SETUP, SERVICE, LIMIT = 2, 3, 4, 5
TRIES = 5
MAX_SITES = 15
COMMON = {"title", "url", "snippet", "date", "language"}
VIDEO = COMMON | {"duration", "channel", "views"}


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web and a key."""
    monkeypatch.setenv("KAGI_API_KEY", KEY)
    return FakeWeb.install(monkeypatch, tmp_path / "state")


@pytest.fixture
def ledger(tmp_path: Path) -> Path:
    """Make the current folder an investigation folder, and give its ledger."""
    return investigation(tmp_path)


def run(*args: str) -> Result:
    """Run `lmt search` with --json."""
    return CliRunner().invoke(main, ["search", *args, "--json"])


def sent(web: FakeWeb) -> dict:
    """Give the body of the one request."""
    [request] = web.to(SEARCH)
    return json.loads(request.content)


def group(name: str, key: str) -> list[dict]:
    """Give one group of a recorded answer."""
    data = json_of(f"kagi/{name}")
    assert isinstance(data, dict)
    return data["data"][key]


def groups(**rows: list[dict]) -> httpx.Response:
    """Give an answer with these groups, in the form of the recorded answers."""
    return json_answer({"meta": {}, "data": rows})


def failure(status: int, *messages: str, name: str = "errors") -> httpx.Response:
    """Give an error answer, made by hand in the form of the recorded errors."""
    errors = [{"code": "general.x", "message": message} for message in messages]
    return json_answer({"meta": {}, "data": None, name: errors}, status)


def saved(envelope: dict) -> dict:
    """Give the full result in the file that the envelope names."""
    [path] = envelope["files"]
    return json.loads(Path(path).read_text(encoding="utf-8"))


@pytest.mark.usefixtures("ledger")
def test_a_plain_search_sends_only_the_query_the_kind_and_safe_search_off(
    web: FakeWeb,
) -> None:
    """The default of the service also hides pages that are not adult pages."""
    web.add(SEARCH, answer("kagi/web"))

    result_of(run('"Clock Man" -clock (site:a.org OR site:b.org)'))

    assert sent(web) == {
        "query": '"Clock Man" -clock (site:a.org OR site:b.org)',
        "workflow": "search",
        "filters": {"safe_search": False},
    }
    [request] = web.requests
    assert request.method == "POST"
    assert request.headers["Authorization"] == f"Bearer {KEY}"
    assert web.paced == [("kagi.com", 0.6)]


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("args", "field", "value"),
    [
        (("--kind", "images"), "workflow", "images"),
        (("--region", "jp"), "filters", {"safe_search": False, "region": "JP"}),
        (("--page", "2"), "page", 2),
        (
            ("--sites", "wikis"),
            "lens",
            {"sites_included": list(SITE_SETS["wikis"].hosts)},
        ),
    ],
)
def test_each_option_is_one_field_of_the_request(
    web: FakeWeb, args: tuple[str, ...], field: str, value: object
) -> None:
    """An option is only for a thing that the query cannot say."""
    web.add(SEARCH, answer("kagi/empty"))

    result_of(run(QUERY, *args))

    assert sent(web)[field] == value


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("kind", "key", "channels", "fields"),
    [
        ("web", "search", None, COMMON),
        ("images", "image", None, COMMON - {"snippet"} | {"image"}),
        ("videos", "video", "video_creator", VIDEO),
        ("podcasts", "podcast", "podcast_creator", COMMON | {"duration"}),
        ("news", "news", None, COMMON),
    ],
)
def test_each_kind_gives_its_rows_with_their_fields(
    web: FakeWeb, kind: str, key: str, channels: str | None, fields: set[str]
) -> None:
    """The order is the order of the service, and the file has all rows."""
    web.add(SEARCH, answer(f"kagi/{kind}"))

    envelope = json.loads(run(QUERY, "--kind", kind).stdout)

    result = envelope["result"]
    rows = group(kind, key)
    assert [row["url"] for row in result["results"]] == [
        row["url"] for row in rows[:SHOWN_ROWS]
    ]
    assert [row["url"] for row in saved(envelope)["results"]] == [
        row["url"] for row in rows
    ]
    assert set(result["results"][0]) == fields
    urls = [row["url"] for row in group(kind, channels)] if channels else []
    assert [row["url"] for row in result["channels"]] == urls
    assert {name: result[name] for name in ("query", "kind", "region", "sites")} == {
        "query": QUERY,
        "kind": kind,
        "region": None,
        "sites": None,
    }
    assert (result["page"], result["service"]) == (1, "kagi")


@pytest.mark.usefixtures("ledger")
def test_the_shows_of_a_podcast_search_are_channels(web: FakeWeb) -> None:
    """The recorded answer has the shows in their own group."""
    web.add(SEARCH, answer("kagi/podcasts"))

    result = result_of(run(QUERY, "--kind", "podcasts"))

    shows = group("podcasts", "podcast_creator")
    assert [set(row) for row in result["channels"]] == [{"title", "url", "date"}] * len(
        shows
    )
    assert (
        result["results"][0]["duration"]
        == (group("podcasts", "podcast")[0]["props"]["duration"])
    )


@pytest.mark.usefixtures("ledger")
def test_a_video_and_an_image_have_their_own_facts(web: FakeWeb) -> None:
    """The values come from `props` and from `image` of the answer."""
    web.add(SEARCH, answer("kagi/videos"), answer("kagi/images"))

    [video, *_] = result_of(run(QUERY, "--kind", "videos"))["results"]
    [image, *_] = result_of(run(QUERY, "--kind", "images"))["results"]

    props = group("videos", "video")[0]["props"]
    assert (video["duration"], video["channel"], video["views"]) == (
        props["duration"],
        props["creator_name"],
        props["view_count"],
    )
    assert image["image"] == group("images", "image")[0]["image"]


@pytest.mark.usefixtures("ledger")
def test_the_videos_and_the_archived_pages_of_a_web_search_stay(web: FakeWeb) -> None:
    """The other groups go away: they are noise or an encyclopedia article.

    The group of archived pages is rare, so its row here is made by hand.
    """
    old = {"url": "https://web.archive.org/web/2003/http://a.org/", "title": "A page"}
    videos = group("web-page-2", "video")
    web.add(
        SEARCH,
        groups(
            search=group("web", "search"),
            video=videos,
            web_archive=[old],
            infobox=group("web", "infobox"),
        ),
        groups(
            search=group("web", "search"),
            video=videos,
            web_archive=[old],
            infobox=group("web", "infobox"),
        ),
    )

    envelope = json.loads(run(QUERY).stdout)
    plain = CliRunner().invoke(main, ["search", QUERY]).stdout

    result = envelope["result"]
    assert [row["url"] for row in result["archived"]] == [old["url"]]
    assert set(result["videos"][0]) == VIDEO
    assert len(result["videos"]) == len(videos)
    assert "infobox" not in result
    assert f"and {len(videos)} videos and 1 archived page:" in plain.splitlines()[0]
    path = Path(plain.rsplit(" are in ", 1)[1].strip().removesuffix("."))
    text = path.read_text(encoding="utf-8")
    assert f"\nArchived pages:\nA page | {old['url']}\n" in text
    assert "\nVideos:\n" in text


@pytest.mark.usefixtures("ledger")
def test_a_region_a_set_and_a_page_are_in_the_result(web: FakeWeb) -> None:
    """The answers are the recorded ones for the region, the set and page 2."""
    web.add(
        SEARCH, answer("kagi/region"), answer("kagi/sites"), answer("kagi/web-page-2")
    )

    region = result_of(run("黄金バット", "--region", "JP"))
    sites = result_of(run(QUERY, "--sites", "wikis"))
    page = result_of(run(QUERY, "--page", "2"))

    assert (region["region"], sites["sites"], page["page"]) == ("JP", "wikis", 2)
    assert "ja" in {row["language"] for row in region["results"]}
    hosts = {httpx.URL(row["url"]).host for row in sites["results"]}
    assert all(host.endswith(SITE_SETS["wikis"].hosts) for host in hosts)
    first = {row["url"] for row in group("web", "search")}
    assert {row["url"] for row in page["results"]} - first


@pytest.mark.usefixtures("ledger")
def test_a_title_and_a_snippet_have_no_html(web: FakeWeb) -> None:
    """A row can have no title, no snippet and no date, and it then has its address."""
    row = {
        "url": "https://a.org/",
        "title": "The <strong>Clock</strong> &amp; Man",
        "snippet": '<a href="https://b.org">It&#39;s</a> 1 &lt; 2\n\n...',
    }
    web.add(SEARCH, groups(search=[row, {"url": "https://c.org/"}]))

    [first, second] = result_of(run("x"))["results"]

    assert first["title"] == "The Clock & Man"
    assert first["snippet"] == "It's 1 < 2\n\n..."
    assert second == {
        "title": "https://c.org/",
        "url": "https://c.org/",
        "snippet": None,
        "date": None,
        "language": None,
    }


@pytest.mark.usefixtures("ledger")
def test_the_plain_text_has_one_line_for_each_of_the_first_20_rows(
    web: FakeWeb,
) -> None:
    """A long snippet is cut on stdout, and the file has all of it."""
    rows = [
        {
            "url": f"https://a.org/{n}",
            "title": f"Page\n{n}",
            "time": "2026-03-13T00:00:00Z",
            "snippet": "word " * 200,
        }
        for n in range(SHOWN_ROWS + 1)
    ]
    web.add(SEARCH, groups(search=rows), groups(search=rows))

    lines = CliRunner().invoke(main, ["search", "x"]).stdout.splitlines()
    envelope = json.loads(run("x").stdout)

    assert lines[0] == "21 results for 'x':"
    assert len(lines) == SHOWN_ROWS + 2
    start = "Page 0 | https://a.org/0 | 2026-03-13 | "
    assert lines[1].startswith(start)
    assert lines[1].endswith("…")
    assert len(lines[1]) <= len(start) + SHORT_SNIPPET
    assert lines[-1].startswith("These are 20 of 21 items. All of them are in ")
    text = Path(lines[-1].rsplit(" are in ", 1)[1].removesuffix(".")).read_text("utf-8")
    assert text.splitlines()[-1].endswith("word word")
    assert len(envelope["result"]["results"][0]["snippet"]) <= SHORT_SNIPPET
    assert saved(envelope)["results"][0]["snippet"] == ("word " * 200).strip()


def test_a_short_list_also_goes_to_a_file_in_the_folder_of_the_option(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The user paid for the list. The option also names the folder of the ledger."""
    ledger = investigation(tmp_path / "case")
    web.add(SEARCH, answer("kagi/news"))

    envelope = json.loads(
        run(QUERY, "--kind", "news", "--investigation", str(ledger.parent)).stdout
    )

    [path] = envelope["files"]
    assert Path(path).parent == ledger.parent / "files"
    assert len(saved(envelope)["results"]) == len(group("news", "news"))
    assert len(lines_of(ledger)) == 1


def test_a_search_writes_its_line_and_shows_no_cost(web: FakeWeb, ledger: Path) -> None:
    """An empty list is an answer, so it costs the same."""
    web.add(SEARCH, answer("kagi/web"), answer("kagi/empty"))

    full, empty = run(QUERY), run("x")

    for line in lines_of(ledger):
        assert line.pop("time")
        assert line == {
            "type": "call",
            "command": "search",
            "service": "kagi",
            "requests": 1,
            "price": {"request": PRICE},
            "usd": PRICE,
        }
    assert len(lines_of(ledger)) == len(web.requests)
    for result in (full, empty):
        assert not {"usd", "cost", "price"} & set(result_of(result))


def test_an_answer_that_is_not_readable_also_counts(web: FakeWeb, ledger: Path) -> None:
    """The service did the search, so it can take the money."""
    web.add(SEARCH, html_answer(200))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("not_json", SERVICE)
    assert "web search of the harness" in error["next"]
    assert len(lines_of(ledger)) == 1


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize("query", ["cat before:2010-01-01", "cat After:2026-01-01"])
def test_a_date_filter_gives_a_warning(web: FakeWeb, query: str) -> None:
    """The filter removes each page with no known date."""
    web.add(SEARCH, answer("kagi/web"), answer("kagi/web"))

    [warning] = json.loads(run(query).stdout)["warnings"]
    none = json.loads(run('"before:the" beginning').stdout)["warnings"]

    assert "no known date" in warning
    assert none == []


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("args", "words"),
    [
        (('"no such phrase"',), ["these exact words"]),
        (("site:a.org x",), ["`lmt wayback`"]),
        (("x", "--sites", "old-hosts"), ["`lmt wayback`"]),
        (("x before:2001-01-01",), ["removed each page with no known date"]),
        (("inurl:x",), ["make a very short list"]),
        (("intitle:x",), ["make a very short list"]),
        (("x", "--kind", "news"), ["Use --kind web"]),
        (("x", "--page", "3"), ["was the last one"]),
        (('"a b" site:c.org',), ["these exact words", "`lmt wayback`"]),
        (('x "" -site:a.org',), []),
    ],
)
def test_an_empty_list_names_the_causes_that_fit(
    web: FakeWeb, args: tuple[str, ...], words: list[str]
) -> None:
    """The service gives no reason, so the exit code is 0 and there is no file."""
    web.add(SEARCH, answer("kagi/empty"))

    result = CliRunner().invoke(main, ["search", *args])

    assert result.exit_code == 0
    lines = result.stdout.splitlines()
    assert lines[:2] == [f"No results for '{args[0]}'.", "Possible causes:"]
    assert len(lines) == len(words) + 3
    assert all(word in line for word, line in zip(words, lines[2:], strict=False))
    assert "does not prove that no page exists" in lines[-1]
    assert not Path("files").exists()


@pytest.mark.usefixtures("ledger")
def test_a_list_with_only_videos_goes_to_a_file(web: FakeWeb) -> None:
    """The main list is empty, and the paid rows stay."""
    web.add(SEARCH, groups(video=group("web-page-2", "video")))

    envelope = json.loads(run("x").stdout)

    assert envelope["result"]["results"] == []
    assert len(saved(envelope)["videos"]) == len(group("web-page-2", "video"))


def test_with_no_key_the_command_names_the_search_of_the_harness(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check of the key comes before the check of the folder."""
    monkeypatch.delenv("KAGI_API_KEY")

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("no_key", SETUP)
    assert "web search of the harness" in error["next"]
    assert "`lmt doctor`" in error["next"]
    assert web.requests == []


def test_outside_an_investigation_the_command_sends_nothing(web: FakeWeb) -> None:
    """The call would count against no limit."""
    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("no_investigation", USAGE)
    assert web.requests == []


def test_at_the_cost_limit_the_command_sends_nothing(
    web: FakeWeb, ledger: Path
) -> None:
    """Only this message gives the total, the limit and the cost of the call."""
    CliRunner().invoke(main, ["cost", "limit", "0.01"])

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("cost_limit", LIMIT)
    assert "this call costs about 0.012 USD" in error["message"]
    assert web.requests == []
    assert len(lines_of(ledger)) == 1


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("  ",), "no_query"),
        (("site:a.org cat", "--sites", "wikis"), "two_site_filters"),
        (("(SITE:a.org OR cat)", "--sites", "wikis"), "two_site_filters"),
    ],
)
def test_a_query_that_cannot_work_is_a_usage_error(
    web: FakeWeb, args: tuple[str, ...], code: str
) -> None:
    """The options come first, so this needs no key and no folder."""
    error = error_of(run(*args))

    assert (error["code"], error["exit"]) == (code, USAGE)
    assert web.requests == []


@pytest.mark.usefixtures("ledger")
def test_a_set_goes_with_a_site_that_the_query_removes(web: FakeWeb) -> None:
    """The service obeys the two together."""
    web.add(SEARCH, answer("kagi/sites"))

    result_of(run("cat -site:tvtropes.org", "--sites", "wikis"))

    assert sent(web)["query"] == "cat -site:tvtropes.org"


@pytest.mark.parametrize(
    ("args", "words"),
    [
        (("--region", "uk"), "the code of the United Kingdom is gb"),
        (("--region", "jpn"), "'jpn' is not a country code of two letters"),
        (("--region", "j1"), "'j1' is not a country code"),
        (("--region", "éa"), "'éa' is not a country code"),
        (("--page", "11"), "11"),
        (("--sites", "blogs"), "blogs"),
    ],
)
def test_a_bad_option_names_the_correct_form(
    web: FakeWeb, args: tuple[str, ...], words: str
) -> None:
    """The command sends nothing."""
    result = CliRunner().invoke(main, ["search", "x", *args])

    assert result.exit_code == USAGE
    assert words in " ".join(result.stderr.split())
    assert web.requests == []


REGION = "'ZZ' is not supported"
BAD_KEY = "Failed to verify"


@pytest.mark.parametrize(
    ("given", "code", "words"),
    [
        (answer("kagi/bad-region"), "bad_query", (REGION, "change the query")),
        (answer("kagi/bad-key"), "bad_key", (BAD_KEY, "search of the harness")),
        (
            failure(403, "No access from this IP."),
            "address_refused",
            ("No access from this IP.", "https://kagi.com/api/keys"),
        ),
        (failure(400, "One", "Two."), "bad_query", ("One Two.", "change")),
        (failure(400, "Old", name="error"), "bad_query", ("Old.", "change")),
        (failure(400), "bad_query", ("400 Bad Request.", "change")),
        (html_answer(401), "bad_key", ("401 Unauthorized.", "harness")),
        (json_answer([], 400), "bad_query", ("400 Bad Request.", "change")),
    ],
)
def test_each_refusal_has_its_error_and_writes_no_line(
    web: FakeWeb, ledger: Path, given: httpx.Response, code: str, words: tuple[str, str]
) -> None:
    """The document of the service calls the list `error`, and its answers `errors`."""
    web.add(SEARCH, given)

    error = error_of(run(QUERY))

    exits = {"bad_query": USAGE, "bad_key": SETUP, "address_refused": SERVICE}
    assert (error["code"], error["exit"]) == (code, exits[code])
    assert words[0] in error["message"]
    assert words[1] in error["next"]
    assert KEY not in json.dumps(error)
    assert lines_of(ledger) == []


def test_a_challenge_is_not_an_address_that_the_key_refuses(
    web: FakeWeb, ledger: Path
) -> None:
    """A challenge for a browser is made by hand, and no retry follows it."""
    web.add(SEARCH, httpx.Response(403, headers={"cf-mitigated": "challenge"}))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("http_status", SERVICE)
    assert "web search of the harness" in error["next"]
    assert lines_of(ledger) == []


def test_the_limit_of_the_service_gives_its_words_and_the_two_causes(
    web: FakeWeb, ledger: Path
) -> None:
    """The status is the same for the rate limit and for the spending cap."""
    web.add(SEARCH, *(failure(429, "Too many requests") for _ in range(TRIES)))

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == ("kagi_limit", LIMIT)
    assert "The service says: Too many requests." in error["message"]
    assert "rate limit or the spending cap" in error["message"]
    assert "https://kagi.com/api/billing" in error["next"]
    assert len(web.requests) == TRIES
    assert lines_of(ledger) == []


@pytest.mark.parametrize(
    ("given", "code"),
    [(failure(500, "Oops"), "http_status"), (httpx.ReadTimeout("slow"), "no_answer")],
)
def test_a_service_that_is_down_sends_the_agent_to_the_harness(
    web: FakeWeb, ledger: Path, given: httpx.Response | Exception, code: str
) -> None:
    """The command tries again first."""
    web.add(SEARCH, *[given] * TRIES)

    error = error_of(run(QUERY))

    assert (error["code"], error["exit"]) == (code, SERVICE)
    assert "web search of the harness" in error["next"]
    assert "try again later" in error["next"]
    assert len(web.requests) == TRIES
    assert lines_of(ledger) == []


def test_each_set_has_at_most_15_different_hosts() -> None:
    """The help lists the sets, and each host is a plain name in small letters."""
    for name, each in SITE_SETS.items():
        assert 0 < len(each.hosts) <= MAX_SITES, name
        assert len(set(each.hosts)) == len(each.hosts)
        assert all(host == host.lower() and "/" not in host for host in each.hosts)
