"""The command `lmt ask` with one question about several sources."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import gemini, model_service

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.make_media import PICTURE, TONE, make
from tests.toolkit.model_web import (
    ASK,
    FILE,
    FINISH,
    START,
    VIDEO,
    add_upload,
    answer_with,
    error_of,
    investigation,
    lines_of,
    model_web,
    result_of,
    sent,
)
from tests.toolkit.recorded import answer, json_of

USAGE = 2
QUESTION = "Is this the same voice?"
ONE_VIDEO = 85_000
RANGE = {
    "start": {"at": 10.0, "time": "00:00:10"},
    "end": {"at": 20.0, "time": "00:00:20"},
}


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


def run(*args: str) -> Result:
    """Run the command with the question and --json."""
    return CliRunner().invoke(main, ["ask", QUESTION, *args, "--json"])


def options(*sources: str) -> list[str]:
    """Give one --source for each source."""
    return [word for source in sources for word in ("--source", source)]


def test_one_call_asks_about_several_sources_with_their_names(
    web: FakeWeb, tmp_path: Path
) -> None:
    """Each source has its name before it, and its own range."""
    sound = make(tmp_path / "tone.wav", *TONE)
    add_upload(web)
    web.add(ASK, answer("model-service/ask-several"))

    result = result_of(run(*options(str(sound), f"{VIDEO}@0:10-20")))

    recorded = json_of("model-service/ask-several")
    assert isinstance(recorded, dict)
    assert result["answer"] == recorded["steps"][-1]["content"][0]["text"]
    assert set(result) == {
        *("answer", "model", "sources", "detail", "seconds", "attempt_count")
    }
    first, second = result["sources"]
    assert (first["name"], first["source"]) == ("source 1", str(sound))
    assert (first["kind"], first["range"]) == ("audio", None)
    assert second == {
        "name": "source 2",
        "source": VIDEO,
        "kind": "video",
        "duration": None,
        "range": RANGE,
    }
    [body] = [json.loads(each.content) for each in web.to(ASK)]
    names, media = body["input"][:-1:2], body["input"][1:-1:2]
    assert names[0] == {"type": "text", "text": "source 1:"}
    assert names[1]["text"].startswith("source 2: The media is only the part from ")
    assert "from 00:00:10 to 00:00:20 of the full file" in names[1]["text"]
    assert [each["type"] for each in media] == ["audio", "video"]
    assert "processing" not in media[0]
    assert media[1]["processing"] == {
        "type": "static",
        "start_offset": "10.0s",
        "end_offset": "20.0s",
    }
    assert body["input"][-1] == {"type": "text", "text": QUESTION}
    assert "the name of its source" in body["system_instruction"]


def test_the_plain_text_repeats_each_name_with_its_source(web: FakeWeb) -> None:
    """The answer gives only the names, so the reader needs the list."""
    web.add(ASK, answer_with("The same."))

    result = CliRunner().invoke(
        main, ["ask", QUESTION, "--source", f"{VIDEO},{VIDEO}@0:10-1:20.5"]
    )

    assert result.stdout.splitlines()[:3] == [
        "The same.",
        f"source 1: {VIDEO}",
        f"source 2: {VIDEO}, 00:00:10 to 00:01:20.5",
    ]


def test_the_ledger_and_the_search_log_have_one_line_with_each_source(
    web: FakeWeb, tmp_path: Path
) -> None:
    """One call is paid one time, and the two files tell what it was about."""
    web.add(ASK, answer_with("The same."))

    result = result_of(run(*options(VIDEO, f"{VIDEO}@0:10-20")))

    [line] = lines_of(tmp_path / "ledger.jsonl")
    assert line["command"] == "ask"
    assert line["sources"] == result["sources"]
    assert [each["source"] for each in line["sources"]] == [VIDEO, VIDEO]
    [entry] = lines_of(tmp_path / "search-log.jsonl")
    assert entry["command"] == "ask"
    assert VIDEO in entry["input"]
    assert f"{VIDEO}@0:10-20" in entry["input"]


def test_two_ranges_of_one_file_use_one_upload(web: FakeWeb, tmp_path: Path) -> None:
    """The second source finds the upload of the first."""
    sound = make(tmp_path / "tone.wav", *TONE)
    add_upload(web)
    web.add(FILE, answer("model-service/file"))
    web.add(ASK, answer_with("The same."))

    result_of(run(*options(f"{sound}@0-1", f"{sound}@1-2")))

    assert len(web.to(FINISH)) == 1


def test_the_estimate_counts_each_source(web: FakeWeb, tmp_path: Path) -> None:
    """Sound uses 30 tokens a second, and a video 100."""
    sound = make(tmp_path / "tone.wav", *TONE, seconds=10)
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=10)

    all_of_it = result_of(run(*options(str(sound), str(film)), "--dry-run"))
    parts = result_of(run(*options(f"{sound}@0-5", f"{VIDEO}@0-5"), "--dry-run"))
    high = result_of(
        run(*options(f"{sound}@0-5", f"{VIDEO}@0-5"), "--dry-run", "--high-detail")
    )

    assert all_of_it["estimated_input_tokens"] == pytest.approx(1300, rel=0.05)
    assert parts["estimated_input_tokens"] == 150 + 500
    assert parts["estimated_usd"] == pytest.approx((650 * 1.5 + 5300 * 7.5) / 1e6)
    assert high["estimated_input_tokens"] == 150 + 1550
    assert [each["name"] for each in parts["sources"]] == ["source 1", "source 2"]
    assert not web.requests


def test_a_dry_run_names_each_source_with_no_known_length(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The agent gives a range for these sources only."""
    sound = make(tmp_path / "tone.wav", *TONE)

    result = run(*options(str(sound), VIDEO, f"{VIDEO}@0-5", VIDEO), "--dry-run")

    assert result_of(result)["estimated_usd"] is None
    summary = json.loads(result.stdout)["summary"]
    assert "unknown for source 2, source 4, so" in summary
    assert not web.requests


@pytest.mark.parametrize(("limit", "sent_calls"), [("0.29", 0), ("0.30", 1)])
def test_the_cost_limit_counts_each_source_before_the_call(
    web: FakeWeb, limit: str, sent_calls: int
) -> None:
    """Two full videos count 85,000 tokens each, which cost 0.29475 USD with the answer.

    With one video, the call would cost 0.16725 USD.
    """
    assert CliRunner().invoke(main, ["cost", "limit", limit]).exit_code == 0
    web.add(ASK, answer_with("The same."))

    result = run(*options(VIDEO, VIDEO))

    assert len(web.to(ASK)) == sent_calls
    if not sent_calls:
        error = error_of(result)
        assert error["code"] == "cost_limit"
        assert "after an @" not in error["next"]


def test_a_source_that_counts_as_very_long_is_named_at_the_cost_limit(
    web: FakeWeb,
) -> None:
    """High detail loads the full video, and the model has a limit for one call."""
    assert CliRunner().invoke(main, ["cost", "limit", "1.6"]).exit_code == 0

    error = error_of(run(*options(f"{VIDEO}@0-5", VIDEO, VIDEO), "--high-detail"))

    assert error["code"] == "cost_limit"
    assert "costs about 1.61 USD" in error["message"]
    assert error["next"].startswith("give the range of source 2, source 3 after an @")
    assert not web.requests


def test_more_than_ten_sources_send_nothing(web: FakeWeb) -> None:
    """The documents of the service give 10 videos for one request."""
    web.add(ASK, answer_with("The same."))

    result_of(run(*options(*[VIDEO] * gemini.MAX_SOURCES)))
    error = error_of(run(*options(*[VIDEO] * (gemini.MAX_SOURCES + 1))))

    assert (error["code"], error["exit"]) == ("too_many_sources", USAGE)
    assert "11 sources" in error["message"]
    assert "10" in error["next"]
    assert len(web.to(ASK)) == 1


def test_sources_that_are_too_long_together_send_nothing(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each one can be short enough on its own."""
    sound = make(tmp_path / "tone.wav", *TONE, seconds=10)
    monkeypatch.setattr(model_service, "CONTEXT", 500)

    result_of(run("--source", str(sound), "--dry-run"))
    error = error_of(run(*options(str(sound), str(sound))))
    alone = error_of(run("--source", f"{VIDEO}@0-50", "--dry-run"))

    assert (error["code"], error["exit"]) == ("too_large", USAGE)
    assert "fewer sources" in error["next"]
    assert "film.mp4@0:10-0:40" in alone["next"]
    assert "--start" not in alone["next"]
    assert not web.requests


@pytest.mark.parametrize(
    ("source", "code", "words"),
    [
        ("tone.wav@9-12", "bad_range", ("source 2, tone.wav:", "range of source 2")),
        ("tone.wav@2-1", "bad_range", ("source 2, tone.wav:", "SOURCE@START-END")),
        ("one, two.wav", "no_file", ("one", "A comma divides two sources")),
        ("none.mp4", "no_file", ("none.mp4", "path")),
        ("tone.wav@0:01", "no_file", ("tone.wav@0:01", "film.mp4@0:10-0:40")),
        ("film.rm", "unsupported_format", ("source 2, film.rm:", "film-h264.mp4")),
    ],
)
def test_a_source_that_the_command_cannot_use_is_named(
    web: FakeWeb, tmp_path: Path, source: str, code: str, words: tuple[str, str]
) -> None:
    """The other sources can be correct."""
    make(tmp_path / "tone.wav", *TONE)
    make(tmp_path / "film.rm", *PICTURE, codecs=("-f", "matroska"))

    error = error_of(run(*options("tone.wav", source)))

    assert (error["code"], error["exit"]) == (code, USAGE)
    assert words[0] in error["message"]
    assert words[1] in error["next"]
    assert not web.requests


@pytest.mark.parametrize(
    "source",
    [
        "https://youtu.be/9hE5-98ZeCg?si=abc@0:10",
        "https://youtu.be/9hE5-98ZeCg?si=abc@0:10-",
        "https://youtu.be/9hE5-98ZeCg?si=abc@0:10-1:75",
        "https://youtu.be/9hE5-98ZeCg?si=abc@10s-20s",
        "https://youtu.be/9hE5-98ZeCg?si=abc@start-0:40",
        f"{VIDEO}&t=5@",
    ],
)
def test_a_wrong_range_of_an_address_does_not_pay_for_the_full_video(
    web: FakeWeb, source: str
) -> None:
    """YouTube ignores the end of such an address, so the service would read it."""
    error = error_of(run("--source", source))

    assert (error["code"], error["exit"]) == ("invalid_input", USAGE)
    assert source in error["message"]
    assert "SOURCE@START-END" in error["next"]
    assert "--start" not in error["next"]
    assert not web.requests


def test_the_address_of_a_channel_is_no_wrong_range(web: FakeWeb) -> None:
    """Its name comes after an @, and it can start with a digit."""
    video = f"{VIDEO}&ab_channel=@60minutes"

    channel = error_of(run("--source", "https://www.youtube.com/@60minutes"))
    result = result_of(run("--source", video, "--dry-run"))

    assert channel["code"] == "not_youtube"
    assert result["sources"][0]["source"] == video
    assert not web.requests


def test_a_range_after_the_argument_source_tells_the_options(web: FakeWeb) -> None:
    """The form for one source has its range in --start and --end."""
    address = "https://youtu.be/9hE5-98ZeCg?si=abc@0:10-0:40"

    error = error_of(
        CliRunner().invoke(main, ["ask", address, QUESTION, "--dry-run", "--json"])
    )

    assert error["code"] == "invalid_input"
    assert "--start and --end" in error["next"]
    assert "--source" not in error["next"]
    assert not web.requests


def test_an_error_after_an_upload_tells_which_file_the_service_has(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The user must know what went to the service."""
    small = make(tmp_path / "small.wav", *TONE, seconds=1)
    big = make(tmp_path / "big.wav", *TONE, seconds=20)
    monkeypatch.setattr(model_service, "MAX_FILE", small.stat().st_size + 1)
    add_upload(web)

    error = error_of(run(*options(VIDEO, str(small), f"{big}@0-19")))

    assert error["code"] == "too_large"
    assert error["message"].startswith("source 3, big.wav: ")
    assert "it has the file of source 2." in error["not_done"]
    assert not web.to(ASK)


def test_a_bad_key_is_not_an_error_of_one_source(web: FakeWeb, tmp_path: Path) -> None:
    """The key is the same for each upload."""
    sound = make(tmp_path / "tone.wav", *TONE)
    web.add(START, answer("model-service/bad-key"))

    error = error_of(run("--source", str(sound)))

    assert error["code"] == "bad_key"
    assert "source 1" not in error["message"]


def test_an_upload_that_the_service_does_not_prepare_is_named(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The service can refuse the content of one file (answer made by hand)."""
    sound = make(tmp_path / "tone.wav", *TONE)
    finished = json_of("model-service/upload-finish")
    assert isinstance(finished, dict)
    finished["file"]["state"] = "FAILED"
    add_upload(web)
    web.routes[FINISH] = [json_answer(finished)]

    error = error_of(run(*options(VIDEO, str(sound))))

    assert error["code"] == "file_not_ready"
    assert error["message"].startswith("source 2, tone.wav: ")
    assert "ffmpeg" in error["next"]
    assert "it has the file of source 2." in error["not_done"]
    assert not web.to(ASK)


def test_a_name_with_an_at_sign_or_a_comma_is_one_source(
    web: FakeWeb, tmp_path: Path
) -> None:
    """Two times after the last @ are a range, and a comma can be a part of a name."""
    names = ("me@home.wav", "one, two.wav", "a@1-2.wav", "tape@1-2")
    for name in names:
        make(tmp_path / name, *TONE, codecs=("-f", "wav"))
    given = ("me@home.wav", "one, two.wav@0-1", "a@1-2.wav@1-2", "tape@1-2")

    result = result_of(run(*options(*given), "--dry-run"))

    assert [each["source"] for each in result["sources"]] == list(names)
    assert [each["range"] is None for each in result["sources"]] == [
        *(True, False),
        *(False, True),
    ]
    assert not web.requests


@pytest.mark.parametrize(
    "words",
    [
        ("film.mp4",),
        ("film.mp4", QUESTION, "more"),
        (),
        ("film.mp4", QUESTION, "--source", VIDEO),
        ("--source", VIDEO),
    ],
)
def test_the_arguments_must_agree_with_the_form(
    web: FakeWeb, words: tuple[str, ...]
) -> None:
    """The message tells which arguments each form has."""
    result = CliRunner().invoke(main, ["ask", *words])

    assert result.exit_code == USAGE
    assert "--source" in result.stderr
    assert "QUESTION" in result.stderr
    assert not web.requests


def test_the_range_options_are_not_for_several_sources(web: FakeWeb) -> None:
    """One range for all sources would hide which source it cuts."""
    error = error_of(run("--source", VIDEO, "--start", "0:10"))

    assert (error["code"], error["exit"]) == ("invalid_input", USAGE)
    assert "--start cannot go with --source" in error["message"]
    assert "film.mp4@0:10-0:40" in error["message"]
    assert not web.requests


def test_a_cut_of_a_large_file_tells_its_start_at_its_own_name(
    web: FakeWeb, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The start of one source says nothing about the other one."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=8, codecs=("-g", "5"))
    monkeypatch.setattr(model_service, "MAX_FILE", film.stat().st_size - 1)
    add_upload(web)
    web.add(ASK, answer_with("The same."))

    error = error_of(run(*options(VIDEO, str(film))))
    result_of(run(*options(VIDEO, f"{film}@2-4")))

    assert error["code"] == "too_large"
    assert "film.mp4@0:10-0:40" in error["next"]
    body = sent(web)
    assert body["input"][0]["text"] == "source 1:"
    assert "starts at 00:00:02 of" in body["input"][2]["text"]
    assert "00:00:02" not in body["system_instruction"]


@pytest.mark.parametrize(("rate", "warned"), [(33, True), (104, False)])
def test_the_sound_of_all_films_alone_gives_a_warning(
    web: FakeWeb, tmp_path: Path, rate: int, *, warned: bool
) -> None:
    """The service gives one count of tokens for all sources (answers made by hand)."""
    film = make(tmp_path / "film.avi", *PICTURE, *TONE, seconds=12)
    copy = make(tmp_path / "copy.avi", *PICTURE, *TONE, seconds=11)
    add_upload(web)
    add_upload(web)
    web.add(FILE, answer("model-service/file"))
    web.add(ASK, answer_with("I hear music.", media_tokens=rate * 15))

    result = run(*options(f"{film}@0-5", f"{film}@5-10", f"{copy}@0-5"))

    result_of(result)
    text = " ".join(json.loads(result.stdout)["warnings"])
    assert ("one or more of these films: film.avi, copy.avi, and" in text) is warned


def test_a_count_with_a_source_that_is_no_film_gives_no_warning(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The count of the sound then hides the count of the film."""
    film = make(tmp_path / "film.avi", *PICTURE, *TONE, seconds=12)
    add_upload(web)
    web.add(ASK, answer_with("I hear music.", media_tokens=330))

    result = run(*options(f"{film}@0-5", f"{VIDEO}@5-10"))

    result_of(result)
    assert not json.loads(result.stdout)["warnings"]
