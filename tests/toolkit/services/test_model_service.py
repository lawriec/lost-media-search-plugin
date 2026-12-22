"""The upload of a file to the model service, when two commands need it at one time."""

import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from lost_media_toolkit.client import http
from lost_media_toolkit.services.model_service import ModelService

from tests.toolkit.make_media import TONE, make
from tests.toolkit.model_web import FILE, FINISH, add_upload, model_web
from tests.toolkit.recorded import answer


def test_two_commands_with_one_file_send_it_one_time(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Parallel workers often ask about the same film."""
    web = model_web(monkeypatch, tmp_path / "state")
    add_upload(web)
    web.add(FILE, answer("model-service/file"))
    sound = make(tmp_path / "tone.wav", *TONE)

    def slow_copy(folder: Path) -> Path:
        time.sleep(0.3)
        return Path(shutil.copy(sound, folder))

    def upload(_: int) -> str:
        with http.Client() as client:
            return ModelService(client).upload("a", "audio/wav", slow_copy).uri

    with ThreadPoolExecutor(2) as pool:
        first, second = pool.map(upload, range(2))

    assert first == second
    assert len(web.to(FINISH)) == 1
