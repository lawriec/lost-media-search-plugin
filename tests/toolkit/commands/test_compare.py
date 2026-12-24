"""The shared parts of `lmt compare`, with made films and the real ffmpeg."""

import json
from pathlib import Path

import numpy as np
import pytest

from tests.toolkit.compared import (
    BOTH,
    NEAR,
    compared,
    envelope_of,
    near,
    run,
    seconds,
    times,
)
from tests.toolkit.make_media import (
    RATE,
    film,
    notes,
    save,
    save_film,
)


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


@pytest.mark.parametrize("cut", ["start", "end"])
def test_a_copy_that_is_some_rows_shorter_is_one_part(cut: str) -> None:
    """The first or the last window of the recording is then partly outside the copy."""
    sound = notes(50, seed=1)
    lost = RATE * 13 // 100
    save("one", sound)
    save("two", sound[lost:] if cut == "start" else sound[:-lost])

    result = compared("one.wav", "two.wav")

    assert [times(part["a"]) for part in result["shared_parts"]] == [near(0, 50)]
    assert result["only_in"] == []


@pytest.mark.parametrize("changed", ["sound", "picture"])
def test_a_new_ending_of_one_stream_is_in_only_in(changed: str) -> None:
    """The two streams make one part, because they agree for almost the full file."""
    pictures, sound = film(100, seed=1), notes(100, seed=1)
    save_film("one", pictures, sound)
    if changed == "sound":
        sound = np.concatenate([seconds(sound, 0, 85), notes(15, seed=2)])
    else:
        pictures = np.concatenate([seconds(pictures, 0, 85), film(15, seed=2)])
    save_film("two", pictures, sound)

    result = compared("one.mkv", "two.mkv")

    assert [part["by"] for part in result["shared_parts"]] == [BOTH]
    own = [(each["file"], each["by"], times(each)) for each in result["only_in"]]
    assert own == [
        ("one.mkv", [changed], near(85, 100)),
        ("two.mkv", [changed], near(85, 100)),
    ]


def test_changes_of_the_two_streams_at_different_times_are_in_only_in() -> None:
    """Each stream has eight seconds with no match, in three rows."""
    pictures, sound = film(60, seed=1), notes(60, seed=1)
    save_film("one", pictures, sound)
    pictures, sound = pictures.copy(), sound.copy()
    pictures[240:320] = film(8, seed=2)
    sound[28 * RATE : 36 * RATE] = notes(8, seed=2)
    save_film("two", pictures, sound)

    own = compared("one.mkv", "two.mkv")["only_in"]

    first = [(each["by"], times(each)) for each in own if each["file"] == "one.mkv"]
    assert first == [
        (["picture"], near(24, 28)),
        (BOTH, near(28, 32)),
        (["sound"], near(32, 36)),
    ]


def test_a_loop_in_a_part_of_the_copy_does_not_make_it_weak() -> None:
    """The other minutes do not repeat."""
    sound = notes(300, seed=1)
    sound[115 * RATE : 185 * RATE] = np.tile(notes(2, seed=2), 35)
    noise = np.random.default_rng(3).normal(size=len(sound)) * 0.4
    save("one", sound)
    save("two", sound + noise)

    (part,) = compared("one.wav", "two.wav")["shared_parts"]

    assert part["verdict"] == "match"
    assert times(part["a"]) == near(0, 300)


def test_a_black_scene_gives_no_part_at_another_speed() -> None:
    """The quiet rows of a part prove nothing."""
    pictures = film(100, seed=1)
    black = pictures.copy()
    black[400:520] = 16
    save_film("full", pictures)
    save_film("black", black)

    result = compared("full.mkv", "black.mkv")

    assert {part["speed"] for part in result["shared_parts"]} == {1}
    assert times(result["only_in"][0]) == near(40, 52)
