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
        ("wayback", "with no http:// and no www."),
        ("wayback", "4 to 14 digits, from YYYY to YYYYMMDDhhmmss"),
        ("wayback", "timestamp, original, mimetype, statuscode, digest and length"),
        ("wayback", "adds the playback_url of each capture"),
        ("wayback", "gives resume_key"),
        ("wayback", "warc/revisit means that the content did not change"),
        ("wayback", "domain adds its subdomains"),
        ("wayback", "urlkey gives the first capture of each URL"),
        ("wayback", "digest gives one capture for each change of the content"),
        ("wayback", "with no toolbar of the archive"),
        ("wayback", "follows a redirect capture"),
        ("wayback", "A warning gives the distance"),
        ("wayback", "also of a warc/revisit capture"),
        ("wayback", "waits between its requests, also when several copies run"),
        ("wayback", "site_excluded"),
        ("commoncrawl", "one or more requests for each crawl"),
        ("commoncrawl", "a year has up to 12 crawls"),
        ("commoncrawl", "crawls_failed and crawls_not_searched"),
        ("commoncrawl", "does not go with --from and --to"),
        ("commoncrawl", "truncated is true"),
        ("commoncrawl", "domain adds its subdomains"),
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
    result = CliRunner().invoke(main, ["commoncrawl", "--help"], terminal_width=80)
    assert "CC-MAIN-2016-50" in result.output
