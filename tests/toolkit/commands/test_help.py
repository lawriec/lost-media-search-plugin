"""The help of each command documents its options, its result and its limits."""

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
        ("commoncrawl", "crawls_failed and crawls_not_searched"),
        ("commoncrawl", "such as CC-MAIN-2016-50"),
        ("commoncrawl", "does not go with --from and --to"),
        ("commoncrawl", "truncated is true"),
        ("commoncrawl", "domain adds its subdomains"),
        ("search", "asks the search engines"),
        ("search", "adds the engines of the region"),
        ("search", "does not translate the query"),
        ("search", "does not go with --category"),
        ("search", "--engines 'google cse,yahoo'"),
        ("search", "unresponsive_engines"),
        ("search", "empty_engines"),
        ("search", "suggestions"),
        ("search", "LMT_CONTACT"),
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
