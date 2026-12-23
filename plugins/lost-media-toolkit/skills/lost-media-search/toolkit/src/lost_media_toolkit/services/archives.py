"""The question to the two web archives at the same time.

The module tests and joins the rows, gives the state of each archive, and keeps the
place of the next part in a file of the state folder.
"""

import re
import secrets
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from lost_media_toolkit.client import state, terminal
from lost_media_toolkit.models.captures import (
    COMMON_CRAWL,
    TITLES,
    Answer,
    Capture,
    Collector,
    Counts,
    Question,
    State,
)
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ToolkitError,
)
from lost_media_toolkit.services import common_crawl, wayback_machine
from lost_media_toolkit.services.url_keys import url_key

FOLDER = "archive"
KEY = re.compile(r"[0-9a-f]{8}")
KEY_BYTES = 4
KEPT_SECONDS = 30 * 24 * 3600
LINES_OF_A_PART = 50_000
# These crawls get no second try, so a summary of more parts names them again.
FOR_GOOD = frozenset({"too_large", "failed", "no_language"})
# These errors tell that a part has only crawls that the command cannot read.
NO_CRAWL = frozenset({"too_large", "each_crawl_failed"})

type Kind = Literal["list", "summary"]


@dataclass
class Start:
    """Where a part of a question starts. The state folder keeps it for `--resume`.

    `places` has the archives that this part asks. `finished` has the state of each
    archive that an earlier part finished. The counts and the crawls of the parts
    before are only for a summary.
    """

    kind: Kind
    question: Question
    limit: int | None
    places: dict[str, dict[str, Any] | None]
    finished: dict[str, State] = field(default_factory=dict)
    counts: dict[str, Counts] = field(default_factory=dict)
    read: list[dict[str, Any]] = field(default_factory=list)
    not_read: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def new(
        cls,
        kind: Kind,
        question: Question,
        selected: tuple[str, ...],
        limit: int | None,
    ) -> "Start":
        """Start a question at the first capture of each selected archive."""
        return cls(kind, question, limit, dict.fromkeys(selected))

    @classmethod
    def kept(cls, kind: Kind, key: str) -> "Start":
        """Read the start of the next part, or stop when the key does not exist."""
        path = state.state_dir() / FOLDER / f"{key}.json"
        data = state.read_json(path) if KEY.fullmatch(key) else None
        try:
            start = cls._parsed(data if isinstance(data, dict) else {})
        except (AttributeError, KeyError, TypeError) as error:
            message = f"there is no next part with the key '{key}'."
            raise InvalidInputError(
                message,
                not_done="the command sent no request.",
                next_step="use a key of the last 30 days from this computer, or give "
                "the address again.",
                code="resume_not_found",
            ) from error
        if start.kind != kind:
            message = f"the key '{key}' is from `lmt archive {start.kind}`."
            raise InvalidInputError(
                message,
                not_done="the command sent no request.",
                next_step=f"run `lmt archive {start.kind} --resume {key}`.",
            )
        return start

    @classmethod
    def _parsed(cls, data: dict[str, Any]) -> "Start":
        counts = {
            name: Counts.from_data(value) for name, value in data["counts"].items()
        }
        question = Question.from_data(data["question"])
        fields: dict[str, Any] = {**data, "question": question, "counts": counts}
        return cls(**fields)

    def keep(self) -> str:
        """Write the start to the state folder, and give its new key."""
        folder = state.ensure(FOLDER)
        state.drop_older(folder, KEPT_SECONDS)
        key = secrets.token_hex(KEY_BYTES)
        counts = {name: value.kept() for name, value in self.counts.items()}
        data = {**vars(self), "question": asdict(self.question), "counts": counts}
        state.write_json(folder / f"{key}.json", data)
        return key


@dataclass
class Part:
    """What one part of a question gave.

    `failure` is the error of a part that gave no full answer. The rows before a
    refusal are still in the part.
    """

    question: Question
    answers: dict[str, Answer]
    rows: list[Capture]
    counts: dict[str, Counts]
    resume_key: str | None = None
    failure: ToolkitError | None = None
    earlier: frozenset[str] = frozenset()


def read_part(start: Start, max_crawls: int | None) -> Part:
    """Read one part of a question, and keep the place of the next one."""
    part, asked = _read(start, max_crawls, continues=True)
    places = {name: answer.place for name, answer in asked.items() if answer.place}
    if places and not all(answer.nothing for answer in asked.values()):
        part.resume_key = _next(start, part.answers, places).keep()
    return part


def _read(
    start: Start, max_crawls: int | None, *, continues: bool = False
) -> tuple[Part, dict[str, Answer]]:
    """Ask each archive of the part at the same time, and join the answers.

    `continues` tells that the question can have a next part.
    """
    question = start.question
    rows: list[Capture] = []
    if start.kind == "summary":
        key = url_key(question.url, folder=True)
        for name in start.places:
            start.counts.setdefault(name, Counts.of(key, question.match))

    def ask(name: str) -> Answer:
        take = start.counts[name].add if start.kind == "summary" else rows.append
        collector = Collector(question, take, start.limit)
        place = start.places[name]
        if name == COMMON_CRAWL:
            answer = common_crawl.ask(question, collector, place, max_crawls)
            if continues and (place or answer.place):
                _permit_no_crawl(answer)
            return answer
        lines = start.limit or LINES_OF_A_PART
        return wayback_machine.ask(question, collector, place, lines)

    with ThreadPoolExecutor(max_workers=len(start.places)) as pool:
        asked = dict(zip(start.places, pool.map(ask, start.places), strict=True))
    answers = {
        name: asked.get(name) or Answer(start.finished.get(name, "not_asked"))
        for name in TITLES
    }
    if start.kind == "summary":
        _add_earlier(start, answers)
    failure = failure_of(asked, only=len(start.places) + len(start.finished) == 1)
    if failure is None:
        warn_problems(asked)
    part = Part(
        question=question,
        answers=answers,
        rows=sorted(rows, key=lambda row: (row.key, row.timestamp)),
        counts=start.counts,
        failure=failure,
        earlier=frozenset(start.finished),
    )
    return part, asked


def _permit_no_crawl(answer: Answer) -> None:
    """Take the error away when only large or damaged crawls are in a part.

    The other parts of the question can have captures.
    """
    if answer.error is not None and answer.error.code in NO_CRAWL:
        answer.state, answer.error, answer.nothing = "more", None, False


def list_all(
    question: Question, selected: tuple[str, ...], max_crawls: int | None
) -> Part:
    """List the captures of an address with no limit of rows, and with no next part."""
    return _read(Start.new("list", question, selected, None), max_crawls)[0]


def _next(
    start: Start, answers: dict[str, Answer], places: dict[str, dict[str, Any]]
) -> Start:
    done = {name: answers[name].state for name in start.places if name not in places}
    crawls = answers[COMMON_CRAWL]
    is_summary = start.kind == "summary"
    return Start(
        kind=start.kind,
        question=start.question,
        limit=start.limit,
        places=dict(places),
        finished={**start.finished, **done},
        counts=start.counts,
        read=(crawls.crawls_read or []) if is_summary else [],
        not_read=[
            crawl
            for crawl in crawls.crawls_not_read or []
            if is_summary and crawl["reason"] in FOR_GOOD
        ],
    )


def _add_earlier(start: Start, answers: dict[str, Answer]) -> None:
    """Add the crawls and the counts of the parts before to a summary."""
    for name, counts in start.counts.items():
        answers[name].count = counts.captures
    crawls = answers[COMMON_CRAWL]
    if crawls.state == "not_asked":
        return
    read = {crawl["id"]: dict(crawl) for crawl in start.read}
    for crawl in crawls.crawls_read or []:
        before = read.setdefault(
            crawl["id"], {"id": crawl["id"], "captures": 0, "addresses": 0}
        )
        for name in ("captures", "addresses"):
            before[name] += crawl[name]
    crawls.crawls_read = list(read.values())
    crawls.crawls_not_read = [*start.not_read, *(crawls.crawls_not_read or [])]
    missed = any(crawl["reason"] != "no_language" for crawl in crawls.crawls_not_read)
    if crawls.state == "complete" and missed:
        crawls.state = "more"


def warn_problems(asked: dict[str, Answer]) -> None:
    """Give a warning for each archive that did not do its full work."""
    for name, answer in asked.items():
        error = answer.error
        if error is not None:
            terminal.warn(f"{TITLES[name]}: {error.message} Next: {error.next_step}")


def failure_of(asked: dict[str, Answer], *, only: bool) -> ToolkitError | None:
    """Give the error that stops the command, or None when an archive answered."""
    errors = {
        name: answer.error
        for name, answer in asked.items()
        if answer.error is not None and (answer.nothing or only)
    }
    if len(errors) < len(asked):
        return None
    causes = list(errors.values())
    if len(causes) == 1:
        return causes[0]
    is_limit = any(isinstance(cause, RateLimitedError) for cause in causes)
    return (RateLimitedError if is_limit else ServiceFailedError)(
        "each archive failed. "
        + " ".join(
            f"{TITLES[name]}: {cause.message}" for name, cause in errors.items()
        ),
        not_done="the command got no captures.",
        next_step=" ".join(
            f"{TITLES[name]}: {cause.next_step}" for name, cause in errors.items()
        ),
        code="each_archive_failed",
    )
