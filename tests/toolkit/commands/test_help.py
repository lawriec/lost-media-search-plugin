"""The help of the commands holds the facts that the skill leaves to it."""

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main


def help_of(command: str) -> str:
    """Give the help of a command, on wide lines that cut no word at a hyphen."""
    args = [*command.split(), "--help"]
    result = CliRunner().invoke(main, args, terminal_width=1000)
    assert result.exit_code == 0
    return " ".join(result.output.split())


@pytest.mark.parametrize(
    ("command", "fact"),
    [
        ("archive", "with no http:// and no www."),
        ("archive", "4 to 14 digits, from YYYY to YYYYMMDDhhmmss"),
        ("archive", "excluded (the Wayback Machine hides the site)"),
        ("archive", "later, too_large, refused, failed or no_language"),
        ("archive", "site_excluded (use --in commoncrawl)"),
        ("archive", "resume_not_found"),
        ("archive", "No capture is not an error"),
        ("archive list", "status, digest and record_size"),
        ("archive list", "adds playback_url"),
        ("archive list", "warc/revisit means that the content did not change"),
        ("archive list", "gives resume_key"),
        ("archive list", "domain adds its subdomains"),
        ("archive list", "urlkey gives the first capture of each address"),
        ("archive list", "digest gives one capture for each content"),
        ("archive list", "the command for the next part"),
        ("archive list", "one crawl of each year with no period"),
        ("archive list", "Crawls before 2018-34 do not have it"),
        ("archive summary", "give a path as the URL"),
        ("archive changes", "each capture and each full difference in files/"),
        ("archive get", "only when the Wayback Machine has no capture"),
        ("archive summary", "a sample of one crawl for each year"),
        ("archive changes", "longest_gap"),
        ("archive get", "truncated is true"),
        ("archive get", "For a redirect capture"),
        ("archive get", "A warning gives the distance"),
        ("archive get", "Write the original bytes"),
        ("archive crawls", "the ID and the period"),
        ("browser", "for an app that has no browser"),
        ("browser", "a browser of the harness refused"),
        ("browser", "The text of a frame is not in the file"),
        ("browser", "page_refused"),
        ("browser", "not_a_page"),
        ("browser", "browser_not_started"),
        ("search", "Put QUERY in single quotation marks"),
        ("search", "the title, url, snippet, date and language of each page"),
        ("search", "at most 300 characters of each snippet"),
        ("search", "the page in url has the original"),
        ("search", "a weak preference and not a filter"),
        ("search", "does not translate the query"),
        ("search", "Each page is one more paid call"),
        ("search", "no_key: use the web search of the harness"),
        ("search", "kagi_limit"),
        ("search", "cost_limit"),
        ("search", "oocities.org, geocities.ws"),
        ("cost", "lmt search"),
        ("wiki", "a language part when it has one"),
        ("wiki", "wiki is the host that answered"),
        ("wiki", "it is null at the end"),
        ("wiki", "title_search_off (use --prefix)"),
        ("wiki", "wiki_error (the message has the error of the wiki)"),
        ("wiki search", "found_as is an old title"),
        ("wiki search", "total is the number of all pages that fit"),
        ("wiki search", "Fandom gives no snippets and no total"),
        ("wiki search", "6 a file and 14 a category"),
        ("wiki page", "redirected_from has the old title"),
        ("wiki page", "one request reads 50 of them"),
        ("wiki page", "0 is the text before the first heading"),
        ("wiki page", "Fandom does not have it"),
        ("wiki history", "difference in bytes to the revision before"),
        ("wiki history", "does not follow a redirect"),
        ("wiki log", "moved_to, the new title"),
        ("wiki page", "not_read has the titles after an error"),
        ("wiki item", "the original title or name first"),
        ("wiki log", "The comment of a deletion gives its reason"),
        ("wiki category", "14 is a category in this category"),
        ("wiki item", "at most 5 items"),
        ("wiki item", "VIAF, IMDb and MusicBrainz"),
        ("captions", "json3"),
        ("captions", "in files/"),
        ("find-clip", "Give a clip of 10 to 30 seconds"),
        ("find-clip", "at (in seconds), time, score, speed and verdict"),
        ("find-clip", "match for a score of 0.25 or more, weak from 0.12"),
        ("find-clip", "the clip plays 4% faster than the recording"),
        ("find-clip", "no_sound"),
        ("find-clip", "not_media"),
        ("game-names", "does not run it"),
        ("game-names", "whose end is missing"),
        ("game-names", "FWS, CWS or ZWS"),
        ("game-names", "more than 200 MB"),
        ("game-names", "address or file"),
        ("torrent search", "no peer sees the IP address"),
        ("torrent search", "piratebay, bt4g, bitsearch, nyaa (Japanese media)"),
        ("torrent search", "the names of the files inside a torrent"),
        ("torrent search", "at most the first five that match"),
        ("torrent search", "only its first page, which is 15 to 100 torrents"),
        ("torrent search", "size (in bytes), file_count, seeders, leechers, date"),
        ("torrent search", "not the date of the media"),
        ("torrent search", "no proof of a live torrent"),
        ("torrent search", "the address of the .torrent file"),
        ("torrent search", "Give magnet to lmt torrent info with no change"),
        ("torrent search", "ok, empty, refused or failed"),
        ("torrent search", "indexes_failed"),
        ("torrent info", "magnet:?xt=urn:btih:"),
        ("torrent info", "index (from 0), path, size and flag"),
        ("torrent info", "no_metadata"),
        ("torrent info", "for a .torrent file it is always true"),
        ("torrent info", "advice only"),
        ("torrent info", "archive_item"),
        ("torrent info", "private"),
        ("torrent info", "unsafe path"),
        ("torrent info", "double extension"),
        ("torrent get", "that lmt torrent info gives"),
        ("torrent get", "too_large"),
        ("torrent get", "no_peers"),
        ("torrent get", "invalid_index"),
        ("torrent get", "use_http"),
        ("torrent get", "continues the download"),
        ("torrent get", ".lmt-torrent.json"),
    ],
)
def test_the_help_gives_the_fact(command: str, fact: str) -> None:
    """The skill does not repeat the help, so the help holds each of these facts."""
    assert fact in help_of(command)


def test_the_help_does_not_break_the_id_of_a_crawl() -> None:
    """A reader copies the ID, and a line break at a hyphen puts a space in it."""
    result = CliRunner().invoke(main, ["archive", "list", "--help"], terminal_width=80)
    assert "CC-MAIN-2016-50" in result.output
