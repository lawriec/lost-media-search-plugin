"""The commands `lmt ask` and `lmt transcribe`, which use the model service."""

from collections.abc import Sequence
from pathlib import Path
from typing import TypedDict, Unpack, override

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import (
    PATH,
    TIME,
    ListType,
    NameType,
    TimeType,
    investigation_option,
    join,
    refuse,
)
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import gemini, ledger, media_source, transcription
from lost_media_toolkit.services.asked_media import AskedMedia
from lost_media_toolkit.services.media_source import Span, resolve

SHOWN_LINES = 5


class SourceList(ListType[str]):
    """A list of sources, where a file name can have a comma."""

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> tuple[str, ...]:
        """Give one source when the full text names a file, or one for each comma."""
        if media_source.names_a_file(value):
            return (value,)
        return super().convert(value, param, ctx)


class AskOptions(TypedDict):
    """The options of `lmt ask`."""

    words: tuple[str, ...]
    source: tuple[str, ...]
    start: float | None
    end: float | None
    high_detail: bool
    model: str | None
    dry_run: bool
    investigation: Path | None


class TranscribeOptions(TypedDict):
    """The options of `lmt transcribe`."""

    source: str
    start: float | None
    end: float | None
    part: float
    model: str | None
    dry_run: bool
    out: Path | None
    investigation: Path | None


def _model(name: str | None) -> str:
    """Give the model of the command, with a warning when its price is not known."""
    model = name or config.model()
    if model not in prices.GEMINI:
        terminal.warn(
            f"the toolkit does not know the price of {model}, so a call counts at the "
            "highest price that it knows for this service."
        )
    return model


@output.command(
    "ask", short_help="Ask a question about audio or video. It costs money."
)
@click.argument("words", nargs=-1, metavar="[SOURCE] QUESTION")
@click.option(
    "--source",
    type=SourceList(NameType()),
    multiple=True,
    callback=join,
    metavar="SOURCE[@START-END][,...]",
    help="A source of a question about several ones, with its range. "
    "Repeat the option for each source, in place of the argument SOURCE.",
)
@click.option("--start", type=TIME, help="Use the media from this time.")
@click.option("--end", type=TIME, help="Use the media to this time.")
@click.option(
    "--high-detail",
    is_flag=True,
    help="Read small text in a video better. "
    "It costs about three times as much for each second.",
)
@click.option("--model", metavar="M", help="The model to use, in place of the default.")
@click.option(
    "--dry-run",
    is_flag=True,
    help="Send nothing, and give the estimated input tokens and the cost in USD. "
    "This needs no key and no investigation folder.",
)
@investigation_option
def ask(**options: Unpack[AskOptions]) -> Result:
    """Ask the model service a question about audio or video files, or YouTube URLs.

    The media goes to Google. The user permits the uploads one time, with the
    brief, and techniques/audio-and-video.md gives the facts of an upload.

    SOURCE is an audio or video file, or the URL of a public YouTube video.
    Download media from another site first.
    A file of more than 2 GB needs --start and --end, and then only that part
    goes out. A smaller file goes out in full, also with --start and --end.
    The questions about one file use one upload for 47 hours.

    T is a time in seconds, MM:SS or HH:MM:SS. The times in an answer count
    from the start of the full media, also with --start. range gives the start and
    the end, each one with at (in seconds) and time.

    For one question about several sources, give only QUESTION as the argument, and
    at most 10 sources with --source, as the last example shows.

    The range after an @ is in place of --start and --end, and it has the two times.
    A file with a comma in its name needs its own --source.
    --high-detail is for each video. The sources have the names "source 1",
    "source 2" and so on, in their order. Ask for the source of each time.
    The result repeats each name with its source.
    Compare many long recordings with `lmt compare`, which costs nothing.

    With no range, the model selects the parts of a video itself, and can use
    fewer tokens than the estimate. With a range or --high-detail, it reads the
    full range, or the full video.
    A YouTube video needs --end for the estimate of --dry-run.
    The free tier takes 8 hours of YouTube video a day.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit.
    """
    question = _question(options)
    first = question.media[0]
    several = bool(first.name)
    rows = [each.as_dict() for each in question.media]
    facts: dict[str, object] = {
        **({"sources": rows} if several else rows[0]),
        "detail": "high" if options["high_detail"] else "default",
    }
    expected = gemini.estimate(question)
    if options["dry_run"]:
        return _estimated(
            question.model, expected, facts, [each.name for each in question.unknown]
        )
    config.require_gemini_key()
    book = ledger.of_investigation("ask", options["investigation"])
    answer = gemini.ask(question, ledger=book)
    names = [
        ", ".join(filter(None, (f"{each.name}: {each.source.given}", each.range_text)))
        for each in question.media
    ]
    about = count_text(len(names), "source") if several else first.source.name
    return Result(
        summary=f"{answer.model} answered the question about {about}",
        text="\n".join(
            [
                answer.text,
                *(names if several else []),
                f"({answer.model}, {answer.seconds:.0f} s)",
            ]
        ),
        data={
            "answer": answer.text,
            "model": answer.model,
            **facts,
            "seconds": answer.seconds,
            "attempt_count": answer.attempts,
        },
        subject=first.source.name,
        folder=book.folder,
    )


def _question(options: AskOptions) -> gemini.Question:
    """Give the question about one source, or about each source of --source."""
    sources, words = options["source"], options["words"]
    if len(words) != (1 if sources else 2):
        message = (
            "with --source, the one argument is QUESTION."
            if sources
            else "give the two arguments SOURCE and QUESTION, or QUESTION and --source."
        )
        raise click.UsageError(message, click.get_current_context())
    high_detail = options["high_detail"]
    if sources:
        refuse(
            ("start", "end"),
            f"cannot go with --source. Give a range as {media_source.RANGE_FORM}",
        )
        model = _model(options["model"])
        return gemini.named(sources, words[0], model, high_detail=high_detail)
    source, text = words
    media = AskedMedia(
        resolve(source), Span(options["start"], options["end"]), high_detail
    )
    return gemini.Question((media,), text, _model(options["model"]))


def _estimated(
    model: str,
    tokens: Tokens | None,
    facts: dict[str, object],
    unknown: Sequence[str] = (),
) -> Result:
    count = usd = None
    if tokens is None:
        names = ", ".join(filter(None, unknown))
        summary = "the length is unknown, so there is no estimate. Give --end"
        if names:
            summary = (
                f"the length is unknown for {names}, so there is no estimate. "
                "Give the range after an @"
            )
    else:
        count, usd = tokens.input, prices.gemini(model, tokens).usd
        summary = (
            f"about {count:,} input tokens and {ledger.dollars(usd)}. "
            "Nothing went to the model service"
        )
    return Result(
        summary=summary,
        text=f"{summary}.",
        data={"estimated_input_tokens": count, "estimated_usd": usd, **facts},
    )


@output.command(
    "transcribe", short_help="Write a transcript with times. It costs money."
)
@click.argument("source")
@click.option("--start", type=TIME, help="Transcribe from this time.")
@click.option("--end", type=TIME, help="Transcribe to this time.")
@click.option(
    "--part",
    type=TimeType(least=60),
    default="10:00",
    show_default=True,
    help="The length of each part, from 1:00. "
    "A new length starts again from the first part, and you pay for it again.",
)
@click.option("--model", metavar="M", help="The model to use, in place of the default.")
@click.option(
    "--dry-run",
    is_flag=True,
    help="Send nothing, and give the estimated input tokens and the cost in USD. "
    "This needs no key and no investigation folder.",
)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the transcript to this file.",
)
@investigation_option
def transcribe(**options: Unpack[TranscribeOptions]) -> Result:
    """Write a transcript with times from one audio or video file, in parts.

    The media goes to Google. The user permits the uploads one time, with the
    brief, and techniques/audio-and-video.md gives the facts of an upload.

    SOURCE is an audio or video file, or the URL of a public YouTube video.
    Download media from another site first.
    From a file, the sound of the full file goes out, also with --start and --end.
    A YouTube video needs --end for its length.
    The free tier takes 8 hours of YouTube video a day.

    T is a time in seconds, MM:SS or HH:MM:SS. Each line of the transcript has
    the form "[HH:MM:SS] Speaker: text", in the language of the speaker.
    The number of a speaker can change from one part to the next.

    When a limit or an error stops the command, the file has the finished
    parts. After a limit, run the same command again to continue with the next
    part. After an error, do the step that the message gives.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit.
    """
    job = transcription.Job(
        source=resolve(options["source"]),
        span=Span(options["start"], options["end"]),
        part=options["part"],
        model=_model(options["model"]),
        out=options["out"].resolve() if options["out"] else None,
    )
    tokens, count = transcription.estimate(job)
    if options["dry_run"]:
        facts = {**job.source.as_dict(), "parts_total": count}
        return _estimated(job.model, tokens, facts)
    config.require_gemini_key()
    book = ledger.of_investigation("transcribe", options["investigation"])
    made = transcription.transcribe(job, book)
    path = made.path or Path()
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines:
        summary = f"the transcript has {len(lines)} lines: {path}"
    else:
        summary = f"there is no speech in {job.source.name}. The file is empty: {path}"
    return Result(
        summary=summary,
        text="\n".join([*lines[:SHOWN_LINES], summary]),
        data=made.as_dict(),
        files=[path],
        subject=job.source.name,
        folder=book.folder,
        count=None if lines else 0,
    )
