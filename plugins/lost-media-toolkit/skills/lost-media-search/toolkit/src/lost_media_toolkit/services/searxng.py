"""The SearXNG processes of the toolkit, and the proxy check."""

from collections.abc import Callable

from lost_media_toolkit.models.results import Check


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of SearXNG and of each region proxy for `lmt doctor`."""
    return []
