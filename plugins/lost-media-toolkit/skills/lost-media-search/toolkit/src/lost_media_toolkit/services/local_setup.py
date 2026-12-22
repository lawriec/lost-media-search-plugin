"""The checks of the local set-up for `lmt doctor`: the state folder and the programs.

The programs are uv, ffmpeg, and the tools yt-dlp and ia that the skill starts.
The check of YouTube tells if yt-dlp can read a video from this network address.
"""

from collections.abc import Callable

import imageio_ffmpeg

from lost_media_toolkit.client import process, state
from lost_media_toolkit.models.errors import SetupMissingError, ToolkitError
from lost_media_toolkit.models.results import Check, sentence

UV_REMEDY = "Install uv with the command on https://docs.astral.sh/uv/."
PYPI_REMEDY = "Allow access to pypi.org."
VERSION_WAIT = 30.0
# The first call of uvx downloads the tool and its packages.
UVX_WAIT = 300.0
YT_DLP = ("uvx", "--from", "yt-dlp[default,deno,curl-cffi]", "yt-dlp")
YOUTUBE_WAIT = 60.0
YOUTUBE_VIDEO = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
# yt-dlp writes the message of YouTube with a typographic apostrophe.
SIGN_IN_SIGN = "not a bot"
SIGN_IN_REMEDY = (
    "The user selects one of two routes. "
    "Route 1: export the cookies of a second Google account, never the main one, to a "
    "file, because YouTube can close the account when a program uses it. "
    "Put the line '--cookies \"<file>\"', with the quotation marks, in the "
    "configuration file of yt-dlp, which is ~/.config/yt-dlp/config, or "
    "%APPDATA%\\yt-dlp\\config on Windows. "
    "If the line is there, export the cookies again, because they become invalid. "
    "Do not give the cookies in the conversation. "
    "Route 2: give the address of a public video to 'lmt ask' or 'lmt transcribe', "
    "which need no cookies and cost money."
)
YOUTUBE_REMEDY = (
    "Allow access to youtube.com. If the access is open, run a yt-dlp command one "
    "time with 'uvx --refresh' in place of 'uvx', because an old version stops to work."
)
IA = ("uvx", "--from", "internetarchive", "ia", "--version")
FFMPEG_REMEDY = (
    "Check that IMAGEIO_FFMPEG_EXE is not set to a bad path. "
    "If it is not set, tell the maintainer the platform: "
    "imageio-ffmpeg can have no ffmpeg for it."
)


def check_state_folder() -> Check:
    """Write and delete a file in the state folder."""
    try:
        folder = state.check_writable()
    except SetupMissingError as error:
        return Check("state folder", "fail", error.message, sentence(error.next_step))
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
    return _uvx_tool("yt-dlp", (*YT_DLP, "--version"))


def check_youtube() -> Check:
    """Read one video with yt-dlp and with the configuration file of the user."""
    command = [*YT_DLP, "--no-update", "--simulate", "--print", "id", YOUTUBE_VIDEO]
    try:
        # The error of a code that is not allowed repeats the last lines of yt-dlp,
        # and a warning of yt-dlp can hold a line of the cookies file.
        done = process.run(command, timeout=YOUTUBE_WAIT, allow=range(256))
    except ToolkitError as error:
        missing = isinstance(error, SetupMissingError)
        remedy = UV_REMEDY if missing else YOUTUBE_REMEDY
        return Check("YouTube", "fail", error.message, remedy)
    if done.code == 0:
        return Check("YouTube", "ok", "yt-dlp reads a YouTube video")
    errors = [line for line in done.stderr.splitlines() if line.startswith("ERROR:")]
    if any(SIGN_IN_SIGN in line for line in errors):
        detail = 'YouTube answers "Sign in to confirm you\'re not a bot"'
        return Check("YouTube", "fail", detail, SIGN_IN_REMEDY)
    detail = errors[-1] if errors else f"yt-dlp stopped with exit code {done.code}"
    return Check("YouTube", "fail", detail, YOUTUBE_REMEDY)


def check_ia() -> Check:
    """Run `ia --version` through uvx, as the skill starts it."""
    return _uvx_tool("ia", IA)


def doctor_checks() -> list[Callable[[], Check]]:
    """Give the checks of the state folder and of each program for `lmt doctor`."""
    return [
        check_state_folder,
        check_uv,
        check_ffmpeg,
        check_yt_dlp,
        check_youtube,
        check_ia,
    ]
