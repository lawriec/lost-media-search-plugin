"""The command `lmt search`: the request, the result, the output and the errors."""

import json
import shlex
from datetime import date, timedelta
from pathlib import Path

import httpx
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.commands.search import EXAMPLES, SHOWN_ROWS
from lost_media_toolkit.commands.search_text import SHORT_SNIPPET
from lost_media_toolkit.models.site_sets import SITE_SETS
from lost_media_toolkit.models.timestamps import seconds_of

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
    sent_all,
)
from tests.toolkit.model_web import error_of, investigation, lines_of, result_of
from tests.toolkit.recorded import answer, sent_body

PRICE = 0.012
MAX_SITES = 15
WIKIS = list(SITE_SETS["wikis"].hosts)
PARTS = (
    *("--site", "bbc.co.uk/programmes", "--site", "bbc.co.uk/sounds"),
    *("--site", "radiotimes.com", "--not-site", "radiotimes.com/tv/sci-fi"),
)
FILTERS = {
    "since": "2005",
    "until": "2010-06",
    "site": ["wikis", "a.org"],
    "not_site": ["b.org/c"],
    "filetype": "pdf",
}
NO_FILTERS = {
    "since": None,
    "until": None,
    "site": [],
    "not_site": [],
    "filetype": None,
}
FILTER_TEXT = {
    ("--site", "old-hosts"): ", on old-hosts",
    ("--site", "a.org"): ", on a.org",
    ("--to", "2001"): ", to 2001-12-31",
}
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
        (("--site", "wikis"), "lens", {"sites_included": WIKIS}),
        (
            ("--site", "wikis,tvtropes.org", "--site", "a.org/b"),
            "lens",
            {"sites_included": [*WIKIS, "a.org/b"]},
        ),
        (
            ("--site", "HTTPS://WWW.Reddit.com/r/LostMedia/"),
            "lens",
            {"sites_included": ["reddit.com/r/LostMedia"]},
        ),
        (
            ("--site", "web.archive.org/web/2005/http://a.org/b"),
            "lens",
            {"sites_included": ["web.archive.org/web/2005/http://a.org/b"]},
        ),
        (
            ("--not-site", "youtube.com", "--not-site", "old-hosts"),
            "lens",
            {"sites_excluded": ["youtube.com", *SITE_SETS["old-hosts"].hosts]},
        ),
        (("--filetype", ".PDF"), "lens", {"file_type": "pdf"}),
        (
            ("--from", "2005", "--to", "2010-06"),
            "filters",
            {"safe_search": False, "after": "2004-12-31", "before": "2010-07-01"},
        ),
        (
            ("--from", "0001", "--to", "99991231"),
            "filters",
            {"safe_search": False, "after": "0001-01-01", "before": "9999-12-31"},
        ),
    ],
)
def test_each_option_is_one_field_of_the_request(
    web: FakeWeb, args: tuple[str, ...], field: str, value: object
) -> None:
    """A filter for the full search goes out in the field that the service documents.

    The service leaves out the day of each date field, so the request asks for one
    day more on each side. The calendar ends at the years 1 and 9999.
    """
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
    assert {name: result[name] for name in ("query", "kind", "region")} == {
        "query": QUERY,
        "kind": kind,
        "region": None,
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
    assert result["results"][0]["duration"] == seconds_of(
        group("podcasts", "podcast")[0]["props"]["duration"]
    )


@pytest.mark.usefixtures("ledger")
def test_a_video_and_an_image_have_their_own_facts(web: FakeWeb) -> None:
    """The values come from `props` and from `image` of the answer."""
    web.add(SEARCH, answer("kagi/videos"), answer("kagi/images"))

    [video, *_] = result_of(run(QUERY, "--kind", "videos"))["results"]
    [image, *_] = result_of(run(QUERY, "--kind", "images"))["results"]

    props = group("videos", "video")[0]["props"]
    assert (video["duration"], video["channel"], video["views"]) == (
        seconds_of(props["duration"]),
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
    first = plain.splitlines()[0]
    assert f"and {len(videos)} videos and 1 archived page. The first 20 are" in first
    assert "and all 30 and the other lists are in " in first
    path = Path(first.rsplit(" are in ", 1)[1].removesuffix("."))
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
    sites = result_of(run(QUERY, "--site", "wikis"))
    page = result_of(run(QUERY, "--page", "2"))

    assert (region["region"], sites["site"], page["page"]) == (
        "JP",
        ["wikis"],
        2,
    )
    assert "ja" in {row["language"] for row in region["results"]}
    hosts = {httpx.URL(row["url"]).host for row in sites["results"]}
    assert all(host.endswith(SITE_SETS["wikis"].hosts) for host in hosts)
    first = {row["url"] for row in group("web", "search")}
    assert {row["url"] for row in page["results"]} - first


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("name", "args"),
    [
        ("period", ("--from", "2023", "--to", "2023")),
        ("site-part", PARTS),
        ("file-type", ("--filetype", "pdf")),
    ],
)
def test_the_recorded_request_of_each_filter_is_the_request_of_the_command(
    web: FakeWeb, name: str, args: tuple[str, ...]
) -> None:
    """So each recorded answer shows what the service does with these fields."""
    web.add(SEARCH, answer(f"kagi/{name}"))

    result = saved(json.loads(run(QUERY, *args).stdout))

    assert sent(web) == sent_body(f"kagi/{name}")
    recorded = [row["url"] for row in group(name, "search") if not _day_before(row)]
    assert [row["url"] for row in result["results"]] == recorded


def _day_before(row: dict) -> bool:
    """Tell if a recorded row is of the day before the recorded period."""
    return (row.get("time") or "").startswith("2022-12-31")


def test_the_service_obeys_the_recorded_filters() -> None:
    """The recorded answers show it: a period, parts of a site and a type of file.

    With the two hosts and no part, the service also gives other sections of the
    BBC, and the articles of the magazine in the section that this request removes.
    """
    days = [(row.get("time") or "")[:10] for row in group("period", "search")]
    urls = [httpx.URL(row["url"]) for row in group("site-part", "search")]
    files = [row["url"].lower() for row in group("file-type", "search")]

    assert all("2022-12-31" <= day <= "2023-12-31" for day in days if day)
    assert {"2023"} <= {day[:4] for day in days}
    paths = {url.host.removeprefix("www."): set() for url in urls}
    for url in urls:
        paths[url.host.removeprefix("www.")].add(url.path.split("/")[1])
    assert paths["bbc.co.uk"] == {"programmes", "sounds"}
    assert paths["radiotimes.com"]
    assert not any(url.path.startswith("/tv/sci-fi") for url in urls)
    assert sum(".pdf" in url for url in files) > len(files) / 2


@pytest.mark.usefixtures("ledger")
def test_the_first_day_of_a_period_is_complete(web: FakeWeb) -> None:
    """The request asks for the day before, and the command removes its rows.

    A row of another day stays, because the service can know a second date of its page.
    """
    web.add(SEARCH, answer("kagi/period"))
    rows = group("period", "search")
    recorded = [row["time"].removesuffix("T00:00:00Z") for row in rows]
    before = min(time[:10] for time in recorded if "T" in time)
    first = (date.fromisoformat(before) + timedelta(days=1)).isoformat()

    result = saved(json.loads(run(QUERY, "--from", first).stdout))

    dates = [row["date"] for row in result["results"]]
    assert dates == [time for time in recorded if time[:10] != before]
    assert len(dates) < len(recorded)
    assert min(dates) < before
    assert sent(web)["filters"]["after"] == before
    assert (result["since"], result["until"]) == (first, None)


@pytest.mark.usefixtures("ledger")
def test_a_row_with_no_date_stays_in_a_period(web: FakeWeb) -> None:
    """The command cannot tell if such a page is in the period."""
    web.add(SEARCH, answer("kagi/file-type"))
    times = (row.get("time") or "" for row in group("file-type", "search"))
    recorded = [time.removesuffix("T00:00:00Z") or None for time in times]

    result = saved(json.loads(run(QUERY, "--from", "2025").stdout))

    assert [row["date"] for row in result["results"]] == recorded
    assert None in recorded


@pytest.mark.usefixtures("ledger")
def test_the_filters_are_in_the_summary_and_in_the_result(web: FakeWeb) -> None:
    """The summary gives the first and the last day, and each site one time."""
    web.add(SEARCH, answer("kagi/web"), answer("kagi/web"))
    args = ("--from", "2005", "--to", "2010-06", "--site", "wikis,a.org")
    more = ("--not-site", "b.org/c", "--not-site", "b.org/c", "--filetype", "pdf")

    envelope = json.loads(run(QUERY, *args, "--site", "a.org", *more).stdout)
    plain = json.loads(run(QUERY).stdout)

    filters = "from 2005-01-01 to 2010-06-30, on wikis, a.org, not on b.org/c, of the"
    assert f"for '{QUERY}', {filters} type pdf." in envelope["summary"]
    assert envelope["result"] | FILTERS == envelope["result"]
    assert plain["result"] | NO_FILTERS == plain["result"]
    assert f"for '{QUERY}'." in plain["summary"]
    assert sent_all(web)[0]["lens"] == {
        "sites_included": [*WIKIS, "a.org"],
        "sites_excluded": ["b.org/c"],
        "file_type": "pdf",
    }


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

    start = "21 results for 'x'. The first 20 are here, and all 21 are in "
    assert lines[0].startswith(start)
    assert len(lines) == SHOWN_ROWS + 1
    text = Path(lines[0].removeprefix(start).removesuffix(".")).read_text("utf-8")
    start = "Page 0 | https://a.org/0 | 2026-03-13 | "
    assert lines[1].startswith(start)
    assert lines[1].endswith("…")
    assert len(lines[1]) <= len(start) + SHORT_SNIPPET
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
    rows = len(group("news", "news"))
    assert len(saved(envelope)["results"]) == rows
    # The file has no more rows than stdout, but it has the full snippets.
    note = f"{rows} results for '{QUERY}'. The full text is in {path}."
    assert envelope["summary"] == note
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
@pytest.mark.parametrize("args", [("--from", "2010"), ("--to", "2026-01")])
def test_a_period_gives_a_warning(web: FakeWeb, args: tuple[str, str]) -> None:
    """The filter can remove pages with no known date."""
    web.add(SEARCH, answer("kagi/web"), answer("kagi/web"))

    [warning] = json.loads(run("cat", *args).stdout)["warnings"]
    none = json.loads(run('"before:the" beginning').stdout)["warnings"]

    assert "no known date" in warning
    assert none == []


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("query", "option"),
    [("cat before:2010-01-01", "--to"), ("cat After:2026-01-01", "--from")],
)
def test_a_date_operator_goes_to_the_service_and_names_its_option(
    web: FakeWeb, query: str, option: str
) -> None:
    """The service does not document the operator, so the option is the safe way."""
    web.add(SEARCH, answer("kagi/web"))

    envelope = json.loads(run(query).stdout)

    undocumented, no_date = envelope["warnings"]
    assert "does not document" in undocumented
    assert f"Use {option} in its place" in undocumented
    assert "no known date" in no_date
    assert sent(web)["query"] == query
    assert envelope["result"]["results"]


@pytest.mark.usefixtures("ledger")
def test_each_example_of_the_help_is_a_command_that_works(web: FakeWeb) -> None:
    """A reader copies an example, so each one has only options that the command has."""
    text = CliRunner().invoke(main, ["search", "--help"]).stdout
    examples = [line.strip() for line in text.splitlines() if "  lmt search " in line]
    web.add(SEARCH, *(answer("kagi/web") for _ in examples))

    results = [CliRunner().invoke(main, shlex.split(line)[1:]) for line in examples]

    assert examples == list(EXAMPLES)
    assert [result.exit_code for result in results] == [0] * len(EXAMPLES)


@pytest.mark.usefixtures("ledger")
@pytest.mark.parametrize(
    ("args", "words"),
    [
        (('"no such phrase"',), ["these exact words"]),
        (("site:a.org x",), ["`lmt archive`"]),
        (("x", "--site", "old-hosts"), ["`lmt archive`"]),
        (("x", "--site", "a.org"), ["`lmt archive`"]),
        (("x before:2001-01-01",), ["can remove a page with no known date"]),
        (("x", "--to", "2001"), ["can remove a page with no known date"]),
        (("inurl:x",), ["make a very short list"]),
        (("intitle:x",), ["make a very short list"]),
        (("x", "--kind", "news"), ["Use --kind web"]),
        (("x", "--page", "3"), ["was the last one"]),
        (('"a b" site:c.org',), ["these exact words", "`lmt archive`"]),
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
    filters = FILTER_TEXT.get(args[1:], "")
    assert lines[:2] == [f"No results for '{args[0]}'{filters}.", "Possible causes:"]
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
    assert "6 videos. The other lists are in " in envelope["summary"]


def test_each_set_has_at_most_15_different_hosts() -> None:
    """The help lists the sets, and each host is a plain name in small letters."""
    for name, each in SITE_SETS.items():
        assert 0 < len(each.hosts) <= MAX_SITES, name
        assert len(set(each.hosts)) == len(each.hosts)
        assert all(host == host.lower() and "/" not in host for host in each.hosts)
