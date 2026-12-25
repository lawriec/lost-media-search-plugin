"""The video sites that the skill reads with yt-dlp, for `lmt doctor`.

Each check reads one video with the yt-dlp of the skill, and downloads no
video. YouTube also gives the captions of its video.
"""

import functools
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from lost_media_toolkit.client import process
from lost_media_toolkit.models.config import YT_DLP
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, State, closed_network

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
REFUSAL_WORDS = re.compile(
    r"--cookies|sign in|logged[- ]in|registered users|rate[- ]limit|captcha"
    r"|geo.restrict",
    re.IGNORECASE,
)
NO_ANSWER = re.compile(
    r"HTTP Error 5\d\d\b|temporarily unavailable"
    r"|caused by <?(?:(?:Transport|Proxy|SSL|CertificateVerify)Error|IncompleteRead)"
)
# yt-dlp advises the cookies of the browser, which hold each sign-in of the user.
NOT_SHOWN = re.compile(r" \(caused by |\. +Use --cookies")
# uvx writes its errors in this form, and yt-dlp writes "ERROR:".
UVX_ERROR = re.compile(r"^(?:error:|\s*\u00d7)", re.MULTILINE)
CAPTIONS_ERROR = re.compile(r"Unable to download video subtitles .*")
STATUS = re.compile(r"HTTP Error \d+")

NOT_STARTED = "yt-dlp does not start. The check yt-dlp gives the remedy."
MODEL_ROUTE = (
    "Give the address of a public video to 'lmt ask' or 'lmt transcribe', which "
    "need no account and can cost money. "
)
SIGN_IN_REMEDY = (
    "YouTube probably does not trust the network address. "
    "First, try with no VPN. "
    f"Second: {MODEL_ROUTE}"
    "Third, only for what needs yt-dlp itself, the user can set a cookies file: "
    "export the cookies of a second Google account, never the main one, because "
    "YouTube can close the account when a program uses it. "
    "Put the line '--cookies \"<file>\"', with the quotation marks, in the "
    "configuration file of yt-dlp, which is ~/.config/yt-dlp/config, or "
    "%APPDATA%\\yt-dlp\\config on Windows. "
    "If the line is there, export the cookies again, because they become invalid. "
    "Do not give the cookies in the conversation."
)
YOUTUBE_INSTEAD = f"{MODEL_ROUTE}Or wait some hours, then read one video at a time."
SITE_INSTEAD = (
    "Open the page in the harness browser, or with `lmt browser` when the harness "
    "has none. If this fails too, give the link to the user. The site can refuse the "
    "address of a VPN or of a data centre, so this state tells nothing about the "
    "videos."
)
OLD_VERSION_REMEDY = (
    "Run a yt-dlp command one time with 'uvx --refresh' in place of 'uvx', because "
    "an old version stops working when a site changes. If the error stays, report "
    "it to the maintainer of the toolkit."
)
SET_UP_REMEDY = (
    "The user corrects the configuration file of yt-dlp. If the file names a "
    "cookies file, the user exports it again in the Netscape format. "
    "Do not read or print the cookies file."
)
# With this option, yt-dlp uses the certificates of the system and of SSL_CERT_FILE.
CERTIFICATE_REMEDY = (
    "When a proxy decrypts the https connections, set SSL_CERT_FILE to a PEM file "
    "with its certificate and the public certificates, and put the line "
    "'--compat-options no-certifi' in the configuration file of yt-dlp."
)
CONFIGURATION_REMEDY = "The user corrects the configuration file of yt-dlp."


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
CAPTIONS_CHECK = f"{YOUTUBE.name} captions"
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


def _down(site: Site, detail: str, *, certificate: bool = False) -> Check:
    if certificate:
        remedy = f"{site.instead} {CERTIFICATE_REMEDY}"
        return Check(site.name, "down", detail, remedy)
    hosts = str(urlsplit(site.url).hostname)
    return Check(site.name, "down", detail, f"{site.instead} {closed_network(hosts)}")


def _no_error(site: Site, stderr: str) -> Check:
    if UVX_ERROR.search(stderr):
        return Check(site.name, "skip", NOT_STARTED)
    remedy = SET_UP_REMEDY if site is YOUTUBE else CONFIGURATION_REMEDY
    return Check(site.name, "fail", "yt-dlp gave no video.", remedy)


def _problem(site: Site, stderr: str) -> Check:
    """Give the state of a site that gave no video.

    yt-dlp can repeat a line of the cookies file in a warning and in an error, so
    the detail holds only an error of the part of yt-dlp for this site.
    """
    start = f"ERROR: [{site.extractor}]"
    errors = [line for line in stderr.splitlines() if line.startswith(start)]
    if not errors:
        return _no_error(site, stderr)
    error = errors[-1]
    if site is YOUTUBE and SIGN_IN_SIGN in error:
        detail = 'YouTube answers "Sign in to confirm you\'re not a bot".'
        return Check(site.name, "refused", detail, SIGN_IN_REMEDY)
    shown = NOT_SHOWN.split(error)[0]
    refusal = REFUSAL.search(error)
    if refusal or REFUSAL_WORDS.search(error):
        answer = f"{site.name} answers yt-dlp with {refusal[0]}." if refusal else shown
        return Check(site.name, "refused", answer, site.instead)
    if NO_ANSWER.search(error):
        return _down(site, shown, certificate="CertificateVerifyError" in error)
    return Check(site.name, "fail", shown, OLD_VERSION_REMEDY)


def _read(site: Site, *options: str) -> tuple[Check, str]:
    """Read the video of the site, and give also the messages of yt-dlp."""
    command = [*YT_DLP, *READ, *ONE_ATTEMPT, *options, site.url]
    try:
        done = process.run(command, timeout=WAIT, allow=range(256))
    except (InvalidInputError, SetupMissingError):
        return Check(site.name, "skip", NOT_STARTED), ""
    except ToolkitError as error:
        if error.code == "program_timeout":
            detail = (
                f"yt-dlp did not end in {WAIT} s, "
                f"so the check does not tell if {site.name} works."
            )
            return _down(site, detail), ""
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
    if video.state in {"fail", "skip"}:
        detail = "yt-dlp did not read the video, so it did not ask for the captions."
        return Check(CAPTIONS_CHECK, "skip", detail)
    if video.state != "ok":
        detail = "With no data of the video, yt-dlp did not ask for the captions."
        return Check(CAPTIONS_CHECK, video.state, detail, MODEL_ROUTE.strip())
    if any(folder.glob("*.json3")):
        detail = (
            "yt-dlp downloads the captions that a person made. "
            "The check does not read automatic captions."
        )
        return Check(CAPTIONS_CHECK, "ok", detail)
    error = CAPTIONS_ERROR.search(messages)
    if error is None:
        detail = "yt-dlp reads the video, and gives no captions file and no error."
        return Check(CAPTIONS_CHECK, "down", detail, MODEL_ROUTE.strip())
    status = STATUS.search(error[0])
    state: State = "refused" if REFUSAL.search(error[0]) else "down"
    answer = status[0] if status else "no answer"
    detail = f"yt-dlp reads the video, and its captions give {answer}."
    return Check(CAPTIONS_CHECK, state, detail, MODEL_ROUTE.strip())


def check_youtube() -> list[Check]:
    """Read one video, and download its captions, in one run of yt-dlp."""
    with process.temporary_folder() as folder:
        target = str(Path(folder, "captions.%(ext)s"))
        video, messages = _read(YOUTUBE, *CAPTIONS, "-o", target)
        return [video, _captions(video, messages, Path(folder))]


def check_site(site: Site) -> Check:
    """Read one video of a site, with no cookies."""
    return _read(site, *DATA_ONLY)[0]


def doctor_checks() -> list[DoctorCheck]:
    """Give the checks of YouTube and of each other site for `lmt doctor`."""
    return [
        DoctorCheck((YOUTUBE.name, CAPTIONS_CHECK), check_youtube),
        *(
            DoctorCheck((site.name,), functools.partial(check_site, site))
            for site in OTHER_SITES
        ),
    ]
