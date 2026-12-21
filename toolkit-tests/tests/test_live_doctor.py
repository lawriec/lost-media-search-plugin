"""The doctor checks of the tools, with one real call each."""

from collections.abc import Callable

import pytest
from lost_media_toolkit import doctor
from lost_media_toolkit.output import Check

pytestmark = pytest.mark.live


@pytest.mark.parametrize(
    ("check", "start"),
    [
        (doctor.check_uv, "uv "),
        (doctor.check_ffmpeg, "ffmpeg "),
        (doctor.check_yt_dlp, "yt-dlp 20"),
        (doctor.check_ia, "ia "),
    ],
)
def test_each_tool_answers_its_version(check: Callable[[], Check], start: str) -> None:
    """uv, ffmpeg, and yt-dlp and ia through uvx, each give a version."""
    result = check()

    assert result.state == "ok", result
    assert result.detail.startswith(start)
