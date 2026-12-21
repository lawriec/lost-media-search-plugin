"""The lines of a transcript: read them, join two parts, and write them."""

import re
from collections.abc import Iterable
from itertools import accumulate
from typing import NamedTuple

from lost_media_toolkit.models.timestamps import clock

NO_SPEECH = "NO SPEECH"
# Two parts overlap by this many seconds, so that no word at an edge gets lost.
OVERLAP = 5.0
# The model gives the time of one utterance with a difference of some seconds.
SLACK = 3.0
# A shorter match can be chance.
MIN_MATCH = 8
# A short line such as "No." is a copy only when its time is almost the same.
NEAR = 1.0
# The model can add bold marks, a list mark, a part of a second or an end time.
TIMED = re.compile(
    r"[-*\s]*\[(?:(\d+):)?(\d+):(\d+)(?:\.\d+)?(?:\s*-[^\]]*)?\][*\s]*(.*)"
)
SPEAKER = re.compile(r"[^:]{1,40}: ")


class Line(NamedTuple):
    """One utterance: its start in seconds, and the speaker with the words."""

    time: float
    text: str


def parse(answer: str, start: float) -> list[Line]:
    """Give the lines of one answer. Text before the first time gets `start`."""
    lines: list[Line] = []
    for row in filter(None, map(str.strip, answer.splitlines())):
        timed = TIMED.fullmatch(row)
        if timed:
            hours, minutes, seconds, text = timed.groups()
            time = int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds)
            if text.strip("*.") != NO_SPEECH:
                lines.append(Line(time, text))
        elif row.strip("[]*.") == NO_SPEECH:
            continue
        elif lines:
            lines[-1] = Line(lines[-1].time, f"{lines[-1].text} {row}")
        else:
            lines.append(Line(start, row))
    return lines


def render(lines: Iterable[Line]) -> str:
    """Give the text of a transcript, with one line for each utterance."""
    return "".join(f"[{clock(line.time)}] {line.text}\n" for line in lines)


def join(before: list[Line], after: list[Line], *, start: float) -> list[Line]:
    """Add the lines of a part that starts at `start`, with no line two times.

    Only the seconds that the two parts share can hold a copy.
    """
    joined = list(before)
    first_copy = max(
        (n for n, line in enumerate(before) if line.time < start), default=0
    )
    copies = range(first_copy, len(before))
    for line in after:
        shared = line.time <= start + OVERLAP + SLACK
        new = _without_copy(joined, copies, line) if shared else line
        if new is not None:
            joined.append(new)
    return joined


def _without_copy(joined: list[Line], copies: range, line: Line) -> Line | None:
    """Give the new part of a line, or None when an earlier line has all of it.

    When the earlier line is the shorter copy, the full line takes its place.
    """
    speaker, words = _split(line.text)
    new = _key(words)
    for index in copies:
        old = _key(_split(joined[index].text)[1])
        near = abs(line.time - joined[index].time) <= NEAR
        if (new == old and near) or (len(new) >= MIN_MATCH and new in old):
            return None
        if len(old) >= MIN_MATCH and old in new:
            joined[index] = Line(joined[index].time, line.text)
            return None
        shared = _shared(old, new)
        if shared:
            return Line(line.time, speaker + _after(words, shared))
    return line


def _split(text: str) -> tuple[str, str]:
    named = SPEAKER.match(text)
    return (named[0], text[named.end() :]) if named else ("", text)


def _key(words: str) -> str:
    """Give only the letters and digits, so that a comma makes no difference."""
    return "".join(filter(str.isalnum, words.casefold()))


def _shared(old: str, new: str) -> int:
    """Give how many letters at the end of `old` are also the start of `new`."""
    sizes = range(min(len(old), len(new)) - 1, MIN_MATCH - 1, -1)
    return next((size for size in sizes if old.endswith(new[:size])), 0)


def _after(words: str, letters: int) -> str:
    """Give the words after the first letters and digits, with no space before."""
    counts = accumulate(len(_key(char)) for char in words)
    last = sum(1 for count in counts if count < letters)
    return words[last + 1 :].lstrip(" ,.")
