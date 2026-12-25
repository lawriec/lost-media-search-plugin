"""The rows of a recording, which `lmt compare` compares with those of another one.

A recording gives eight rows for each second of its sound and of its picture. A row of
the sound holds the marks of its bands. A row of the picture tells how the brightness of
each part of the picture changes against the other parts.
"""

import os
from collections.abc import Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from lost_media_toolkit.client import ffmpeg
from lost_media_toolkit.models.media import Media
from lost_media_toolkit.services import sound_marks

ROWS_A_SECOND = 8

RATE = 8000
WINDOW = 4096
BANDS = np.geomspace(300, 3000, 34)

SIDE = 64
PIXELS = SIDE * SIDE
GRID = 6
PICTURES_AT_ONCE = 1024
# A change is the difference between two pictures that are this number of rows apart.
STEP = 4
# The size of the changes near a time is the mean of this number of rows, about 4 s.
NEAR = 33
# A change of less than this number of grey levels is mostly the noise of the encoder.
NOISE = 0.5
# One large change, such as a cut, must not decide where the picture is.
LARGEST = 20
# A line of the picture is a still border when it changes less than this part of the
# lines in the middle.
STILL = 0.4

THREADS = min(4, os.cpu_count() or 1)

type Rows = np.ndarray


@dataclass(frozen=True)
class Recording:
    """The length of a recording, and its rows at each speed.

    `sound` or `picture` is empty when the recording has no sound or no picture.
    """

    seconds: float
    sound: Mapping[float, Rows]
    picture: Mapping[float, Rows]


def _sound_rows(padded: np.ndarray, speed: float) -> Rows:
    """Give the rows of a sound that plays `speed` times as fast as the other one.

    `padded` is the sound with the silence of half a window at each end, so the middle
    of the first window is the start of the sound.
    """
    count = int((len(padded) - WINDOW) * speed * ROWS_A_SECOND / RATE)
    # A row is the difference between two windows, so the last row needs one more.
    starts = (np.arange(count + 1) * RATE / ROWS_A_SECOND / speed).astype(int)
    edges = (BANDS * speed * WINDOW / RATE).round().astype(int)
    rows = sound_marks.marks(padded, starts, window=WINDOW, edges=edges)
    return rows.astype("i1")


def _pictures(path: Path) -> Iterator[np.ndarray]:
    """Give the small pictures of a file in parts, with one row for each picture."""
    count = path.stat().st_size // PIXELS
    for start in range(0, count, PICTURES_AT_ONCE):
        part = np.fromfile(
            path, "u1", count=PICTURES_AT_ONCE * PIXELS, offset=start * PIXELS
        )
        yield part.reshape(-1, PIXELS).astype("f4")


def _moving_part(path: Path) -> tuple[slice, slice]:
    """Give the rows and the columns that change, without a border that is still.

    The border is a black bar, or the room around a television screen.
    """
    total = np.zeros(PIXELS)
    for part in _pictures(path):
        changes = part[STEP:] - part[:-STEP]
        # A camera changes its exposure, and then the full picture changes.
        changes -= np.median(changes, axis=1, keepdims=True)
        total += (np.clip(changes, -LARGEST, LARGEST) ** 2).sum(axis=0)
    size = np.sqrt(total).reshape(SIDE, SIDE)
    found = []
    for axis in (1, 0):
        lines = np.percentile(size, 75, axis=axis)
        moving = np.nonzero(lines >= STILL * np.percentile(lines, 85))[0]
        found.append(slice(int(moving[0]), int(moving[-1]) + 1))
    return found[0], found[1]


def _shares(lines: slice) -> np.ndarray:
    """Give the part of each line that each cell of the grid holds."""
    edges = np.linspace(lines.start, lines.stop, GRID + 1)
    places = np.arange(SIDE)
    inside = np.minimum(edges[1:, None], places + 1) - np.maximum(
        edges[:-1, None], places
    )
    shares = inside.clip(0)
    return (shares / shares.sum(axis=1, keepdims=True)).astype("f4")


def _brightness(path: Path) -> np.ndarray:
    """Give the brightness of each cell of the grid, for each small picture."""
    rows, columns = (_shares(lines) for lines in _moving_part(path))
    parts = [
        rows @ part.reshape(-1, SIDE, SIDE) @ columns.T for part in _pictures(path)
    ]
    return np.concatenate(parts).reshape(-1, GRID * GRID)


def _moves(cells: np.ndarray) -> bool:
    """Tell if a picture changes for one second or more.

    A still picture also changes a little, because of the encoder.
    """
    changes = cells[STEP:] - cells[:-STEP]
    changes -= changes.mean(axis=1, keepdims=True)
    size = np.sqrt((changes**2).mean(axis=1))
    return int((size > NOISE).sum()) >= ROWS_A_SECOND


def _picture_rows(cells: np.ndarray, speed: float) -> Rows:
    """Give the rows of a picture that plays `speed` times as fast as the other one."""
    places = np.arange(int(len(cells) * speed)) / speed
    before = places.astype(int)
    after = np.minimum(before + 1, len(cells) - 1)
    share = (places - before)[:, None].astype("f4")
    slow = cells[before] * (1 - share) + cells[after] * share
    padded = np.pad(slow, ((STEP // 2, STEP // 2), (0, 0)), "edge")
    changes = padded[STEP:] - padded[:-STEP]
    changes -= changes.mean(axis=1, keepdims=True)
    power = np.pad((changes**2).mean(axis=1), NEAR // 2, "edge")
    size = np.sqrt(np.convolve(power, np.full(NEAR, 1 / NEAR), "valid"))
    changes /= size[:, None] + NOISE
    return (changes / np.sqrt(changes**2 + 1)).astype("f4")


def read(
    source: Path,
    media: Media,
    folder: Path,
    *,
    sound_speeds: Sequence[float],
    picture_speeds: Sequence[float],
) -> Recording:
    """Read a file, and give its rows at each of the speeds.

    `folder` holds the raw samples and pictures for a short time.
    """
    samples, pictures = ffmpeg.extract_for_comparison(
        source, media, folder, rate=RATE, small=(ROWS_A_SECOND, SIDE)
    )
    sound = np.fromfile(samples, "<i2") if media.has_audio else np.empty(0, "<i2")
    cells = np.empty((0, 0))
    # The file of a music upload often has one picture, which has no change.
    if media.has_video and pictures.stat().st_size > STEP * PIXELS:
        cells = _brightness(pictures)
        cells = cells if _moves(cells) else cells[:0]
    if media.has_audio and len(cells):
        # A damaged file can give a start after its own end.
        end = media.duration or len(cells) / ROWS_A_SECOND
        late = min(ffmpeg.sound_start(source), end)
        sound = np.pad(sound, (int(late * RATE), 0))
    with ThreadPoolExecutor(THREADS) as pool:
        # One copy with the silence, because the sound of two hours needs 0.1 GB.
        padded = np.pad(sound, WINDOW // 2)
        heard = pool.map(lambda speed: _sound_rows(padded, speed), sound_speeds)
        seen = pool.map(lambda speed: _picture_rows(cells, speed), picture_speeds)
        return Recording(
            max(len(sound) / RATE, len(cells) / ROWS_A_SECOND),
            dict(zip(sound_speeds, heard, strict=True)) if sound.any() else {},
            dict(zip(picture_speeds, seen, strict=True)) if len(cells) else {},
        )
