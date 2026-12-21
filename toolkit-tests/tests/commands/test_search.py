"""The command `lmt search`."""

from tests.commands.test_cli import assert_not_built


def test_search_reads_a_query_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("search", "lost media")


def test_search_stop_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("search", "--stop")
