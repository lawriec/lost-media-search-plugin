"""The commands `lmt torrent info` and `lmt torrent get`."""

from tests.test_cli import assert_not_built


def test_torrent_info_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("torrent", "info", "magnet:?xt=urn:btih:0")


def test_torrent_get_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("torrent", "get", "a.torrent", "--files", "0,2", "--dest", "out")
