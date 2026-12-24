"""The parts that two recordings share, from the rows of their sound or their picture.

The search compares each window of 10 s of the first recording with each place of the
second one, at each speed. A shared part gives some windows in sequence whose places
stay on one line. Chance gives a high score for one window, but not for such a chain.
"""

from collections.abc import Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np

from lost_media_toolkit.services.recording_rows import ROWS_A_SECOND, THREADS, Rows

WINDOW = 10 * ROWS_A_SECOND
STEP = WINDOW // 2
# The matrix library of numpy uses one thread for a product up to about this size, and
# all cores above it. Then the threads of the pool wait for each other.
LARGEST_PRODUCT = 60_000
# A part with less change than this gives no proof: silence, or a picture that is still.
QUIET = 0.08
# A chain can have a hole of this length, for example a still scene or a silent one.
LONGEST_HOLE = 30 * ROWS_A_SECOND
# The place of a window can be wrong by this number of rows. The true speed can be
# between two steps, so the error also grows with this part of the distance of windows.
LOOSE = 3
LOOSE_SPEED = 0.01
LOOSEST = int(LOOSE + LOOSE_SPEED * LONGEST_HOLE)
# The agreement of a row is the mean of this number of rows, which is about 4 s.
NEAR = 33
# The part ends when its rows do not agree for this time. A row that is quiet in one of
# the two counts less, so there it ends after 5 s to 10 s.
LONGEST_DIFFERENCE = 3 * ROWS_A_SECOND
ONE_QUIET = 0.3
SHORTEST = 4 * ROWS_A_SECOND
# From this length, the places of the windows give a better speed than the steps.
LONG = 60 * ROWS_A_SECOND
# Two sounds that repeat agree at each place. A limit for the places of a window and for
# the chains of two recordings stops work that grows with the square of the length.
MOST_PLACES = 30
MOST_CHAINS = 1000
# A sound with an equal beat or a picture with one light agrees at other times too. A
# part is alone when a shift of 1 s to 30 s gives less than this part of its score.
ALONE = 0.7
# From this score, chance and repetition do not make two different recordings agree.
SURE = 0.9
# The number of places in a part where the command tests one minute.
MINUTES = 5
SHIFTS = range(ROWS_A_SECOND, 30 * ROWS_A_SECOND + 1)
# At almost equal scores, the usual speed is correct.
USUAL_SPEED = 1.03

type Place = tuple[float, int, int]


@dataclass(frozen=True)
class Kind:
    """How to compare the sound or the picture, and what a score proves.

    `least` is the lowest score of a window that a chain can use. `match` and `weak` are
    the limits of the score of a part of 10 s, and a longer part needs a lower one, as
    `strength` tells. The score of a match is never below `clear`.
    """

    name: str
    speeds: tuple[float, ...]
    least: float
    weak: float
    match: float
    clear: float

    def verdict(self, score: float, seconds: float) -> str:
        """Tell what the score of a part proves."""
        strength = score * (seconds * ROWS_A_SECOND / WINDOW) ** 0.5
        if strength >= self.match and score >= self.clear:
            return "match"
        return "weak" if strength >= self.weak else "none"


def _steps(size: float) -> tuple[float, ...]:
    count = round(0.1 / size)
    return tuple(round(1 + size * step, 2) for step in range(-count, count + 1))


SOUND = Kind("sound", _steps(0.01), least=0.12, weak=0.2, match=0.3, clear=0.25)
PICTURE = Kind("picture", _steps(0.02), least=0.25, weak=0.65, match=0.75, clear=0.4)


@dataclass(frozen=True)
class Part:
    """A part that two recordings share, with its times in seconds.

    A speed of 1.04 means that the second recording plays 4% faster.
    """

    a: tuple[float, float]
    b: tuple[float, float]
    speed: float
    score: float
    verdict: str
    kinds: tuple[str, ...]

    @property
    def seconds(self) -> float:
        """Give the length of the part in the first recording."""
        return self.a[1] - self.a[0]


def _energy(rows: Rows) -> np.ndarray:
    return (rows * rows).sum(axis=1, dtype="f8")


def _norm(one: np.ndarray, two: np.ndarray, least: float) -> np.ndarray:
    return np.sqrt(np.maximum(one, least) * np.maximum(two, least))


def _places(first: Rows, second: Rows, least: float) -> Iterator[Place]:
    """Give the score, the window and its best place in each part of the second."""
    size, width = 2 * WINDOW, first.shape[1]
    # A copy can start or end some rows earlier, so a place can be partly outside.
    parts = max(1, -(-(len(second) + 2 * LOOSE - WINDOW + 1) // WINDOW))
    after = (parts + 1) * WINDOW - len(second) - LOOSE
    padded = np.pad(second, ((LOOSE, after), (0, 0)))
    blocks = np.stack([padded[at * WINDOW :][:size] for at in range(parts)])
    spectrum = np.fft.rfft(blocks, axis=1).transpose(1, 2, 0)
    total = np.pad(np.cumsum(_energy(padded)), (1, 0))
    held = (total[WINDOW:-1] - total[: -WINDOW - 1]).reshape(parts, WINDOW)
    floor = QUIET * WINDOW * width
    last = len(first) - WINDOW
    # The last window holds the end of the recording.
    starts = np.unique(np.append(np.arange(0, last + 1, STEP), last))
    at_once = max(1, LARGEST_PRODUCT // (width * parts))
    for some in np.array_split(starts, len(starts) // at_once + 1):
        windows = np.stack([first[at : at + WINDOW] for at in some])
        own = (windows * windows).sum(axis=(1, 2))[None, :, None]
        turned = np.fft.rfft(windows, size, axis=1).conj().transpose(1, 0, 2)
        score = np.fft.irfft(turned @ spectrum, size, axis=0)[:WINDOW]
        score /= _norm(own, held.T[:, None, :], floor)
        place = score.argmax(axis=0)
        best = np.take_along_axis(score, place[None], axis=0)[0]
        if parts > MOST_PLACES:
            least_of_window = np.partition(best, -MOST_PLACES, axis=1)[:, -MOST_PLACES]
            best[best < least_of_window[:, None]] = 0
        for window, part in np.argwhere(best >= least):
            at = int(part) * WINDOW + int(place[window, part]) - LOOSE
            yield float(best[window, part]), int(some[window]), at


def _chains(places: Iterable[Place]) -> list[list[Place]]:
    """Join the places of windows in sequence when they stay on one line."""
    chains: list[list[Place]] = []
    # The last chain at each distance between the two recordings. Two long recordings
    # have thousands of open chains, so a search through all of them takes minutes.
    latest: dict[int, list[Place]] = {}
    for place in sorted(places, key=lambda each: (each[1], -each[0])):
        _, at, there = place
        offset = there - at
        near = [
            (gap, abs(offset - other), other)
            for other in range(offset - LOOSEST, offset + LOOSEST + 1)
            if other in latest
            and (gap := at - latest[other][-1][1]) <= LONGEST_HOLE
            and abs(offset - other) <= LOOSE + LOOSE_SPEED * gap
        ]
        chain: list[Place] = []
        if near:
            gap, _, other = min(near)
            # A place at the edge of two parts of the search comes two times.
            if gap == 0:
                continue
            chain = latest.pop(other)
        else:
            chains.append(chain)
        chain.append(place)
        latest[offset] = chain
    return chains


def _near_sum(values: np.ndarray) -> np.ndarray:
    return np.convolve(np.pad(values, NEAR // 2), np.ones(NEAR), "valid")


def _stretches(
    first: Rows, second: Rows, chain: list[Place], kind: Kind
) -> Iterator[Part]:
    """Give each stretch of the line of a chain where the rows agree.

    The times are in rows, and the speed is the one against the rows of the second one.
    """
    scores, starts, places = (np.array(each) for each in zip(*chain, strict=True))
    middle = WINDOW // 2
    rows = np.arange(
        max(0, starts[0] - WINDOW), min(len(first), starts[-1] + 2 * WINDOW)
    )
    there = rows + np.interp(rows, starts + middle, places - starts).round().astype(int)
    inside = (there >= 0) & (there < len(second))
    rows, there = rows[inside], there[inside]
    one, two = first[rows], second[there].astype("f4")
    both = (one * two).sum(axis=1)
    powers = _energy(one), _energy(two)
    width = first.shape[1]
    near = [_near_sum(power) for power in powers]
    agreement = _near_sum(both) / _norm(*near, QUIET * NEAR * width)
    limit = float(scores.mean()) / 2
    content = np.sum([power >= QUIET * NEAR * width for power in near], axis=0)
    # Two rows with content differ. One quiet row can also hide in the noise of a copy.
    differs = np.where(agreement < limit, np.choose(content, (0, ONE_QUIET, 1)), 0)
    for begin, end in _runs(agreement >= limit, differs):
        start, stop = _exact(both - limit * _norm(*powers, 0), begin, end)
        if stop - start < SHORTEST:
            continue
        floor = QUIET * (stop - start) * width
        held = [power[start:stop].sum() for power in powers]
        slope = 1.0
        if stop - start >= LONG:
            slope = float(np.polyfit(rows[start:stop], there[start:stop], 1)[0])
        score = float(both[start:stop].sum() / _norm(*held, floor))
        # A quiet row proves nothing, so it does not make the part stronger.
        proof = np.count_nonzero(content[start:stop] == len(near)) / ROWS_A_SECOND
        yield Part(
            a=(rows[start], rows[stop - 1] + 1),
            b=(there[start], there[stop - 1] + 1),
            speed=slope,
            score=score,
            verdict=kind.verdict(score, proof),
            kinds=(kind.name,),
        )


def _runs(agrees: np.ndarray, differs: np.ndarray) -> Iterator[tuple[int, int]]:
    """Give the runs of rows that agree, over short differences and quiet rows."""
    rows = np.flatnonzero(agrees)
    divided = np.diff(np.cumsum(differs)[rows]) > LONGEST_DIFFERENCE
    starts = np.concatenate([rows[:1], rows[1:][divided]])
    ends = np.concatenate([rows[:-1][divided], rows[-1:]]) + 1
    yield from zip(starts.tolist(), ends.tolist(), strict=True)


def _is_alone(first: Rows, second: Rows, part: Part) -> bool:
    """Tell if a part agrees much better than the same part at other times.

    The times of the part are in rows, as `_stretches` gives them. One minute that does
    not repeat is enough, so the function tests some of them in a long part.
    """
    rows = np.arange(*part.a)
    there = np.linspace(*part.b, len(rows), endpoint=False).astype(int)
    for start in np.linspace(0, max(0, len(rows) - LONG), MINUTES).astype(int):
        piece = slice(start, start + LONG)
        own = _agreement(first, second, rows[piece], there[piece])
        if own > part.score / 2 and all(
            _agreement(first, second, rows[piece], there[piece] + shift) <= ALONE * own
            for size in SHIFTS
            for shift in (size, -size)
        ):
            return True
    return False


def _agreement(first: Rows, second: Rows, rows: Rows, there: Rows) -> float:
    """Give the score of some rows, or 0 when most of them are outside the second."""
    inside = (there >= 0) & (there < len(second))
    if inside.sum() < len(rows) / 2:
        return 0
    one, two = first[rows[inside]], second[there[inside]].astype("f4")
    return float((one * two).sum() / _norm((one * one).sum(), (two * two).sum(), 1))


def _exact(gain: np.ndarray, begin: int, end: int) -> tuple[int, int]:
    """Move the two ends of a run to the rows where the agreement starts and stops."""
    total = np.pad(np.cumsum(gain), (1, 0))
    reach = NEAR // 2
    first = max(0, begin - reach)
    start = first + int(total[first : begin + reach].argmin())
    before_end = max(start, end - reach)
    return start, before_end + int(total[before_end : end + reach + 1].argmax())


def shared_parts(first: Rows, second: Mapping[float, Rows], kind: Kind) -> list[Part]:
    """Give the parts that two recordings share, with the strongest one first.

    `second` holds the rows of the second recording at each speed of `kind`.
    """
    # One stream of a file can be shorter than one window.
    missing = max(0, WINDOW - len(first))
    first = np.pad(first.astype("f4"), ((0, missing), (0, 0)))

    def at_speed(speed: float) -> list[tuple[float, float, list[Place]]]:
        found = []
        for chain in _chains(_places(first, second[speed].astype("f4"), kind.least)):
            total = sum(score for score, _, _ in chain)
            rows = min(chain[-1][1] - chain[0][1] + WINDOW, len(chain) * WINDOW)
            seconds = rows / ROWS_A_SECOND
            if kind.verdict(total / len(chain), seconds) != "none":
                found.append((total * (USUAL_SPEED if speed == 1 else 1), speed, chain))
        return found

    with ThreadPoolExecutor(THREADS) as pool:
        chains = [each for some in pool.map(at_speed, kind.speeds) for each in some]
    covered: tuple[list[tuple[float, float]], ...] = ([], [])
    parts = []
    for _, speed, chain in sorted(chains, key=lambda each: -each[0])[:MOST_CHAINS]:
        for stretch in _stretches(first, second[speed], chain, kind):
            a = _seconds(stretch.a, 1)
            b = _seconds(stretch.b, speed)
            verdict = stretch.verdict
            # The same part at another speed, or music that repeats in the two.
            again = _covered(a, covered[0]) and _covered(b, covered[1])
            if verdict == "none" or again:
                continue
            sure = verdict == "weak" or stretch.score >= SURE
            if not sure and not _is_alone(first, second[speed], stretch):
                verdict = "weak"
            covered[0].append(a)
            covered[1].append(b)
            exact = speed / stretch.speed
            parts.append(Part(a, b, exact, stretch.score, verdict, (kind.name,)))
    return parts


def _seconds(rows: tuple[float, float], speed: float) -> tuple[float, float]:
    start, end = rows
    return float(start) / speed / ROWS_A_SECOND, float(end) / speed / ROWS_A_SECOND


def _covered(part: tuple[float, float], others: Sequence[tuple[float, float]]) -> bool:
    """Tell if the other parts hold half of a part or more."""
    left = sum(end - start for start, end in uncovered(part, others))
    return left <= (part[1] - part[0]) / 2


def uncovered(
    part: tuple[float, float], others: Sequence[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Give the pieces of a part that no other part holds."""
    at, end = part
    left = []
    for other in sorted(others):
        if other[0] >= end:
            break
        if other[0] > at:
            left.append((at, other[0]))
        at = max(at, other[1])
    if at < end:
        left.append((at, end))
    return left
