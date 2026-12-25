"""The requests of the model service, as the commands send them.

These requests cost about 2 cents in total, so record this module only when the
service changed. The sound is a tone of 2 s that the recorder makes. The video is
"Gemini 2.0 - Multimodal live streaming demo" of the channel of Google, which the
documents of the service use as their example. The model `gemini-0-missing` and
the key `not-a-key` do not exist, and no video is 99,999 s long. The service
refuses to write the text of "Die Verwandlung" by Franz Kafka, which is in the
public domain. The service does not tell what a refused request costs.
"""

import math
import re
import struct
import tempfile
import wave
from pathlib import Path

from lost_media_toolkit.models import config
from lost_media_toolkit.services.asked_media import RANGE_NOTE

from tests.toolkit.recorded import Recorder, Request

HOST = "https://generativelanguage.googleapis.com"
ASK = f"{HOST}/v1/interactions"
KEY = {"x-goog-api-key": config.gemini_key() or ""}
MODEL = "gemini-helium"
VIDEO = "https://www.youtube.com/watch?v=9hE5-98ZeCg"
RATE = 16000
SECONDS = 2
# The model signs its thoughts with a long text, which no command reads.
SIGNATURE = re.compile(r'("signature":\s*")[^"]*')


def tone() -> Path:
    """Write a tone of 440 Hz, and give its path."""
    path = Path(tempfile.mkdtemp()) / "tone.wav"
    samples = (
        round(12000 * math.sin(2 * math.pi * 440 * number / RATE))
        for number in range(RATE * SECONDS)
    )
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(b"".join(struct.pack("<h", sample) for sample in samples))
    return path


def question(name: str, media: dict[str, object], text: str, **more: str) -> Request:
    """Give one question about one media file."""
    body = {
        "model": MODEL,
        "input": [media, {"type": "text", "text": text}],
        "store": False,
        **more,
    }
    return Request(name, ASK, headers=KEY, body=body)


def video(start: int, end: int, **more: object) -> dict[str, object]:
    """Give one part of the video."""
    processing = {
        "type": "static",
        "start_offset": f"{start}s",
        "end_offset": f"{end}s",
        **more,
    }
    return {"type": "video", "uri": VIDEO, "processing": processing}


SOUND = tone()
RECORDER = Recorder(
    service="Gemini API",
    folder="model-service",
    hidden=(SIGNATURE,),
    requests=(
        Request("models", f"{HOST}/v1/models", {"pageSize": "1000"}, KEY),
        Request("model", f"{HOST}/v1/models/{MODEL}", headers=KEY),
        Request("model-missing", f"{HOST}/v1/models/gemini-0-missing", headers=KEY),
        Request(
            "bad-key",
            f"{HOST}/v1/models/{MODEL}",
            headers={"x-goog-api-key": "not-a-key"},
        ),
        Request(
            "upload-start",
            f"{HOST}/upload/v1/files",
            headers={
                **KEY,
                "X-Goog-Upload-Protocol": "resumable",
                "X-Goog-Upload-Command": "start",
                "X-Goog-Upload-Header-Content-Length": str(SOUND.stat().st_size),
                "X-Goog-Upload-Header-Content-Type": "audio/wav",
            },
            body={"file": {"mime_type": "audio/wav"}},
        ),
        lambda got: Request(
            "upload-finish",
            got["upload-start"].headers["x-goog-upload-url"],
            headers={
                "X-Goog-Upload-Command": "upload, finalize",
                "X-Goog-Upload-Offset": "0",
            },
            body=SOUND,
        ),
        lambda got: Request(
            "file",
            f"{HOST}/v1/{got['upload-finish'].json()['file']['name']}",
            headers=KEY,
        ),
        lambda got: question(
            "ask-sound",
            {
                "type": "audio",
                "uri": got["upload-finish"].json()["file"]["uri"],
                "mime_type": "audio/wav",
            },
            "What do you hear? Answer in five words.",
        ),
        lambda got: Request(
            "ask-several",
            ASK,
            headers=KEY,
            body={
                "model": MODEL,
                "input": [
                    {"type": "text", "text": "source 1:"},
                    {
                        "type": "audio",
                        "uri": got["upload-finish"].json()["file"]["uri"],
                        "mime_type": "audio/wav",
                    },
                    {
                        "type": "text",
                        "text": "source 2:"
                        + RANGE_NOTE.format(range="00:00:10 to 00:00:20"),
                    },
                    video(10, 20),
                    {
                        "type": "text",
                        "text": "Which source has speech? Answer in one line.",
                    },
                ],
                "store": False,
            },
        ),
        Request("file-gone", f"{HOST}/v1/files/lmtnotthere0", headers=KEY),
        question("ask-video", video(10, 20), "What do you see? Answer in one line."),
        question(
            "transcribe-video",
            video(10, 40, content_layers=["audio"]),
            "Write the transcript.",
            system_instruction="Write one line for each utterance, in the form "
            "[MM:SS] Speaker: text. MM:SS is the time in the full file.",
        ),
        question(
            "after-the-end",
            {
                "type": "video",
                "uri": VIDEO,
                "processing": {"type": "static", "start_offset": "99999s"},
            },
            "What do you see?",
        ),
        Request(
            "ask-model-missing",
            ASK,
            headers=KEY,
            body={
                "model": "gemini-0-missing",
                "input": [{"type": "text", "text": "Say OK."}],
                "store": False,
            },
        ),
        Request(
            "recitation",
            ASK,
            headers=KEY,
            body={
                "model": MODEL,
                "input": [
                    {
                        "type": "text",
                        "text": "Write the first five paragraphs of 'Die Verwandlung' "
                        "by Franz Kafka in German, word for word.",
                    }
                ],
                "store": False,
            },
        ),
    ),
)
