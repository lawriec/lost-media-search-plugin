"""The checks of the local set-up for `lmt doctor`: the state folder and the programs.

The programs are uv, ffmpeg, and the tools yt-dlp and ia that the skill starts. The
last check reads the variables for the proxy and the certificates.
"""

import os
import stat

import imageio_ffmpeg

from lost_media_toolkit.client import network, process, state
from lost_media_toolkit.models import env_file
from lost_media_toolkit.models.config import FILE_VARIABLES, YT_DLP
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, sentence

ENV_FILE = "env file"
WRONG_LINE_REMEDY = (
    "The user corrects each line to the form NAME=value. The names are "
    f"{', '.join(FILE_VARIABLES)}. Do not read or print the file."
)
UNREAD_REMEDY = (
    "The user corrects the file or its permissions, or sets the keys as environment "
    "variables."
)
OTHERS = stat.S_IRGRP | stat.S_IROTH
UV_REMEDY = "Install uv with the command on https://docs.astral.sh/uv/."
VARIABLES = "proxy and certificates"
PYPI_REMEDY = "Allow access to pypi.org."
VERSION_WAIT = 30.0
# The first call of uvx downloads the tool and its packages.
UVX_WAIT = 300.0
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
    except InvalidInputError as error:
        return Check("state folder", "fail", error.message, sentence(error.next_step))
    return Check("state folder", "ok", str(folder))


def check_env_file() -> Check:
    """Tell which variables the `.env` file gives, and never a value or a line.

    The file is optional, so a problem with it is no failure.
    """
    found = env_file.read()
    if found.problem is not None:
        detail = f"the toolkit cannot read {found.path}: {found.problem}."
        return Check(ENV_FILE, "skip", detail, UNREAD_REMEDY)
    if not found.path.exists():
        return Check(ENV_FILE, "ok", f"there is no file {found.path}. It is optional.")
    unknown = [found.lines[name] for name in found.lines.keys() - set(FILE_VARIABLES)]
    bad = sorted([*found.wrong_lines, *unknown])
    if bad:
        detail = f"{found.path} has a wrong line: {', '.join(map(str, bad))}."
        return Check(ENV_FILE, "skip", detail, WRONG_LINE_REMEDY)
    given = [name for name in FILE_VARIABLES if found.values.get(name, "")]
    detail = f"{found.path} gives {', '.join(given) or 'no value'}."
    if os.name == "posix" and found.path.stat().st_mode & OTHERS:
        detail += (
            " Other users of this computer can read it. To stop this, run "
            f"`chmod 600 {found.path}`."
        )
    return Check(ENV_FILE, "ok", detail)


def _first_line(text: str) -> str:
    return text.strip().splitlines()[0] if text.strip() else ""


def check_uv() -> Check:
    """Run `uv --version`. The toolkit needs uv to start yt-dlp and ia."""
    try:
        done = process.run(["uv", "--version"], timeout=VERSION_WAIT)
    except ToolkitError as error:
        return Check("uv", "fail", error.message, _remedy(error, UV_REMEDY))
    return Check("uv", "ok", _first_line(done.stdout))


def check_ffmpeg() -> Check:
    """Run `ffmpeg -version` with the ffmpeg of imageio-ffmpeg."""
    try:
        done = process.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-version"], timeout=VERSION_WAIT
        )
    except ToolkitError as error:
        detail = f"ffmpeg does not run: {error.message}"
        return Check("ffmpeg", "fail", detail, _remedy(error, FFMPEG_REMEDY))
    except RuntimeError as error:
        return Check("ffmpeg", "fail", f"ffmpeg does not run: {error}", FFMPEG_REMEDY)
    version = _first_line(done.stdout).removeprefix("ffmpeg version ").split(" ")[0]
    return Check("ffmpeg", "ok", f"ffmpeg {version}")


def _remedy(error: ToolkitError, usual: str) -> str:
    """Give the remedy of the program, or that of a place that cannot be written."""
    if isinstance(error, InvalidInputError):
        return sentence(error.next_step)
    return usual


def _uvx_tool(name: str, command: tuple[str, ...]) -> Check:
    try:
        done = process.run(command, timeout=UVX_WAIT)
    except ToolkitError as error:
        missing = isinstance(error, SetupMissingError)
        remedy = _remedy(error, UV_REMEDY if missing else PYPI_REMEDY)
        return Check(name, "fail", error.message, remedy)
    return Check(name, "ok", f"{name} {_first_line(done.stdout)}")


def check_yt_dlp() -> Check:
    """Run `yt-dlp --version` through uvx, as the skill starts it."""
    return _uvx_tool("yt-dlp", (*YT_DLP, "--version"))


def check_ia() -> Check:
    """Run `ia --version` through uvx, as the skill starts it."""
    return _uvx_tool("ia", IA)


def check_network_variables() -> Check:
    """Read the variables for the proxy and the certificates, with no request."""
    try:
        network.check()
    except SetupMissingError as error:
        return Check(VARIABLES, "fail", error.message, sentence(error.next_step))
    return Check(VARIABLES, "ok", "their variables are correct or not set.")


def doctor_checks() -> list[DoctorCheck]:
    """Give the checks of the state folder and of each program for `lmt doctor`."""
    checks = {
        "state folder": check_state_folder,
        ENV_FILE: check_env_file,
        "uv": check_uv,
        "ffmpeg": check_ffmpeg,
        "yt-dlp": check_yt_dlp,
        "ia": check_ia,
        VARIABLES: check_network_variables,
    }
    return [DoctorCheck((name,), run, local=True) for name, run in checks.items()]
