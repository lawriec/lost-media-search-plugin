"""The command `lmt doctor`: one real call for each tool and service.

Each command module gives its own checks through its function `doctor_checks`.
"""

import shutil
import subprocess
from collections.abc import Callable

import imageio_ffmpeg

from lost_media_toolkit import archives, config, gemini, output, searxng, state, torrent
from lost_media_toolkit.errors import Partial, SetupMissingError
from lost_media_toolkit.output import Check

UV_REMEDY = "Install uv with the command on https://docs.astral.sh/uv/."
FFMPEG_REMEDY = (
    "This platform has no imageio-ffmpeg wheel. Tell the maintainer the platform."
)


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:]


def check_state_folder() -> Check:
    """Write and delete a file in the state folder."""
    try:
        folder = state.check_writable()
    except SetupMissingError as error:
        return Check("state folder", "fail", error.message, _sentence(error.next_step))
    return Check("state folder", "ok", str(folder))


def check_uv() -> Check:
    """Find uv on PATH. The toolkit needs it to start SearXNG, yt-dlp and ia."""
    uv = shutil.which("uv")
    if uv is None:
        return Check("uv", "fail", "uv is not on PATH.", UV_REMEDY)
    return Check("uv", "ok", uv)


def check_ffmpeg() -> Check:
    """Run `ffmpeg -version` with the ffmpeg of imageio-ffmpeg."""
    try:
        version = imageio_ffmpeg.get_ffmpeg_version()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        return Check("ffmpeg", "fail", f"ffmpeg does not run: {error}", FFMPEG_REMEDY)
    return Check("ffmpeg", "ok", f"ffmpeg {version}")


def check_key() -> Check:
    """Check that GEMINI_API_KEY is set, and warn when GOOGLE_API_KEY is also set."""
    if config.google_key_is_set():
        output.warn("GOOGLE_API_KEY is also set. The toolkit uses only GEMINI_API_KEY.")
    if config.gemini_key() is None:
        detail = "GEMINI_API_KEY is not set. ask and transcribe need it."
        return Check("Gemini key", "fail", detail, _sentence(config.KEY_REMEDY))
    return Check("Gemini key", "ok", "GEMINI_API_KEY is set.")


def checks() -> list[Callable[[], Check]]:
    """Give each check in the order of the report."""
    return [
        check_state_folder,
        check_uv,
        check_ffmpeg,
        *searxng.doctor_checks(),
        *archives.doctor_checks(),
        check_key,
        *gemini.doctor_checks(),
        *torrent.doctor_checks(),
    ]


def run_checks() -> list[Check]:
    """Run each check. A failure does not stop the next check."""
    return [check() for check in checks()]


def _line(check: Check) -> str:
    line = f"{check.state:<5} {check.name}: {check.detail}"
    return f"{line}\n      remedy: {check.remedy}" if check.remedy else line


@output.command("doctor")
def doctor() -> output.Result:
    """Check each tool and service with one real call, and give each remedy."""
    results = run_checks()
    data: dict[str, object] = {"checks": [check.as_dict() for check in results]}
    text = "\n".join(_line(check) for check in results)
    failed = [check.name for check in results if check.state == "fail"]
    if failed:
        message = f"{len(failed)} of {len(results)} checks failed: {', '.join(failed)}."
        raise SetupMissingError(
            message,
            not_done="the toolkit is not ready for each command.",
            next_step="do the remedy of each failed check, "
            "then run 'lmt doctor' again.",
            code="checks_failed",
            partial=Partial(result=data, text=text),
        )
    return output.Result(
        summary=f"each of the {len(results)} checks passed or was skipped",
        text=text,
        data=data,
    )
