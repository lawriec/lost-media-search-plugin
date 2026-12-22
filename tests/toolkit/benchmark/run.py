"""Ask a model each question of the benchmark, mark the answers, and give the score."""

import json
import sys
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from threading import Event
from typing import Any
from urllib.parse import unquote, urlsplit

import click
from lost_media_toolkit.client import ffmpeg, http, state
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.services import gemini, media_source
from lost_media_toolkit.services.media_source import Span
from lost_media_toolkit.services.model_service import Answer, ModelService

DATA = Path(__file__).parent
WORK = Path("benchmark-results")
AUDIO, FALSE, VIDEO = "audio", "false-questions", "video"
CORRECT, UNCLEAR = "CORRECT", "UNCLEAR"
MARKS = (CORRECT, "PARTLY", "WRONG")
# USD for one million tokens of input, cached input and output.
PRICES = {"gemini-helium": (1.50, 0.075, 7.50)}
JUDGE_INSTRUCTION = (
    "You mark one answer about a recording or a film against the correct answer. "
    "The first word of your reply is CORRECT, PARTLY or WRONG. "
    "Then give the reason in one sentence. "
    "CORRECT: each fact that the question asks for agrees with the correct answer. "
    "Other words, another spelling and more detail are fine, "
    "and so is a time inside the tolerance. "
    "PARTLY: some of the facts agree. "
    "WRONG: the answer does not agree, or it accepts a thing that is not there."
)
TOLERANCE = "Times can differ by 2 seconds."


@dataclass(frozen=True)
class Clip:
    """The part of a public file that a question is about, or the full file."""

    name: str
    url: str
    span: Span


@dataclass(frozen=True)
class Job:
    """One question, with the correct answer and what else a person accepts."""

    id: str
    kind: str
    clip: Clip
    question: str
    truth: str
    accept: str = TOLERANCE


def load(data: Path) -> list[Job]:
    """Give each question of the three question files."""
    sounds = _read(data / "audio" / "questions.json")
    false = _read(data / "audio" / "false-questions.json")
    film = _read(data / "video" / "questions.json")
    clips = {
        name: Clip(name, each["url"], Span(each["start"], each["end"]))
        for name, each in sounds.items()
    }
    jobs = [
        Job(f"{kind}:{name}:{number}", kind, clips[name], question, truth)
        for kind, questions in ((AUDIO, sounds), (FALSE, false))
        for name, each in questions.items()
        for number, (question, truth) in enumerate(each["q"], 1)
    ]
    whole = Clip("film", film["url"], Span())
    return jobs + [
        Job(
            f"{VIDEO}:{each['id']}",
            VIDEO,
            whole,
            each["question"],
            json.dumps(each["ground_truth"], ensure_ascii=False),
            json.dumps(each.get("accept", TOLERANCE), ensure_ascii=False),
        )
        for each in film["questions"]
    ]


class Run:
    """One run for one model. It keeps each answer, so that a stopped run continues."""

    def __init__(self, work: Path, model: str, judge: str, interval: float) -> None:
        """Read the answers of a run that stopped."""
        self.path = work / f"{model}.json"
        self.model = model
        self._judge = judge
        self._sources = work / "sources"
        self._policy = http.HostPolicy(connect=10, read=120, interval=interval)
        saved = state.read_json(self.path)
        self.results: dict[str, dict[str, Any]] = (
            {each["id"]: each for each in saved["results"]}
            if isinstance(saved, dict)
            else {}
        )

    def file(self, clip: Clip) -> Path:
        """Give the file of a clip. The source comes from its site one time."""
        source = self._sources / Path(unquote(urlsplit(clip.url).path)).name
        if not source.is_file():
            click.echo(f"download of {clip.url}")
            try:
                with http.Client() as client:
                    client.download(clip.url, source)
            except ToolkitError as error:
                error.next_step = (
                    "run the same command again later, or get the file with a browser "
                    f"and put it at {source.resolve()}"
                )
                raise
        if not clip.span:
            return source
        target = self._sources / "clips" / f"{clip.name}.flac"
        if not target.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            sound = target.with_name(f"{clip.name}-source.flac")
            part = target.with_name(f"{clip.name}-part.flac")
            ffmpeg.extract_audio(source, sound)
            ffmpeg.cut(sound, part, start=clip.span.start or 0, end=clip.span.end)
            # The copy of a part keeps the length of the source in its header.
            ffmpeg.extract_audio(part, target)
            sound.unlink()
            part.unlink()
        return target

    def ask(self, job: Job, file: Path) -> None:
        """Ask one question with the code of `lmt ask`."""
        question = gemini.Question(
            media_source.resolve(str(file)), job.question, Span(), model=self.model
        )
        answer = gemini.ask(question, self._policy)
        self.results[job.id] = {
            "id": job.id,
            "question": job.question,
            "truth": job.truth,
            "answer": answer.text,
            "seconds": answer.seconds,
            "usage": answer.usage,
            "usd": _usd(self.model, answer),
        }

    def mark(self, job: Job) -> None:
        """Let the judge compare one answer with the correct one."""
        result = self.results[job.id]
        text = (
            f"Question: {job.question}\nCorrect answer: {job.truth}\n"
            f"Tolerance: {job.accept}\nAnswer to mark: {result['answer']}"
        )
        with http.Client() as client:
            reply = ModelService(client, self._policy).ask(
                self._judge, JUDGE_INSTRUCTION, None, text
            )
        word, *reason = reply.text.split(maxsplit=1)
        mark = word.strip(".:,*").upper()
        # A new dictionary, because another thread can write the old one to the file.
        self.results[job.id] = {
            **result,
            "mark": mark if mark in MARKS else UNCLEAR,
            "reason": "".join(reason),
            "mark_usd": _usd(self._judge, reply),
        }

    def score(self, required: dict[str, int]) -> dict[str, int]:
        """Give the number of correct answers of each question file."""
        marks = [
            each["id"].partition(":")[0]
            for each in list(self.results.values())
            if each.get("mark") == CORRECT
        ]
        return {kind: marks.count(kind) for kind in required}

    def save(self, order: list[str], required: dict[str, int]) -> None:
        """Write the result file, with the questions in their usual order."""
        kept = [self.results[name] for name in order if name in self.results]
        costs = [
            each[name] for each in kept for name in ("usd", "mark_usd") if name in each
        ]
        state.write_json(
            self.path,
            {
                "model": self.model,
                "judge": self._judge,
                "correct": self.score(required),
                "usd": None if None in costs else round(sum(costs), 4),
                "results": kept,
            },
        )


def _usd(model: str, answer: Answer) -> float | None:
    if model not in PRICES:
        return None
    fresh, cached, output = PRICES[model]
    used = answer.usage
    total = (
        (used["input"] - used["cached"]) * fresh
        + used["cached"] * cached
        + (used["thought"] + used["output"]) * output
    )
    return round(total / 1e6, 5)


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _each(
    workers: int, work: Callable[[Job], None], jobs: Iterable[Job]
) -> Iterable[Job]:
    """Do the work of each job. After an error, no other job starts."""
    stopped = Event()

    def step(job: Job) -> bool:
        if stopped.is_set():
            return False
        try:
            work(job)
        except ToolkitError:
            stopped.set()
            raise
        return True

    with ThreadPoolExecutor(workers) as pool:
        futures = {pool.submit(step, job): job for job in jobs}
        for future in as_completed(futures):
            if future.result():
                yield futures[future]


@click.command()
@click.option(
    "--model", help="The model to test. The default is the one of the toolkit."
)
@click.option("--data", type=click.Path(path_type=Path), default=DATA, hidden=True)
@click.option(
    "--work", type=click.Path(path_type=Path), default=WORK, show_default=True
)
@click.option("--workers", default=4, show_default=True, help="Requests at one time.")
@click.option(
    "--interval",
    default=13.0,
    show_default=True,
    help="Seconds between two requests. A key with billing can use 0.",
)
def main(
    model: str | None, data: Path, work: Path, workers: int, interval: float
) -> None:
    """Run the benchmark. The same command continues a run that stopped."""
    required = _read(data / "required.json")
    needed: dict[str, int] = required["correct"]
    jobs = load(data)
    order = [job.id for job in jobs]
    run = Run(work, model or config.model(), required["judge"], interval)
    try:
        files = {job.clip: run.file(job.clip) for job in jobs}
        to_ask = [job for job in jobs if job.id not in run.results]
        for done in _each(workers, lambda job: run.ask(job, files[job.clip]), to_ask):
            run.save(order, needed)
            click.echo(f"answer {done.id}")
        to_mark = [job for job in jobs if "mark" not in run.results[job.id]]
        for done in _each(workers, run.mark, to_mark):
            run.save(order, needed)
            click.echo(f"{run.results[done.id]['mark']} {done.id}")
    except ToolkitError as error:
        click.echo(f"error: {error.message}\nnext: {error.next_step}", err=True)
        sys.exit(1)
    finally:
        run.save(order, needed)
    _report(run, needed)


def _report(run: Run, needed: dict[str, int]) -> None:
    for each in run.results.values():
        if each["mark"] != CORRECT:
            click.echo(
                f"\n{each['mark']} {each['id']}: {each['question']}\n"
                f"  answer: {each['answer']}\n  correct: {each['truth']}\n"
                f"  reason: {each['reason']}"
            )
    score = run.score(needed)
    for kind, count in needed.items():
        asked = sum(name.startswith(f"{kind}:") for name in run.results)
        click.echo(f"{kind}: {score[kind]} of {asked}, and {count} is necessary")
    click.echo(f"the result file: {run.path}")
    if any(score[kind] < count for kind, count in needed.items()):
        sys.exit(1)


if __name__ == "__main__":
    main()
