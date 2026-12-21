"""The command `lmt frame`."""

from tests.commands.test_cli import assert_not_built


def test_frame_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("frame", "film.mp4", "--at", "1:00,2:00", "--format", "jpg")
