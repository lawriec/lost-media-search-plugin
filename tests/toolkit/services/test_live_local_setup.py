"""The doctor checks of the tools, with one real call each."""

from collections.abc import Callable

import pytest
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import local_setup

pytestmark = pytest.mark.live


@pytest.mark.parametrize(
    ("check", "start"),
    [
        (local_setup.check_uv, "uv "),
        (local_setup.check_ffmpeg, "ffmpeg "),
        (local_setup.check_yt_dlp, "yt-dlp 20"),
        (local_setup.check_ia, "ia "),
    ],
)
def test_each_tool_answers_its_version(check: Callable[[], Check], start: str) -> None:
    """uv, ffmpeg, and yt-dlp and ia through uvx, each give a version."""
    result = check()

    assert result.state == "ok", result
    assert result.detail.startswith(start)


def test_youtube_answers_or_asks_for_a_sign_in() -> None:
    """YouTube asks for a sign-in when it does not trust the network address."""
    result = local_setup.check_youtube()

    assert result.state == "ok" or result.remedy == local_setup.SIGN_IN_REMEDY, result
