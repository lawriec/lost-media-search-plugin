"""One source of a question: what the model loads of it, and its part of the request."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

from lost_media_toolkit.client import ffmpeg
from lost_media_toolkit.models.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.models.timestamps import clock
from lost_media_toolkit.services import media_source, model_service
from lost_media_toolkit.services.media_source import Source, Span
from lost_media_toolkit.services.model_service import ModelService, Upload

CUT_NOTE = (
    " The media is a cut of a longer file, and it starts at {start} of that file. "
    "Give each time from the start of the longer file."
)
# With no such note, the model often counts the times of a sound from the start of the
# range.
RANGE_NOTE = (
    " The media is only the part from {start} to {end} of the full file. "
    "Give each time from the start of the full file."
)
FLAC = "audio/flac"
# The output tokens of an answer, with the thought tokens, as the benchmark had them.
SOUND_ANSWER, FILM_ANSWER = 1_500, 5_300


@dataclass(frozen=True)
class AskedMedia:
    """One source with its range and its detail.

    `name` is the name of the source in a question about several ones, such as
    "source 2". It is empty in a question about one source.
    """

    source: Source
    span: Span = field(default_factory=Span)
    high_detail: bool = False
    name: str = ""

    def as_dict(self) -> dict[str, object]:
        """Give the source and its range for the JSON result."""
        facts = {**self.source.as_dict(), "range": self.span.as_dict()}
        return {"name": self.name, **facts} if self.name else facts

    @property
    def written(self) -> str:
        """Give the source in the form SOURCE[@START-END], with the times in seconds."""
        if not self.span:
            return self.source.given
        return f"{self.source.given}@{self.span.start:g}-{self.span.end:g}"

    @property
    def seconds(self) -> float | None:
        """Give the length of the range, or None when it is unknown."""
        return self.span.seconds(self.source.duration)

    @property
    def is_full(self) -> bool:
        """Tell if the model loads all of the range: only a video has another mode."""
        return self._static or self.source.kind == media_source.AUDIO

    @property
    def film_seconds(self) -> float | None:
        """Give the length of a film file with sound that the model loads in full."""
        source = self.source
        film = source.path and source.kind == media_source.VIDEO and source.has_audio
        return self.seconds if film and self._static else None

    @property
    def answer_tokens(self) -> int:
        """Give the most output tokens that an answer usually needs."""
        return SOUND_ANSWER if self.source.kind == media_source.AUDIO else FILM_ANSWER

    @property
    def most_tokens(self) -> int:
        """Give the input tokens to count when the length is unknown."""
        return model_service.CONTEXT if self.is_full else media_source.AUTOMATIC_TOKENS

    def tokens(self) -> int | None:
        """Give the estimated input tokens, or None when the length is unknown.

        Stop when the service cannot take the source.
        """
        with self._named():
            media_source.check_span(self.source, self.span)
            media_source.check_format(self.source)
            if self.source.path and not self.span:
                model_service.check_size(self.source.path)
        tokens = media_source.tokens(self.source, self.span, self._rate)
        if tokens is None or self.is_full:
            return tokens
        return min(tokens, media_source.AUTOMATIC_TOKENS)

    def request(self, service: ModelService) -> tuple[dict[str, object], str]:
        """Upload the source when it is a file.

        Give its part of the request, and a note on its times or an empty text.
        """
        source, span, note = self.source, self.span, self._range_note()
        if source.path is None:
            uri, mime = source.url, None
        else:
            cut = bool(span) and source.path.stat().st_size > model_service.MAX_FILE
            file = _sendable(source, source.path, span if cut else None)
            with self._named():
                upload = service.upload(*file)
            uri, mime = upload.uri, upload.mime
            if cut:
                note = CUT_NOTE.format(start=clock(_cut_start(source, span, upload)))
                span = Span()
        block = media_source.block(source, uri, mime, self._processing(span))
        if self.high_detail and source.kind == media_source.VIDEO:
            block["resolution"] = "high"
        return block, note

    @property
    def _static(self) -> bool:
        """Tell if the model loads all of a video, and not only parts of its choice."""
        return bool(self.span) or self.high_detail

    @property
    def _rate(self) -> int:
        """Give the tokens for each second of this source in static mode."""
        if self.source.kind == media_source.AUDIO:
            return media_source.AUDIO_RATE
        return media_source.HIGH_RATE if self.high_detail else media_source.VIDEO_RATE

    def _range_note(self) -> str:
        if not self.span:
            return ""
        end = "the end" if self.span.end is None else clock(self.span.end)
        return RANGE_NOTE.format(start=clock(self.span.start or 0), end=end)

    def _processing(self, span: Span) -> str | dict[str, object] | None:
        if self._static:
            return media_source.static(span)
        # With no mode in the request, the service loads all of a long video.
        return "auto" if self.source.kind == media_source.VIDEO else None

    @contextmanager
    def _named(self) -> Generator[None]:
        """Put the name of the source into an error, when the question has several."""
        try:
            yield
        except ToolkitError as error:
            if self.name:
                error.message = f"{self.name}, {self.source.name}: {error.message}"
                if isinstance(error, InvalidInputError) and error.code in {
                    "bad_range",
                    "too_large",
                }:
                    error.next_step = (
                        f"give another range of {self.name}: "
                        f"{media_source.range_example(self.source.given)}"
                    )
            raise


def _cut_start(source: Source, span: Span, cut: Upload) -> float:
    """Give the start of a cut, which can be at an earlier key picture."""
    length = cut.duration or 0
    early = length - (span.seconds(source.duration) or length)
    return max(0, round((span.start or 0) - max(0, early)))


def _sendable(
    source: Source, path: Path, cut: Span | None
) -> tuple[str, str, Callable[[Path], Path]]:
    """Give the upload key, the type, and the function that gives the file."""
    key = model_service.file_key(path)
    if cut is not None:
        mime = FLAC if source.kind == media_source.AUDIO else source.mime or ""
        return (
            f"{key}:{cut.start}-{cut.end}",
            mime,
            partial(_cut, source, path, cut),
        )
    if source.mime is None:
        return f"{key}:sound", FLAC, partial(_sound, path)
    return key, source.mime, lambda _folder: path


def _cut(source: Source, path: Path, span: Span, folder: Path) -> Path:
    target = folder / f"cut{path.suffix}"
    ffmpeg.cut(path, target, start=span.start or 0, end=span.end)
    # The copy of a part of a FLAC file keeps the length of the source in its header.
    return _sound(target, folder) if source.kind == media_source.AUDIO else target


def _sound(path: Path, folder: Path) -> Path:
    target = folder / "sound.flac"
    ffmpeg.extract_audio(path, target)
    return target
