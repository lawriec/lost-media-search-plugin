"""The isolation of each test from the machine and from other test runs."""

from pathlib import Path

from lost_media_toolkit import state


def test_each_test_has_its_own_state_folder(tmp_path: Path) -> None:
    """Two test runs at the same time do not share locks, records or cache."""
    assert state.state_dir().is_relative_to(tmp_path)
