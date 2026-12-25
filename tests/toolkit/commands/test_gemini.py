"""The command `lmt ask`, with recorded answers of the model service."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import ffmpeg
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import model_service

from tests.toolkit.fake_web import FakeWeb, html_answer, json_answer
from tests.toolkit.make_media import PICTURE, TONE, make
from tests.toolkit.model_web import (
    ASK,
    FILE,
    FINISH,
    HOST,
    KEY,
    VIDEO,
    add_upload,
    answer_with,
    error_of,
    investigation,
    model_web,
    result_of,
    sent,
)
from tests.toolkit.recorded import answer, json_of

OK, SETUP, SERVICE, LIMIT, USAGE = 0, 3, 4, 5, 2
TWO_MINUTES = 120


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


def run(*args: str) -> Result:
    """Run the command with --json."""
    return CliRunner().invoke(main, ["ask", *args, "--json"])


def test_ask_uploads_a_sound_file_and_gives_the_answer(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The question goes out with the address of the upload, and the key in a header."""
    sound = make(tmp_path / "tone.wav", *TONE)
    add_upload(web)
    web.add(ASK, answer("model-service/ask-sound"))

    result = result_of(run(str(sound), "What do you hear?"))

    recorded = json_of("model-service/ask-sound")
    assert isinstance(recorded, dict)
    assert result["answer"] == recorded["steps"][-1]["content"][0]["text"]
    assert result["model"] == "gemini-helium"
    assert result["attempt_count"] == 1
    assert result["range"] is None
    assert (result["source"], result["kind"]) == (str(sound), "audio")
    assert result["duration"] == pytest.approx(3, abs=0.1)
    assert set(result) == {
        *("answer", "model", "source", "kind", "duration", "range", "detail"),
        *("seconds", "attempt_count"),
    }
    body = sent(web)
    media, question = body["input"]
    assert media["type"] == "audio"
    assert "processing" not in media
    assert question == {"type": "text", "text": "What do you hear?"}
    assert body["store"] is False
    assert set(body) == {"model", "system_instruction", "input", "store"}
    assert "Do not guess" in body["system_instruction"]
    assert web.to(FINISH)[0].read() == sound.read_bytes()
    assert {each.headers["x-goog-api-key"] for each in web.to(HOST)} == {KEY}
    assert KEY not in str([each.url for each in web.requests])


def test_each_question_has_a_time_limit_of_two_minutes(web: FakeWeb) -> None:
    """A request with no time limit can wait for ever."""
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(VIDEO, "What is it?"))

    assert web.to(ASK)[0].extensions["timeout"]["read"] == TWO_MINUTES


@pytest.mark.parametrize(
    "url",
    [
        "https://youtu.be/9hE5-98ZeCg?si=abc",
        "https://m.youtube.com/watch?app=desktop&v=9hE5-98ZeCg&t=10s",
        "https://www.youtube.com/shorts/9hE5-98ZeCg",
        VIDEO,
    ],
)
def test_a_youtube_video_goes_to_the_service_with_no_upload(
    web: FakeWeb, url: str
) -> None:
    """The service reads a public video itself, and picks what it loads."""
    web.add(ASK, answer("model-service/ask-video"))

    result = result_of(run(url, "What is it?"))

    facts = (result["source"], result["kind"], result["duration"])
    assert facts == (url, "video", None)
    assert sent(web)["input"][0] == {
        "type": "video",
        "uri": VIDEO,
        "processing": "auto",
    }


def test_a_range_sets_the_static_mode_and_its_offsets(web: FakeWeb) -> None:
    """The service takes offsets only in static mode."""
    web.add(ASK, answer("model-service/ask-video"))

    result = result_of(
        run(VIDEO, "What?", "--start", "0:10", "--end", "20", "--high-detail")
    )

    assert result["range"] == {
        "start": {"at": 10.0, "time": "00:00:10"},
        "end": {"at": 20.0, "time": "00:00:20"},
    }
    assert result["detail"] == "high"
    assert sent(web)["input"][0] == {
        "type": "video",
        "uri": VIDEO,
        "processing": {
            "type": "static",
            "start_offset": "10.0s",
            "end_offset": "20.0s",
        },
        "resolution": "high",
    }


@pytest.mark.parametrize(
    ("options", "words"),
    [
        (("--start", "1:00", "--end", "1:30"), "from 00:01:00 to 00:01:30 of the full"),
        (("--start", "1:00"), "from 00:01:00 to the end of the full"),
        (("--end", "1:30"), "from 00:00:00 to 00:01:30 of the full"),
        (("--start", "1.2", "--end", "1.8"), "from 00:00:01.2 to 00:00:01.8 of the"),
        ((), None),
    ],
)
def test_the_instruction_tells_the_range(
    web: FakeWeb, options: tuple[str, ...], words: str | None
) -> None:
    """The model can otherwise count the times from the start of the range."""
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(VIDEO, "What?", *options))

    instruction = sent(web)["system_instruction"]
    assert ("only the part" in instruction) is (words is not None)
    assert words is None or words in instruction


def test_a_second_question_uses_the_same_upload(web: FakeWeb, tmp_path: Path) -> None:
    """The service keeps a file for 48 hours, so the bytes go out one time."""
    sound = make(tmp_path / "tone.wav", *TONE)
    add_upload(web)
    web.add(ASK, *(answer("model-service/ask-sound") for _ in range(2)))
    web.add(FILE, answer("model-service/file"))

    result_of(run(str(sound), "What?"))
    result_of(run(str(sound), "Who?"))

    assert len(web.to(FINISH)) == 1


def test_an_upload_that_the_service_deleted_is_sent_again(
    web: FakeWeb, tmp_path: Path
) -> None:
    """Another key, or a deleted file, gives a refusal for the old address."""
    sound = make(tmp_path / "tone.wav", *TONE)
    web.add(ASK, *(answer("model-service/ask-sound") for _ in range(2)))
    web.add(FILE, answer("model-service/file-gone"))
    add_upload(web)
    add_upload(web)

    result_of(run(str(sound), "What?"))
    result_of(run(str(sound), "Who?"))

    assert len(web.to(FINISH)) == 1 + 1


def test_an_old_upload_is_not_used(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After 47 hours, the file can go away while the service reads it."""
    sound = make(tmp_path / "tone.wav", *TONE)
    web.add(ASK, *(answer("model-service/ask-sound") for _ in range(2)))
    add_upload(web)
    add_upload(web)
    result_of(run(str(sound), "What?"))
    later = model_service.time.time() + 47 * 3600 + 1
    monkeypatch.setattr(model_service.time, "time", lambda: later)

    result_of(run(str(sound), "Who?"))

    assert len(web.to(FINISH)) == 1 + 1


def test_ask_waits_while_the_service_prepares_the_file(
    web: FakeWeb, tmp_path: Path
) -> None:
    """A video is not ready at once, and a question before that fails."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE)
    finished = json_of("model-service/upload-finish")
    assert isinstance(finished, dict)
    finished["file"]["state"] = "PROCESSING"
    add_upload(web)
    web.routes[FINISH] = [json_answer(finished)]
    web.add(FILE, json_answer(finished["file"]), answer("model-service/file"))
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(str(film), "What?"))

    assert len(web.to(FILE)) == 1 + 1
    assert sent(web)["input"][0]["type"] == "video"


@pytest.mark.parametrize("state", ["FAILED", "PROCESSING"])
def test_a_file_that_never_gets_ready_stops_the_command(
    web: FakeWeb, tmp_path: Path, state: str
) -> None:
    """The service can refuse the content of a file (answer made by hand)."""
    sound = make(tmp_path / "tone.wav", *TONE)
    finished = json_of("model-service/upload-finish")
    assert isinstance(finished, dict)
    finished["file"]["state"] = state
    add_upload(web)
    web.routes[FINISH] = [json_answer(finished)]
    web.add(FILE, *(json_answer(finished["file"]) for _ in range(400)))

    error = error_of(run(str(sound), "What?"))

    assert error["code"] == "file_not_ready"
    assert error["exit"] == SERVICE
    assert not web.to(ASK)


def test_with_no_key_the_command_sends_nothing(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The message tells how to get a key."""
    monkeypatch.delenv("GEMINI_API_KEY")

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("no_key", SETUP)
    assert "aistudio.google.com/apikey" in error["next"]
    assert not web.requests


def test_a_key_that_the_service_refuses_gives_the_same_remedy(web: FakeWeb) -> None:
    """A wrong key is a part of the set-up."""
    web.add(ASK, answer("model-service/bad-key"))

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("bad_key", SETUP)
    assert "aistudio.google.com/apikey" in error["next"]


def test_an_unknown_model_is_an_input_that_the_command_cannot_use(
    web: FakeWeb,
) -> None:
    """The message of the service names the model."""
    web.add(ASK, answer("model-service/ask-model-missing"))

    error = error_of(run(VIDEO, "What?", "--model", "gemini-0-missing"))

    assert (error["code"], error["exit"]) == ("unknown_model", USAGE)
    assert "gemini-0-missing" in error["message"]
    assert sent(web)["model"] == "gemini-0-missing"


def test_a_refusal_of_the_media_shows_the_message_of_the_service(web: FakeWeb) -> None:
    """A start after the end of a video gives an error that does not say so."""
    web.add(ASK, answer("model-service/after-the-end"))

    error = error_of(run(VIDEO, "What?", "--start", "99999"))

    assert (error["code"], error["exit"]) == ("request_refused", SERVICE)
    assert "media data is empty" in error["message"]
    assert "range starts before the end" in error["next"]


def test_a_refusal_to_write_a_published_text_says_so_and_gives_what_helps(
    web: FakeWeb,
) -> None:
    """The media is good, so a check of the file or of the range is no help."""
    web.add(ASK, answer("model-service/recitation"))

    error = error_of(run(VIDEO, "Write the exact words."))

    assert (error["code"], error["exit"]) == ("recitation", SERVICE)
    assert "published text" in error["message"]
    assert "copyright/recitation content" in error["message"]
    assert "shorter range" in error["next"]
    assert "summary" in error["next"]
    assert "public" not in error["next"]
    assert web.waits == []


@pytest.mark.parametrize(
    "body",
    [
        {"error": {"code": "quota_exceeded", "message": "You have exceeded."}},
        {
            "error": {
                "code": 429,
                "status": "RESOURCE_EXHAUSTED",
                "details": [
                    {"violations": [{"quotaId": "GenerateRequestsPerDayPerProject"}]}
                ],
            }
        },
    ],
    ids=["code", "quota-id"],
)
def test_the_daily_limit_stops_with_no_retry(
    web: FakeWeb, body: dict[str, Any]
) -> None:
    """A retry cannot help before the next day (answers made by hand)."""
    web.add(ASK, json_answer(body, 429))

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("daily_limit", LIMIT)
    assert "Billing on the key, at https://aistudio.google.com/billing" in error["next"]
    assert "cent" not in error["next"]
    assert web.waits == []


def test_the_limit_for_each_minute_gets_a_retry(web: FakeWeb) -> None:
    """The limit ends after a short wait (answer made by hand)."""
    busy = {"error": {"code": "rate_limit_exceeded", "message": "Per minute."}}
    web.add(ASK, json_answer(busy, 429), answer("model-service/ask-video"))

    result = CliRunner().invoke(main, ["ask", VIDEO, "What?"])

    assert result.exit_code == OK
    assert "retry 1 of 4" in result.stderr
    assert len(web.waits) == 1


def test_an_error_page_in_html_is_not_read_as_an_answer(web: FakeWeb) -> None:
    """A gateway can answer in place of the service (answers made by hand)."""
    web.add(ASK, httpx.Response(418, text="<html>teapot</html>"))
    web.add(ASK, httpx.Response(429, text="<html>busy</html>"))
    web.add(ASK, answer("model-service/ask-video"))

    assert error_of(run(VIDEO, "What?"))["code"] == "request_refused"
    result_of(run(VIDEO, "What?"))


def test_an_empty_answer_is_a_failure(web: FakeWeb) -> None:
    """The service can stop an answer and give no text (answer made by hand)."""
    web.add(ASK, answer_with("", "incomplete"))

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("no_answer_text", SERVICE)
    assert "incomplete" in error["message"]


def test_an_answer_that_is_cut_gives_a_warning(web: FakeWeb) -> None:
    """An answer can reach the output limit (answer made by hand)."""
    web.add(ASK, answer_with("The film shows", "incomplete"))

    result = run(VIDEO, "What?")

    assert result_of(result)["answer"] == "The film shows"
    assert "not complete" in json.loads(result.stdout)["warnings"][0]


def test_a_dry_run_sends_nothing_and_needs_no_key(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The estimate is for the cost of a large job."""
    monkeypatch.delenv("GEMINI_API_KEY")
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=10)

    low = result_of(run(str(film), "What?", "--dry-run"))
    high = result_of(run(str(film), "What?", "--dry-run", "--high-detail"))
    part = result_of(run(str(film), "What?", "--dry-run", "--start", "5"))
    unknown = result_of(run(VIDEO, "What?", "--dry-run"))

    assert low["estimated_input_tokens"] == pytest.approx(1000, rel=0.1)
    assert low["estimated_usd"] == pytest.approx(0.04125, rel=0.01)
    assert high["estimated_input_tokens"] == pytest.approx(3100, rel=0.1)
    assert part["estimated_input_tokens"] == pytest.approx(500, rel=0.1)
    assert unknown["estimated_input_tokens"] is None
    assert unknown["estimated_usd"] is None
    assert not web.requests


@pytest.mark.parametrize(
    ("args", "code", "words"),
    [
        (("https://vimeo.com/1", "x"), "not_youtube", "yt-dlp"),
        (("https://www.youtube.com/@channel", "x"), "not_youtube", "yt-dlp"),
        (("missing.mp4", "x"), "no_file", "path"),
        (("tone.wav", "x", "--start", "9"), "bad_range", "--start"),
        (("tone.wav", "x", "--start", "2", "--end", "1"), "bad_range", "--start"),
        ((VIDEO, "x", "--start", "2", "--end", "1"), "bad_range", "--start"),
        (("film.rm", "x"), "unsupported_format", "film-h264.mp4"),
    ],
)
def test_an_input_that_the_command_cannot_use_sends_nothing(
    web: FakeWeb, tmp_path: Path, args: tuple[str, ...], code: str, words: str
) -> None:
    """The command stops before the upload, and tells what to do."""
    make(tmp_path / "tone.wav", *TONE)
    make(tmp_path / "film.rm", *PICTURE, codecs=("-f", "matroska"))

    error = error_of(run(*args))

    assert (error["code"], error["exit"]) == (code, USAGE)
    assert words in error["next"]
    assert not web.requests


def test_a_sound_in_a_format_that_the_service_does_not_take_is_converted(
    web: FakeWeb, tmp_path: Path
) -> None:
    """An old recording is often in a format such as WMA."""
    sound = make(tmp_path / "old.wma", *TONE)
    add_upload(web)
    web.add(ASK, answer("model-service/ask-sound"))

    result_of(run(str(sound), "What?"))

    assert web.to(FINISH)[0].read().startswith(b"fLaC")


def test_a_long_film_in_high_detail_needs_a_range(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One hour in high detail is more than the model can take."""
    film = make(tmp_path / "film.mp4", *PICTURE, seconds=2)
    monkeypatch.setattr(model_service, "CONTEXT", 500)

    error = error_of(run(str(film), "What?", "--high-detail"))

    assert (error["code"], error["exit"]) == ("too_large", USAGE)
    assert "--end" in error["next"]
    assert not web.requests


def test_a_file_over_the_limit_needs_a_range_and_goes_out_as_a_cut(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The service takes 2 GB for each file, and the times stay those of the film."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=8, codecs=("-g", "5"))
    monkeypatch.setattr(model_service, "MAX_FILE", film.stat().st_size - 1)

    error = error_of(run(str(film), "What?"))

    assert (error["code"], error["exit"]) == ("too_large", USAGE)
    assert "--start" in error["next"]

    add_upload(web)
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(str(film), "What?", "--start", "2", "--end", "4"))

    body = sent(web)
    assert len(web.to(FINISH)[0].read()) < film.stat().st_size
    assert body["input"][0]["processing"] == {"type": "static"}
    assert "00:00:02" in body["system_instruction"]


def test_a_cut_of_a_large_film_tells_its_real_start(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A copy starts at the key picture before the range, here at the start."""
    film = make(tmp_path / "film.mkv", *PICTURE, *TONE, seconds=20)
    monkeypatch.setattr(model_service, "MAX_FILE", film.stat().st_size - 1)
    add_upload(web)
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(str(film), "What?", "--start", "12", "--end", "16"))

    assert "starts at 00:00:00 of" in sent(web)["system_instruction"]


def test_high_detail_loads_the_full_film(web: FakeWeb) -> None:
    """The automatic mode selects its own detail, so this option leaves it."""
    web.add(ASK, answer("model-service/ask-video"))

    result_of(run(VIDEO, "What?", "--high-detail"))

    media = sent(web)["input"][0]
    assert (media["processing"], media["resolution"]) == ({"type": "static"}, "high")


def test_a_part_of_a_large_flac_file_has_its_own_length(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A copied part keeps the length of the source in its header."""
    sound = make(tmp_path / "sound.flac", *TONE, seconds=6)
    monkeypatch.setattr(model_service, "MAX_FILE", sound.stat().st_size - 1)
    add_upload(web)
    web.add(ASK, answer_with("A tone."))

    result_of(run(str(sound), "What?", "--start", "2", "--end", "4"))

    part = tmp_path / "part.flac"
    part.write_bytes(web.to(FINISH)[0].read())
    assert ffmpeg.probe(part).duration == pytest.approx(2, abs=0.3)


def test_a_dry_run_also_stops_at_a_file_that_is_too_large(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The estimate is for a command that can run."""
    sound = make(tmp_path / "sound.wav", *TONE)
    monkeypatch.setattr(model_service, "MAX_FILE", sound.stat().st_size - 1)

    error = error_of(run(str(sound), "What?", "--dry-run"))

    assert error["code"] == "too_large"
    assert not web.requests


def test_an_error_with_another_form_is_a_failure_of_the_service(web: FakeWeb) -> None:
    """The message then gives the status (answer made by hand)."""
    web.add(ASK, json_answer({"error": "broken"}, 400))

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("request_refused", SERVICE)
    assert "400" in error["message"]


def test_a_page_in_html_in_place_of_an_answer_is_a_failure_of_the_service(
    web: FakeWeb,
) -> None:
    """A gateway can give a page with the status 200 (answer made by hand)."""
    web.add(ASK, html_answer(200))

    error = error_of(run(VIDEO, "What?"))

    assert (error["code"], error["exit"]) == ("not_json", SERVICE)


def test_plain_text_gives_the_answer_and_no_cost(web: FakeWeb) -> None:
    """A person reads the answer first, and the ledger holds the tokens."""
    web.add(ASK, answer_with("A desk."))

    result = CliRunner().invoke(main, ["ask", VIDEO, "What?"])

    assert result.stdout.startswith("A desk.\n")
    assert "gemini-helium" in result.stdout
    assert "token" not in result.output
    assert "USD" not in result.output
