"""The command `lmt search`: the request, the result, the output and the errors."""

import json
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.commands.search import SHORT_SNIPPET, SHOWN_ROWS
from lost_media_toolkit.models.site_sets import SITE_SETS

from tests.toolkit.fake_web import FakeWeb, html_answer
from tests.toolkit.kagi_web import (
    KEY,
    QUERY,
    SEARCH,
    SERVICE,
    group,
    groups,
    run,
    saved,
    sent,
)
from tests.toolkit.model_web import error_of, investigation, lines_of, result_of
from tests.toolkit.recorded import answer

PRICE = 0.012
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
    """The filter can remove pages with no known date."""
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
        (("x before:2001-01-01",), ["can remove a page with no known date"]),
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
    assert "All of them, and the other lists, are in" in envelope["summary"]


def test_each_set_has_at_most_15_different_hosts() -> None:
    """The help lists the sets, and each host is a plain name in small letters."""
    for name, each in SITE_SETS.items():
        assert 0 < len(each.hosts) <= MAX_SITES, name
        assert len(set(each.hosts)) == len(each.hosts)
        assert all(host == host.lower() and "/" not in host for host in each.hosts)
