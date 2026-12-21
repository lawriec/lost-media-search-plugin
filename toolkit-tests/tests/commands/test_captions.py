"""The command `lmt captions`."""

from pathlib import Path

from tests.commands.test_cli import assert_not_built


def test_captions_reads_a_file_that_exists_and_is_not_built(tmp_path: Path) -> None:
    """With a file that exists, the command reads its options and is not built."""
    captions = tmp_path / "clip.en.json3"
    captions.write_text("{}", encoding="utf-8")

    assert_not_built("captions", str(captions))
