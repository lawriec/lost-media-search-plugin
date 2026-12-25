"""The transcript of `lmt transcribe`: parts, the resume after a stop, and the file."""

import hashlib
import json
import math
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path

from lost_media_toolkit.client import ffmpeg, http, state, terminal
from lost_media_toolkit.client.files import check_out, result_path
from lost_media_toolkit.models import config, prices, transcript
from lost_media_toolkit.models.codes import InputCode
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.models.timestamps import clock
from lost_media_toolkit.models.transcript import OVERLAP, Line
from lost_media_toolkit.services import media_source, model_service
from lost_media_toolkit.services.ledger import Ledger
from lost_media_toolkit.services.media_source import Source, Span
from lost_media_toolkit.services.model_service import Answer, ModelService

INSTRUCTION = (
    "You write transcripts. Write one line for each utterance, "
    "in the form [MM:SS] Speaker: text. "
    "MM:SS is the time when the utterance starts, from the start of the full file. "
    "Speaker is the name when the media gives it, or else Speaker 1, Speaker 2 "
    "and so on. Write singing as its words, with the speaker Singer. "
    "Write the words in the language of the speaker, and do not translate. "
    "Write only what you hear, and do not guess. "
    f"If there is no speech and no singing, write only {transcript.NO_SPEECH}."
)
REQUEST = "Write the transcript."
FLAC = "audio/flac"
FOLDER = "transcripts"
# The output tokens for each second of speech, with the thought tokens.
TEXT_RATE = 10
MINUTE = 60
CONTINUES = " The same command continues with the next part."


@dataclass(frozen=True)
class Job:
    """One transcript: the source, its range, the seconds of a part, and the model."""

    source: Source
    span: Span
    part: float
    model: str
    out: Path | None = None


@dataclass
class Transcript:
    """The transcript so far, with its finished parts."""

    path: Path | None = None
    total: int = 0
    starts: list[float] = field(default_factory=list)
    done: list[list[Line]] = field(default_factory=list)
    model: str = ""

    def as_dict(self) -> dict[str, object]:
        """Give the fields of the JSON result."""
        return {
            "path": str(self.path) if self.path else None,
            "parts_done": len(self.done),
            "parts_total": self.total,
            "complete": len(self.done) == self.total,
            "model": self.model,
        }


@dataclass(frozen=True)
class Place:
    """Where a job keeps its work: the ledger, the record, and the key of its media."""

    ledger: Ledger
    record: Path
    identity: str


def parts(start: float, end: float, length: float) -> list[tuple[float, float]]:
    """Give the start and the end of each part.

    Two parts overlap, and a rest of up to half a part goes with the part before it.
    """
    found = []
    while end - start > 1.5 * length:
        found.append((start, start + length + OVERLAP))
        start += length
    return [*found, (start, end)]


def estimate(job: Job) -> tuple[Tokens, int]:
    """Give the estimated tokens and the number of parts, or stop."""
    if not job.source.has_audio:
        message = f"{job.source.name} has no sound."
        raise _unusable(message, "use lmt ask for a silent film.", "no_sound")
    media_source.check_span(job.source, job.span)
    seconds = job.span.seconds(job.source.duration)
    if seconds is None:
        message = f"the length of {job.source.name} is unknown."
        next_step = (
            "give the length of the media with --end. "
            "yt-dlp shows it with --print duration_string."
        )
        raise _unusable(message, next_step, "no_length")
    found = _parts(job, job.source.duration)
    return _tokens(found), len(found)


def _tokens(ranges: list[tuple[float, float]]) -> Tokens:
    # The overlap of the parts also costs tokens.
    heard = sum(end - start for start, end in ranges)
    return Tokens(
        input=round(heard * media_source.AUDIO_RATE),
        cached=0,
        output=round(heard * TEXT_RATE),
    )


def transcribe(job: Job, ledger: Ledger) -> Transcript:
    """Write the transcript, and continue one that stopped before its end.

    The cost limit is checked for all parts that remain, before the upload.
    """
    _, total = estimate(job)
    if job.out is not None:
        check_out(job.out)
    path = job.source.path
    identity = model_service.file_key(path) if path else job.source.url
    record = state.ensure(FOLDER) / f"{_key(job, identity)}.json"
    place = Place(ledger, record, identity)
    made = _saved(record)
    made.total = total
    try:
        if made.done:
            _write(made, job, ledger.folder)
        with http.Client() as client:
            service = ModelService(client, model_service.PACED)
            rest = _parts(job, job.source.duration)[len(made.done) :]
            if rest:
                ledger.check(prices.gemini(job.model, _tokens(rest)).usd)
            _continue(job, service, place, made)
    except ToolkitError as error:
        if made.done:
            is_kept = len(_saved(record).done) == len(made.done)
            error.partial = _partial(made, error, is_kept=is_kept)
        raise
    record.unlink(missing_ok=True)
    return made


def _continue(job: Job, service: ModelService, place: Place, made: Transcript) -> None:
    media, duration = _media(job, service, place.identity)
    ranges = _parts(job, duration)
    made.total = len(ranges)
    for number, (start, end) in enumerate(ranges, 1):
        if number <= len(made.done):
            continue
        place.ledger.check(
            prices.gemini(job.model, _tokens([(start, end)])).usd,
            not_done=f"part {number} and the parts after it did not go to the service.",
        )
        terminal.progress(
            f"part {number} of {len(ranges)}: {clock(start)} to {clock(end)}"
        )
        try:
            answer = service.ask(
                job.model, INSTRUCTION, [_sound(media, start, end)], REQUEST
            )
        except ServiceFailedError as error:
            if error.code == model_service.RECITATION:
                error.next_step = _after_recitation(job, start, end)
            raise
        # The part is paid, so a failure of a file or of the ledger does not stop the
        # other ones. The record gets the part before the file, which can fail.
        try:
            if answer.text and answer.complete:
                _add(made, answer, start)
                try:
                    _keep(place.record, made)
                finally:
                    _write(made, job, place.ledger.folder)
                _keep(place.record, made)
        finally:
            place.ledger.add(prices.gemini(job.model, answer.tokens))
        model_service.check_text(answer)
        _check_complete(answer, number)


def _parts(job: Job, duration: float | None) -> list[tuple[float, float]]:
    ends = [end for end in (job.span.end, duration) if end is not None]
    return parts(job.span.start or 0, min(ends), job.part)


def _media(
    job: Job, service: ModelService, identity: str
) -> tuple[dict[str, object], float | None]:
    """Give the media part with no range, and its length."""
    source = job.source
    if source.path is None:
        return media_source.block(source, source.url, None, None), None
    upload = service.upload(f"{identity}:sound", FLAC, partial(_flac, source.path))
    sound = replace(source, kind=media_source.AUDIO, duration=upload.duration)
    # The sound of a film can end before its picture.
    media_source.check_span(sound, job.span)
    return media_source.block(sound, upload.uri, FLAC, None), upload.duration


def _flac(path: Path, folder: Path) -> Path:
    target = folder / "sound.flac"
    ffmpeg.extract_audio(path, target)
    return target


def _sound(media: dict[str, object], start: float, end: float) -> dict[str, object]:
    processing = media_source.static(Span(start, end))
    if media["type"] == media_source.VIDEO:
        processing["content_layers"] = ["audio"]
    return {**media, "processing": processing}


def _check_complete(answer: Answer, number: int) -> None:
    if not answer.complete:
        message = f"the answer for part {number} stopped before its end."
        raise ServiceFailedError(
            message,
            not_done="the transcript has only the parts before this one.",
            next_step="run the command again with a smaller --part. "
            "It then starts from the first part.",
            code="part_not_complete",
        )


def _after_recitation(job: Job, start: float, end: float) -> str:
    """Give the next step after a refused part, with no gap up to the end of the job."""
    if len(parts(start, end, MINUTE)) > 1:
        step = "run the command from this part on with shorter parts, because these "
        step += f"often pass: {_rest(job, start)}"
    else:
        middle = (start + end) / 2
        step = "run the same command again, because a short part can pass at a second "
        step += "try. If it does not, divide the part: "
        step += f"--start {clock(start)} --end {clock(math.ceil(middle + OVERLAP))}, "
        step += f"and then {_rest(job, middle)}"
    if job.out is not None:
        step += " Give another --out each time, to keep the finished parts."
    return step


def _rest(job: Job, start: float) -> str:
    end = f" --end {clock(math.ceil(job.span.end))}" if job.span.end else ""
    return f"--start {clock(start)}{end} --part 1:00."


def _add(made: Transcript, answer: Answer, start: float) -> None:
    made.done.append(transcript.parse(answer.text, start))
    made.starts.append(start)
    made.model = answer.model


def _write(made: Transcript, job: Job, investigation: Path) -> None:
    lines: list[Line] = []
    for start, new in zip(made.starts, made.done, strict=True):
        lines = transcript.join(lines, new, start=start)
    try:
        # The first parts can have their file in the folder of another investigation.
        if (
            made.path is None
            or job.out is not None
            or investigation not in made.path.parents
        ):
            made.path = result_path(
                "transcribe",
                job.source.name,
                "txt",
                out=job.out,
                investigation=investigation,
            )
        made.path.parent.mkdir(parents=True, exist_ok=True)
        made.path.write_text(config.redact(transcript.render(lines)), encoding="utf-8")
    except OSError as error:
        made.path = None
        message = f"the transcript cannot be written: {error}."
        raise InvalidInputError(
            message,
            not_done="the transcript has no file. The finished parts are kept.",
            next_step="run the same command with --out and a path that you can write. "
            "It does not pay for the finished parts again.",
            code="not_writable",
        ) from error


def _partial(made: Transcript, error: ToolkitError, *, is_kept: bool) -> Partial:
    done = f"{len(made.done)} of {made.total} parts are done."
    where = f" They are in {made.path}." if made.path else ""
    continues = is_kept and error.code != model_service.RECITATION
    again = CONTINUES if continues else ""
    return Partial(
        result=made.as_dict(),
        files=[made.path] if made.path else [],
        text=f"{done}{where}{again}",
    )


def _key(job: Job, identity: str) -> str:
    # JSON writes 10 and 10.0 in two ways, and a record that waits keeps its key.
    minutes = job.part / MINUTE
    part = int(minutes) if minutes.is_integer() else minutes
    facts = [identity, job.span.start, job.span.end, part, job.model]
    return hashlib.sha256(json.dumps(facts).encode()).hexdigest()[:32]


def _as_record(made: Transcript) -> dict[str, object]:
    return {
        "path": str(made.path) if made.path else None,
        "starts": made.starts,
        "done": made.done,
        "model": made.model,
    }


def _keep(record: Path, made: Transcript) -> None:
    try:
        state.write_json(record, _as_record(made))
    except OSError as error:
        message = f"the record {record} cannot be written: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="the parts after this one did not go to the service. "
            "A new run pays again for each part that is not in the record.",
            next_step=f"{state.STATE_REMEDY} Then transcribe the parts that are "
            "left with --start.",
            code="not_writable",
        ) from error


def _saved(record: Path) -> Transcript:
    data = state.read_json(record)
    if not isinstance(data, dict):
        return Transcript()
    return Transcript(
        path=Path(data["path"]) if data["path"] else None,
        starts=data["starts"],
        done=[[Line(*line) for line in part] for part in data["done"]],
        model=data["model"],
    )


def _unusable(message: str, next_step: str, code: InputCode) -> InvalidInputError:
    return InvalidInputError(
        message, not_done=media_source.NOTHING_SENT, next_step=next_step, code=code
    )
