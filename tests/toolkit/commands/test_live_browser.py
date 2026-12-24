"""`lmt browser` with 15 pages that refuse or need a browser. A person starts it.

The result is a count and not a gate: a site can change its answer on each day.
A page with no error can still be a sign-in wall or an error page of the site.
"""

import json
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

pytestmark = pytest.mark.live

PAGES = {
    "Filmot, search": "https://filmot.com/search/lost%20media/1",
    "Discogs, release": "https://www.discogs.com/release/249504",
    "Discogs, search": "https://www.discogs.com/search/?q=nirvana&type=all",
    "IMDb, title": "https://www.imdb.com/title/tt0111161/",
    "Lost Media Wiki, page": "https://lostmediawiki.com/Home",
    "Lost Media Wiki, forum": "https://forums.lostmediawiki.com/",
    "Fandom, search": "https://lostmedia.fandom.com/wiki/Special:Search?query=pilot",
    "Rate Your Music, search": "https://rateyourmusic.com/search?searchterm=nirvana",
    "WhoSampled, search": "https://www.whosampled.com/search/?q=nirvana",
    "WorldCat, search": "https://search.worldcat.org/search?q=lost+film",
    "eBay, search": "https://www.ebay.com/sch/i.html?_nkw=vhs+commercials",
    "Bilibili, search": "https://search.bilibili.com/all?keyword=cm",
    "Niconico, search": "https://www.nicovideo.jp/search/cm",
    "TV Tropes, article": "https://tvtropes.org/pmwiki/pmwiki.php/Main/MissingEpisode",
    "Dailymotion, search": "https://www.dailymotion.com/search/pilot/videos",
}
CODES = {None, "not_a_page", "page_refused", "page_failed"}


def test_count_the_pages_that_open(capsys: pytest.CaptureFixture[str]) -> None:
    """Print one line for each page: its error, its status and its characters.

    A person reads the files, because only the text tells if the page has its content.
    """
    rows = []
    for name, url in PAGES.items():
        result = CliRunner().invoke(main, ["browser", url, "--screenshot", "--json"])
        envelope = json.loads(result.stdout)
        code = (envelope["error"] or {}).get("code")
        rows.append((name, code, envelope["result"] or {}))
    opened = sum(code is None for _name, code, _page in rows)
    with capsys.disabled():
        click.echo(
            f"\n{opened} of {len(rows)} pages gave no error. "
            f"Files: {Path.cwd() / 'files'}"
        )
        for name, code, page in rows:
            counts = f"status {page.get('status')}, {page.get('characters')} characters"
            click.echo(f"{code or 'opened':<13} {name}: {counts}")

    assert {code for _name, code, _page in rows} <= CODES
