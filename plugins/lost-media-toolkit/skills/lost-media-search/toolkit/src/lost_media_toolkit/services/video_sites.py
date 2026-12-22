"""The video sites that the skill reads with yt-dlp, for `lmt doctor`.

Each check reads one video with the start command of the skill, and downloads no
video. YouTube also gives the captions of its video.
"""

import functools
import re
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from lost_media_toolkit.client import process
from lost_media_toolkit.models.config import YT_DLP
from lost_media_toolkit.models.errors import SetupMissingError, ToolkitError
from lost_media_toolkit.models.results import Check, State

WAIT = 30
ONE_ATTEMPT = ("--retries", "0", "--extractor-retries", "0")
READ = ("--no-update", "--print", "id")
# `--print` alone turns on `--simulate`, which writes no captions.
CAPTIONS = (
    *("--skip-download", "--no-simulate"),
    *("--write-subs", "--sub-langs", "en", "--sub-format", "json3"),
)
# yt-dlp writes the cookies file of the user at its end, so only one process of the
# checks can have it.
DATA_ONLY = ("--simulate", "--no-cookies", "--no-cookies-from-browser")
# yt-dlp writes the message of YouTube with a typographic apostrophe.
SIGN_IN_SIGN = "not a bot"
REFUSAL = re.compile(r"HTTP Error (?:401|403|412|429)\b")
NO_ANSWER = re.compile(r"HTTP Error 5\d\d\b|caused by (?:Transport|Proxy|SSL)Error")
CAPTIONS_ERROR = re.compile(r"Unable to download video subtitles .*")
STATUS = re.compile(r"HTTP Error \d+")

MODEL_ROUTE = (
    "Give the address of a public video to 'lmt ask' or 'lmt transcribe', which "
    "read YouTube without yt-dlp, need no cookies and cost money. "
)
SIGN_IN_REMEDY = (
    f"{MODEL_ROUTE}"
    "Or the user sets a cookies file, which is their choice: "
    "export the cookies of a second Google account, never the main one, to a "
    "file, because YouTube can close the account when a program uses it. "
    "Put the line '--cookies \"<file>\"', with the quotation marks, in the "
    "configuration file of yt-dlp, which is ~/.config/yt-dlp/config, or "
    "%APPDATA%\\yt-dlp\\config on Windows. "
    "If the line is there, export the cookies again, because they become invalid. "
    "Do not give the cookies in the conversation."
)
YOUTUBE_INSTEAD = f"{MODEL_ROUTE}Or wait some hours, then read one video at a time."
SITE_INSTEAD = (
    "Open the page in a browser, when the harness has one, or give the link to the "
    "user. The site can refuse the address of a VPN or of a data centre, so this "
    "state tells nothing about the videos."
)
OLD_VERSION_REMEDY = (
    "Run a yt-dlp command one time with 'uvx --refresh' in place of 'uvx', because "
    "an old version stops working when a site changes."
)
SET_UP_REMEDY = (
    "Do the remedy of the check yt-dlp, if that check failed. "
    "If not, the user corrects the configuration file of yt-dlp, or exports the "
    "cookies file again in the Netscape format. "
    "Do not read or print the cookies file."
)


@dataclass(frozen=True)
class Site:
    """One video of a site. `extractor` is the name of the site in yt-dlp."""

    name: str
    extractor: str
    url: str
    video: str
    instead: str = SITE_INSTEAD


YOUTUBE = Site(
    "YouTube",
    "youtube",
    "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "jNQXAC9IVRw",
    YOUTUBE_INSTEAD,
)
OTHER_SITES = (
    Site(
        "Dailymotion",
        "dailymotion",
        "https://www.dailymotion.com/video/x8vqf5a",
        "x8vqf5a",
    ),
    Site("Vimeo", "vimeo", "https://vimeo.com/76979871", "76979871"),
    Site("Niconico", "niconico", "https://www.nicovideo.jp/watch/sm9", "sm9"),
    Site(
        "Bilibili",
        "BiliBili",
        "https://www.bilibili.com/video/BV1GJ411x7h7",
        "BV1GJ411x7h7",
    ),
)
SITES = (YOUTUBE, *OTHER_SITES)


def _problem(site: Site, stderr: str) -> Check:
    """Give the state of a site that gave no video.

    yt-dlp can repeat a line of the cookies file in a warning and in an error, so
    the detail holds only an error of the part of yt-dlp for this site.
    """
    start = f"ERROR: [{site.extractor}]"
    errors = [line for line in stderr.splitlines() if line.startswith(start)]
    if not errors:
        return Check(site.name, "fail", "yt-dlp gave no video.", SET_UP_REMEDY)
    error = errors[-1]
    if SIGN_IN_SIGN in error:
        detail = 'YouTube answers "Sign in to confirm you\'re not a bot".'
        return Check(site.name, "refused", detail, SIGN_IN_REMEDY)
    if refusal := REFUSAL.search(error):
        detail = f"{site.name} answers yt-dlp with {refusal[0]}."
        return Check(site.name, "refused", detail, site.instead)
    shown = error.split(" (caused by ")[0]
    if NO_ANSWER.search(error):
        return Check(site.name, "down", shown, site.instead)
    return Check(site.name, "fail", shown, OLD_VERSION_REMEDY)


def _read(site: Site, *options: str) -> tuple[Check, str]:
    """Read the video of the site, and give also the messages of yt-dlp."""
    command = [*YT_DLP, *READ, *ONE_ATTEMPT, *options, site.url]
    try:
        done = process.run(command, timeout=WAIT, allow=range(256))
    except SetupMissingError:
        detail = "yt-dlp does not start. The check yt-dlp gives the remedy."
        return Check(site.name, "skip", detail), ""
    except ToolkitError as error:
        if error.code == "program_timeout":
            detail = f"{site.name} gave no answer in {WAIT} s."
            return Check(site.name, "down", detail, site.instead), ""
        # The message of this error repeats the last lines of yt-dlp.
        return _problem(site, ""), ""
    if site.video not in done.stdout.split():
        return _problem(site, done.stderr), ""
    detail = (
        "yt-dlp reads the data of a video. "
        "The check downloads no video, so a download can still fail."
    )
    return Check(site.name, "ok", detail), done.stderr


def _captions(video: Check, messages: str, folder: Path) -> Check:
    name = f"{YOUTUBE.name} captions"
    if video.state in {"fail", "skip"}:
        detail = "yt-dlp did not read the video. The check YouTube gives the remedy."
        return Check(name, "skip", detail)
    if video.state != "ok":
        detail = "With no data of the video, yt-dlp did not ask for the captions."
        return Check(name, video.state, detail, MODEL_ROUTE.strip())
    if any(folder.glob("*.json3")):
        return Check(name, "ok", "yt-dlp downloads the captions of a video.")
    error = CAPTIONS_ERROR.search(messages)
    text = error[0] if error else ""
    status = STATUS.search(text)
    state: State = "refused" if REFUSAL.search(text) else "down"
    answer = status[0] if status else "no answer"
    detail = f"yt-dlp reads the video, and its captions give {answer}."
    return Check(name, state, detail, MODEL_ROUTE.strip())


def check_youtube() -> list[Check]:
    """Read one video, and download its captions, in one run of yt-dlp."""
    with tempfile.TemporaryDirectory() as folder:
        target = str(Path(folder, "captions.%(ext)s"))
        video, messages = _read(YOUTUBE, *CAPTIONS, "-o", target)
        return [video, _captions(video, messages, Path(folder))]


def check_site(site: Site) -> Check:
    """Read one video of a site, with no cookies."""
    return _read(site, *DATA_ONLY)[0]


def doctor_checks() -> list[Callable[[], Check | list[Check]]]:
    """Give the checks of YouTube and of each other site for `lmt doctor`."""
    return [
        check_youtube,
        *(functools.partial(check_site, site) for site in OTHER_SITES),
    ]
