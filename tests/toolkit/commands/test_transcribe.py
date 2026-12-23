"""The command `lmt transcribe`, with recorded answers of the model service."""

import json
from pathlib import Path

import httpx
import imageio_ffmpeg
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import process
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import transcription

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.make_media import PICTURE, TONE, make
from tests.toolkit.model_web import (
    ASK,
    FINISH,
    START,
    VIDEO,
    add_upload,
    answer_with,
    error_of,
    fill_disk,
    investigation,
    model_web,
    result_of,
    sent,
)
from tests.toolkit.recorded import answer, json_of

SERVICE, LIMIT, USAGE = 4, 5, 2
TWO_MINUTES = 120
LONG = ("--end", "20:00")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


def run(*args: str) -> Result:
    """Run the command with --json."""
    return CliRunner().invoke(main, ["transcribe", *args, "--json"])


def daily_limit() -> httpx.Response:
    """Give the refusal at the daily limit, made by hand."""
    return json_answer({"error": {"code": "quota_exceeded", "message": "Daily."}}, 429)


def test_a_transcript_goes_to_a_file_with_one_line_for_each_utterance(
    web: FakeWeb,
) -> None:
    """The times of the service count from the start of the full media."""
    web.add(ASK, answer("model-service/transcribe-video"))

    result = result_of(run(VIDEO, "--start", "10", "--end", "40"))

    path = Path(result["path"])
    recorded = json_of("model-service/transcribe-video")
    assert isinstance(recorded, dict)
    first = recorded["steps"][-1]["content"][0]["text"].splitlines()[0]
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == first.replace("[", "[00:")
    assert lines[0].startswith("[00:00:1")
    assert path.parent.name == "files"
    assert result["complete"] is True
    assert (result["parts_done"], result["parts_total"]) == (1, 1)
    assert result["model"] == "gemini-helium"
    assert set(result) == {"path", "parts_done", "parts_total", "complete", "model"}


def test_a_youtube_video_sends_only_its_sound(web: FakeWeb) -> None:
    """The picture costs more than the sound, and a transcript does not need it."""
    web.add(ASK, answer_with("[00:10] A: x"))

    result_of(run(VIDEO, "--start", "10", "--end", "40"))

    assert sent(web)["input"][0]["processing"] == {
        "type": "static",
        "start_offset": "10.0s",
        "end_offset": "40.0s",
        "content_layers": ["audio"],
    }


def test_a_file_sends_its_sound_one_time_for_all_parts(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The upload has the sound alone, and each request names its part."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=150)
    add_upload(web)
    web.add(ASK, answer_with("[00:05] A: one"), answer_with("[01:05] A: two"))

    result = result_of(run(str(film), "--part-minutes", "1"))

    assert web.to(FINISH)[0].read().startswith(b"fLaC")
    assert len(web.to(FINISH)) == 1
    offsets = [sent(web, number)["input"][0] for number in range(2)]
    assert [each["type"] for each in offsets] == ["audio", "audio"]
    assert [
        (each["processing"]["start_offset"], each["processing"]["end_offset"])
        for each in offsets
    ] == [("0.0s", "65.0s"), ("60.0s", "150.0s")]
    assert result["parts_total"] == 1 + 1


def test_the_parts_are_paced_and_overlap_with_no_line_two_times(web: FakeWeb) -> None:
    """A wait between the parts stays below the limit for each minute."""
    web.add(
        ASK,
        answer_with("[00:05] A: Good evening.\n[10:01] A: Here is the news today."),
        answer_with("[10:01] A: Here is the news today.\n[10:09] A: First, the war."),
    )

    result = result_of(run(VIDEO, *LONG))

    assert Path(result["path"]).read_text(encoding="utf-8").splitlines() == [
        "[00:00:05] A: Good evening.",
        "[00:10:01] A: Here is the news today.",
        "[00:10:09] A: First, the war.",
    ]
    assert [wait for _, wait in web.paced] == [13, 13]
    limits = {each.extensions["timeout"]["read"] for each in web.to(ASK)}
    assert limits == {TWO_MINUTES}


def test_at_the_daily_limit_the_same_command_continues_later(web: FakeWeb) -> None:
    """The finished parts are paid, so the command keeps them."""
    web.add(ASK, answer_with("[00:05] A: One."), daily_limit())

    stopped = run(VIDEO, *LONG)

    assert error_of(stopped)["exit"] == LIMIT
    partial = json.loads(stopped.stdout)["result"]
    path = Path(partial["path"])
    assert (partial["parts_done"], partial["parts_total"]) == (1, 2)
    assert partial["complete"] is False
    assert path.read_text(encoding="utf-8") == "[00:00:05] A: One.\n"
    assert json.loads(stopped.stdout)["files"] == [str(path)]

    web.add(ASK, answer_with("[10:30] A: Two."))
    result = result_of(run(VIDEO, *LONG))

    assert result["complete"] is True
    assert result["path"] == str(path)
    assert len(web.to(ASK)) == 1 + 1 + 1
    assert sent(web, 2)["input"][0]["processing"]["start_offset"] == "600.0s"
    assert path.read_text(encoding="utf-8").endswith("[00:10:30] A: Two.\n")


def test_a_limit_before_the_first_part_leaves_no_file(web: FakeWeb) -> None:
    """There is nothing to keep, so the message names no path."""
    web.add(ASK, daily_limit())

    stopped = run(VIDEO, *LONG)

    assert error_of(stopped)["exit"] == LIMIT
    assert json.loads(stopped.stdout)["files"] == []
    assert not list(Path.cwd().glob("files/*"))


def test_a_limit_at_a_new_upload_still_names_the_finished_parts(
    web: FakeWeb, tmp_path: Path
) -> None:
    """After 47 hours, the same command sends the sound again."""
    sound = make(tmp_path / "sound.wav", *TONE, seconds=150)
    args = (str(sound), "--part-minutes", "1")
    add_upload(web)
    web.add(ASK, answer_with("[00:05] A: One."), daily_limit())
    path = json.loads(run(*args).stdout)["result"]["path"]
    (tmp_path / "state" / "uploads.json").unlink()
    web.add(START, daily_limit())

    stopped = json.loads(run(*args).stdout)

    assert stopped["error"]["exit"] == LIMIT
    assert stopped["result"]["path"] == path
    assert (stopped["result"]["parts_done"], stopped["result"]["parts_total"]) == (1, 2)


def test_a_range_after_the_end_of_a_short_sound_stops(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A film can be longer than its sound, and the picture has no words."""
    film = make(tmp_path / "film.mp4", *TONE, *PICTURE, seconds=2)
    long = tmp_path / "long.mkv"
    make(tmp_path / "picture.mp4", *PICTURE, seconds=9)
    process.run(
        [
            *(imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error"),
            *("-i", str(tmp_path / "picture.mp4"), "-i", str(film)),
            *("-map", "0:v", "-map", "1:a", "-c", "copy", str(long)),
        ],
        timeout=30,
    )
    add_upload(web)

    error = error_of(run(str(long), "--start", "5"))

    assert (error["code"], error["exit"]) == ("bad_range", USAGE)
    assert not web.to(ASK)


def test_a_part_with_no_answer_stops_the_command_and_is_not_skipped(
    web: FakeWeb,
) -> None:
    """A gap that nobody sees is worse than a stop (answers made by hand)."""
    busy = json_answer({"error": {"message": "Overloaded."}}, 503)
    web.add(ASK, answer_with("[00:05] A: One."), *[busy] * 5)

    stopped = run(VIDEO, *LONG)

    assert error_of(stopped)["exit"] == SERVICE
    assert json.loads(stopped.stdout)["result"]["parts_done"] == 1


def test_a_part_that_is_cut_stops_the_command(web: FakeWeb) -> None:
    """A long part can reach the output limit, and a shorter part does not."""
    web.add(ASK, answer_with("[00:05] A: One.", "incomplete"))

    error = error_of(run(VIDEO, *LONG))

    assert (error["code"], error["exit"]) == ("part_not_complete", SERVICE)
    assert "--part-minutes" in error["next"]


def test_a_part_near_a_published_text_keeps_the_paid_parts_and_gives_the_range(
    web: FakeWeb,
) -> None:
    """One command does the rest in short parts, up to the end that the user gave."""
    web.add(ASK, answer_with("[00:05] A: One."), answer("model-service/recitation"))

    stopped = run(VIDEO, "--end", "1800.5")

    error = error_of(stopped)
    assert (error["code"], error["exit"]) == ("recitation", SERVICE)
    assert "--start 00:10:00 --end 00:30:01 --part-minutes 1." in error["next"]
    assert "--out" not in error["next"]
    result = json.loads(stopped.stdout)["result"]
    assert (result["parts_done"], result["parts_total"]) == (1, 3)
    path = Path(result["path"])
    assert path.read_text(encoding="utf-8") == "[00:00:05] A: One.\n"


def test_the_range_after_a_refused_part_goes_to_the_end_of_a_file(
    web: FakeWeb, tmp_path: Path
) -> None:
    """With no --end of the user, the message gives none."""
    sound = make(tmp_path / "sound.wav", *TONE, seconds=150)
    add_upload(web)
    web.add(ASK, answer("model-service/recitation"))

    error = error_of(run(str(sound)))

    assert "--start 00:00:00 --part-minutes 1." in error["next"]


def test_after_a_refused_part_the_same_command_can_also_continue(web: FakeWeb) -> None:
    """The service does not refuse each time, and a finished part is not paid again."""
    web.add(ASK, answer_with("[00:05] A: One."), answer("model-service/recitation"))
    run(VIDEO, *LONG)
    web.add(ASK, answer_with("[10:30] A: Two."))

    result = result_of(run(VIDEO, *LONG))

    assert result["complete"] is True
    assert len(web.to(ASK)) == 1 + 1 + 1
    text = Path(result["path"]).read_text(encoding="utf-8")
    assert text == "[00:00:05] A: One.\n[00:10:30] A: Two.\n"


def test_a_part_near_a_published_text_does_not_promise_that_the_command_continues(
    web: FakeWeb,
) -> None:
    """The text output gives the finished parts, and the next step is another one."""
    web.add(ASK, answer_with("[00:05] A: One."), answer("model-service/recitation"))

    stopped = CliRunner().invoke(main, ["transcribe", VIDEO, *LONG])

    assert "1 of 2 parts are done." in stopped.output
    assert "continues with the next part" not in stopped.output


def test_the_range_after_a_refused_part_needs_another_file(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The same --out would write over the finished parts."""
    web.add(ASK, answer_with("[00:05] A: One."), answer("model-service/recitation"))

    error = error_of(run(VIDEO, *LONG, "--out", str(tmp_path / "film.txt")))

    assert "another --out" in error["next"]


@pytest.mark.parametrize(
    ("args", "first", "second"),
    [
        (
            ("--end", "80"),
            "--start 00:00:00 --end 00:00:45",
            "--start 00:00:40 --end 00:01:20 --part-minutes 1.",
        ),
        (
            ("--start", "60", "--end", "10:00", "--part-minutes", "1"),
            "--start 00:01:00 --end 00:01:38",
            "--start 00:01:32 --end 00:10:00 --part-minutes 1.",
        ),
    ],
    ids=["short-range", "short-parts"],
)
def test_a_short_part_near_a_published_text_gets_another_try_and_then_two_halves(
    web: FakeWeb, args: tuple[str, ...], first: str, second: str
) -> None:
    """Parts of 1 minute do not divide it, so the message gives the two ranges."""
    web.add(ASK, answer("model-service/recitation"))

    error = error_of(run(VIDEO, *args))

    assert "same command again" in error["next"]
    assert f"{first}, and then {second}" in error["next"]


def test_a_new_out_gets_the_parts_that_are_done(web: FakeWeb, tmp_path: Path) -> None:
    """A path in the output always names a file that exists."""
    web.add(ASK, answer_with("[00:05] A: One."), daily_limit(), daily_limit())
    run(VIDEO, *LONG)
    path = tmp_path / "new.txt"

    stopped = json.loads(run(VIDEO, *LONG, "--out", str(path)).stdout)

    assert stopped["result"]["path"] == str(path)
    assert path.read_text(encoding="utf-8") == "[00:00:05] A: One.\n"


def test_a_file_that_cannot_be_written_keeps_the_paid_part(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The disk can be full after the check of --out.

    The same command with another path sends no question again.
    """
    web.add(ASK, answer_with("[00:05] A: One."))
    full, path = tmp_path / "full.txt", tmp_path / "good.txt"
    fill_disk(monkeypatch, full)

    error = error_of(run(VIDEO, "--end", "60", "--out", str(full)))
    result = result_of(run(VIDEO, "--end", "60", "--out", str(path)))

    assert (error["code"], error["exit"]) == ("file_not_written", USAGE)
    assert "--out" in error["next"]
    assert result["complete"] is True
    assert path.read_text(encoding="utf-8") == "[00:00:05] A: One.\n"
    assert len(web.to(ASK)) == 1


def test_a_complete_transcript_starts_new_the_next_time(web: FakeWeb) -> None:
    """The user can ask for a second transcript to compare the two."""
    web.add(ASK, answer_with("[00:05] A: One."), answer_with("[00:05] A: Won."))
    args = (VIDEO, "--end", "60")

    first, second = (result_of(run(*args)) for _ in range(2))

    assert first["path"] != second["path"]
    assert Path(second["path"]).read_text(encoding="utf-8") == "[00:00:05] A: Won.\n"


def test_media_with_no_speech_gives_an_empty_transcript(web: FakeWeb) -> None:
    """Silence is a result, and the summary says it."""
    web.add(ASK, answer_with("NO SPEECH"))

    result = CliRunner().invoke(main, ["transcribe", VIDEO, "--end", "60"])

    assert result.exit_code == 0
    assert "no speech" in result.stdout


def test_out_gives_the_file(web: FakeWeb, tmp_path: Path) -> None:
    """The transcript goes to the path of the user."""
    web.add(ASK, answer_with("[00:05] A: One."))
    path = tmp_path / "notes" / "film.txt"

    result = result_of(run(VIDEO, "--end", "60", "--out", str(path)))

    assert result["path"] == str(path)
    assert path.is_file()


def test_the_question_asks_for_the_words_of_the_speaker(web: FakeWeb) -> None:
    """A translation in place of the words hides the original."""
    web.add(ASK, answer_with("[00:05] A: One."))

    result_of(run(VIDEO, "--end", "60", "--model", "gemini-3.8-flash"))

    body = sent(web)
    assert "do not translate" in body["system_instruction"]
    assert "NO SPEECH" in body["system_instruction"]
    assert body["model"] == "gemini-3.8-flash"


def test_a_dry_run_gives_the_parts_and_the_tokens(web: FakeWeb) -> None:
    """The estimate is for the cost of a long recording."""
    result = result_of(run(VIDEO, *LONG, "--dry-run"))

    assert result["estimated_input_tokens"] == pytest.approx(36150)
    assert result["estimated_usd"] == pytest.approx(0.1446)
    assert result["parts_total"] == 1 + 1
    assert not web.requests


@pytest.mark.parametrize(
    ("args", "code"),
    [
        ((VIDEO,), "no_length"),
        (("silent.mp4",), "no_sound"),
        (("tone.wav", "--start", "99"), "bad_range"),
    ],
)
def test_an_input_with_nothing_to_hear_sends_nothing(
    web: FakeWeb, tmp_path: Path, args: tuple[str, ...], code: str
) -> None:
    """The command stops before the upload."""
    make(tmp_path / "silent.mp4", *PICTURE)
    make(tmp_path / "tone.wav", *TONE)

    error = error_of(run(*args))

    assert (error["code"], error["exit"]) == (code, USAGE)
    assert not web.requests


@pytest.mark.parametrize(
    ("end", "parts"),
    [
        (50, [(0, 50)]),
        (600, [(0, 600)]),
        (640, [(0, 640)]),
        (1300, [(0, 605), (600, 1300)]),
        (1900, [(0, 605), (600, 1205), (1200, 1900)]),
    ],
)
def test_a_short_rest_goes_with_the_part_before_it(
    end: int, parts: list[tuple[int, int]]
) -> None:
    """A request for some seconds has no context and costs the same wait."""
    assert transcription.parts(0, end, 600) == parts
