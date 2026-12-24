"""The command `lmt compare`, with made films and the real ffmpeg."""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError

from tests.toolkit.make_media import (
    FRAMES_A_SECOND,
    PICTURE,
    RATE,
    TONE,
    film,
    make,
    notes,
    save,
    save_film,
)

# The ends of a part can be wrong by this number of seconds.
NEAR = 1.0
BOTH = ["sound", "picture"]


def run(*args: str) -> Result:
    """Run `lmt compare` with these arguments."""
    return CliRunner().invoke(main, ["compare", *args])


def envelope_of(*args: str) -> Mapping[str, Any]:
    """Give the JSON envelope of a command that did its work."""
    result = run(*args, "--json")
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    return envelope


def compared(*args: str) -> Mapping[str, Any]:
    """Give the result of a command that did its work."""
    return envelope_of(*args)["result"]


def error_of(*args: str) -> dict[str, str]:
    """Give the error of a command that stopped at a wrong input."""
    result = run(*args, "--json")
    assert result.exit_code == InvalidInputError.exit_code
    return json.loads(result.stdout)["error"]


def times(side: Mapping[str, Any]) -> tuple[float, float]:
    """Give the start and the end of a part, in seconds."""
    return side["start"]["at"], side["end"]["at"]


def near(start: float, end: float) -> object:
    """Give the two times, with the error that the command can have."""
    return pytest.approx((start, end), abs=NEAR)


def seconds(film_or_sound: np.ndarray, start: int, end: int) -> np.ndarray:
    """Cut a part from pictures or from a sound."""
    rate = FRAMES_A_SECOND if film_or_sound.ndim > 1 else RATE
    return film_or_sound[start * rate : end * rate]


def test_a_copy_with_noise_is_one_match_and_no_file_has_a_part_alone() -> None:
    """A small copy of a poor quality shares its full length."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    rng = np.random.default_rng(2)
    small = pictures[:, ::2, ::2] * 0.7 + rng.uniform(0, 30, (400, 24, 32))
    save_film("good", pictures, sound)
    save_film("poor", small.astype("u1"), sound + rng.normal(size=len(sound)) * 0.3)

    result = compared("good.mkv", "poor.mkv")

    (part,) = result["shared_parts"]
    assert (part["a"]["file"], part["b"]["file"]) == ("good.mkv", "poor.mkv")
    assert times(part["a"]) == near(0, 40)
    assert times(part["b"]) == near(0, 40)
    assert part["duration"] == pytest.approx(40, abs=NEAR)
    assert (part["verdict"], part["by"]) == ("match", BOTH)
    assert part["speed"] == 1
    assert result["only_in"] == []
    assert [(each["sound"], each["picture"]) for each in result["files"]] == [
        (True, True),
        (True, True),
    ]


def test_a_recording_of_a_television_with_a_camera_matches_by_its_picture() -> None:
    """The room around the television is still, and the exposure changes."""
    pictures = film(40, seed=1)
    room = np.full((400, 96, 128), 60.0)
    room[:, 30:78, 20:84] = pictures * 0.6 + 30
    exposure = 12 * np.sin(np.arange(400) * 0.9)
    save_film("tape", pictures)
    save_film("camera", (room + exposure[:, None, None]).astype("u1"))

    (part,) = compared("tape.mkv", "camera.mkv")["shared_parts"]

    assert times(part["b"]) == near(0, 40)
    assert (part["verdict"], part["by"]) == ("match", ["picture"])


@pytest.mark.parametrize("speed", [25 / 24, 0.965])
def test_a_copy_at_another_speed_gives_the_speed_and_the_times(speed: float) -> None:
    """A film on PAL video plays 4% faster than on NTSC video."""
    pictures, sound = film(90, seed=1), notes(90, seed=1)
    save_film("ntsc", pictures, sound)
    save_film("pal", pictures, sound, speed=speed)

    (part,) = compared("ntsc.mkv", "pal.mkv")["shared_parts"]

    assert part["speed"] == pytest.approx(speed, abs=0.002)
    assert times(part["a"]) == near(0, 90)
    assert times(part["b"]) == near(0, 90 / speed)
    assert part["by"] == BOTH


def test_a_copy_that_starts_between_two_steps_of_the_search_is_one_part() -> None:
    """Two places next to each other then have almost the same score."""
    sound = notes(150, seed=1)
    save("one", sound)
    save("two", np.concatenate([np.zeros(RATE // 16), sound]))

    (part,) = compared("one.wav", "two.wav")["shared_parts"]

    assert times(part["a"]) == near(0, 150)
    assert part["speed"] == 1


def test_a_sound_that_is_shorter_than_the_window_of_the_search_is_found() -> None:
    """The film has ten seconds, and its sound has eight."""
    save_film("short", film(10, seed=1), notes(8, seed=1))
    save_film("long", film(30, seed=1), notes(30, seed=1))

    parts = compared("short.mkv", "long.mkv")["shared_parts"]

    assert (["sound"], near(0, 8)) in [(each["by"], times(each["b"])) for each in parts]


def test_the_last_ten_seconds_of_a_recording_are_found() -> None:
    """The search also has the last place where a window fits."""
    sound = notes(30, seed=1)
    save("clip", seconds(sound, 20, 30))
    save("long", sound)

    (part,) = compared("clip.wav", "long.wav")["shared_parts"]

    assert times(part["b"]) == near(20, 30)


def test_a_copy_with_another_sound_or_with_no_picture_tells_what_agrees() -> None:
    """The command uses what the two files have."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    save_film("film", pictures, sound)
    save_film("dub", pictures, notes(40, seed=9))
    save("sound", sound)

    result = compared("film.mkv", "dub.mkv", "sound.wav")

    found = {
        (part["a"]["file"], part["b"]["file"]): part["by"]
        for part in result["shared_parts"]
    }
    assert found == {
        ("film.mkv", "dub.mkv"): ["picture"],
        ("film.mkv", "sound.wav"): ["sound"],
    }
    assert [each["picture"] for each in result["files"]] == [True, True, False]


def test_a_shared_part_in_two_different_recordings_has_its_times_in_each() -> None:
    """The rest of each recording is only in this recording."""
    part_film, part_sound = film(20, seed=1), notes(20, seed=1)
    one, two = film(60, seed=2), film(50, seed=3)
    one_sound, two_sound = notes(60, seed=2), notes(50, seed=3)
    save_film(
        "one",
        np.concatenate([seconds(one, 0, 40), part_film, seconds(one, 40, 60)]),
        np.concatenate(
            [seconds(one_sound, 0, 40), part_sound, one_sound[-20 * RATE :]]
        ),
    )
    save_film(
        "two",
        np.concatenate([seconds(two, 0, 15), part_film, seconds(two, 15, 50)]),
        np.concatenate(
            [seconds(two_sound, 0, 15), part_sound, two_sound[-35 * RATE :]]
        ),
    )

    result = compared("one.mkv", "two.mkv")

    (part,) = result["shared_parts"]
    assert times(part["a"]) == near(40, 60)
    assert times(part["b"]) == near(15, 35)
    assert part["verdict"] == "match"
    own = [(each["file"], times(each)) for each in result["only_in"]]
    assert own == [
        ("one.mkv", near(0, 40)),
        ("one.mkv", near(60, 80)),
        ("two.mkv", near(0, 15)),
        ("two.mkv", near(35, 70)),
    ]


def test_two_episodes_with_one_opening_share_only_the_opening() -> None:
    """They are not the same recording, and the plain text says so."""
    opening, music = film(20, seed=1), notes(20, seed=1)
    for number in (2, 3):
        save_film(
            f"episode{number}",
            np.concatenate([opening, film(60, seed=number)]),
            np.concatenate([music, notes(60, seed=number)]),
        )

    text = run("episode2.mkv", "episode3.mkv").stdout

    assert "2 files share 1 part, and 1 of them is a match." in text
    assert "episode2.mkv: 00:00:" in text
    assert "00:00:00-00:00:" in text
    assert "sound and picture" in text


def test_different_recordings_share_nothing() -> None:
    """Each full file is then only in this file."""
    save_film("one", film(120, seed=1), notes(120, seed=1))
    save_film("two", film(120, seed=2), notes(120, seed=2))

    result = compared("one.mkv", "two.mkv")

    assert result["shared_parts"] == []
    assert [times(each) for each in result["only_in"]] == [near(0, 120), near(0, 120)]


def test_a_replaced_scene_divides_the_part_and_a_still_scene_does_not() -> None:
    """A still scene has nothing to compare, so it is no difference."""
    pictures = film(80, seed=1)
    still = pictures.copy()
    still[300:400] = 90
    other = still.copy()
    other[550:650] = film(10, seed=5)
    save_film("one", still)
    save_film("two", other)

    result = compared("one.mkv", "two.mkv")

    parts = sorted(times(part["a"]) for part in result["shared_parts"])
    assert parts == [near(0, 55), near(65, 80)]
    assert times(result["only_in"][0]) == near(55, 65)
    assert result["only_in"][0]["by"] == ["picture"]


def test_a_scene_that_is_black_in_one_copy_is_only_in_the_other() -> None:
    """The full copy has something that the other copy does not have."""
    pictures = film(80, seed=1)
    black = pictures.copy()
    black[300:500] = 16
    save_film("full", pictures)
    save_film("black", black)

    result = compared("full.mkv", "black.mkv")

    assert len(result["shared_parts"]) == len(["before", "after"])
    assert times(result["only_in"][0]) == near(30, 50)


@pytest.mark.parametrize("names", [("a.wav", "b.wav"), ("b.wav", "a.wav")])
def test_a_shared_part_at_the_end_of_a_file_is_found(names: tuple[str, str]) -> None:
    """The order of the two files does not change the result."""
    shared = notes(11, seed=1)
    save("a", np.concatenate([notes(3, seed=2), shared]))
    save("b", np.concatenate([shared, notes(3, seed=3)]))

    (part,) = compared(*names)["shared_parts"]

    assert part["duration"] == pytest.approx(11, abs=NEAR)


def test_two_sounds_with_one_beep_each_second_are_weak() -> None:
    """The beep agrees at each second, so it does not prove one recording."""
    time = np.arange(60 * RATE) / RATE
    beep = np.sin(2 * np.pi * 1000 * time) * (np.sin(2 * np.pi * time) > 0)
    for name, seed in (("one", 1), ("two", 2)):
        noise = np.random.default_rng(seed).normal(size=len(time))
        save(name, beep + noise * 0.05)

    parts = compared("one.wav", "two.wav")["shared_parts"]

    assert {part["verdict"] for part in parts} == {"weak"}


def test_a_loop_of_music_is_compared_in_a_short_time() -> None:
    """Each window agrees with each repetition, so there is no one true place."""
    loop = np.tile(notes(5, seed=1), 72)
    save("one", loop)
    save("two", loop + np.random.default_rng(1).normal(size=len(loop)) * 0.1)

    longest = compared("one.wav", "two.wav")["shared_parts"][0]

    assert longest["duration"] > len(loop) / RATE / 2


def test_music_that_repeats_in_the_two_copies_gives_no_more_parts() -> None:
    """A tape that has the clip two times gives the two places."""
    clip = notes(20, seed=1)
    rest = notes(20, seed=2)
    save("song", np.concatenate([clip, rest, clip]))
    save("copy", np.concatenate([clip, rest, clip]))
    save("clip", clip)

    whole = compared("song.wav", "copy.wav")["shared_parts"]
    places = compared("clip.wav", "song.wav")["shared_parts"]

    assert [times(part["a"]) for part in whole] == [near(0, 60)]
    assert sorted(times(part["b"]) for part in places) == [near(0, 20), near(40, 60)]


def test_another_sound_in_a_part_of_the_copy_has_its_own_rows() -> None:
    """The picture is the same for the full film, and the sound only for a part."""
    pictures, sound = film(80, seed=1), notes(80, seed=1)
    changed = np.concatenate([seconds(sound, 0, 30), notes(50, seed=4)])
    save_film("one", pictures, sound)
    save_film("two", pictures, changed)

    result = compared("one.mkv", "two.mkv")

    parts = [(part["by"], times(part["a"])) for part in result["shared_parts"]]
    assert parts == [(["picture"], near(0, 80)), (["sound"], near(0, 30))]
    own = [(each["file"], each["by"], times(each)) for each in result["only_in"]]
    assert own == [
        ("one.mkv", ["sound"], near(30, 80)),
        ("two.mkv", ["sound"], near(30, 80)),
    ]


def test_a_sound_that_is_late_in_the_copy_has_its_own_row() -> None:
    """The sound and the picture agree at different places."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    save_film("one", pictures, sound)
    save_film("two", pictures, np.concatenate([notes(5, seed=4), sound]))

    parts = compared("one.mkv", "two.mkv")["shared_parts"]

    places = {part["by"][0]: times(part["b"]) for part in parts}
    assert places == {"picture": near(0, 40), "sound": near(5, 45)}


def test_a_very_noisy_copy_is_weak_and_stays_in_the_parts_of_one_file() -> None:
    """The user must listen to the two."""
    sound = notes(20, seed=1)
    noise = np.random.default_rng(2).normal(size=len(sound))
    save("one", sound)
    save("two", sound + noise * 2)

    result = compared("one.wav", "two.wav")

    assert [part["verdict"] for part in result["shared_parts"]] == ["weak"]
    assert [each["file"] for each in result["only_in"]] == ["one.wav", "two.wav"]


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
    assert "no sound and no moving picture" in reasons["silence.wav"]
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


def test_a_sound_that_starts_late_keeps_its_time() -> None:
    """The times count from the start of the file."""
    pictures, sound = film(40, seed=1), notes(40, seed=1)
    save_film("whole", pictures, sound)
    save_film("silent", pictures)
    save("rest", seconds(sound, 10, 40))
    late = ("-i", "silent.mkv", "-itsoffset", "10", "-i", "rest.wav")
    make(Path("late.mkv"), *late, seconds=40)

    parts = compared("whole.mkv", "late.mkv")["shared_parts"]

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


def test_the_limit_leaves_out_the_shortest_parts_and_out_gets_all() -> None:
    """The parts of only one file use all shared parts."""
    clips = [notes(length, seed=length) for length in (12, 16, 20)]
    save("one", np.concatenate([*clips, notes(20, seed=50)]))
    gaps = [notes(12, seed=seed) for seed in range(60, 67)]
    pieces = [gaps[0], clips[2], gaps[1], clips[0], gaps[2], clips[1], gaps[3]]
    save("two", np.concatenate(pieces))

    envelope = envelope_of("one.wav", "two.wav", "--limit", "1", "--out", "all.json")
    full = json.loads(Path("all.json").read_text(encoding="utf-8"))

    (part,) = envelope["result"]["shared_parts"]
    assert part["duration"] == pytest.approx(20, abs=NEAR)
    assert "leaves out 2 shared parts" in envelope["warnings"][0]
    assert envelope["files"] == [str(Path("all.json").resolve())]
    assert [round(each["duration"] / 4) for each in full["shared_parts"]] == [5, 4, 3]
    assert envelope["result"]["only_in"] == full["only_in"]
    assert (
        "The full result is in" in run("one.wav", "two.wav", "--out", "b.json").stdout
    )


def test_the_text_gives_the_first_parts_of_only_one_file() -> None:
    """The JSON result has all of them."""
    clips = [notes(12, seed=seed) for seed in range(1, 7)]
    gaps = [notes(12, seed=seed) for seed in range(20, 26)]
    mixed = [each for pair in zip(gaps, clips, strict=True) for each in pair]
    save("long", np.concatenate(mixed))
    save("clips", np.concatenate(clips))

    assert "and 1 more" in run("long.wav", "clips.wav").stdout


@pytest.mark.parametrize("args", [("one.wav",), ("one.wav", "./one.wav")])
def test_one_file_is_too_few(args: tuple[str, ...]) -> None:
    """The next step tells what to give."""
    save("one", notes(15, seed=1))

    error = error_of(*args)

    assert error["code"] == "invalid_input"
    assert "two different" in error["next"]


@pytest.mark.parametrize(
    ("name", "code"), [("silence.wav", "invalid_input"), ("page.mp4", "not_media")]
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
