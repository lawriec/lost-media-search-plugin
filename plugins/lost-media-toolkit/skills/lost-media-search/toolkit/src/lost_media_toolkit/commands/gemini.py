"""The commands `lmt ask` and `lmt transcribe`, which use the model service."""

from dataclasses import replace
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import TIME
from lost_media_toolkit.models import config
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import gemini, transcription
from lost_media_toolkit.services.media_source import Span, resolve

SHOWN_LINES = 5


BEFORE_UPLOAD = (
    "Before the first upload, write a message to the user: the file goes to Google, "
    "how long Google keeps it, who can read it, the daily limit of the free tier, "
    "and the expected cost."
)


class AskOptions(TypedDict):
    """The options of `lmt ask`."""

    source: str
    question: str
    start: float | None
    end: float | None
    high_detail: bool
    model: str | None
    dry_run: bool


class TranscribeOptions(TypedDict):
    """The options of `lmt transcribe`."""

    source: str
    start: float | None
    end: float | None
    part_minutes: int
    model: str | None
    dry_run: bool
    out: Path | None


@output.command("ask")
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
    help="Send nothing, and give the estimated input tokens.",
)
def ask(**options: Unpack[AskOptions]) -> Result:
    """Ask the model service a question about one audio or video file, or a YouTube URL.

    The media goes to Google. Before your first upload, write a message to the
    user: the file goes to Google, how long Google keeps it, who can read it,
    the daily limit of the free tier, and the expected cost.

    techniques/audio-and-video.md gives these facts.

    SOURCE is an audio or video file, or the URL of a public YouTube video.
    Download media from another site first.
    A file of more than 2 GB needs --start and --end, and then only that part
    goes out. The questions about one file use one upload for 47 hours.

    T is a time in seconds, MM:SS or HH:MM:SS. The times in an answer count
    from the start of the full media, also with --start.

    With no range, the model selects the parts of a video itself, and can use
    fewer tokens than the estimate. With a range or --high-detail, it reads the
    full range, or the full video.
    A YouTube video needs --end for the estimate of --dry-run.
    The free tier takes 8 hours of YouTube video a day.
    """
    question = gemini.Question(
        source=resolve(options["source"]),
        text=options["question"],
        span=Span(options["start"], options["end"]),
        high_detail=options["high_detail"],
        model=options["model"],
    )
    facts: dict[str, object] = {
        "source": question.source.as_dict(),
        "range": question.span.as_dict(),
        "detail": "high" if question.high_detail else "default",
    }
    if options["dry_run"]:
        return _estimated(gemini.estimate(question), facts)
    answer = gemini.ask(question)
    used = answer.usage
    line = (
        f"({answer.model}, {used['input']:,} input tokens and "
        f"{used['thought'] + used['output']:,} output tokens, {answer.seconds:.0f} s)"
    )
    return Result(
        summary=f"{answer.model} answered the question about {question.source.name}",
        text=f"{answer.text}\n{line}",
        data={
            "answer": answer.text,
            "model": answer.model,
            **facts,
            "usage": used,
            "seconds": answer.seconds,
            "attempts": answer.attempts,
        },
        subject=question.source.name,
    )


def _estimated(tokens: int | None, facts: dict[str, object]) -> Result:
    if tokens is None:
        summary = "the length is unknown, so there is no estimate. Give --end"
    else:
        summary = f"about {tokens:,} input tokens. Nothing went to the model service"
    return Result(
        summary=summary,
        text=f"{summary}.\nNext: {BEFORE_UPLOAD}",
        data={"estimated_input_tokens": tokens, **facts, "next": BEFORE_UPLOAD},
    )


@output.command("transcribe")
@click.argument("source")
@click.option("--start", type=TIME, help="Transcribe from this time.")
@click.option("--end", type=TIME, help="Transcribe to this time.")
@click.option(
    "--part-minutes",
    type=click.IntRange(min=1),
    default=10,
    show_default=True,
    metavar="N",
    help="The length of each part. "
    "A new length starts again from the first part, and you pay for it again.",
)
@click.option("--model", metavar="M", help="The model to use, in place of the default.")
@click.option(
    "--dry-run",
    is_flag=True,
    help="Send nothing, and give the estimated input tokens.",
)
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Write the transcript to this file.",
)
def transcribe(**options: Unpack[TranscribeOptions]) -> Result:
    """Write a transcript with times from one audio or video file, in parts.

    The media goes to Google. Before your first upload, write a message to the
    user: the file goes to Google, how long Google keeps it, who can read it,
    the daily limit of the free tier, and the expected cost.

    techniques/audio-and-video.md gives these facts.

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
    """
    job = transcription.Job(
        source=resolve(options["source"]),
        span=Span(options["start"], options["end"]),
        part_minutes=options["part_minutes"],
        model=options["model"] or config.model(),
        out=options["out"].resolve() if options["out"] else None,
    )
    if options["dry_run"]:
        tokens, count = transcription.estimate(job)
        result = _estimated(tokens, {"source": job.source.as_dict()})
        return replace(result, data={**(result.data or {}), "parts_total": count})
    made = transcription.transcribe(job)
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
    )
