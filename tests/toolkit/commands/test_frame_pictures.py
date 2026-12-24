"""The command `lmt frame` gives the correct picture for files that are difficult."""

from collections.abc import Callable
from pathlib import Path

import av
import av.error
import pytest
from lost_media_toolkit.models.errors import InvalidInputError

from tests.toolkit.count_film import (
    COUNT,
    H264,
    MPEG2,
    RATE,
    count_film,
    envelope_of,
    error_of,
    frames_of,
    grey_rows,
    picture,
    run,
    shown,
)
from tests.toolkit.make_media import PICTURE, TONE, make

COMB_LIMIT = 40
JPEG_ERROR = 0.9
MOVING = "geq=lum='if(lt(mod(X-N*4,64),16),235,16)':cb=128:cr=128,format=yuv420p"
BAR = ("-f", "lavfi", "-i", f"color=black:size=64x48:rate=50,{MOVING}")


def comb(rows: list[bytes]) -> int:
    """Count the points that differ much from the row above and from the row below."""
    return sum(
        abs(here - above) > COMB_LIMIT and abs(here - below) > COMB_LIMIT
        for i in range(1, len(rows) - 1)
        for above, here, below in zip(rows[i - 1], rows[i], rows[i + 1], strict=True)
    )


def test_the_time_comes_from_the_pts_and_not_from_a_frame_count(
    tmp_path: Path,
) -> None:
    """After 1 s this film has only 5 frames in a second, so its average rate is low."""
    film = count_film(
        tmp_path / "film.mp4",
        *("-vf", "select='lt(n,25)+not(mod(n,5))'", "-fps_mode", "vfr", *H264),
    )
    with av.open(str(film)) as video:
        assert video.streams.video[0].average_rate != RATE

    frames = frames_of(run(film, "--at", "0.52,2.1,3"))

    assert shown(run(film, "--at", "0.52,2.1,3")) == [(0.52, 13), (2.1, 50), (3.0, 75)]
    assert [frame["picture"]["at"] for frame in frames] == [0.52, 2.0, 3.0]


@pytest.mark.parametrize(
    ("name", "codecs"),
    [
        ("film.mpg", MPEG2),
        ("film.ts", H264),
        ("film.avi", ("-c:v", "mpeg4", "-q:v", "2")),
        ("film.mkv", H264),
    ],
)
def test_a_seek_that_does_not_find_the_time_goes_back_and_decodes_forward(
    tmp_path: Path, name: str, codecs: tuple[str, ...]
) -> None:
    """A seek can hit the end of the file, or give a frame after the time.

    In the MPEG-PS file, the seek to 3.96 s hits the end of the file.
    The MPEG-PS and the MPEG-TS file start at a time that is not 0.
    """
    film = count_film(tmp_path / name, *codecs)

    assert shown(run(film, "--at", "0,0.8,1.8,3.4,3.96")) == [
        (0.0, 0),
        (0.8, 20),
        (1.8, 45),
        (3.4, 85),
        (3.96, 99),
    ]


def test_an_mpeg_ps_file_that_was_cut_with_stream_copy(tmp_path: Path) -> None:
    """The cut file starts in the middle of a group of pictures."""
    full = make(
        tmp_path / "full.mpg", *COUNT, *TONE, codecs=(*MPEG2, "-c:a", "mp2"), seconds=4
    )
    cut = make(
        tmp_path / "cut.mpg", "-ss", "1.3", "-i", str(full), codecs=("-c", "copy")
    )
    with av.open(str(cut)) as video:
        start = (video.start_time or 0) / av.time_base
        times = [round((frame.time or 0) - start, 3) for frame in video.decode(video=0)]

    asked = [times[0], times[20], times[-1]]
    got = shown(run(cut, "--at", ",".join(map(str, asked))))

    last = RATE * 4 - 1
    first = last - len(times) + 1
    assert [seen for _, seen in got] == [first, first + 20, last]


def test_the_largest_video_stream_gives_the_picture(tmp_path: Path) -> None:
    """A cover picture is a video stream of the file, but it is not the video."""
    film = make(
        tmp_path / "film.mp4",
        *PICTURE,
        *("-f", "lavfi", "-i", "testsrc=size=96x64:rate=10"),
        *("-f", "lavfi", "-i", "color=red:size=300x300:rate=1"),
        codecs=(
            *("-map", "0", "-map", "1", "-map", "2", "-c:v:2", "mjpeg"),
            *("-frames:v:2", "1", "-disposition:v:2", "attached_pic"),
        ),
    )

    [frame] = frames_of(run(film, "--at", "1"))

    assert (frame["width"], frame["height"]) == (96, 64)


@pytest.mark.parametrize("image_format", ["png", "jpg"])
def test_pixels_that_are_not_square_become_square(
    tmp_path: Path, image_format: str
) -> None:
    """The width of an NTSC picture with the pixel shape 40/33 becomes larger."""
    film = count_film(tmp_path / "film.mkv", "-vf", "setsar=40/33", *H264)

    [frame] = frames_of(run(film, "--at", "1", "--format", image_format))

    image = picture(Path(frame["path"]))
    assert (frame["width"], frame["height"]) == (78, 48)
    assert (image.width, image.height) == (78, 48)


def test_a_jpeg_keeps_the_colour_and_the_detail(tmp_path: Path) -> None:
    """Small text on a frame must stay readable."""
    film = make(tmp_path / "film.mkv", *PICTURE, codecs=("-c:v", "ffv1"), seconds=1)
    [exact] = frames_of(run(film, "--at", "0.5"))

    [frame] = frames_of(run(film, "--at", "0.5", "--format", "jpg"))

    assert picture(Path(frame["path"])).format.name == "yuvj444p"
    right = b"".join(grey_rows(Path(exact["path"])))
    points = zip(right, b"".join(grey_rows(Path(frame["path"]))), strict=True)
    assert sum(abs(one - other) for one, other in points) / len(right) < JPEG_ERROR


def test_an_interlaced_picture_has_no_comb_lines(tmp_path: Path) -> None:
    """In interlaced video, the odd and the even lines are from two moments."""
    film = make(
        tmp_path / "film.mpg",
        *BAR,
        codecs=("-vf", "interlace", "-flags", "+ildct+ilme", *MPEG2),
    )
    with av.open(str(film)) as video:
        raw = next(video.decode(video=0))
    plane = bytes(raw.planes[0])
    step = raw.planes[0].line_size
    combed = [plane[y * step : y * step + raw.width] for y in range(raw.height)]
    assert comb(combed) > RATE

    [frame] = frames_of(run(film, "--at", "1"))

    assert comb(grey_rows(Path(frame["path"]))) == 0


def test_a_picture_size_that_changes_in_the_film(tmp_path: Path) -> None:
    """A recording of a TV channel can change its picture size between two programs."""
    parts = [
        make(
            tmp_path / f"part{width}.ts",
            *("-f", "lavfi", "-i", f"testsrc=size={width}x48:rate=50"),
            codecs=("-vf", "interlace", "-flags", "+ildct+ilme", *MPEG2),
            seconds=1,
        )
        for width in (64, 96)
    ]
    film = tmp_path / "film.ts"
    names = tmp_path / "parts.txt"
    names.write_text("".join(f"file '{part}'\n" for part in parts), encoding="utf-8")
    joined = ("-f", "concat", "-safe", "0", "-i", str(names))
    make(film, *joined, codecs=("-c", "copy"))

    around = ("--every", "0.04", "--start", "0.8", "--end", "1.2")
    frames = frames_of(run(film, *around))

    widths = [frame["width"] for frame in frames]
    assert set(widths) == {64, 96}
    assert widths == sorted(widths)


def test_a_damaged_part_of_a_file_does_not_stop_the_command(tmp_path: Path) -> None:
    """The decoder refuses the damaged packet, and the other pictures come out."""
    film = count_film(tmp_path / "film.mp4")
    with av.open(str(film)) as video:
        packet = list(video.demux(video=0))[50]
        place, size = packet.pos or 0, packet.size
    data = bytearray(film.read_bytes())
    data[place : place + size] = b"\xff" * size
    film.write_bytes(data)
    with av.open(str(film)) as video, pytest.raises(av.error.InvalidDataError):
        list(video.decode(video=0))

    assert shown(run(film, "--at", "0.2,3.8")) == [(0.2, 5), (3.8, 95)]
    assert shown(run(film, "--every", "3.8")) == [(0.0, 0), (3.8, 95), (4.0, 99)]


def test_a_file_with_no_length_in_its_header_gets_its_length_from_the_pts(
    tmp_path: Path,
) -> None:
    """A recording that a program stopped has no length in its header."""
    film = count_film(tmp_path / "film.mkv", *H264, "-live", "1")
    with av.open(str(film)) as video:
        assert video.duration is None

    result = envelope_of(run(film, "--at", "2"))["result"]

    assert result["duration"] == pytest.approx(4.0)


def not_media(folder: Path) -> Path:
    """Write a file that is no video."""
    path = folder / "film.rm"
    path.write_bytes(b".RMF" + b"\x00" * 200)
    return path


def unknown_codec(folder: Path) -> Path:
    """Write a file that opens, but whose codec does not exist."""
    path = count_film(folder / "film.avi", "-c:v", "mpeg4")
    path.write_bytes(path.read_bytes().replace(b"FMP4", b"ZZZZ"))
    return path


def damaged_pictures(folder: Path) -> Path:
    """Write a file that opens, but where no picture can be decoded."""
    path = count_film(folder / "film.mp4", *H264)
    data = path.read_bytes()
    start = data.index(b"mdat") + 4
    end = data.index(b"moov") - 4
    path.write_bytes(data[:start] + b"\xff" * (end - start) + data[end:])
    return path


def no_times(folder: Path) -> Path:
    """Write a file that has pictures with no times."""
    return count_film(folder / "film.h264", *H264)


def few_times(folder: Path) -> Path:
    """Write a file where most pictures have no time, but the file has a length.

    Each packet of this MPEG-PS file holds many small pictures and one time.
    """
    codecs = (*H264, "-c:a", "mp2")
    return make(folder / "film.mpg", *COUNT, *TONE, codecs=codecs, seconds=4)


@pytest.mark.parametrize(
    "make_file", [not_media, unknown_codec, damaged_pictures, no_times, few_times]
)
def test_a_file_that_cannot_be_decoded_tells_the_agent_to_convert_it(
    tmp_path: Path, make_file: Callable[[Path], Path]
) -> None:
    """Ffmpeg can read some files that the decoder of the toolkit cannot."""
    error = error_of(run(make_file(tmp_path), "--at", "1"), InvalidInputError)

    assert error["code"] == "not_media"
    assert "ffmpeg -i" in error["next"]
    assert not list((tmp_path / "files").glob("*"))


def test_a_file_with_only_sound_or_a_cover_picture_has_no_video(tmp_path: Path) -> None:
    """The code is no_video, with exit code 2."""
    song = make(
        tmp_path / "song.mp3",
        *TONE,
        *("-f", "lavfi", "-i", "color=red:size=300x300:rate=1"),
        codecs=(
            *("-c:v", "mjpeg", "-frames:v", "1"),
            *("-disposition:v", "attached_pic"),
        ),
    )

    error = error_of(run(song, "--at", "1"), InvalidInputError)

    assert error["code"] == "no_video"


def test_the_picture_that_ends_before_the_sound(tmp_path: Path) -> None:
    """After its end the last picture comes only once, and a warning tells it."""
    film = make(
        tmp_path / "film.mkv",
        *("-t", "2", *COUNT, *TONE),
        codecs=H264,
        seconds=8,
    )

    envelope = envelope_of(run(film, "--at", "1,5,6,7"))

    assert [frame["picture"]["at"] for frame in envelope["result"]["frames"]] == [
        1.0,
        1.96,
    ]
    [warning] = envelope["warnings"]
    assert warning == (
        "the picture ends at 1.96 s, before the end of the file: the frame of 5.0 s "
        "shows this last picture. 2 later times have no frame."
    )


@pytest.mark.parametrize(
    ("times", "end"),
    [
        ("7", "the frame of 7.0 s shows this last picture."),
        ("5,7", "last picture. 1 later time has no frame."),
    ],
)
def test_the_last_time_after_the_end_of_the_picture_also_gets_a_warning(
    tmp_path: Path, times: str, end: str
) -> None:
    """The frame is not from the time that the user asked for."""
    inputs = ("-t", "2", *COUNT, *TONE)
    film = make(tmp_path / "film.mkv", *inputs, codecs=H264, seconds=8)

    [warning] = envelope_of(run(film, "--at", times))["warnings"]

    assert warning.endswith(end)


def test_a_time_just_after_the_last_picture_gives_no_warning(tmp_path: Path) -> None:
    """In most files the sound is a little longer than the picture."""
    inputs = ("-t", "2", *COUNT, *TONE)
    film = make(tmp_path / "film.mkv", *inputs, codecs=H264, seconds=8)

    assert envelope_of(run(film, "--at", "2.9"))["warnings"] == []


def test_a_last_picture_that_stays_for_some_seconds(tmp_path: Path) -> None:
    """In a film of still pictures, each time of the last picture gets a frame."""
    stills = ("-f", "lavfi", "-i", "testsrc=size=64x48:rate=1/5")
    film = make(tmp_path / "film.mp4", *stills, codecs=("-c:v", "mpeg4"), seconds=10)

    envelope = envelope_of(run(film, "--at", "7,8,9.5"))

    actual = [frame["picture"]["at"] for frame in envelope["result"]["frames"]]
    assert actual == [5.0, 5.0, 5.0]
    assert envelope["warnings"] == []
