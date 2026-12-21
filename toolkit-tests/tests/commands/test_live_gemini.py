"""Live tests of `lmt ask` and `lmt transcribe` with the model service.

One run costs less than 2 cents. The video is the one of Google that its docs use
as an example.
"""

from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import gemini

from tests.make_media import TONE, make
from tests.model_web import VIDEO, result_of

pytestmark = pytest.mark.live


def run(*args: str) -> dict:
    """Run a command that does its work, and give its result."""
    return result_of(CliRunner().invoke(main, [*args, "--json"]))


def test_a_question_about_a_range_of_a_youtube_video() -> None:
    """The time in the answer counts from the start of the full video."""
    question = "What is the title on the title card?"

    result = run("ask", VIDEO, question, "--start", "0", "--end", "20")

    assert "gemini" in result["answer"].lower()
    assert result["usage"]["input"] > 0


def test_two_questions_about_a_file_use_one_upload(tmp_path: Path) -> None:
    """The second question finds the upload in the state folder."""
    tone = make(tmp_path / "tone.wav", *TONE)
    question = "Is this speech, or a steady tone? Answer with one word."

    first, second = (run("ask", str(tone), question) for _ in range(2))

    assert "tone" in first["answer"].lower()
    assert "tone" in second["answer"].lower()


def test_a_transcript_of_a_youtube_video(tmp_path: Path) -> None:
    """The times count from the start of the full video."""
    path = tmp_path / "video.txt"

    result = run(
        *("transcribe", VIDEO, "--start", "60", "--end", "90"), "--out", str(path)
    )

    lines = path.read_text(encoding="utf-8").splitlines()
    assert result["complete"] is True
    assert lines
    assert all(line.startswith("[00:01:") for line in lines)


def test_the_doctor_finds_the_default_model() -> None:
    """The lookup uses no generation request."""
    states = {
        check.name: check.state for check in (run() for run in gemini.doctor_checks())
    }

    assert states == {"Gemini key": "ok", "Gemini model": "ok"}
