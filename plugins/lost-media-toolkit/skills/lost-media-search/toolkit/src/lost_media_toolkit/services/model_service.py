"""The Gemini API: the key, the upload of a file, and one question with its retries."""

import hashlib
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import httpx

from lost_media_toolkit.client import ffmpeg, http, process, state, terminal
from lost_media_toolkit.models import config
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.prices import Tokens

SITE = "https://generativelanguage.googleapis.com"
# A redirect could take the key to another host.
TIME_LIMITS = http.HostPolicy(connect=10, read=120, redirects="none")
# Many requests one after the other stay below 5 in each minute.
PACED = replace(TIME_LIMITS, interval=13)
CONTEXT = 1_048_576
COUNTED = ("input", "tool_use", "cached", "thought", "output")
MAX_FILE = 2_000_000_000
# The service deletes a file after 48 hours.
UPLOAD_LIFE = 47 * 3600
READY_POLL = 2.0
READY_POLLS = 300
UPLOADS = "uploads.json"
REFUSED = "the model service refused the request"
NO_ANSWER = "the model service gave no answer."
RECITATION = "recitation"
BILLING_PAGE = "https://aistudio.google.com/billing"
# The service gives such a message with the status 402 or 429, and no wait helps.
NO_MONEY = re.compile(r"credits are depleted|spending cap", re.IGNORECASE)
ADDRESS = re.compile(r"https://[^\s\"'<>()]+")


@dataclass(frozen=True)
class Upload:
    """A file at the service. `duration` is the length of the file that went out."""

    uri: str
    mime: str
    duration: float | None


@dataclass(frozen=True)
class Answer:
    """What the model answered, and what it used.

    `media_tokens` is the input without the text.
    """

    text: str
    model: str
    status: str
    tokens: Tokens
    media_tokens: int
    seconds: float
    attempts: int

    @property
    def complete(self) -> bool:
        """Tell if the answer reached its end."""
        return self.status == "completed"


class ModelService:
    """The calls of the Gemini API with the key of the user."""

    def __init__(
        self,
        client: http.Client,
        policy: http.HostPolicy = TIME_LIMITS,
    ) -> None:
        """Keep the client, and stop when there is no key."""
        self._client = client
        self._policy = policy
        self._headers = {"x-goog-api-key": config.require_gemini_key()}

    def ask(
        self,
        model: str,
        instruction: str,
        media: Sequence[dict[str, object]],
        text: str,
    ) -> Answer:
        """Send one question after its media parts, which can be none.

        The text of the answer can be empty. `check_text` stops at such an answer,
        after the caller counted its cost.
        """
        body = {
            "model": model,
            "system_instruction": instruction,
            "input": [*media, {"type": "text", "text": text}],
            "store": False,
        }
        started = time.monotonic()
        response = self._client.post(
            f"{SITE}/v1/interactions",
            body=body,
            headers=self._headers,
            policy=self._policy,
            refused=_long_limit,
        )
        data = _data(response)
        return _answer(data, model, time.monotonic() - started, response)

    def models(self) -> set[str]:
        """Give the name of each model that the key can use."""
        response = self._get("/v1/models?pageSize=1000")
        return {
            model["name"].removeprefix("models/") for model in _data(response)["models"]
        }

    def check_model(self, model: str) -> None:
        """Look up one model, or stop when the key cannot use it."""
        _data(self._get(f"/v1/models/{model}"))

    def upload(self, key: str, mime: str, make: Callable[[Path], Path]) -> Upload:
        """Give the upload with this key, and send the file when there is none.

        `make` gets a temporary folder, and gives the file to send. It runs only
        when the service does not have the file. A second command with the same
        file waits, and then uses the upload of the first.
        """
        with state.held(f"upload-{key}"):
            saved = _records().get(key)
            if saved and saved["until"] > time.time() and self._has(saved["name"]):
                return Upload(saved["uri"], saved["mime"], saved["duration"])
            with process.temporary_folder() as folder:
                file = make(Path(folder))
                check_size(file)
                duration = ffmpeg.probe(file).duration
                sent = self._ready(self._send(file, mime))
            _keep(
                key,
                {
                    "name": sent["name"],
                    "uri": sent["uri"],
                    "mime": mime,
                    "duration": duration,
                    "until": time.time() + UPLOAD_LIFE,
                },
            )
        return Upload(sent["uri"], mime, duration)

    def _get(self, path: str) -> httpx.Response:
        return self._client.get(
            f"{SITE}{path}", headers=self._headers, policy=TIME_LIMITS
        )

    def _has(self, name: str) -> bool:
        """Tell if the service still has a file. It gives 403 for a deleted one."""
        response = self._get(f"/v1/{name}")
        return response.is_success and response.json()["state"] == "ACTIVE"

    def _send(self, file: Path, mime: str) -> dict[str, Any]:
        size = file.stat().st_size
        terminal.progress(f"upload of {file.name} to Google: {size / 1e6:.1f} MB")
        started = self._client.post(
            f"{SITE}/upload/v1/files",
            body={"file": {"mime_type": mime}},
            headers={
                **self._headers,
                "X-Goog-Upload-Protocol": "resumable",
                "X-Goog-Upload-Command": "start",
                "X-Goog-Upload-Header-Content-Length": str(size),
                "X-Goog-Upload-Header-Content-Type": mime,
            },
            policy=TIME_LIMITS,
            refused=_long_limit,
        )
        _check(started)
        finished = self._client.post(
            started.headers["x-goog-upload-url"],
            body=file,
            headers={
                "X-Goog-Upload-Command": "upload, finalize",
                "X-Goog-Upload-Offset": "0",
            },
            policy=TIME_LIMITS,
            refused=_long_limit,
        )
        return _data(finished)["file"]

    def _ready(self, file: dict[str, Any]) -> dict[str, Any]:
        """Wait while the service prepares a file. A question before that fails."""
        for _ in range(READY_POLLS):
            if file["state"] != "PROCESSING":
                break
            time.sleep(READY_POLL)
            file = _data(self._get(f"/v1/{file['name']}"))
        if file["state"] != "ACTIVE":
            message = f"the service did not prepare the file: {file['state']}."
            raise ServiceFailedError(
                message,
                not_done="no question went out.",
                next_step="check that the file plays, convert it to MP4 or FLAC "
                "with ffmpeg, or try again later.",
                code="file_not_ready",
            )
        return file


def check_text(answer: Answer) -> None:
    """Stop at an answer with no text."""
    if not answer.text:
        message = f"the answer has no text. Its status is '{answer.status}'."
        raise ServiceFailedError(
            message,
            not_done=NO_ANSWER,
            next_step="ask in other words, or for a shorter range. "
            "The service can refuse some content, for example a full song text.",
            code="no_answer_text",
        )


def file_key(path: Path) -> str:
    """Give the hash of a file, so that a second question uses the same upload."""
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def _records() -> dict[str, Any]:
    data = state.read_json(state.state_dir() / UPLOADS)
    return data if isinstance(data, dict) else {}


def _keep(key: str, record: dict[str, Any]) -> None:
    """Add the record of an upload, and remove the old ones."""
    with state.held("uploads"):
        now = time.time()
        kept = {name: each for name, each in _records().items() if each["until"] > now}
        state.write_json(state.state_dir() / UPLOADS, {**kept, key: record})


def check_size(file: Path) -> None:
    """Stop at a file that is too large for the service."""
    size = file.stat().st_size
    if size > MAX_FILE:
        message = (
            f"{file.name} has {size:,} bytes, and the limit for one file is "
            f"{MAX_FILE:,} bytes."
        )
        raise InvalidInputError(
            message,
            not_done="nothing went to the model service.",
            next_step="give a shorter range with --start and --end, or cut the file: "
            f"ffmpeg -ss <start> -i {file.name} -t <seconds> -c copy part{file.suffix}",
            code="too_large",
        )


def _error_of(response: httpx.Response) -> dict[str, Any]:
    """Give the error object of a response, or {} for a page of a gateway."""
    try:
        error = response.json()["error"]
    except (ValueError, KeyError, TypeError):
        return {}
    return error if isinstance(error, dict) else {}


def _long_limit(response: httpx.Response) -> None:
    """Stop at a limit that does not end after a short wait.

    These limits are the one for each day, and the money of the project.
    """
    error = _error_of(response)
    code, told = error.get("code"), str(error.get("message"))
    if NO_MONEY.search(told):
        raise _billing(told)
    if code != "quota_exceeded" and "PerDay" not in response.text:
        return
    message = "the daily limit of the model service for this key is used up."
    raise RateLimitedError(
        message,
        not_done="the command stopped at this request.",
        next_step="run the same command again tomorrow. Billing on the key, at "
        f"{BILLING_PAGE}, removes the limit.",
        code="daily_limit",
    )


def _data(response: httpx.Response) -> dict[str, Any]:
    _check(response)
    data = http.json_body(response)
    return data if isinstance(data, dict) else {}


def _check(response: httpx.Response) -> None:
    if response.is_success:
        return
    error = _error_of(response)
    if error.get("code") == RECITATION:
        message = (
            "the model did not write its answer, because the text is near to a "
            f"published text. The service says: {error.get('message')}"
        )
        raise ServiceFailedError(
            message,
            not_done=NO_ANSWER,
            next_step="ask about a shorter range, for example 1 minute. Or ask "
            "for a summary, and not for the exact words.",
            code=RECITATION,
        )
    told = error.get("message") or f"{response.status_code} {response.reason_phrase}"
    unpaid = response.status_code == httpx.codes.PAYMENT_REQUIRED
    if unpaid or "billing" in told.lower():
        raise _billing(told)
    message = f"{REFUSED}: {told}"
    raise _refusal(response, error)(message)


def _billing(told: str) -> ServiceRefusedError:
    """Give the error of a project that needs money, credit or a higher cap."""
    page = ADDRESS.search(told)
    address = page[0].rstrip(".,") if page else BILLING_PAGE
    message = f"{REFUSED}: {told}"
    return ServiceRefusedError(
        message,
        not_done=NO_ANSWER,
        next_step=f"the user corrects the billing of the project at {address}, for "
        "example with more credit or a higher spending cap. Then run the same command "
        "again.",
        code="request_refused",
    )


def _refusal(
    response: httpx.Response, error: dict[str, Any]
) -> Callable[[str], ToolkitError]:
    if "API_KEY_INVALID" in str(error) or "API key" in str(error.get("message")):
        return lambda message: SetupMissingError(
            message,
            not_done=NO_ANSWER,
            next_step=config.gemini_remedy(),
            code="bad_key",
        )
    if response.status_code == httpx.codes.NOT_FOUND:
        return lambda message: InvalidInputError(
            message,
            not_done=NO_ANSWER,
            next_step="give another model with --model or LMT_GEMINI_MODEL.",
            code="unknown_model",
        )
    return lambda message: ServiceRefusedError(
        message,
        not_done=NO_ANSWER,
        next_step="check that each video is public, that each range starts before "
        "the end of its media, and that each file plays.",
        code="request_refused",
    )


def _answer(
    data: dict[str, Any], model: str, seconds: float, response: httpx.Response
) -> Answer:
    texts = [
        content.get("text") or ""
        for step in data.get("steps") or []
        if step.get("type") == "model_output"
        for content in step.get("content") or []
    ]
    used = data.get("usage") or {}
    count = {key: used.get(f"total_{key}_tokens") or 0 for key in COUNTED}
    media = [
        part.get("tokens") or 0
        for part in used.get("input_tokens_by_modality") or []
        if part.get("modality") != "text"
    ]
    return Answer(
        text="".join(texts).strip(),
        model=data.get("model") or model,
        status=str(data.get("status")),
        tokens=Tokens(
            # The service counts what the model loads from a long video as tool use,
            # at the price of input.
            input=count["input"] + count["tool_use"],
            cached=count["cached"],
            output=count["thought"] + count["output"],
        ),
        media_tokens=sum(media),
        seconds=round(seconds, 1),
        attempts=http.attempts(response),
    )
