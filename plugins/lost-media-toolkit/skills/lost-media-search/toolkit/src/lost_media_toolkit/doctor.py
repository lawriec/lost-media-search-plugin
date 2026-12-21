"""The command `lmt doctor`: one real call for each tool and service.

Each command module gives its own checks through its function `doctor_checks`.
"""

from collections.abc import Callable

import imageio_ffmpeg

from lost_media_toolkit import (
    archives,
    config,
    gemini,
    output,
    process,
    searxng,
    state,
    torrent,
)
from lost_media_toolkit.errors import Partial, SetupMissingError, ToolkitError
from lost_media_toolkit.output import Check

UV_REMEDY = "Install uv with the command on https://docs.astral.sh/uv/."
PYPI_REMEDY = "Allow access to pypi.org."
VERSION_WAIT = 30.0
# The first call of uvx downloads the tool and its packages.
UVX_WAIT = 300.0
YT_DLP = ("uvx", "--from", "yt-dlp[default,deno,curl-cffi]", "yt-dlp", "--version")
IA = ("uvx", "--from", "internetarchive", "ia", "--version")
FFMPEG_REMEDY = (
    "Check that IMAGEIO_FFMPEG_EXE is not set to a bad path. "
    "If it is not set, tell the maintainer the platform: "
    "imageio-ffmpeg can have no ffmpeg for it."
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


def _first_line(text: str) -> str:
    return text.strip().splitlines()[0] if text.strip() else ""


def check_uv() -> Check:
    """Run `uv --version`. The toolkit needs uv to start SearXNG, yt-dlp and ia."""
    try:
        done = process.run(["uv", "--version"], timeout=VERSION_WAIT)
    except ToolkitError as error:
        return Check("uv", "fail", error.message, UV_REMEDY)
    return Check("uv", "ok", _first_line(done.stdout))


def check_ffmpeg() -> Check:
    """Run `ffmpeg -version` with the ffmpeg of imageio-ffmpeg."""
    try:
        done = process.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-version"], timeout=VERSION_WAIT
        )
    except ToolkitError as error:
        return Check(
            "ffmpeg", "fail", f"ffmpeg does not run: {error.message}", FFMPEG_REMEDY
        )
    except RuntimeError as error:
        return Check("ffmpeg", "fail", f"ffmpeg does not run: {error}", FFMPEG_REMEDY)
    version = _first_line(done.stdout).removeprefix("ffmpeg version ").split(" ")[0]
    return Check("ffmpeg", "ok", f"ffmpeg {version}")


def _uvx_tool(name: str, command: tuple[str, ...]) -> Check:
    try:
        done = process.run(command, timeout=UVX_WAIT)
    except ToolkitError as error:
        missing = isinstance(error, SetupMissingError)
        return Check(name, "fail", error.message, UV_REMEDY if missing else PYPI_REMEDY)
    return Check(name, "ok", f"{name} {_first_line(done.stdout)}")


def check_yt_dlp() -> Check:
    """Run `yt-dlp --version` through uvx, as the skill starts it."""
    return _uvx_tool("yt-dlp", YT_DLP)


def check_ia() -> Check:
    """Run `ia --version` through uvx, as the skill starts it."""
    return _uvx_tool("ia", IA)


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
        check_yt_dlp,
        check_ia,
        *searxng.doctor_checks(),
        *archives.doctor_checks(),
        check_key,
        *gemini.doctor_checks(),
        *torrent.doctor_checks(),
    ]


def _run(check: Callable[[], Check]) -> Check:
    try:
        return check()
    except ToolkitError as error:
        name = getattr(check, "__name__", "check").removeprefix("check_")
        name = name.replace("_", " ")
        return Check(name, "fail", error.message, _sentence(error.next_step))


def run_checks() -> list[Check]:
    """Run each check. A failure does not stop the next check."""
    return [_run(check) for check in checks()]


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
        summary=f"no check of the {len(results)} checks failed",
        text=text,
        data=data,
    )
