"""The commands `lmt ask` and `lmt transcribe`, which use the model service."""

from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import TIME, TimeType, investigation_option
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import gemini, ledger, transcription
from lost_media_toolkit.services.media_source import Span, resolve

SHOWN_LINES = 5


class AskOptions(TypedDict):
    """The options of `lmt ask`."""

    source: str
    question: str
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
@click.argument("source")
@click.argument("question")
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
    """Ask the model service a question about one audio or video file, or a YouTube URL.

    The media goes to Google. The user permits the uploads one time, with the
    brief, and techniques/audio-and-video.md gives the facts of an upload.

    SOURCE is an audio or video file, or the URL of a public YouTube video.
    Download media from another site first.
    A file of more than 2 GB needs --start and --end, and then only that part
    goes out. The questions about one file use one upload for 47 hours.

    T is a time in seconds, MM:SS or HH:MM:SS. The times in an answer count
    from the start of the full media, also with --start. range gives the start and
    the end, each one with at (in seconds) and time.

    With no range, the model selects the parts of a video itself, and can use
    fewer tokens than the estimate. With a range or --high-detail, it reads the
    full range, or the full video.
    A YouTube video needs --end for the estimate of --dry-run.
    The free tier takes 8 hours of YouTube video a day.

    The command costs money, so it needs an investigation folder, whose ledger gets
    the cost. At the cost limit of the investigation, it stops with cost_limit.
    """
    question = gemini.Question(
        source=resolve(options["source"]),
        text=options["question"],
        span=Span(options["start"], options["end"]),
        model=_model(options["model"]),
        high_detail=options["high_detail"],
    )
    facts: dict[str, object] = {
        "source": question.source.as_dict(),
        "range": question.span.as_dict(),
        "detail": "high" if question.high_detail else "default",
    }
    expected = gemini.estimate(question)
    if options["dry_run"]:
        return _estimated(question.model, expected, facts)
    config.require_gemini_key()
    book = ledger.of_investigation("ask", options["investigation"])
    answer = gemini.ask(question, ledger=book)
    return Result(
        summary=f"{answer.model} answered the question about {question.source.name}",
        text=f"{answer.text}\n({answer.model}, {answer.seconds:.0f} s)",
        data={
            "answer": answer.text,
            "model": answer.model,
            **facts,
            "seconds": answer.seconds,
            "attempts": answer.attempts,
        },
        subject=question.source.name,
        folder=book.folder,
    )


def _estimated(model: str, tokens: Tokens | None, facts: dict[str, object]) -> Result:
    count = usd = None
    if tokens is None:
        summary = "the length is unknown, so there is no estimate. Give --end"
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
    type=click.Path(dir_okay=False, path_type=Path),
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
        facts: dict[str, object] = {"source": job.source.as_dict()}
        return _estimated(job.model, tokens, {**facts, "parts_total": count})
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
    )
