"""The commands `lmt wayback` and `lmt commoncrawl`."""

from tests.test_cli import assert_not_built


def test_wayback_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("wayback", "example.com", "--from", "2005", "--match", "prefix")


def test_commoncrawl_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built(
        "commoncrawl", "example.com", "--crawl", "CC-MAIN-2008-2009", "--get", "2009"
    )
