"""The files that `lmt compare` reads, also the odd ones, and its errors."""

import json
import os
from pathlib import Path

import numpy as np
import pytest
from lost_media_toolkit.client import ffmpeg
from lost_media_toolkit.models.errors import ServiceFailedError

from tests.toolkit.compared import (
    BOTH,
    compared,
    envelope_of,
    error_of,
    near,
    run,
    seconds,
    times,
)
from tests.toolkit.make_media import (
    PICTURE,
    RATE,
    TONE,
    film,
    make,
    notes,
    save,
    save_film,
)


def test_a_sound_that_is_shorter_than_the_window_of_the_search_is_found() -> None:
    """The film has ten seconds, and its sound has eight."""
    save_film("short", film(10, seed=1), notes(8, seed=1))
    save_film("long", film(30, seed=1), notes(30, seed=1))

    parts = compared("short.mkv", "long.mkv")["shared_parts"]

    assert (["sound"], near(0, 8)) in [(each["by"], times(each["b"])) for each in parts]


def test_a_file_that_is_not_usable_does_not_stop_the_others() -> None:
    """The result names each one, with the reason."""
    sound = notes(30, seed=1)
    for name in ("one", "two"):
        save(name, sound)
    save("short", seconds(sound, 0, 4))
    save("silence", np.zeros(30 * RATE))
    Path("page.mp4").write_text("<html>", encoding="utf-8")

    args = ("one.wav", "page.mp4", "short.wav", "silence.wav", "two.wav")
    result = compared(*args)

    assert [each["file"] for each in result["files"]] == ["one.wav", "two.wav"]
    reasons = {each["file"]: each["reason"] for each in result["skipped"]}
    assert "not an audio or video file" in reasons["page.mp4"]
    assert "lmt find-clip" in reasons["short.wav"]
    assert "no sound, or only silence, and no moving picture" in reasons["silence.wav"]
    assert "Skipped page.mp4" in run(*args).stdout


def test_a_sound_and_a_silent_film_have_nothing_to_compare() -> None:
    """The warning says that this is no result."""
    save("sound", notes(15, seed=1))
    save_film("silent", film(15, seed=1))

    envelope = envelope_of("sound.wav", "silent.mkv")

    assert envelope["result"]["shared_parts"] == []
    assert "did not compare sound.wav and silent.mkv" in envelope["warnings"][0]


def test_a_video_with_one_picture_is_compared_by_its_sound() -> None:
    """Many uploads of music have only the cover as their picture."""
    sound = notes(20, seed=1)
    save("song", sound)
    make(Path("dot.png"), *PICTURE, codecs=("-frames:v", "1"))
    make(Path("upload.mkv"), "-i", "dot.png", "-i", "song.wav", seconds=20)

    result = compared("song.wav", "upload.mkv")

    assert [part["by"] for part in result["shared_parts"]] == [["sound"]]
    assert result["files"][1]["picture"] is False


def test_a_change_of_the_sound_channels_does_not_move_the_sound() -> None:
    """A TV recording changes from one channel to two at a commercial break."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    save_film("whole", pictures, sound)
    data = b""
    for number, channels in enumerate(("1", "2")):
        name, start = f"part{number}", 20 * number
        save_film(
            name,
            seconds(pictures, start, start + 20),
            seconds(sound, start, start + 20),
        )
        form = ("-c:v", "mpeg2video", "-c:a", "mp2", "-ac", channels, "-r", "25")
        codecs = (*form, "-output_ts_offset", str(start))
        tape = make(Path(f"{name}.ts"), "-i", f"{name}.mkv", codecs=codecs, seconds=20)
        data += tape.read_bytes()
    Path("tape.ts").write_bytes(data)

    result = compared("whole.mkv", "tape.ts")

    (part,) = result["shared_parts"]
    assert part["by"] == BOTH
    assert times(part["b"]) == near(0, 40)


@pytest.mark.parametrize("kind", ["mkv", "ts"])
def test_a_sound_that_starts_late_keeps_its_time(kind: str) -> None:
    """The times count from the start of the file."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    save_film("whole", pictures, sound)
    save_film("silent", pictures)
    save("rest", seconds(sound, 10, 40))
    late = ("-i", "silent.mkv", "-itsoffset", "10", "-i", "rest.wav")
    codecs = ("-c:v", "mpeg2video", "-r", "25", "-c:a", "mp2")
    make(Path(f"late.{kind}"), *late, seconds=40, codecs=codecs)

    parts = compared("whole.mkv", f"late.{kind}")["shared_parts"]

    assert {tuple(part["by"]): times(part["b"]) for part in parts} == {
        ("picture",): near(0, 40),
        ("sound",): near(10, 40),
    }


@pytest.mark.parametrize(
    ("codec", "lost", "left"),
    [(b"A_PCM", "sound", "picture"), (b"V_MPE", "picture", "sound")],
)
def test_a_stream_that_ffmpeg_cannot_decode_leaves_the_other_one(
    codec: bytes, lost: str, left: str
) -> None:
    """An old file often has a codec that no program knows."""
    save_film("film", film(20, seed=1), notes(20, seed=1))
    codecs = ("-c:v", "mpeg4", "-c:a", "pcm_s16le")
    odd = make(Path("odd.mkv"), "-i", "film.mkv", codecs=codecs, seconds=20)
    odd.write_bytes(odd.read_bytes().replace(codec, codec[:2] + b"XXX"))

    envelope = envelope_of("film.mkv", "odd.mkv")

    assert envelope["result"]["shared_parts"][0]["by"] == [left]
    assert f"cannot decode the {lost} of odd.mkv" in envelope["warnings"][0]


def test_a_cover_with_a_sound_that_ffmpeg_cannot_decode_is_skipped() -> None:
    """One picture is not enough, and the message tells about the sound."""
    save("one", notes(15, seed=1))
    make(Path("dot.png"), *PICTURE, codecs=("-frames:v", "1"))
    streams = ("-i", "dot.png", "-i", "one.wav")
    odd = make(Path("odd.mkv"), *streams, codecs=("-c:a", "pcm_s16le"), seconds=15)
    odd.write_bytes(odd.read_bytes().replace(b"A_PCM", b"A_XXX"))

    error = error_of("one.wav", "odd.mkv")

    assert error["code"] == "not_media"
    assert "odd.mkv" in error["message"]


def test_a_file_with_no_stream_that_ffmpeg_can_decode_is_skipped() -> None:
    """The message names the file."""
    save("one", notes(15, seed=1))
    odd = make(Path("odd.mkv"), "-i", "one.wav", codecs=("-c:a", "pcm_s16le"))
    odd.write_bytes(odd.read_bytes().replace(b"A_PCM", b"A_XXX"))

    error = error_of("one.wav", "odd.mkv")

    assert error["code"] == "not_media"
    assert "odd.mkv" in error["message"]


@pytest.mark.parametrize("out", ["two.wav", "./two.wav", "link.wav"])
def test_the_result_never_replaces_a_recording(out: str) -> None:
    """The command stops before the work."""
    for name in ("one", "two"):
        save(name, notes(12, seed=1))
    Path("link.wav").hardlink_to("two.wav")
    before = Path("two.wav").read_bytes()

    error = error_of("one.wav", "two.wav", "--out", out)

    assert error["code"] == "invalid_input"
    assert Path("two.wav").read_bytes() == before


@pytest.mark.parametrize("args", [("one.wav",), ("one.wav", "./one.wav")])
def test_one_file_is_too_few(args: tuple[str, ...]) -> None:
    """The next step tells what to give."""
    save("one", notes(15, seed=1))

    error = error_of(*args)

    assert error["code"] == "invalid_input"
    assert "two different" in error["next"]


@pytest.mark.parametrize(
    ("name", "code"), [("silence.wav", "no_sound"), ("page.mp4", "not_media")]
)
def test_one_usable_file_is_too_few(name: str, code: str) -> None:
    """The code tells if ffmpeg could read the other file."""
    save("one", notes(15, seed=1))
    save("silence", np.zeros(15 * RATE))
    Path("page.mp4").write_text("<html>", encoding="utf-8")

    error = error_of("one.wav", name)

    assert error["code"] == code
    assert name in error["message"]


def test_an_error_stops_the_command_before_the_work() -> None:
    """A path with no file, and a place that cannot be written."""
    make(Path("one.wav"), *TONE, seconds=12)
    Path("folder").mkdir()

    assert error_of("one.wav", "none.wav")["code"] == "no_file"
    assert error_of("one.wav", "one.wav", "--out", "folder")["code"] == "not_writable"


@pytest.mark.skipif(os.name != "posix", reason="Windows permits no colon in a name")
def test_a_name_that_looks_like_a_protocol_is_a_file() -> None:
    """Ffmpeg reads the start of such a name as a protocol."""
    for name in ("one", "two"):
        save(name, notes(15, seed=1))
    Path("one.wav").rename("concat:one.wav")

    result = compared("concat:one.wav", "two.wav")

    assert len(result["shared_parts"]) == 1


def test_a_video_of_a_still_picture_has_no_moving_picture() -> None:
    """The encoder changes a still picture a little, and this is no moving picture."""
    make(Path("dot.png"), *PICTURE, codecs=("-frames:v", "1"))
    still = ("-loop", "1", "-framerate", "25", "-i", "dot.png")
    codecs = ("-c:v", "mpeg4", "-b:v", "60k")
    for number in (1, 2):
        save(f"song{number}", notes(20, seed=number))
        inputs = (*still, "-i", f"song{number}.wav")
        make(Path(f"{number}.mkv"), *inputs, codecs=codecs, seconds=20)

    result = compared("1.mkv", "2.mkv")

    assert [each["picture"] for each in result["files"]] == [False, False]
    assert result["shared_parts"] == []


def test_a_late_sound_below_a_still_picture_keeps_its_time() -> None:
    """The times count from the start of the file, as in lmt find-clip."""
    make(Path("dot.png"), *PICTURE, codecs=("-frames:v", "1"))
    save("song", notes(30, seed=1))
    still = ("-loop", "1", "-framerate", "25", "-i", "dot.png")
    late = (*still, "-itsoffset", "5", "-i", "song.wav")
    make(Path("late.mkv"), *late, codecs=("-c:v", "mpeg4"), seconds=35)

    result = compared("song.wav", "late.mkv")

    [part] = result["shared_parts"]
    assert times(part["b"]) == near(5, 35)
    assert result["files"][1]["duration"] == pytest.approx(35, abs=0.5)


def test_a_time_limit_of_ffmpeg_keeps_its_code(monkeypatch: pytest.MonkeyPatch) -> None:
    """The user can run the command again, so it is no wrong input."""
    for name in ("one", "two"):
        save(name, notes(15, seed=1))
    monkeypatch.setattr(ffmpeg, "WORK_WAIT", 0.001)

    result = run("one.wav", "two.wav", "--json")

    assert result.exit_code == ServiceFailedError.exit_code
    assert json.loads(result.stdout)["error"]["code"] == "program_timeout"
