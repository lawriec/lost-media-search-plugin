"""The conversion of downloaded captions to clean text with times."""

import html
import json
import re
from dataclasses import dataclass, replace
from pathlib import Path

from lost_media_toolkit.client import files
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.timestamps import clock

FORMATS = ("json3", "vtt", "srt")
JSON3_KEYS = {"events", "wireMagic"}
CLOCK = r"(?:(\d+):)?(\d+):(\d+)[.,](\d{1,3})"
TIMING = re.compile(rf"\s*{CLOCK}\s*-->\s*{CLOCK}")
# The start of an SRT cue. Some files have no empty line or too many before a time.
SRT_START = re.compile(
    rf"^(?:[ \t]*\d+[ \t]*\n\s*)?(?=[ \t]*{CLOCK}[ \t]*-->)", re.MULTILINE
)
TAG = re.compile(r"</?[a-zA-Z][^<>]*>|<[\d:.]+>|\{\\[^{}]*\}")
TIME_TAG = re.compile(r"<[\d:]+\.\d{3}>")
SHORT_CUE = 0.0105
SHORT_SHARE = 4
NOT_CAPTIONS = ("NOTE", "STYLE", "REGION")


@dataclass(frozen=True)
class Converted:
    """The text file of a caption file, and its lines."""

    format: str
    lines: list[str]
    path: Path


@dataclass(frozen=True)
class Cue:
    """The rows of text that a video shows between two times, in seconds."""

    start: float
    end: float
    rows: list[str]


def _json3_cues(text: str) -> list[Cue]:
    data = json.loads(text)
    if not JSON3_KEYS & data.keys():
        message = "it has no events"
        raise ValueError(message)
    return [
        Cue(
            event["tStartMs"] / 1000,
            (event["tStartMs"] + event.get("dDurationMs", 0)) / 1000,
            "".join(part.get("utf8", "") for part in event["segs"]).splitlines(),
        )
        for event in data.get("events", [])
        if "segs" in event
    ]


def _seconds(hours: str | None, minutes: str, seconds: str, part: str) -> float:
    whole = int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds)
    return whole + float(f"0.{part}")


def _block_cues(text: str) -> list[Cue]:
    """Read the blocks of a VTT or SRT file, which have an empty line between them."""
    cues: list[Cue] = []
    for block in re.split(r"\n{2,}", text):
        rows = block.split("\n")
        place = next((i for i, row in enumerate(rows) if "-->" in row), None)
        if place is not None:
            times = TIMING.match(rows[place])
            if times is None:
                message = f"the time '{rows[place].strip()}' is damaged"
                raise ValueError(message)
            start, end = _seconds(*times.groups()[:4]), _seconds(*times.groups()[4:])
            cues.append(Cue(start, end, rows[place + 1 :]))
        elif cues and not block.startswith(NOT_CAPTIONS):
            cues[-1].rows.extend(["", *rows])
    return cues


def _clean(row: str) -> str:
    return " ".join(html.unescape(TAG.sub("", row)).split())


def _rolls(text: str, cues: list[Cue]) -> bool:
    """Tell if each new line also shows the line before it, as in auto captions.

    Such a file has a time tag for each word. After a change of format the tags
    can be absent, but about half of the cues still take only 10 ms.
    """
    short = sum(cue.end - cue.start <= SHORT_CUE for cue in cues)
    return bool(TIME_TAG.search(text)) or short * SHORT_SHARE > len(cues)


def _new_rows(before: list[str], rows: list[str]) -> list[str]:
    """Give the rows that do not repeat the last rows of the cue before."""
    for count in range(min(len(before), len(rows)), 0, -1):
        if before[-count:] == rows[:count]:
            return rows[count:]
    return rows


def _unrolled(cues: list[Cue]) -> list[Cue]:
    """Remove the rows that a cue repeats from the cue before it.

    An empty first row stays in the comparison: it shows that the row below it is
    new speech, also when the words are the same.
    """
    new: list[Cue] = []
    before: list[str] = []
    for cue in cues:
        rows = [_clean(row) for row in cue.rows]
        new.append(replace(cue, rows=_new_rows(before, rows)))
        while rows and not rows[-1]:
            rows.pop()
        before = rows
    return new


def _line(cue: Cue) -> str | None:
    words = " ".join(row for row in map(_clean, cue.rows) if row)
    return f"[{clock(cue.start)}] {words}" if words else None


def _cues(text: str, kind: str) -> list[Cue]:
    if kind == "json3":
        return _json3_cues(text)
    cues = _block_cues(SRT_START.sub("\n\n", text) if kind == "srt" else text)
    if kind == "vtt" and not text.startswith("WEBVTT"):
        message = "it does not start with WEBVTT"
        raise ValueError(message)
    if kind == "srt" and not cues:
        message = "it has no time line"
        raise ValueError(message)
    return _unrolled(cues) if _rolls(text, cues) else cues


def _read(source: Path, kind: str) -> list[Cue]:
    try:
        return _cues(source.read_text(encoding="utf-8-sig"), kind)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        reason = f": {error}" if isinstance(error, ValueError) else ""
        message = f"{source.name} is not a correct {kind} file{reason}."
        raise InvalidInputError(
            message,
            code="captions_not_read",
            not_done="the command wrote no text.",
            next_step="open the file and look at its content. Download it again if it "
            "is an error page, or save it as UTF-8 if it has a different character "
            "set.",
        ) from error


def convert(source: Path, *, out: Path | None) -> Converted:
    """Write the captions of a file as lines of the form `[HH:MM:SS] text`."""
    files.require_file(source, not_done="the command wrote no text.")
    kind = source.suffix.lower().removeprefix(".")
    if kind not in FORMATS:
        message = f"{source.name} has no known caption format in its name."
        raise InvalidInputError(
            message,
            code="unsupported_format",
            not_done="the command wrote no text.",
            next_step="give a file with the extension .json3, .vtt or .srt. yt-dlp "
            "writes json3 with --sub-format json3.",
        )
    files.check_out(out)
    lines = [line for cue in _read(source, kind) if (line := _line(cue)) is not None]
    data = file_text("".join(f"{line}\n" for line in lines))
    path = files.write_result("captions", source.name, "txt", data, out=out)
    return Converted(format=kind, lines=lines, path=path)
