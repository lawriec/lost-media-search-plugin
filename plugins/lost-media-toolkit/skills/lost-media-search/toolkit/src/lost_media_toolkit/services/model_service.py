"""The Gemini API: the key, the upload of a file, and one question with its retries."""

import hashlib
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from lost_media_toolkit.client import ffmpeg, http, state, terminal
from lost_media_toolkit.models import config, prices
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.prices import Tokens
from lost_media_toolkit.services.ledger import Ledger

SITE = "https://generativelanguage.googleapis.com"
TIME_LIMITS = http.HostPolicy(connect=10, read=120)
# Many requests one after the other stay below 5 in each minute.
PACED = http.HostPolicy(connect=10, read=120, interval=13)
CONTEXT = 1_048_576
MAX_FILE = 2_000_000_000
# The service deletes a file after 48 hours.
UPLOAD_LIFE = 47 * 3600
READY_POLL = 2.0
READY_POLLS = 300
UPLOADS = "uploads.json"
NO_ANSWER = "the model service gave no answer."
RECITATION = "recitation"


@dataclass(frozen=True)
class Upload:
    """A file at the service. `duration` is the length of the file that went out."""

    uri: str
    mime: str
    duration: float | None


@dataclass(frozen=True)
class Answer:
    """What the model answered, and what it used.

    `complete` is false for a cut text. `media_tokens` is the input without the text.
    """

    text: str
    model: str
    complete: bool
    tokens: Tokens
    media_tokens: int
    seconds: float
    attempts: int


class ModelService:
    """The calls of the Gemini API with the key of the user."""

    def __init__(
        self,
        client: http.Client,
        policy: http.HostPolicy = TIME_LIMITS,
        ledger: Ledger | None = None,
    ) -> None:
        """Keep the client, and stop when there is no key.

        The ledger gets a line for each answer.
        """
        self._client = client
        self._policy = policy
        self._ledger = ledger
        self._headers = {"x-goog-api-key": config.require_gemini_key()}

    def ask(
        self,
        model: str,
        instruction: str,
        media: dict[str, object] | None,
        text: str,
    ) -> Answer:
        """Send one question, with a media part when there is one."""
        body = {
            "model": model,
            "system_instruction": instruction,
            "input": [*([media] if media else []), {"type": "text", "text": text}],
            "store": False,
        }
        started = time.monotonic()
        response = self._client.post(
            f"{SITE}/v1/interactions",
            body=body,
            headers=self._headers,
            policy=self._policy,
            refused=_daily_limit,
        )
        data = _data(response)
        answer = _answer(data, model, time.monotonic() - started, response)
        if self._ledger is not None:
            self._ledger.add(prices.gemini(model, answer.tokens))
        if not answer.text:
            message = f"the answer has no text. Its status is '{data.get('status')}'."
            raise ServiceFailedError(
                message,
                not_done=NO_ANSWER,
                next_step="ask in other words, or for a shorter range. "
                "The service can refuse some content, for example a full song text.",
                code="no_answer_text",
            )
        return answer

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
            with tempfile.TemporaryDirectory() as folder:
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
            refused=_daily_limit,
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
    if file.stat().st_size > MAX_FILE:
        message = f"{file.name} has more than 2 GB, the limit for one file."
        raise SetupMissingError(
            message,
            not_done="nothing went to the model service.",
            next_step="give a shorter range with --start and --end, or cut the file: "
            f"ffmpeg -ss <start> -i {file.name} -t <seconds> -c copy part{file.suffix}",
            code="file_too_large",
        )


def _error_of(response: httpx.Response) -> dict[str, Any]:
    """Give the error object of a response, or {} for a page of a gateway."""
    try:
        error = response.json()["error"]
    except (ValueError, KeyError, TypeError):
        return {}
    return error if isinstance(error, dict) else {}


def _daily_limit(response: httpx.Response) -> None:
    """Stop at the limit for each day. The other limits end after a short wait."""
    code = _error_of(response).get("code")
    if code != "quota_exceeded" and "PerDay" not in response.text:
        return
    message = "the daily limit of the model service for this key is used up."
    raise RateLimitedError(
        message,
        not_done="the command stopped at this request.",
        next_step="run the same command again tomorrow. Billing on the key removes "
        "the limit.",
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
            next_step="ask about a shorter range with --start and --end, for example "
            "1 minute. Or ask for a summary, and not for the exact words.",
            code=RECITATION,
        )
    told = error.get("message") or f"{response.status_code} {response.reason_phrase}"
    message = f"the model service refused the request: {told}"
    raise _refusal(response, error)(message)


def _refusal(
    response: httpx.Response, error: dict[str, Any]
) -> Callable[[str], ToolkitError]:
    if "API_KEY_INVALID" in str(error) or "API key" in str(error.get("message")):
        return lambda message: SetupMissingError(
            message,
            not_done=NO_ANSWER,
            next_step=config.KEY_REMEDY,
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
        next_step="check that the video is public, that --start is before its end, "
        "and that the file plays.",
        code="request_refused",
    )


def _answer(
    data: dict[str, Any], model: str, seconds: float, response: httpx.Response
) -> Answer:
    texts = [
        content.get("text", "")
        for step in data.get("steps", [])
        if step.get("type") == "model_output"
        for content in step.get("content", [])
    ]
    used = data.get("usage", {})
    # The service counts what the model loads from a long video as tool use,
    # at the price of input.
    loaded = used.get("total_input_tokens", 0) + used.get("total_tool_use_tokens", 0)
    media = [
        part.get("tokens", 0)
        for part in used.get("input_tokens_by_modality", [])
        if part.get("modality") != "text"
    ]
    return Answer(
        text="".join(texts).strip(),
        model=data.get("model", model),
        complete=data.get("status") == "completed",
        tokens=Tokens(
            input=loaded,
            cached=used.get("total_cached_tokens", 0),
            output=used.get("total_thought_tokens", 0)
            + used.get("total_output_tokens", 0),
        ),
        media_tokens=sum(media),
        seconds=round(seconds, 1),
        attempts=http.attempts(response),
    )
