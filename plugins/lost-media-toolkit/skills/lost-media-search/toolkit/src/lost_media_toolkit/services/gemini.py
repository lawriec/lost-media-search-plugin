"""The model service of `lmt ask` and `lmt transcribe`."""

from collections.abc import Callable

from lost_media_toolkit.client import terminal
from lost_media_toolkit.models import config
from lost_media_toolkit.models.results import Check, sentence


def check_key() -> Check:
    """Check that GEMINI_API_KEY is set, and warn when GOOGLE_API_KEY is also set."""
    if config.google_key_is_set():
        terminal.warn(
            "GOOGLE_API_KEY is also set. The toolkit uses only GEMINI_API_KEY."
        )
    if config.gemini_key() is None:
        detail = "GEMINI_API_KEY is not set. ask and transcribe need it."
        return Check("Gemini key", "fail", detail, sentence(config.KEY_REMEDY))
    return Check("Gemini key", "ok", "GEMINI_API_KEY is set.")


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the key and of the model for `lmt doctor`."""
    return [check_key]
