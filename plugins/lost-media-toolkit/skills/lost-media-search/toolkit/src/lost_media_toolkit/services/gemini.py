"""The question of `lmt ask` about one media file or one YouTube video."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from lost_media_toolkit.client import ffmpeg, http, terminal
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    RateLimitedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.models.results import (
    Check,
    DoctorCheck,
    sentence,
    service_problem,
)
from lost_media_toolkit.models.timestamps import clock
from lost_media_toolkit.services import media_source, model_service
from lost_media_toolkit.services.ledger import Ledger
from lost_media_toolkit.services.media_source import Source, Span
from lost_media_toolkit.services.model_service import Answer, ModelService, Upload

HOST = "generativelanguage.googleapis.com"
INSTEAD = (
    "Read the captions of a video with yt-dlp, and examine its pictures with "
    "`lmt frame`."
)
ADDS = "The key adds `lmt ask` and `lmt transcribe`."
LATER = "Try `lmt ask` and `lmt transcribe` again later."
# The service refuses some countries, and there the key is not the cause.
COUNTRY = "location is not supported"

INSTRUCTION = (
    "You answer questions about one audio recording or one video. "
    "Use only what you hear and see in it. Answer briefly. "
    "Give times as MM:SS from the start of the file. "
    "Quote text on the screen exactly. "
    "If the thing that the question asks about is not in the media, "
    "or if the media cannot show it, say so plainly. Do not guess."
)
CUT_NOTE = (
    " The media is a cut of a longer file, and it starts at {start} of that file. "
    "Give each time from the start of the longer file."
)
FLAC = "audio/flac"
# The output tokens of an answer, with the thought tokens, as the benchmark had them.
SOUND_ANSWER, FILM_ANSWER = 1_500, 5_300
MODEL_REMEDY = "Set LMT_GEMINI_MODEL to a model that your key can use."
# The general models of the service when DEFAULT_MODEL passed the benchmark.
KNOWN_MODELS = frozenset(
    {
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.5-pro",
        "gemini-3.1-flash-lite",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
        "gemini-3.7-flash",
        "gemini-3.8-flash",
        "gemini-4-argon",
        "gemini-4-carbon",
        "gemini-4-helium",
        "gemini-4-hydrogen",
        "gemini-4-neon",
        "gemini-helium",
    }
)
# A model with one of these words in its name has another task.
OTHER_TASKS = ("banana", "embedding", "image", "live", "omni", "preview", "tts")


@dataclass(frozen=True)
class Question:
    """One question about one source, with its range and its detail."""

    source: Source
    text: str
    span: Span
    model: str
    high_detail: bool = False

    @property
    def static(self) -> bool:
        """Tell if the model loads all of a video, and not only parts of its choice."""
        return bool(self.span) or self.high_detail

    @property
    def rate(self) -> int:
        """Give the tokens for each second of this question in static mode."""
        if self.source.kind == media_source.AUDIO:
            return media_source.AUDIO_RATE
        return media_source.HIGH_RATE if self.high_detail else media_source.VIDEO_RATE

    @property
    def answer_tokens(self) -> int:
        """Give the most output tokens that an answer usually needs."""
        return SOUND_ANSWER if self.source.kind == media_source.AUDIO else FILM_ANSWER


def estimate(question: Question) -> Tokens | None:
    """Give the estimated tokens, or None when the length is unknown.

    Stop when the model cannot take the media.
    """
    media_source.check_span(question.source, question.span)
    media_source.check_format(question.source)
    if question.source.path and not question.span:
        model_service.check_size(question.source.path)
    tokens = media_source.tokens(question.source, question.span, question.rate)
    limited = question.static or question.source.kind == media_source.AUDIO
    if tokens is not None and tokens > model_service.CONTEXT and limited:
        message = (
            f"the question needs about {tokens:,} tokens, "
            f"and the model takes {model_service.CONTEXT:,}."
        )
        raise InvalidInputError(
            message,
            not_done=media_source.NOTHING_SENT,
            next_step="give a shorter range with --start and --end.",
            code="too_large",
        )
    if tokens is None:
        return None
    if not limited:
        tokens = min(tokens, media_source.AUTOMATIC_TOKENS)
    return Tokens(input=tokens, cached=0, output=question.answer_tokens)


def ask(
    question: Question,
    policy: http.HostPolicy = model_service.TIME_LIMITS,
    ledger: Ledger | None = None,
) -> Answer:
    """Send the question, with an upload when the source is a file.

    With a ledger, the cost limit is checked before the upload.
    """
    expected = estimate(question) or _most_tokens(question)
    with http.Client() as client:
        service = ModelService(client, policy)
        if ledger is not None:
            _check(ledger, question, expected)
        source, span = question.source, question.span
        note = ""
        if source.path is None:
            uri, mime = source.url, None
        else:
            cut = bool(span) and source.path.stat().st_size > model_service.MAX_FILE
            upload = service.upload(
                *_sendable(source, source.path, span if cut else None)
            )
            uri, mime = upload.uri, upload.mime
            if cut:
                note = CUT_NOTE.format(start=clock(_cut_start(source, span, upload)))
                span = Span()
        processing = _processing(source, span, static=question.static)
        media = media_source.block(source, uri, mime, processing)
        if question.high_detail and source.kind == media_source.VIDEO:
            media["resolution"] = "high"
        answer = service.ask(question.model, INSTRUCTION + note, media, question.text)
    if ledger is not None:
        _count(ledger, question.model, answer)
    model_service.check_text(answer)
    if not answer.complete:
        terminal.warn("the answer is not complete. Ask for less in one question.")
    if _had_no_picture(question, answer):
        terminal.warn(
            f"the service possibly read only the sound of {source.name}, and no "
            "picture. If the picture matters, convert the video and ask again: "
            f"{media_source.conversion(source)}"
        )
    return answer


def _check(ledger: Ledger, question: Question, expected: Tokens) -> None:
    try:
        ledger.check(prices.gemini(question.model, expected).usd)
    except RateLimitedError as error:
        length = question.span.seconds(question.source.duration)
        if _is_full(question) and length is None:
            error.next_step = (
                "give the end of the range with --end, because this call counts as a "
                f"very long recording. If that does not help, {error.next_step}"
            )
        raise


def _is_full(question: Question) -> bool:
    """Tell if the model loads all of the media: only a video has an automatic mode."""
    return question.static or question.source.kind == media_source.AUDIO


def _most_tokens(question: Question) -> Tokens:
    """Give the tokens to count for media with no known length."""
    full = _is_full(question)
    loaded = model_service.CONTEXT if full else media_source.AUTOMATIC_TOKENS
    return Tokens(input=loaded, cached=0, output=question.answer_tokens)


def _count(ledger: Ledger, model: str, answer: Answer) -> None:
    """Put the call into the ledger. A failure there still gives the paid answer."""
    try:
        ledger.add(prices.gemini(model, answer.tokens))
    except ToolkitError as error:
        error.partial = Partial(result={"answer": answer.text}, text=answer.text)
        raise


def _had_no_picture(question: Question, answer: Answer) -> bool:
    """Tell if the service used only as many tokens as the sound of a video file needs.

    In the automatic mode, a low count is usual, so it shows nothing.
    """
    source = question.source
    film = source.path and source.kind == media_source.VIDEO and source.has_audio
    length = question.span.seconds(source.duration)
    if not (film and question.static and length):
        return False
    low, high = media_source.SOUND_ONLY
    return low < answer.media_tokens / length < high


def _cut_start(source: Source, span: Span, cut: Upload) -> float:
    """Give the start of a cut, which can be at an earlier key picture."""
    length = cut.duration or 0
    early = length - (span.seconds(source.duration) or length)
    return max(0, round((span.start or 0) - max(0, early)))


def _processing(
    source: Source, span: Span, *, static: bool
) -> str | dict[str, object] | None:
    if static:
        return media_source.static(span)
    # With no mode in the request, the service loads all of a long video.
    return "auto" if source.kind == media_source.VIDEO else None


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


def check_key() -> Check:
    """Tell if GEMINI_API_KEY is set, and warn when GOOGLE_API_KEY is also set."""
    if config.google_key_is_set():
        terminal.warn(
            "GOOGLE_API_KEY is also set. The toolkit uses only GEMINI_API_KEY."
        )
    if config.gemini_key() is None:
        detail = f"GEMINI_API_KEY is not set. {ADDS}"
        return Check("Gemini key", "skip", detail, sentence(config.gemini_remedy()))
    try:
        config.require_gemini_key()
    except SetupMissingError as error:
        return Check("Gemini key", "fail", sentence(error.message), error.next_step)
    place = config.source(config.GEMINI_KEY_VARIABLE)
    detail = f"GEMINI_API_KEY is set, from {place}. {ADDS}"
    return Check("Gemini key", "ok", detail)


def check_model() -> Check:
    """Look up the selected model, and name each newer one while it is the default."""
    if config.gemini_key() is None:
        return Check("Gemini model", "skip", "There is no key for a lookup.")
    model = config.model()
    try:
        with http.Client(probe=True) as client:
            service = ModelService(client)
            service.check_model(model)
            more = _word_on_newer(service) if model == config.DEFAULT_MODEL else ""
    except ToolkitError as error:
        if error.code == "unknown_model":
            return Check("Gemini model", "fail", error.message, MODEL_REMEDY)
        if isinstance(error, ServiceRefusedError) and COUNTRY not in error.message:
            # A lookup has no video, so only the key can cause the refusal.
            remedy = f"Do what this message says, or {config.gemini_remedy()}"
            return Check("Gemini model", "fail", error.message, remedy)
        return service_problem(
            "Gemini model", error, hosts=HOST, instead=INSTEAD, later=LATER
        )
    return Check("Gemini model", "ok", f"{model} answers ask and transcribe.{more}")


def _word_on_newer(service: ModelService) -> str:
    try:
        newer = _newer(service.models())
    except ToolkitError:
        return " The list of newer models gave no answer."
    if not newer:
        return ""
    return (
        f" The service also has models that are newer: {', '.join(newer)}. "
        "To use one, set LMT_GEMINI_MODEL."
    )


def _newer(names: set[str]) -> list[str]:
    return sorted(
        name
        for name in names - KNOWN_MODELS
        if name.startswith("gemini-") and not any(word in name for word in OTHER_TASKS)
    )


def doctor_checks() -> list[DoctorCheck]:
    """Give the checks of the key and of the model for `lmt doctor`."""
    return [
        DoctorCheck(("Gemini key",), check_key, local=True),
        DoctorCheck(("Gemini model",), check_model),
    ]
