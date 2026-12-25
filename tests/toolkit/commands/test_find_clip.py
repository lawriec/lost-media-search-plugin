"""The command `lmt find-clip`, with made sounds and the real ffmpeg."""

import json
import re
from collections.abc import Collection, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.client import process
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError
from lost_media_toolkit.models.timestamps import clock

from tests.toolkit.make_media import PICTURE, RATE, at_speed, make, notes, save

HOUR = 3600
# The limits of the verdict: a find, and no find.
IN_THE_RECORDING = 0.25
NOT_IN_THE_RECORDING = 0.12
PLACES = 3
# Half of a clip cannot give this score.
COMPLETE = 0.6


def run(*args: str) -> Result:
    """Run `lmt find-clip` with these arguments."""
    return CliRunner().invoke(main, ["find-clip", *args])


def envelope_of(*args: str) -> Mapping[str, Any]:
    """Give the JSON envelope of a command that did its work."""
    result = run(*args, "--json")
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    return envelope


def finds(*args: str) -> Mapping[str, Any]:
    """Give the result of a command that did its work."""
    return envelope_of(*args)["result"]


def warnings_of(*args: str) -> str:
    """Give the warnings of a command that did its work."""
    return " ".join(envelope_of(*args)["warnings"])


def error_of(*args: str) -> dict[str, str]:
    """Give the error of a command that stopped at a wrong input."""
    result = run(*args, "--json")
    assert result.exit_code == InvalidInputError.exit_code
    return json.loads(result.stdout)["error"]


@pytest.fixture
def tape() -> np.ndarray:
    """Give a melody of 120 s, which is also in the file tape.wav."""
    sound = notes(120, seed=1)
    save("tape", sound)
    return sound


@pytest.mark.parametrize("speed", [0.96, 1.0, 1.04])
def test_a_noisy_clip_at_another_speed_is_found(tape: np.ndarray, speed: float) -> None:
    """The recording has the clip at 70 s, and the clip has noise."""
    clip = at_speed(tape[70 * RATE : 85 * RATE], speed)
    save("clip", clip + np.random.default_rng(2).normal(size=len(clip)) * 0.3)

    result = finds("clip.wav", "tape.wav")

    best = result["matches"][0]
    assert result["clip"] == "clip.wav"
    assert result["duration"] == pytest.approx(15 / speed, abs=0.1)
    assert best["score"] >= IN_THE_RECORDING
    assert (best["at"], best["speed"]) == (pytest.approx(70, abs=0.2), speed)
    assert best["time"] == clock(best["at"])
    assert (best["recording"], best["verdict"]) == ("tape.wav", "match")


@pytest.mark.usefixtures("tape")
def test_a_clip_of_another_recording_gets_the_verdict_none() -> None:
    """The command gives three places, and each score is low."""
    save("clip", notes(15, seed=3))

    matches = finds("clip.wav", "tape.wav")["matches"]

    assert len(matches) == PLACES
    assert max(match["score"] for match in matches) < NOT_IN_THE_RECORDING
    assert {match["verdict"] for match in matches} == {"none"}
    assert "has no match in 1 recording" in run("clip.wav", "tape.wav").stdout


def test_a_clip_with_loud_noise_gets_the_verdict_weak(tape: np.ndarray) -> None:
    """The place is correct, but the score is no proof."""
    clip = tape[70 * RATE : 85 * RATE]
    save("clip", clip + np.random.default_rng(2).normal(size=len(clip)) * 2)

    shown = run("clip.wav", "tape.wav", "--limit", "1").stdout

    assert "clip.wav (15.0 s) has only a weak match in 1 of 1 recording" in shown
    assert re.search(r"^weak   score 0\.\d\d  at 00:01:10 ", shown, re.MULTILINE)


def test_the_places_of_all_recordings_have_the_highest_score_first(
    tape: np.ndarray,
) -> None:
    """The plain text gives one line for each place, and the best one is the first."""
    save("clip", tape[70 * RATE : 85 * RATE])
    save("other", notes(60, seed=5))

    shown = run("clip.wav", "other.wav", "tape.wav", "--limit", "2").stdout

    heading, first, *others = shown.splitlines()
    assert "clip.wav (15.0 s) has a match in 1 of 2 recordings" in heading
    assert re.fullmatch(
        r"match  score (1\.00|0\.\d\d)  at 00:01:10 \([\d.]+ s\)  "
        r"speed 1\.00  tape\.wav",
        first,
    )
    assert [line.split()[-1] for line in others].count("other.wav") == len(others) - 1


def test_a_commercial_that_a_tape_has_two_times_gives_two_matches(
    tape: np.ndarray,
) -> None:
    """Each place is there one time."""
    clip = tape[20 * RATE : 35 * RATE]
    save("two", np.concatenate([tape[: 60 * RATE], clip, tape[60 * RATE :]]))
    save("clip", clip)

    matches = finds("clip.wav", "two.wav", "--speeds", "1.00-1.00")["matches"]

    good = [match["at"] for match in matches if match["verdict"] == "match"]
    assert sorted(good) == [pytest.approx(20, abs=0.1), pytest.approx(60, abs=0.1)]


def test_a_clip_over_the_end_of_the_first_hour_is_found() -> None:
    """The command reads a long recording in parts of one hour."""
    clip = notes(15, seed=1)
    long = np.zeros((HOUR + 60) * RATE)
    for start in (HOUR - 7, HOUR + 30):
        long[start * RATE : (start + 15) * RATE] = clip
    save("long", long)
    save("clip", clip)

    matches = finds("clip.wav", "long.wav", "--speeds", "1.00-1.00")["matches"]

    good = [match for match in matches if match["verdict"] == "match"]
    assert sorted(match["time"] for match in good) == ["00:59:53", "01:00:30"]
    assert min(match["score"] for match in good) > COMPLETE


def test_a_recording_of_silence_gives_one_place_with_the_score_zero() -> None:
    """The recording is in the result, so the reader sees that the command read it."""
    save("silence", np.zeros(60 * RATE))
    save("clip", notes(15, seed=1))

    [match] = finds("clip.wav", "silence.wav")["matches"]

    assert (match["score"], match["verdict"]) == (0, "none")


def test_a_recording_that_is_not_usable_does_not_stop_the_others(
    tape: np.ndarray,
) -> None:
    """The result gives the reason for each recording that the command skipped."""
    save("clip", tape[70 * RATE : 85 * RATE])
    save("short", tape[: 5 * RATE])
    make(Path("mute.mp4"), *PICTURE)
    # The number of the codec in the header is one that no program knows.
    data = bytearray(Path("tape.wav").read_bytes())
    data[20:22] = b"\x99\x99"
    Path("odd.wav").write_bytes(data)
    names = ("mute.mp4", "short.wav", "odd.wav", "tape.wav")

    result = finds("clip.wav", *names)
    shown = run("clip.wav", *names).stdout
    error = error_of("odd.wav", "tape.wav")

    assert result["matches"][0]["verdict"] == "match"
    reasons = {each["recording"]: str(each["reason"]) for each in result["skipped"]}
    assert reasons["mute.mp4"] == "it has no sound."
    assert reasons["short.wav"] == "it is shorter than the clip at each speed."
    assert reasons["odd.wav"].startswith("its sound cannot be read")
    assert "Skipped mute.mp4: it has no sound." in shown
    assert error["code"] == "not_media"


def test_a_faster_copy_of_the_clip_alone_is_a_match(tape: np.ndarray) -> None:
    """Two copies of one commercial are almost equally long."""
    save("clip", tape[: 30 * RATE])
    save("copy", at_speed(tape[: 30 * RATE], 1.04))

    match = finds("clip.wav", "copy.wav", "--limit", "1")["matches"][0]

    assert (match["at"], match["speed"]) == (pytest.approx(0, abs=0.1), 0.96)
    assert match["verdict"] == "match"


def test_no_usable_recording_stops_the_command(tape: np.ndarray) -> None:
    """An empty result would look like a dead end."""
    save("clip", tape[: 15 * RATE])
    save("short", tape[: 5 * RATE])

    error = error_of("clip.wav", "short.wav")

    assert error["code"] == "invalid_input"
    assert "short.wav: it is shorter than the clip at each speed." in error["message"]


@pytest.mark.usefixtures("tape")
def test_a_clip_with_no_sound_stops_the_command() -> None:
    """A clip can have no sound stream, or a stream that holds only silence."""
    make(Path("mute.mp4"), *PICTURE)
    save("silence", np.zeros(15 * RATE))

    mute = error_of("mute.mp4", "tape.wav")
    silence = error_of("silence.wav", "tape.wav")

    assert mute["code"] == silence["code"] == "no_sound"
    assert "mute.mp4 has no sound" in mute["message"]
    assert "silence.wav holds only silence" in silence["message"]


def test_a_file_that_is_not_media_does_not_stop_the_others(tape: np.ndarray) -> None:
    """The command stops when it can use none of the recordings."""
    save("clip", tape[: 15 * RATE])
    Path("page.mp4").write_text("<html>", encoding="utf-8")

    result = finds("clip.wav", "page.mp4", "tape.wav")
    error = error_of("clip.wav", "page.mp4")

    assert [each["recording"] for each in result["skipped"]] == ["page.mp4"]
    assert result["matches"][0]["verdict"] == "match"
    assert error["code"] == "not_media"
    assert "page.mp4" in error["message"]


@pytest.mark.parametrize(
    ("seconds", "warning"),
    [
        (5, "less than 10 s can give a score of 0.30 with no match"),
        (31, "more than 30 s can give less than 0.12 for a correct match"),
    ],
)
def test_the_length_of_the_clip_can_give_a_warning(
    tape: np.ndarray, seconds: int, warning: str
) -> None:
    """The limits of the verdict are for a clip of 10 to 30 s."""
    save("clip", tape[: seconds * RATE])

    assert warning in warnings_of("clip.wav", "tape.wav", "--speeds", "1.00-1.00")


def test_a_clip_of_less_than_a_second_stops_the_command(tape: np.ndarray) -> None:
    """Such a clip agrees with each recording."""
    save("clip", tape[: RATE // 2])

    error = error_of("clip.wav", "tape.wav")

    assert error["code"] == "invalid_input"
    assert "give a clip of 10 to 30 s" in error["next"]


@pytest.mark.parametrize(
    ("speed", "speeds", "wider"),
    [
        (1.05, "0.95-1.05", "--speeds 0.95-1.15"),
        (0.95, "0.95-1.05", "--speeds 0.85-1.05"),
        (2.0, "1.95-2.00", None),
        (1.0, "1.00-1.00", None),
        (1.0, "0.95-1.05", None),
    ],
)
def test_a_best_speed_at_the_end_of_the_range_names_a_wider_one(
    tape: np.ndarray, speed: float, speeds: str, wider: str | None
) -> None:
    """The command gives no advice for one speed, or for a range with no wider one."""
    save("clip", at_speed(tape[40 * RATE : 70 * RATE], speed))

    warnings = warnings_of("clip.wav", "tape.wav", "--speeds", speeds)

    assert ("--speeds" in warnings) == (wider is not None)
    assert (wider or "") in warnings


def test_a_recording_with_no_match_gives_no_advice_on_the_speed() -> None:
    """The best speed of silence is always the first one."""
    save("silence", np.zeros(60 * RATE))
    save("clip", notes(15, seed=1))

    assert not warnings_of("clip.wav", "silence.wav", "--speeds", "1.00-1.10")


@pytest.mark.parametrize("speeds", ["1.1-0.9", "0.4-1", "1-2.1", "1", "a-b", "1-1-1"])
@pytest.mark.usefixtures("tape")
def test_a_wrong_range_of_speeds_is_a_usage_error(speeds: str) -> None:
    """The message gives the form and the limits."""
    result = run("tape.wav", "tape.wav", "--speeds", speeds)

    assert result.exit_code == InvalidInputError.exit_code
    assert "from 0.5 to 2.0, such as 0.90-1.10" in " ".join(result.stderr.split())


def test_the_time_of_a_match_counts_from_the_start_of_the_film(
    tape: np.ndarray,
) -> None:
    """The sound of a film can start after its picture."""
    save("clip", tape[20 * RATE : 35 * RATE])
    late = ("-itsoffset", "10", "-i", "tape.wav")
    make(Path("film.mkv"), *PICTURE, *late, seconds=60)

    match = finds("clip.wav", "film.mkv")["matches"][0]

    assert match["at"] == pytest.approx(30, abs=0.2)


def test_a_time_limit_of_the_program_keeps_its_code(
    tape: np.ndarray, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The user can run the command again, so it is no wrong input."""
    save("clip", tape[: 15 * RATE])
    works = process.run

    def slow(
        args: Sequence[str], *, timeout: float, allow: Collection[int] = ()
    ) -> process.Completed:
        is_long = any(arg.endswith("tape.wav") for arg in args) and "s16le" in args
        return works(args, timeout=0.001 if is_long else timeout, allow=allow)

    monkeypatch.setattr(process, "run", slow)

    result = run("clip.wav", "tape.wav", "--json")

    assert result.exit_code == ServiceFailedError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "program_timeout"
