"""The scripts in the Markdown files of the skill do what their entries tell."""

import codecs
import lzma
import re
import shlex
import struct
import sys
import zlib
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import pytest
from lost_media_toolkit.client import process

from tests.toolkit.make_media import make

SKILL = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search"
)
SOUND = SKILL / "techniques" / "audio-and-video.md"
GAMES = SKILL / "media" / "games-and-web.md"
LANGUAGE = SKILL / "techniques" / "foreign-language.md"
RATE = 8000
TABLE = re.MULTILINE | re.DOTALL
WAVES = 7
RESULT = re.compile(r"score ([\d.]+) at ([\d.]+) s, clip speed ([\d.]+)")
# The limits of the table under the script: a find, and no find.
IN_THE_RECORDING = 0.25
NOT_IN_THE_RECORDING = 0.12
PLACES = 3


def block(path: Path, mark: str) -> str:
    """Give the one code block of a skill file that holds `mark`."""
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"^```\w+\n(.*?)^```$", text, TABLE)
    [found] = [each for each in blocks if mark in each]
    return found


def one_line(path: Path, mark: str) -> str:
    """Give the code of the one `python -c` line that holds `mark`."""
    words = shlex.split(block(path, mark))
    return words[words.index("-c") + 1]


def run(*args: str) -> str:
    """Run Python in the folder of the test, and give its output."""
    done = process.run([sys.executable, "-X", "utf8", *args], timeout=60)
    return done.stdout


def notes(seconds: int, seed: int) -> np.ndarray:
    """Give a melody of random chords, five each second."""
    rng = np.random.default_rng(seed)
    time = np.arange(RATE // 5) / RATE
    chords = rng.uniform(300, 2500, (seconds * 5, 4, 1))
    return (np.sin(2 * np.pi * chords * time).sum(axis=1) * np.exp(-9 * time)).ravel()


def save(name: str, sound: np.ndarray) -> None:
    """Write a WAV file with the ffmpeg of the toolkit."""
    raw = Path(f"{name}.raw")
    raw.write_bytes((sound * 5000).astype("<i2").tobytes())
    source = ("-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", str(raw))
    make(Path(f"{name}.wav"), *source, seconds=600)


def find_clip(clip: str) -> list[tuple[float, float, float]]:
    """Give the score, the time and the speed of each place that the script prints."""
    Path("find_clip.py").write_text(block(SOUND, "def marks("), encoding="utf-8")
    lines = run("find_clip.py", f"{clip}.wav", "tape.wav").splitlines()
    return [
        (float(found[1]), float(found[2]), float(found[3]))
        for found in map(RESULT.search, lines)
        if found
    ]


@pytest.mark.parametrize("speed", [0.96, 1.0, 1.04])
def test_find_clip_finds_a_noisy_clip_at_another_speed(speed: float) -> None:
    """The recording has the clip at 70 s, and the clip has noise."""
    tape = notes(120, seed=1)
    save("tape", tape)
    clip = tape[70 * RATE : 85 * RATE]
    clip = np.interp(np.arange(0, len(clip), speed), np.arange(len(clip)), clip)
    save("clip", clip + np.random.default_rng(2).normal(size=len(clip)) * 0.3)

    best = find_clip("clip")[0]

    assert best[0] >= IN_THE_RECORDING
    assert best[1:] == (pytest.approx(70, abs=0.2), speed)


def test_find_clip_gives_a_low_score_to_a_clip_of_another_recording() -> None:
    """The script prints three places, and each score is low."""
    save("tape", notes(120, seed=1))
    save("clip", notes(15, seed=3))

    scores = [score for score, _, _ in find_clip("clip")]

    assert len(scores) == PLACES
    assert max(scores) < NOT_IN_THE_RECORDING


def lzma_swf(body: bytes) -> bytes:
    """Give a SWF file with LZMA: its header has other fields than an LZMA file."""
    packed = lzma.compress(body, format=lzma.FORMAT_ALONE)
    size, packed_size = struct.pack("<I", len(body) + 8), len(packed) - 13
    head = b"ZWS\x0d" + size + struct.pack("<I", packed_size)
    return head + packed[:5] + packed[13:]


@pytest.mark.parametrize("cut", [0, 40])
@pytest.mark.parametrize("kind", ["FWS", "CWS", "ZWS"])
def test_the_names_of_missing_files_come_from_each_kind_of_swf(
    kind: str, cut: int
) -> None:
    """The names are also there when the end of the file is missing."""
    noise = np.random.default_rng(4).bytes(500)
    body = b"\0level2.swf\0http://a.example/b.php?id=3\0snd/boss.mp3\0" + noise
    files = {
        "FWS": b"FWS\x0a" + struct.pack("<I", len(body) + 8) + body,
        "CWS": b"CWS\x0a" + struct.pack("<I", len(body) + 8) + zlib.compress(body),
        "ZWS": lzma_swf(body),
    }
    Path("game.swf").write_bytes(files[kind][: len(files[kind]) - cut])
    lines = block(GAMES, "import lzma").splitlines()
    Path("names.py").write_text("\n".join(lines[1:-1]), encoding="utf-8")

    names = run("-I", "names.py", "game.swf").splitlines()

    assert names == ["http://a.example/b.php?id=3", "level2.swf", "snd/boss.mp3"]


def test_the_line_for_an_old_encoding_gives_the_term_of_the_entry() -> None:
    """The entry gives the first part of the output for its example."""
    shown = run("-c", one_line(LANGUAGE, "u.quote(b)"), "魔女の宅急便", "cp932")

    [address, _] = shown.split(" ", 1)
    assert f"`{address}`" in LANGUAGE.read_text(encoding="utf-8")


def test_python_knows_each_encoding_of_the_table() -> None:
    """An unknown name stops the line of the entry."""
    text = LANGUAGE.read_text(encoding="utf-8")
    [table] = re.findall(r"^\| Language \| Web pages .*?\n\n", text, TABLE)

    names = re.findall(r"`([^`]+)`", table)

    assert names
    assert all(codecs.lookup(name) for name in names)


def picture_with_captions(pair: bytes) -> np.ndarray:
    """Give a black picture that holds two bytes in its line 21, as a tape has them.

    The signal has 7 waves, then the bits 0, 0, 1, then the bytes with odd parity.
    """
    odd = [each | (0 if each.bit_count() % 2 else 128) for each in pair]
    bits = np.array([0, 0, 1, *(each >> k & 1 for each in odd for k in range(8)), 0])
    place = (np.arange(720) - 14) / 26.81
    waves = (0.5 - 0.5 * np.cos(2 * np.pi * place)) * (place >= 0)
    line = np.where(
        place < WAVES, waves, bits[np.clip(place.astype(int) - WAVES, 0, 19)]
    )
    picture = np.full((486, 720), 16, "u1")
    picture[1] = 16 + 110 * line
    return picture


def test_the_captions_line_gives_each_row_of_text_on_its_own_line() -> None:
    """The codes for an accent and for italic text stay in the row."""
    start, row, end = b"\x14\x20", b"\x14\x60", b"\x14\x2f"
    accent, italic = b"\x12\x21", b"\x11\x2e"
    first = [start, start, b"CA", b"FE", accent, accent, b"S\0"]
    second = [row, row, b"SO", italic, b"ON", end, end, b"\0\0"]
    pairs = first + second
    frames = np.stack([picture_with_captions(pair) for pair in pairs])
    Path("tape.gray").write_bytes(frames.tobytes())
    raw = ("-f", "rawvideo", "-pix_fmt", "gray", "-s", "720x486", "-i", "tape.gray")
    make(Path("tape.mkv"), *raw, codecs=("-c:v", "ffv1"))
    words = shlex.split(block(SOUND, "readeia608"))
    ffmpeg = [imageio_ffmpeg.get_ffmpeg_exe(), *words[1 : words.index("|")]]
    data = process.run(ffmpeg, timeout=30).stdout
    Path("data.txt").write_text(data, encoding="utf-8")

    read = "import sys; sys.stdin = open('data.txt')\n"
    shown = run("-c", read + one_line(SOUND, "readeia608"))

    assert shown == "CAFES\nSO ON\n"
