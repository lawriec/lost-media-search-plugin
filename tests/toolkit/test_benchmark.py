"""The benchmark runner, with a small set of questions and no real service."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner, Result

from tests.toolkit.benchmark import run
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.make_media import PICTURE, TONE, make
from tests.toolkit.model_web import ASK, FILE, FINISH, START, answer_with, model_web
from tests.toolkit.recorded import answer

SOUND_URL = "https://a.org/tone.wav"
FILM_URL = "https://a.org/film.mp4"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, and a site with the two sources."""
    fake = model_web(monkeypatch, tmp_path / "state")
    sound = make(tmp_path / "source.wav", *TONE, seconds=6)
    film = make(tmp_path / "source.mp4", *PICTURE, *TONE, seconds=2)
    fake.add("a.org/tone.wav", httpx.Response(200, content=sound.read_bytes()))
    fake.add("a.org/film.mp4", httpx.Response(200, content=film.read_bytes()))
    for _ in range(2):
        started = answer("model-service/upload-start")
        started.headers["x-goog-upload-url"] = f"https://{FINISH}"
        fake.add(START, started)
        fake.add(FINISH, answer("model-service/upload-finish"))
    fake.add(FILE, *(answer("model-service/file") for _ in range(9)))
    return fake


@pytest.fixture
def data(tmp_path: Path) -> Path:
    """Give a folder with one question of each kind."""
    folder = tmp_path / "data"
    clip = {"source": "A tone", "url": SOUND_URL, "start": 2, "end": 5}
    film = {"id": "q1", "question": "Title?", "ground_truth": "T9", "accept": "R9"}
    files = {
        "audio/questions.json": {"c1": {**clip, "q": [["Is it a tone?", "Yes T1."]]}},
        "audio/false-questions.json": {"c1": {"q": [["When is the dog?", "No T2."]]}},
        "video/questions.json": {"url": FILM_URL, "questions": [film]},
        "required.json": {
            "judge": "gemini-helium",
            "correct": {"audio": 1, "false-questions": 1, "video": 1},
        },
    }
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(content), encoding="utf-8")
    return folder


def bench(data: Path, *args: str) -> Result:
    """Run the benchmark one request at a time, so that the answers keep order."""
    fixed = ["--data", str(data), "--work", "work", "--workers", "1"]
    return CliRunner().invoke(run.main, [*fixed, *args])


def bodies(web: FakeWeb) -> list[dict[str, Any]]:
    """Give the body of each question and each mark."""
    return [json.loads(each.content) for each in web.to(ASK)]


def results(name: str = "gemini-helium") -> dict[str, Any]:
    """Give the result file of a run."""
    return json.loads(Path(f"work/{name}.json").read_text(encoding="utf-8"))


def test_a_run_writes_each_answer_with_its_mark_and_its_cost(
    web: FakeWeb, data: Path
) -> None:
    """Each set reaches its score, so the exit code is 0. It has no cost limit."""
    for text in ("A tone.", "No dog.", "The title."):
        web.add(ASK, answer_with(text))
    web.add(ASK, answer_with("CORRECT\n\nIt agrees."))
    web.add(ASK, *(answer_with("CORRECT. It agrees.") for _ in range(2)))

    result = bench(data)

    assert result.exit_code == 0, result.output
    made = results()
    assert made["model"] == "gemini-helium"
    assert made["correct"] == {"audio": 1, "false-questions": 1, "video": 1}
    first = made["results"][0]
    assert first["id"] == "audio:c1:1"
    assert first["answer"] == "A tone."
    assert first["truth"] == "Yes T1."
    assert first["mark"] == "CORRECT"
    assert first["reason"] == "It agrees."
    assert first["usd"] > 0
    assert made["usd"] > first["usd"]
    assert set(first["tokens"]) == {"input", "cached", "output"}
    assert not Path("ledger.jsonl").exists()
    assert "audio: 1 of 1, and 1 is necessary" in result.output


def test_the_model_never_sees_the_correct_answer_before_it_answers(
    web: FakeWeb, data: Path
) -> None:
    """Only the marks need the truth, and they go out after all answers."""
    web.add(ASK, *(answer_with("CORRECT x") for _ in range(6)))

    bench(data)

    sent = [json.dumps(body) for body in bodies(web)]
    assert {each.extensions["timeout"]["read"] for each in web.to(ASK)} == {120}
    assert not any(truth in body for body in sent[:3] for truth in ("T1", "T2", "T9"))
    assert "T9" in sent[5]
    assert "R9" in sent[5]


def test_the_clip_has_the_seconds_of_the_question_file(
    web: FakeWeb, data: Path
) -> None:
    """The model hears the clip, and not the full source."""
    web.add(ASK, *(answer_with("CORRECT x") for _ in range(6)))

    bench(data)

    clip = next(Path("work").rglob("c1.flac"))
    from_probe = run.ffmpeg.probe(clip).duration
    assert from_probe == pytest.approx(3, abs=0.1)


@pytest.mark.parametrize("mark", ["PARTLY. Half.", "WRONG. No.", "Hm."])
def test_a_score_below_the_required_one_fails(
    web: FakeWeb, data: Path, mark: str
) -> None:
    """Only a full mark counts, and the output shows the answer to a person."""
    web.add(ASK, *(answer_with("Something.") for _ in range(3)))
    web.add(ASK, answer_with(mark), *(answer_with("CORRECT x") for _ in range(2)))

    result = bench(data)

    assert result.exit_code == 1
    assert results()["correct"]["audio"] == 0
    assert "audio:c1:1" in result.output
    assert "Something." in result.output


def test_a_run_that_stops_continues_with_the_same_command(
    web: FakeWeb, data: Path
) -> None:
    """The free tier can need some days for one run (refusal made by hand)."""
    limit = json_answer({"error": {"code": "quota_exceeded"}}, 429)
    web.add(ASK, answer_with("A tone."), limit)

    stopped = bench(data)

    assert stopped.exit_code == 1
    assert "daily limit" in stopped.output
    assert [each["answer"] for each in results()["results"]] == ["A tone."]

    web.add(ASK, *(answer_with("CORRECT x") for _ in range(5)))
    done = bench(data)

    assert done.exit_code == 0, done.output
    assert len(bodies(web)) == 2 + 5
    assert len(web.to("a.org")) == 1 + 1


def test_a_site_that_refuses_the_download_gives_the_place_for_the_file(
    web: FakeWeb, data: Path
) -> None:
    """A person can get the file with a browser (refusal made by hand)."""
    clips = json.loads((data / "audio/questions.json").read_text(encoding="utf-8"))
    clips["c1"]["url"] = "https://b.org/gone.wav"
    (data / "audio/questions.json").write_text(json.dumps(clips), encoding="utf-8")
    web.add("b.org/gone.wav", *[httpx.Response(429)] * 5)

    stopped = bench(data)

    assert stopped.exit_code == 1
    assert "https://b.org/gone.wav" in stopped.output
    assert f"{Path('work/sources/gone.wav').resolve()}" in stopped.output
    assert not web.to(ASK)


def test_another_model_has_its_own_result_file_and_no_known_price(
    web: FakeWeb, data: Path
) -> None:
    """The benchmark is the test for a new default model, and one judge marks all."""
    web.add(ASK, *(answer_with("CORRECT x") for _ in range(6)))

    result = bench(data, "--model", "gemini-9-neon")

    assert result.exit_code == 0, result.output
    assert results("gemini-9-neon")["results"][0]["usd"] is None
    assert [body["model"] for body in bodies(web)] == [
        *["gemini-9-neon"] * 3,
        *["gemini-helium"] * 3,
    ]


def test_the_question_files_hold_as_many_questions_as_the_score_needs() -> None:
    """A model must answer each question correctly."""
    jobs = run.load(run.DATA)
    required = json.loads((run.DATA / "required.json").read_text(encoding="utf-8"))

    counts = dict.fromkeys(required["correct"], 0)
    for job in jobs:
        counts[job.kind] += 1
    assert counts == required["correct"]
    assert len({job.id for job in jobs}) == len(jobs)
    assert all(job.clip.url.startswith("https://") for job in jobs)
