"""The command `lmt frame`: the options, the times and the files of the frames."""

import errno
import json
import os
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError

from tests.toolkit.count_film import count_film, envelope_of, error_of, run, shown

MOST = 200


@pytest.fixture(scope="module")
def film(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Give a count film of 4 s with 25 frames in a second."""
    return count_film(tmp_path_factory.mktemp("film") / "The Film.mp4")


def test_at_writes_the_picture_that_the_video_shows_at_each_time(film: Path) -> None:
    """The times come out in their order in the film, and each time only once."""
    result = run(film, "--at", "2.05,1,1")

    assert shown(result) == [(1.0, 25), (2.05, 51)]


def test_the_result_gives_the_source_the_length_and_each_frame(
    film: Path, tmp_path: Path
) -> None:
    """The actual time is the time of the picture, and the files are new."""
    envelope = envelope_of(run(film, "--at", "2.05"))

    result = envelope["result"]
    path = Path(result["frames"][0]["path"])
    assert result == {
        "source": str(film),
        "duration": 4.0,
        "frames": [
            {
                "at": 2.05,
                "time": "00:00:02",
                "picture": {"at": 2.04, "time": "00:00:02"},
                "path": str(path),
                "width": 64,
                "height": 48,
            }
        ],
    }
    assert envelope["files"] == [str(path)]
    assert path.parent == tmp_path / "files"
    assert path.name.endswith("-frame-00-00-02-050-the-film.png")


def test_every_adds_a_frame_at_the_end_of_the_file(film: Path) -> None:
    """The last seconds of a film can hold a logo or a date."""
    assert shown(run(film, "--every", "1.5")) == [
        (0.0, 0),
        (1.5, 37),
        (3.0, 75),
        (4.0, 99),
    ]
    assert shown(run(film, "--every", "2")) == [(0.0, 0), (2.0, 50), (4.0, 99)]


def test_start_and_end_limit_the_interval(film: Path) -> None:
    """The end of the interval also gets a frame."""
    result = run(film, "--every", "1", "--start", "0:01", "--end", "2.4")

    assert shown(result) == [(1.0, 25), (2.0, 50), (2.4, 60)]


@pytest.mark.parametrize(
    ("args", "times", "warning"),
    [
        (
            ("--every", "1", "--limit", "2"),
            [0.0, 1.0],
            "3 frames are left out, because --limit is 2. The first one is at 2.0 s.",
        ),
        (
            ("--at", "1,2,3", "--limit", "2"),
            [1.0, 2.0],
            "1 frame is left out, because --limit is 2. The first one is at 3.0 s.",
        ),
    ],
)
def test_max_limits_the_frames_and_a_warning_tells_what_is_left_out(
    film: Path, args: tuple[str, ...], times: list[float], warning: str
) -> None:
    """The agent can continue from the first time that is left out."""
    envelope = envelope_of(run(film, *args))

    assert [frame["at"] for frame in envelope["result"]["frames"]] == times
    assert envelope["warnings"] == [warning]


def test_an_interval_writes_200_frames_with_no_max(film: Path) -> None:
    """A small interval in a long film does not fill the disk."""
    envelope = envelope_of(run(film, "--every", "0.01"))

    assert sum(path.endswith(".png") for path in envelope["files"]) == MOST
    assert envelope["warnings"] == [
        "201 frames are left out, because --limit is 200. The first one is at 2.0 s."
    ]


@pytest.mark.parametrize(
    ("args", "message"),
    [
        ((), "give --at or --every"),
        (("--at", "1", "--every", "1"), "give --at or --every"),
        (("--at", "1", "--start", "1"), "--start can only go with --every"),
        (("--at", "1", "--end", "1"), "--end can only go with --every"),
        (("--at", "1,4.5"), "4.5 s is after the end of the video at 4.0 s"),
        (("--every", "1", "--start", "5"), "5.0 s is after the end of the video"),
        (("--every", "1", "--end", "5"), "5.0 s is after the end of the video"),
        (("--every", "1", "--start", "3", "--end", "2"), "--start is after the --end"),
    ],
)
def test_times_that_cannot_be_used_are_a_usage_error(
    film: Path, tmp_path: Path, args: tuple[str, ...], message: str
) -> None:
    """The command writes no frame."""
    error = error_of(run(film, *args), InvalidInputError)

    assert message in error["message"]
    assert list(tmp_path.glob("files/*")) == []


def test_a_file_that_does_not_exist_is_a_usage_error() -> None:
    """The name of the file is in the message."""
    error = error_of(run("no-film.mp4", "--at", "1"), InvalidInputError)

    assert error["code"] == "no_file"
    assert "no-film.mp4" in error["message"]


def test_out_names_the_folder_and_format_the_image_type(
    film: Path, tmp_path: Path
) -> None:
    """The folder is new, and a second run replaces the same frames."""
    args = ("--at", "1,2.5", "--out", str(tmp_path / "a" / "b"), "--format", "jpg")

    first, second = shown(run(film, *args)), shown(run(film, *args))

    assert first == second == [(1.0, 25), (2.5, 62)]
    assert sorted(path.name for path in (tmp_path / "a" / "b").iterdir()) == [
        "00-00-01-000-the-film.jpg",
        "00-00-02-500-the-film.jpg",
    ]


def test_the_name_of_a_frame_has_no_key(
    film: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The name of a file has small letters, so a later search does not find the key."""
    monkeypatch.setenv("KAGI_API_KEY", "SeCret-Key")
    source = tmp_path / f"SeCret-Key{film.suffix}"
    source.write_bytes(film.read_bytes())

    shown(run(source, "--at", "1", "--out", str(tmp_path / "out")))

    [frame] = (tmp_path / "out").iterdir()
    assert "secret" not in frame.name


def test_plain_text_gives_one_line_for_each_frame(film: Path, tmp_path: Path) -> None:
    """The heading gives the count and the length of the video."""
    folder = tmp_path / "out"

    result = CliRunner().invoke(
        main, ["frame", str(film), "--at", "2.05", "--out", str(folder)]
    )

    path = folder / "00-00-02-050-the-film.png"
    assert result.stdout.splitlines() == [
        f"1 frame of {film} (4.0 s long):",
        f"2.05 s (picture of 2.04 s, 64x48): {path}",
    ]


def test_a_disk_that_is_full_keeps_the_frames_that_are_complete(
    film: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The error gives the frames before it, and the damaged file is removed."""
    write_bytes = Path.write_bytes

    def second_fails(path: Path, data: bytes) -> int:
        if list(path.parent.glob("*.png")):
            write_bytes(path, data[:10])
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        return write_bytes(path, data)

    monkeypatch.setattr(Path, "write_bytes", second_fails)

    result = run(film, "--at", "1,2,3")

    assert error_of(result, InvalidInputError)["code"] == "not_writable"
    envelope = json.loads(result.stdout)
    [saved] = (tmp_path / "files").iterdir()
    assert envelope["files"] == [str(saved)]
    assert [frame["at"] for frame in envelope["result"]["frames"]] == [1.0]


def test_a_file_name_with_a_colon_is_a_file_and_not_a_protocol(
    film: Path, tmp_path: Path
) -> None:
    """Ffmpeg reads a name such as `data:x` as a protocol."""
    (tmp_path / "data:x.mp4").write_bytes(film.read_bytes())

    assert shown(run("data:x.mp4", "--at", "1")) == [(1.0, 25)]
