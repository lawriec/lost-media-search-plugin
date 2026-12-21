"""The facts of one media file: its length and its streams."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Media:
    """What a media file holds. `duration` is None when the file does not say it."""

    duration: float | None
    has_video: bool
    has_audio: bool
