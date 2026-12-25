"""The fake model service, for the tests of `lmt ask` and `lmt transcribe`."""

import errno
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import Result
from lost_media_toolkit.services import model_service

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer, json_of

HOST = "generativelanguage.googleapis.com"
ASK = f"{HOST}/v1/interactions"
START = f"{HOST}/upload/v1/files"
FILE = f"{HOST}/v1/files/"
FINISH = "upload.test/finish"
VIDEO = "https://www.youtube.com/watch?v=9hE5-98ZeCg"
KEY = "k-123456789"


def model_web(monkeypatch: pytest.MonkeyPatch, state: Path) -> FakeWeb:
    """Give a fake web, a key, the default model, and no real wait."""
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.delenv("LMT_GEMINI_MODEL", raising=False)
    fake = FakeWeb.install(monkeypatch, state)
    monkeypatch.setattr(model_service.time, "sleep", fake.waits.append)
    return fake


def investigation(folder: Path) -> Path:
    """Make an investigation folder, which a paid call needs, and give its ledger."""
    folder.mkdir(exist_ok=True)
    (folder / "INVESTIGATION.md").write_text("# A case", encoding="utf-8")
    return folder / "ledger.jsonl"


def lines_of(ledger: Path) -> list[dict[str, Any]]:
    """Give each line of a ledger."""
    text = ledger.read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def fill_disk(monkeypatch: pytest.MonkeyPatch, path: Path) -> None:
    """Refuse the bytes of one file, as a full disk does after the check of --out."""
    write = Path.write_bytes

    def fail(self: Path, data: bytes) -> int:
        if self == path:
            raise OSError(errno.ENOSPC, "No space left on device")
        return write(self, data)

    monkeypatch.setattr(Path, "write_bytes", fail)


def add_upload(web: FakeWeb) -> None:
    """Add the two answers of one upload.

    The recorded address has no secret, so the test gives another address.
    """
    started = answer("model-service/upload-start")
    started.headers["x-goog-upload-url"] = f"https://{FINISH}"
    web.add(START, started)
    web.add(FINISH, answer("model-service/upload-finish"))


def answer_with(
    text: str, status: str = "completed", media_tokens: int | None = None
) -> httpx.Response:
    """Give the recorded answer with another text, status and count of media tokens."""
    data = json_of("model-service/ask-video")
    assert isinstance(data, dict)
    data["steps"][-1]["content"][0]["text"] = text
    data["status"] = status
    if media_tokens is not None:
        words, media = data["usage"]["input_tokens_by_modality"]
        media["tokens"] = media_tokens
        data["usage"]["total_input_tokens"] = words["tokens"] + media_tokens
    return json_answer(data)


def sent(web: FakeWeb, number: int = 0) -> dict[str, Any]:
    """Give the body of a question that went to the service."""
    return json.loads(web.to(ASK)[number].content)


def result_of(result: Result) -> dict[str, Any]:
    """Give the result of a command that did its work."""
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)["result"]


def error_of(result: Result) -> dict[str, Any]:
    """Give the error of a command that stopped."""
    error = json.loads(result.stdout)["error"]
    assert result.exit_code == error["exit"]
    return error
