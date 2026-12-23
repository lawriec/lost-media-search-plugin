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
        ("search", "asks the search engines"),
        ("search", "Put QUERY in single quotation marks"),
        ("search", "the title, the url, the content and the engines of each result"),
        ("search", "ar, at, au, br, ca, ch"),
        ("search", "adds the engines of the region"),
        ("search", "does not translate the query"),
        ("search", "does not go with --category"),
        ("search", "--engines 'google cse,yahoo'"),
        ("search", "unresponsive_engines"),
        ("search", "empty_engines"),
        ("search", "suggestions"),
        ("search", "LMT_CONTACT can hold an e-mail address or a web page"),
        ("search", "it goes to these and to some other engines"),
        ("search", "LMT_PROXY_JP"),
        ("search", "socks5h://user:password@host:port"),
        ("search", "magnet"),
        ("captions", "json3"),
        ("captions", "in files/"),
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
