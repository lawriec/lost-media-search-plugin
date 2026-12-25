"""Small media files that a test makes with the real ffmpeg of the toolkit."""

from pathlib import Path

import imageio_ffmpeg
import numpy as np
from lost_media_toolkit.client import process

TONE = ("-f", "lavfi", "-i", "sine=frequency=440:sample_rate=16000")
PICTURE = ("-f", "lavfi", "-i", "testsrc=size=64x48:rate=10")
RATE = 8000
LONGEST = 7200
FRAMES_A_SECOND = 10
SHOT = 3 * FRAMES_A_SECOND


def make(
    path: Path, *inputs: str, seconds: float = 3, codecs: tuple[str, ...] = ()
) -> Path:
    """Write a file of `seconds` from the inputs, and give its path."""
    args = ["-v", "error", "-y", *inputs, *codecs, "-t", str(seconds), str(path)]
    process.run([imageio_ffmpeg.get_ffmpeg_exe(), *args], timeout=30)
    return path


def notes(seconds: int, seed: int) -> np.ndarray:
    """Give a melody of random chords, five each second."""
    rng = np.random.default_rng(seed)
    time = np.arange(RATE // 5) / RATE
    chords = rng.uniform(300, 2500, (seconds * 5, 4, 1))
    return (np.sin(2 * np.pi * chords * time).sum(axis=1) * np.exp(-9 * time)).ravel()


def save(name: str, sound: np.ndarray) -> str:
    """Write a WAV file with the ffmpeg of the toolkit, and give its name."""
    raw = Path(f"{name}.raw")
    raw.write_bytes((sound * 5000).astype("<i2").tobytes())
    source = ("-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", str(raw))
    return str(make(Path(f"{name}.wav"), *source, seconds=LONGEST))


def at_speed(sound: np.ndarray, speed: float) -> np.ndarray:
    """Give the sound as a player at another speed plays it."""
    return np.interp(np.arange(0, len(sound), speed), np.arange(len(sound)), sound)


def film(seconds: int, seed: int) -> np.ndarray:
    """Give the grey pictures of a film whose shots have parts that change."""
    rng = np.random.default_rng(seed)
    count = seconds * FRAMES_A_SECOND
    shots = count // SHOT + 1
    start, change = rng.uniform(40, 200, (2, shots, 6, 8))
    time = np.arange(count)
    share = (time % SHOT / SHOT)[:, None, None]
    small = start[time // SHOT] * (1 - share) + change[time // SHOT] * share
    return np.kron(small, np.ones((8, 8))).astype("u1")


def save_film(
    name: str,
    pictures: np.ndarray,
    sound: np.ndarray | None = None,
    *,
    speed: float = 1,
) -> str:
    """Write a video, with a sound or with none, and give its name."""
    raw = Path(f"{name}.grey")
    raw.write_bytes(pictures.tobytes())
    height, width = pictures.shape[1:]
    form = ("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{width}x{height}")
    inputs = [*form, "-r", str(FRAMES_A_SECOND * speed), "-i", str(raw)]
    if sound is not None:
        inputs += ["-i", save(f"{name}-sound", at_speed(sound, speed))]
    codecs = ("-c:v", "mpeg4", "-q:v", "5")
    return str(make(Path(f"{name}.mkv"), *inputs, seconds=LONGEST, codecs=codecs))
