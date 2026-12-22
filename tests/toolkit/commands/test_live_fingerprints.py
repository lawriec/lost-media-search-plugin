"""The fingerprint search of WerZatSong, with the commands that the skill gives.

The two songs are by Kevin MacLeod (CC BY 4.0), from the Internet Archive.
The set of the skill holds the first one, and it does not hold the second one.
"""

import json
import re
from pathlib import Path

import pytest
from lost_media_toolkit.client import http, process
from lost_media_toolkit.models import config

SKILL = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search"
)
SECTION = re.compile(
    r"^## Fingerprint sets for a song$.*?^## ", re.MULTILINE | re.DOTALL
)
BLOCK = re.compile(r"^```bash\n(.*?)^```$", re.MULTILINE | re.DOTALL)
MUSIC = "https://archive.org/download/KevinMacLeod_2019-04_Discography/Kevin%20MacLeod/"
HELD = "Oddities/Kevin%20MacLeod%20-%2005%20-%20Fluffing%20a%20Duck.mp3"
OTHER = "Mystery/Kevin%20MacLeod%20-%2011%20-%20Sneaky%20Snitch.mp3"
START = 20
LENGTH = 15
STRONG_COUNT = 45
STRONG_SHARE = 0.02
pytestmark = pytest.mark.live


def test_the_search_finds_a_song_of_the_set_and_no_other(tmp_path: Path) -> None:
    """The exit code is 0 in the two cases, so the test reads the output."""
    text = (SKILL / "techniques" / "identifying-media.md").read_text(encoding="utf-8")
    [section] = SECTION.findall(text)
    [install, search] = BLOCK.findall(section)
    # The engine is code of other people, so it gets no secret of the user.
    hidden = dict.fromkeys(config.secret_variables())
    process.run(["bash", "-ec", install], timeout=600, cwd=tmp_path, env=hidden)
    for name, song in (("held", HELD), ("other", OTHER)):
        with http.Client() as client:
            client.download(f"{MUSIC}{song}", tmp_path / f"{name}.mp3")
        cut = ["-ss", str(START), "-t", str(LENGTH), "-i", f"{name}.mp3"]
        ffmpeg = str(tmp_path / "bin" / "ffmpeg")
        process.run([ffmpeg, *cut, f"{name}.wav"], timeout=60, cwd=tmp_path)

    done = process.run(
        ["bash", "-ec", search.replace("song.wav", "held.wav other.wav")],
        timeout=900,
        cwd=tmp_path,
        env=hidden,
    )

    lines = done.stdout.splitlines()
    matches = [json.loads(line) for line in lines if line.startswith("{")]
    assert {match["input_file"] for match in matches} == {"held.wav"}, done.stdout
    best = max(matches, key=lambda match: match["common_hashes"])
    assert best["matched_file"].endswith("Fluffing a Duck - Kevin MacLeod.mp3")
    seconds = float(best["match_time"].removesuffix("s"))
    assert seconds == pytest.approx(START, abs=0.5)
    assert best["common_hashes"] >= STRONG_COUNT
    assert best["common_hashes"] / best["total_hashes"] >= STRONG_SHARE
    assert [line for line in lines if line.startswith("NOMATCH other.wav")]
