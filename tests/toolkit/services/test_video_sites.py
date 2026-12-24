"""The checks of the video sites: one video of each, read with yt-dlp.

The messages of yt-dlp are the words of the version 2026.12.12. A message with the
ID `x` is made from its source, because the site gives it rarely.
"""

from collections.abc import Collection, Sequence
from pathlib import Path

import pytest
from lost_media_toolkit.client import process
from lost_media_toolkit.commands.doctor import run_check
from lost_media_toolkit.models.errors import (
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import video_sites

SIGN_IN = (
    "WARNING: [youtube] No title found in player responses; falling back to title "
    "from initial data. Other metadata may also be missing\n"
    "ERROR: [youtube] jNQXAC9IVRw: Sign in to confirm you\u2019re not a bot. "
    "This helps protect our community. "
    "Use --cookies-from-browser or --cookies for the authentication. "
    "See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp  "
    "for how to manually pass cookies.\n"
)
VIMEO = (
    'ERROR: [vimeo] 76979871: Got HTTP Error 403 when using impersonate target "'
    'chrome-152:windows-10". If you are using a data center IP or VPN/proxy, your IP '
    "may be blocked; please report this issue on  https://github.com/yt-dlp/yt-dlp/"
    "issues?q= , filling out the appropriate issue template.\n"
)
BILIBILI = (
    "ERROR: [BiliBili] 1GJ411x7h7: Unable to download webpage: HTTP Error 412: "
    "Precondition Failed (caused by <HTTPError 412: Precondition Failed>)\n"
)
NO_NETWORK = (
    "ERROR: [{0}] x: Unable to download JSON metadata: ('Unable to connect to proxy', "
    "NewConnectionError(\"HTTPSConnection(host='127.0.0.1', port=9): Failed to "
    'establish a new connection: [Errno 111] Connection refused")) (caused by '
    "ProxyError('(\\'Unable to connect to proxy\\', NewConnectionError(...))'))\n"
)
BAD_GATEWAY = (
    "ERROR: [dailymotion] x: Unable to download webpage: HTTP Error 502: Bad Gateway "
    "(caused by <HTTPError 502: Bad Gateway>)\n"
)
BAD_CERTIFICATE = (
    "ERROR: [dailymotion] x: Unable to download webpage: certificate verify failed "
    "(caused by CertificateVerifyError('certificate verify failed'))\n"
)
CUT_OFF = (
    "ERROR: [dailymotion] x: Unable to download webpage: 9 bytes read "
    "(caused by <IncompleteRead: 9 bytes read, 90 more expected>)\n"
)
SITES = (video_sites.YOUTUBE, *video_sites.OTHER_SITES)
# The doctor must end in about 30 seconds.
LONGEST = 30
CAPTIONS_FAILED = "ERROR: Unable to download video subtitles for 'en': {0}\n"


class YtDlp:
    """The program yt-dlp, which ends as the test says for each site."""

    def __init__(self) -> None:
        """Give each video and the captions, until the test changes an end."""
        self.ends: dict[str, tuple[int, str, str] | ToolkitError] = {}
        self.captions = True
        self.commands: list[list[str]] = []

    def run(
        self,
        args: Sequence[str],
        *,
        timeout: float,
        allow: Collection[int] = (),
    ) -> process.Completed:
        """Give the end of the site. A code that the check forbids fails the test."""
        assert 0 < timeout <= LONGEST
        command = list(args)
        self.commands.append(command)
        url = command[-1]
        site = next(site for site in SITES if site.url == url)
        end = self.ends.get(site.name, (0, f"{site.video}\n", ""))
        if isinstance(end, ToolkitError):
            raise end
        code, stdout, stderr = end
        assert code in {0, *allow}
        if "--write-subs" in command and site.video in stdout and self.captions:
            target = command[command.index("-o") + 1].replace("%(ext)s", "en.json3")
            Path(target).write_text("{}", encoding="utf-8")
        return process.Completed(tuple(args), code, stdout, stderr)


@pytest.fixture
def yt_dlp(monkeypatch: pytest.MonkeyPatch) -> YtDlp:
    """Put the fake program in the place of each process."""
    program = YtDlp()
    monkeypatch.setattr(video_sites.process, "run", program.run)
    return program


def checks() -> dict[str, Check]:
    """Run each check, and give the results by their names."""
    found = [run_check(each) for each in video_sites.doctor_checks()]
    return {check.name: check for results in found for check in results}


def test_each_site_that_gives_its_video_works(yt_dlp: YtDlp) -> None:
    """One process for each site, and YouTube also gives its captions."""
    results = checks()

    assert list(results) == [
        "YouTube",
        "YouTube captions",
        "Dailymotion",
        "Vimeo",
        "Niconico",
        "Bilibili",
    ]
    assert {check.state for check in results.values()} == {"ok"}
    assert len(yt_dlp.commands) == len(results) - 1


def test_the_detail_tells_what_the_check_does_not_prove(yt_dlp: YtDlp) -> None:
    """The check downloads no video, so a download can still fail."""
    results = checks()

    detail = results["YouTube"].detail

    assert "The check downloads no video" in detail
    assert "does not read automatic captions" in results["YouTube captions"].detail
    youtube, *others = yt_dlp.commands
    assert "--skip-download" in youtube
    assert all("--simulate" in command for command in others)


def test_yt_dlp_starts_as_in_the_skill_and_does_not_try_again(yt_dlp: YtDlp) -> None:
    """The configuration of the user stays, because it can hold the cookies file."""
    checks()

    for command in yt_dlp.commands:
        assert command[:4] == [
            "uvx",
            "--from",
            "yt-dlp[default,deno,curl-cffi]",
            "yt-dlp",
        ]
        assert command[command.index("--retries") + 1] == "0"
        assert command[command.index("--extractor-retries") + 1] == "0"
        assert "--ignore-config" not in command


def test_only_youtube_gets_the_cookies_file_of_the_user(yt_dlp: YtDlp) -> None:
    """Yt-dlp writes the file at its end, so two processes must not share it."""
    checks()

    youtube, *others = yt_dlp.commands
    assert "--no-cookies" not in youtube
    for command in others:
        assert "--no-cookies" in command
        assert "--no-cookies-from-browser" in command


def test_a_question_for_a_sign_in_is_a_refusal_with_three_routes(
    yt_dlp: YtDlp,
) -> None:
    """The routes with no account come first, and the cookies file is the last one.

    The captions need the data of the video, so there is no second request.
    """
    yt_dlp.ends["YouTube"] = (1, "", SIGN_IN)

    results = checks()

    youtube, captions = results["YouTube"], results["YouTube captions"]
    assert (youtube.state, captions.state) == ("refused", "refused")
    assert "Sign in to confirm you're not a bot" in youtube.detail
    assert "'lmt ask' or 'lmt transcribe'" in youtube.remedy
    assert "can cost money" in youtube.remedy
    routes = [youtube.remedy.index(word) for word in ("VPN", "'lmt ask'", "cookies f")]
    assert routes == sorted(routes)
    assert "'--cookies \"<file>\"', with the quotation marks" in youtube.remedy
    assert "~/.config/yt-dlp/config" in youtube.remedy
    assert "%APPDATA%\\yt-dlp\\config" in youtube.remedy
    assert "a second Google account, never the main one" in youtube.remedy
    assert "YouTube can close the account" in youtube.remedy
    assert "Do not give the cookies in the conversation" in youtube.remedy
    assert "did not ask for the captions" in captions.detail
    assert "lmt transcribe" in captions.remedy


@pytest.mark.parametrize(
    ("messages", "state", "detail"),
    [
        (
            CAPTIONS_FAILED.format("HTTP Error 429: Too Many Requests"),
            "refused",
            "its captions give HTTP Error 429",
        ),
        (
            CAPTIONS_FAILED.format("HTTP Error 503: Service Unavailable"),
            "down",
            "its captions give HTTP Error 503",
        ),
        (
            CAPTIONS_FAILED.format("('Unable to connect to proxy', x)"),
            "down",
            "its captions give no answer",
        ),
        (
            "WARNING: [youtube] There are no subtitles for the requested languages\n",
            "down",
            "gives no captions file and no error",
        ),
    ],
)
def test_captions_can_fail_when_the_data_works(
    yt_dlp: YtDlp, messages: str, state: str, detail: str
) -> None:
    """YouTube gives the captions from another address than the data."""
    yt_dlp.captions = False
    yt_dlp.ends["YouTube"] = (1, "\njNQXAC9IVRw\n", messages)

    results = checks()

    assert results["YouTube"].state == "ok"
    assert results["YouTube captions"].state == state
    assert detail in results["YouTube captions"].detail
    assert "lmt transcribe" in results["YouTube captions"].remedy


@pytest.mark.parametrize(
    ("site", "message", "status"),
    [("Vimeo", VIMEO, "403"), ("Bilibili", BILIBILI, "412")],
)
def test_a_site_that_refuses_shows_its_status(
    yt_dlp: YtDlp, site: str, message: str, status: str
) -> None:
    """The remedy is the browser or the user, and not another address."""
    yt_dlp.ends[site] = (1, "", message)

    check = checks()[site]

    assert check.state == "refused"
    assert check.detail == f"{site} answers yt-dlp with HTTP Error {status}."
    assert "browser" in check.remedy
    assert "VPN" in check.remedy


@pytest.mark.parametrize(
    ("site", "words"),
    [
        ("YouTube", "The current session has been rate-limited by YouTube for an hour"),
        ("YouTube", "YouTube is requiring a captcha challenge before playback"),
        ("YouTube", "Please sign in"),
        ("Bilibili", "You have exceeded the rate limit. Try again later"),
        ("Vimeo", "The web client only works when logged-in"),
        ("Niconico", "This video is only available for registered users"),
        ("Dailymotion", "This video is not available from your location due to geo x"),
    ],
)
def test_a_refusal_with_no_status_is_not_a_defect(
    yt_dlp: YtDlp, site: str, words: str
) -> None:
    """The detail leaves out the advice of yt-dlp to use the cookies of a browser."""
    name = {each.name: each.extractor for each in SITES}[site]
    error = f"ERROR: [{name}] x: {words}"
    advice = ". Use --cookies-from-browser or --cookies for the authentication"
    yt_dlp.ends[site] = (1, "", f"{error}{advice}\n")

    check = checks()[site]

    assert (check.state, check.detail) == ("refused", error)
    assert "uvx --refresh" not in check.remedy


def test_a_certificate_that_is_not_trusted_has_its_own_remedy(yt_dlp: YtDlp) -> None:
    """The host answers, so access to the host does not help."""
    yt_dlp.ends["Dailymotion"] = (1, "", BAD_CERTIFICATE)

    check = checks()["Dailymotion"]

    assert check.state == "down"
    assert "--compat-options no-certifi" in check.remedy
    assert "SSL_CERT_FILE" in check.remedy
    assert "allow access" not in check.remedy


@pytest.mark.parametrize(
    "message",
    [
        NO_NETWORK.format("dailymotion"),
        BAD_GATEWAY,
        CUT_OFF,
        "ERROR: [dailymotion] x: Unable to download: Service temporarily unavailable\n",
    ],
)
def test_a_site_with_no_answer_is_down(yt_dlp: YtDlp, message: str) -> None:
    """The detail holds the message of yt-dlp with no repeat of the cause."""
    yt_dlp.ends["Dailymotion"] = (1, "", message)

    check = checks()["Dailymotion"]

    assert check.state == "down"
    assert check.detail.startswith("ERROR: [dailymotion] x: Unable to download")
    assert "caused by" not in check.detail
    assert "allow access to www.dailymotion.com" in check.remedy


def test_another_error_can_come_from_an_old_yt_dlp(yt_dlp: YtDlp) -> None:
    """The user can correct an old version, so the check fails."""
    error = "ERROR: [youtube] jNQXAC9IVRw: Video unavailable"
    yt_dlp.ends["YouTube"] = (1, "", f"WARNING: x\n{error}\n")

    results = checks()

    check = results["YouTube"]
    assert (check.state, check.detail) == ("fail", error)
    assert "uvx --refresh" in check.remedy
    assert "cookies" not in check.remedy
    assert results["YouTube captions"].state == "skip"


@pytest.mark.parametrize(
    "stderr",
    [
        "WARNING: skipping cookie file entry due to invalid length 1: 'k-1'\n",
        "ERROR: invalid Netscape format cookies file 'c.txt': '.a.com\\tSID\\tk-1'\n",
    ],
)
def test_no_line_of_a_cookies_file_is_in_the_result(yt_dlp: YtDlp, stderr: str) -> None:
    """yt-dlp repeats a damaged line of the cookies file in its messages."""
    yt_dlp.ends["YouTube"] = (1, "", stderr)

    results = checks()

    check = results["YouTube"]
    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video.")
    assert "names a cookies file, the user exports it again" in check.remedy
    assert results["Vimeo"].state == "ok"
    assert "k-1" not in str(check)


def test_a_yt_dlp_that_a_signal_stops_shows_no_line_of_its_output(
    yt_dlp: YtDlp,
) -> None:
    """The error of the process repeats the last lines of yt-dlp."""
    yt_dlp.ends["YouTube"] = ServiceFailedError(
        "'uvx' stopped with exit code -9: k-1",
        not_done="x.",
        next_step="y.",
        code="program_failed",
    )

    check = checks()["YouTube"]

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video.")
    assert "k-1" not in str(check)


def test_a_site_with_no_cookies_has_no_remedy_about_cookies(yt_dlp: YtDlp) -> None:
    """Only YouTube reads the cookies file, and each site reads the configuration."""
    yt_dlp.ends["Vimeo"] = (2, "", "Usage: yt-dlp [OPTIONS]\nyt-dlp: error: x\n")

    check = checks()["Vimeo"]

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video.")
    assert "configuration file of yt-dlp" in check.remedy
    assert "cookies" not in check.remedy


def test_an_end_with_no_video_is_not_ok(yt_dlp: YtDlp) -> None:
    """A download archive of the user can hold the video, and then yt-dlp skips it."""
    yt_dlp.ends["YouTube"] = (0, "", "")

    check = checks()["YouTube"]

    assert (check.state, check.detail) == ("fail", "yt-dlp gave no video.")


def test_a_site_that_is_too_slow_is_down(yt_dlp: YtDlp) -> None:
    """The time limit keeps the doctor fast."""
    yt_dlp.ends["Vimeo"] = ServiceFailedError(
        "'uvx' did not end in 30 s.",
        not_done="x.",
        next_step="y.",
        code="program_timeout",
    )

    check = checks()["Vimeo"]

    assert check.state == "down"
    assert check.detail == (
        "yt-dlp did not end in 30 s, so the check does not tell if Vimeo works."
    )
    assert "allow access to vimeo.com" in check.remedy


@pytest.mark.parametrize(
    "stderr",
    [
        "error: Failed to fetch: `https://pypi.org/simple/yt-dlp/`\n",
        "  \u00d7 No solution found when resolving tool dependencies:\n",
    ],
)
def test_with_no_yt_dlp_from_pypi_the_checks_of_the_sites_are_skipped(
    yt_dlp: YtDlp, stderr: str
) -> None:
    """The messages of uvx tell nothing about a site."""
    yt_dlp.ends = {site.name: (2, "", stderr) for site in SITES}

    results = checks()

    assert {check.state for check in results.values()} == {"skip"}
    assert "check yt-dlp" in results["Vimeo"].detail


def test_with_no_uvx_the_checks_of_the_sites_are_skipped(yt_dlp: YtDlp) -> None:
    """The check of yt-dlp gives the remedy, so one cause gives one failure."""
    missing = SetupMissingError(
        "the program 'uvx' is not on PATH.",
        not_done="x.",
        next_step="y.",
        code="program_missing",
    )
    yt_dlp.ends = {site.name: missing for site in SITES}

    results = checks()

    assert {check.state for check in results.values()} == {"skip"}
    assert "check yt-dlp" in results["Vimeo"].detail
