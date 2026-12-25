"""The recorded answers of the real services, in the files of `recordings/`.

The task `uv run task record` writes the files, and a test reads one as the answer
of a fake service. Thus a test and the code cannot agree on a form that the
service never gives.
"""

import base64
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import httpx
from lost_media_toolkit.client.policies import HostPolicy
from lost_media_toolkit.models import config

RECORDINGS = Path(__file__).resolve().parent / "recordings"
KEPT_HEADERS = (
    "content-range",
    "content-type",
    "etag",
    "location",
    "memento-datetime",
    "retry-after",
    "x-goog-upload-url",
    "x-archive-wayback-runtime-error",
)
URL_HEADERS = frozenset({"location", "x-goog-upload-url"})
# The ID of a request in the JSON of an answer.
TRACE = re.compile(r'("trace":\s*")[^"]*')
SECRET_PARAMS = frozenset({"access_token", "api_key", "key", "token", "upload_id"})


@dataclass(frozen=True)
class Request:
    """One request that a recorder sends, and the name of its file.

    With a `body` it is a POST request, as `Client.post` sends it.

    A parameter with a list of values goes out one time for each value.

    The task does not follow a redirect, so a redirect and its target are two
    requests of the recorder.

    `trim` keeps only a part of the answer, for a page with much text of other people.
    """

    name: str
    url: str
    params: Mapping[str, str | list[str]] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    body: object = None
    trim: Callable[[str], str] | None = None


type Step = Request | Callable[[Mapping[str, httpx.Response]], Request]


@dataclass(frozen=True)
class Recorder:
    """The requests of one service, and the folder of their files.

    A request that needs an earlier answer is a function: it gets the answers so
    far, by the name of their request. `policy` has the pace for hosts that are not
    in the table of the client.
    Each pattern in `hidden` finds a value that no file holds, such as the name of a
    user. Its first group is the text before the value.
    """

    service: str
    folder: str
    requests: tuple[Step, ...]
    policy: HostPolicy | None = None
    hidden: tuple[re.Pattern[str], ...] = ()


def _hide(text: str) -> str:
    return config.redact(text).replace(str(Path.home()), "~")


def _url(url: httpx.URL) -> str:
    params = [
        (name, config.HIDDEN if name.lower() in SECRET_PARAMS else value)
        for name, value in url.params.multi_items()
    ]
    return _hide(str(url.copy_with(params=params) if params else url))


def as_record(
    service: str,
    response: httpx.Response,
    today: date,
    *,
    hidden: tuple[re.Pattern[str], ...] = (),
    trim: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    """Give the file content of one answer, with no secret and no home folder.

    Only the headers that the toolkit reads stay, because another header, such
    as a cookie, can identify a person or a session.
    """
    answer: dict[str, object] = {
        "status": response.status_code,
        "headers": {
            name: _url(httpx.URL(value)) if name in URL_HEADERS else _hide(value)
            for name, value in response.headers.items()
            if name in KEPT_HEADERS
        },
    }
    try:
        text = response.content.decode("utf-8")
        text = _hide(trim(text) if trim is not None else text)
        for pattern in (TRACE, *hidden):
            text = pattern.sub(rf"\g<1>{config.HIDDEN}", text)
        answer["text"] = text
    except UnicodeDecodeError:
        answer["base64"] = base64.b64encode(response.content).decode("ascii")
    request: dict[str, object] = {
        "method": response.request.method,
        "url": _url(response.request.url),
    }
    if "range" in response.request.headers:
        request["headers"] = {"range": response.request.headers["range"]}
    if response.request.headers.get("content-type") == "application/json":
        sent = json.loads(response.request.content)
        request["body"] = config.redact_data(sent)
    return {
        "service": service,
        "recorded": today.isoformat(),
        "request": request,
        "response": answer,
    }


def write(path: Path, record: dict[str, Any]) -> None:
    """Write a record to its file, and make its folder."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, ensure_ascii=False, indent=2)
    path.write_text(f"{text}\n", encoding="utf-8")


def answer(name: str, *, folder: Path = RECORDINGS) -> httpx.Response:
    """Give the recorded answer `<service>/<name>` as a response of the service."""
    data = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    kept = data["response"]
    body = (
        base64.b64decode(kept["base64"])
        if "base64" in kept
        else kept["text"].encode("utf-8")
    )
    return httpx.Response(kept["status"], headers=kept["headers"], content=body)


def sent_body(name: str, *, folder: Path = RECORDINGS) -> object:
    """Give the body of the request that got a recorded answer."""
    record = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    return record["request"]["body"]


def json_of(name: str) -> object:
    """Give the JSON body of a recorded answer, for the values that a test expects."""
    return json.loads(answer(name).content)
