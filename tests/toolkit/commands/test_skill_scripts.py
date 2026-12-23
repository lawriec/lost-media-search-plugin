"""The scripts in the Markdown files of the skill do what their entries tell."""

import codecs
import re
import shlex
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from lost_media_toolkit.client import process

from tests.toolkit.make_media import make

SKILL = Path(__file__).parents[3] / (
    "plugins/lost-media-toolkit/skills/lost-media-search"
)
SOUND = SKILL / "techniques" / "audio-and-video.md"
LANGUAGE = SKILL / "techniques" / "foreign-language.md"
TABLE = re.MULTILINE | re.DOTALL
WAVES = 7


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
