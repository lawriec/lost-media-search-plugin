"""Live tests of `lmt ask` and `lmt transcribe` with the model service.

One run costs less than 2 cents. The video is the one of Google that its docs use
as an example.
"""

from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import http
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.commands.doctor import run_check
from lost_media_toolkit.services import gemini

from tests.toolkit.make_media import TONE, make
from tests.toolkit.model_web import VIDEO, investigation, lines_of, result_of

READING = (
    "https://archive.org/download/japanese_prints_1607_librivox/"
    "japaneseprints_00_fletcher_64kb.mp3"
)
LEAST_TOKENS = 1000
pytestmark = pytest.mark.live


@pytest.fixture(autouse=True)
def ledger(tmp_path: Path) -> Path:
    """Run each test in an investigation folder, and give its ledger."""
    return investigation(tmp_path)


def run(*args: str) -> dict[str, Any]:
    """Run a command that does its work, and give its result."""
    return result_of(CliRunner().invoke(main, [*args, "--json"]))


def test_a_question_about_a_range_of_a_youtube_video(ledger: Path) -> None:
    """The model sees only the range, and the ledger has the tokens of the answer."""
    question = "What is the title on the title card?"

    result = run("ask", VIDEO, question, "--start", "0", "--end", "20")

    assert "gemini" in result["answer"].lower()
    [line] = lines_of(ledger)
    assert (line["command"], line["service"]) == ("ask", "gemini")
    assert line["tokens"]["input"] > LEAST_TOKENS
    assert line["tokens"]["output"] > 0
    assert line["usd"] > 0


def test_two_questions_about_a_file_use_one_upload(tmp_path: Path) -> None:
    """The second question finds the upload in the state folder."""
    tone = make(tmp_path / "tone.wav", *TONE)
    question = "Is this speech, or a steady tone? Answer with one word."

    results = [
        CliRunner().invoke(main, ["ask", str(tone), question, "--json"])
        for _ in range(2)
    ]

    assert all("tone" in result_of(each)["answer"].lower() for each in results)
    assert ["upload of" in each.stderr for each in results] == [True, False]


def test_one_question_about_two_short_clips(ledger: Path, tmp_path: Path) -> None:
    """The answer names the source, and its time counts from the start of the file."""
    sound = tmp_path / "reading.mp3"
    with http.Client() as client:
        client.download(READING, sound)
    question = "Which source has the word 'syllable', and at what time?"
    sources = [f"{VIDEO}@60-90", f"{sound}@60-90"]

    result = run("ask", question, "--source", sources[0], "--source", sources[1])

    assert "source 2" in result["answer"].lower()
    assert "source 1 at" not in result["answer"].lower()
    assert "01:" in result["answer"]
    assert [each["name"] for each in result["sources"]] == ["source 1", "source 2"]
    [line] = lines_of(ledger)
    assert line["sources"] == result["sources"]
    assert line["tokens"]["input"] > LEAST_TOKENS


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


def test_a_transcript_of_a_part_of_a_file(tmp_path: Path) -> None:
    """The times also count from the start of the full file for an upload."""
    sound, path = tmp_path / "reading.mp3", tmp_path / "reading.txt"
    with http.Client() as client:
        client.download(READING, sound)

    run(
        *("transcribe", str(sound), "--start", "60", "--end", "90"),
        *("--out", str(path)),
    )

    lines = path.read_text(encoding="utf-8").splitlines()
    assert "syllable" in " ".join(lines).lower()
    assert all(line.startswith(("[00:01:", "[00:00:5")) for line in lines)


def test_the_doctor_finds_the_default_model() -> None:
    """The lookup uses no generation request."""
    states = {
        check.name: check.state
        for each in gemini.doctor_checks()
        for check in run_check(each)
    }

    assert states == {"Gemini key": "ok", "Gemini model": "ok"}
