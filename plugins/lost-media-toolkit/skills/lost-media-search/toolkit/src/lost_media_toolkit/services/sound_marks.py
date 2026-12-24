"""The marks of a sound, which tell if two sounds are the same recording.

A mark tells if the power of a band rises or falls against the next band, from one
moment to the next. The marks stay almost the same after noise, a new encode or a change
of loudness.
"""

import numpy as np

# The Fourier transform of this number of windows at a time needs about 100 MB.
WINDOWS_AT_ONCE = 2048


def marks(
    sound: np.ndarray, starts: np.ndarray, *, window: int, edges: np.ndarray
) -> np.ndarray:
    """Give one row for each step of time, with 1, 0 or -1 for each pair of bands.

    `starts` holds the first sample of each window, and `edges` holds the first line of
    the spectrum of each band.
    """
    windows = np.lib.stride_tricks.sliding_window_view(sound, window)
    shape = np.hanning(window).astype("f4")
    loudness = []
    for some in np.array_split(starts, len(starts) // WINDOWS_AT_ONCE + 1):
        power = abs(np.fft.rfft(windows[some] * shape)) ** 2
        bands = np.add.reduceat(power, edges, axis=1)[:, :-1]
        loudness.append(np.log(bands + 1))
    steps = np.diff(np.diff(np.concatenate(loudness), axis=1), axis=0)
    return np.sign(steps).astype("f4")
