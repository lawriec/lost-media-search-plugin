"""The commands `lmt ask` and `lmt transcribe`."""

from tests.commands.test_cli import assert_not_built


def test_ask_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built(
        "ask", "clip.mp4", "What is the title?", "--start", "1:00", "--high-detail"
    )


def test_transcribe_reads_its_options_and_is_not_built() -> None:
    """The command reads its options, then stops with the error "not built"."""
    assert_not_built("transcribe", "clip.mp4", "--part-minutes", "5")
