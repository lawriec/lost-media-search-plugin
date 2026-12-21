"""The doctor checks of the tools, with one real call each."""

from collections.abc import Callable

import pytest
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import machine

pytestmark = pytest.mark.live


@pytest.mark.parametrize(
    ("check", "start"),
    [
        (machine.check_uv, "uv "),
        (machine.check_ffmpeg, "ffmpeg "),
        (machine.check_yt_dlp, "yt-dlp 20"),
        (machine.check_ia, "ia "),
    ],
)
def test_each_tool_answers_its_version(check: Callable[[], Check], start: str) -> None:
    """uv, ffmpeg, and yt-dlp and ia through uvx, each give a version."""
    result = check()

    assert result.state == "ok", result
    assert result.detail.startswith(start)
