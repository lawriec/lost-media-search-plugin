"""The question of `lmt ask` about media files and YouTube videos."""

from collections.abc import Sequence
from dataclasses import dataclass, replace

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.clean_text import clean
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
from lost_media_toolkit.services import media_source, model_service
from lost_media_toolkit.services.asked_media import AskedMedia
from lost_media_toolkit.services.ledger import Ledger, price
from lost_media_toolkit.services.model_service import Answer, ModelService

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
    "You answer questions about {media}. "
    "Use only what you hear and see in {it}. Answer briefly. "
    "Give times as MM:SS from the start of the file{named}. "
    "Quote text on the screen exactly. "
    "If the thing that the question asks about is not in the media, "
    "or if the media cannot show it, say so plainly. Do not guess."
)
ABOUT_ONE = INSTRUCTION.format(
    media="one audio recording or one video", it="it", named=""
)
ABOUT_SEVERAL = INSTRUCTION.format(
    media="several audio recordings and videos, and the text before each one is its "
    "name",
    it="them",
    named=", each one with the name of its source, such as 'source 1 at 01:23'",
)
# The documents of the service permit this number of videos in one request, and they
# give no number for sound. The service also took more, but no document promises that.
MAX_SOURCES = 10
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
    """One question about one source, or about several ones that have a name."""

    media: tuple[AskedMedia, ...]
    text: str
    model: str

    @property
    def unknown(self) -> list[AskedMedia]:
        """Give each source whose length is unknown."""
        return [each for each in self.media if each.seconds is None]


def named(
    sources: Sequence[str], text: str, model: str, *, high_detail: bool
) -> Question:
    """Give a question about sources in the form SOURCE[@START-END].

    Their names are "source 1", "source 2" and so on, in their order.
    """
    if len(sources) > MAX_SOURCES:
        message = (
            f"the question has {len(sources)} sources, and the command takes at most "
            f"{MAX_SOURCES}."
        )
        raise InvalidInputError(
            message,
            not_done=media_source.NOTHING_SENT,
            next_step=f"ask about {MAX_SOURCES} sources or fewer in one question.",
            code="too_many_sources",
        )
    media = tuple(
        AskedMedia(*media_source.resolve_range(each), high_detail, f"source {number}")
        for number, each in enumerate(sources, 1)
    )
    return Question(media, text, model)


def estimate(question: Question) -> Tokens | None:
    """Give the estimated tokens, or None when the length of a source is unknown.

    Stop when the model cannot take the media.
    """
    counts = [each.tokens() for each in question.media]
    total = sum(count or 0 for count in counts)
    if total > model_service.CONTEXT:
        next_step = "give a shorter range with --start and --end."
        if question.media[0].name:
            next_step = (
                "ask about fewer sources, or give shorter ranges in the form "
                f"{media_source.RANGE_FORM}."
            )
        message = (
            f"the question needs about {total:,} tokens, "
            f"and the model takes {model_service.CONTEXT:,}."
        )
        raise InvalidInputError(
            message,
            not_done=media_source.NOTHING_SENT,
            next_step=next_step,
            code="too_large",
        )
    return None if None in counts else _expected(question, total)


def ask(
    question: Question,
    policy: http.HostPolicy = model_service.TIME_LIMITS,
    ledger: Ledger | None = None,
) -> Answer:
    """Send the question, with an upload of each source that is a file.

    With a ledger, the cost limit is checked before the first upload.
    """
    expected = estimate(question) or _most(question)
    with http.Client() as client:
        service = ModelService(client, policy)
        if ledger is not None:
            _check(ledger, question, expected)
        media, instruction = _request(question, service)
        answer = service.ask(question.model, instruction, media, question.text)
    if ledger is not None:
        _count(ledger, question, answer, expected)
    model_service.check_text(answer)
    if not answer.complete:
        terminal.warn("the answer is not complete. Ask for less in one question.")
    if _had_no_picture(question, answer):
        # Two ranges of one film are one film here.
        films = dict.fromkeys(each.source for each in question.media)
        names = ", ".join(each.name for each in films)
        some = "one or more of these films: " if len(films) > 1 else ""
        terminal.warn(
            f"the service possibly read only the sound of {some}{names}, and no "
            "picture. If the picture matters, convert the video and ask again: "
            f"{'; '.join(map(media_source.conversion, films))}"
        )
    return answer


def _request(
    question: Question, service: ModelService
) -> tuple[list[dict[str, object]], str]:
    """Give the media parts of the request, each with its name, and the instruction."""
    parts: list[dict[str, object]] = []
    instruction = ABOUT_ONE
    uploaded: list[str] = []
    for each in question.media:
        try:
            block, note = each.request(service)
        except ToolkitError as error:
            if each.name and error.code == "file_not_ready":
                uploaded.append(each.name)
            if uploaded:
                error.not_done = (
                    "no question went to the model service, but it has the file of "
                    f"{', '.join(uploaded)}."
                )
            raise
        if each.source.path:
            uploaded.append(each.name)
        if each.name:
            instruction = ABOUT_SEVERAL
            parts.append({"type": "text", "text": f"{each.name}:{note}"})
        else:
            instruction += note
        parts.append(block)
    return parts, instruction


def _check(ledger: Ledger, question: Question, expected: Tokens) -> None:
    try:
        ledger.check(prices.gemini(question.model, expected).usd)
    except RateLimitedError as error:
        long = [each for each in question.unknown if each.is_full]
        if long:
            ends = ", ".join(each.name for each in long)
            how = (
                f"the range of {ends} after an @"
                if ends
                else "the end of the range with --end"
            )
            error.next_step = (
                f"give {how}, because this call counts as a very long recording. "
                f"If that does not help, {error.next_step}"
            )
        raise


def _most(question: Question) -> Tokens:
    """Give the tokens to count when the length of a source is unknown."""
    counts = [
        each.most_tokens if count is None else count
        for each in question.media
        for count in (each.tokens(),)
    ]
    return _expected(question, min(sum(counts), model_service.CONTEXT))


def _expected(question: Question, tokens: int) -> Tokens:
    output = max(each.answer_tokens for each in question.media)
    return Tokens(input=tokens, cached=0, output=output)


def _count(
    ledger: Ledger, question: Question, answer: Answer, expected: Tokens
) -> None:
    """Put the call into the ledger. A failure there still gives the paid answer."""
    charge = price(question.model, answer.tokens, expected)
    sources = [
        {**each.as_dict(), "source": clean(each.source.given)}
        for each in question.media
        if each.name
    ]
    if sources:
        charge = replace(charge, facts={**charge.facts, "sources": sources})
    try:
        ledger.add(charge)
    except ToolkitError as error:
        error.partial = Partial(result={"answer": answer.text}, text=answer.text)
        raise


def _had_no_picture(question: Question, answer: Answer) -> bool:
    """Tell if the service used only as many tokens as the sound of the films needs.

    The service gives one count for all sources, so each one must be a film with a
    known length that the model loads in full.
    """
    lengths = [each.film_seconds or 0 for each in question.media]
    if not all(lengths):
        return False
    low, high = media_source.SOUND_ONLY
    return low < answer.media_tokens / sum(lengths) < high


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
