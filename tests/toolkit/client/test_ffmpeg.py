"""The calls of ffmpeg, with the real program on small files."""

from pathlib import Path

import imageio_ffmpeg
import pytest
from lost_media_toolkit.client import ffmpeg
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)

from tests.toolkit.make_media import PICTURE, TONE, make


def test_probe_gives_the_length_and_the_streams_of_a_video(tmp_path: Path) -> None:
    """A film has a picture and a sound."""
    media = ffmpeg.probe(make(tmp_path / "film.mp4", *PICTURE, *TONE))

    assert media.duration == pytest.approx(3, abs=0.1)
    assert media.has_video
    assert media.has_audio


def test_the_cover_picture_of_a_song_is_not_a_video(tmp_path: Path) -> None:
    """A music file with a cover has no film in it."""
    cover = make(tmp_path / "cover.png", *PICTURE, seconds=0.1)
    song = make(
        tmp_path / "song.mp3",
        *TONE,
        "-i",
        str(cover),
        codecs=("-map", "0", "-map", "1", "-disposition:v", "attached_pic"),
    )

    media = ffmpeg.probe(song)

    assert media.has_audio
    assert not media.has_video


def test_a_file_with_no_length_in_its_header_has_none(tmp_path: Path) -> None:
    """A stream that was cut while it arrived does not say its length."""
    source = make(tmp_path / "tone.wav", *TONE)
    piped = tmp_path / "live.mkv"
    make(piped, "-i", str(source), codecs=("-live", "1"))

    assert ffmpeg.probe(piped).duration is None


def test_probe_stops_at_a_file_that_is_not_media(tmp_path: Path) -> None:
    """A text file is an input that the command cannot use."""
    path = tmp_path / "notes.mp4"
    path.write_text("not a film", encoding="utf-8")

    with pytest.raises(InvalidInputError) as caught:
        ffmpeg.probe(path)

    assert caught.value.code == "not_media"
    assert "notes.mp4" in caught.value.message


def test_extract_audio_gives_one_channel_and_no_picture(tmp_path: Path) -> None:
    """The model service hears one channel, so the file has only that."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE)

    ffmpeg.extract_audio(film, tmp_path / "sound.flac")

    media = ffmpeg.probe(tmp_path / "sound.flac")
    assert media.duration == pytest.approx(3, abs=0.1)
    assert not media.has_video


def test_extract_audio_stops_when_ffmpeg_cannot_read_the_sound(tmp_path: Path) -> None:
    """A film with no sound has nothing to extract, and no empty file stays."""
    film = make(tmp_path / "film.mp4", *PICTURE)

    with pytest.raises(ServiceFailedError):
        ffmpeg.extract_audio(film, tmp_path / "sound.flac")

    assert not (tmp_path / "sound.flac").exists()


def test_cut_copies_one_part_of_a_file(tmp_path: Path) -> None:
    """The part has the length of the range, with no new encoding."""
    film = make(tmp_path / "film.mp4", *PICTURE, *TONE, seconds=6, codecs=("-g", "5"))

    ffmpeg.cut(film, tmp_path / "part.mp4", start=2, end=4)

    assert ffmpeg.probe(tmp_path / "part.mp4").duration == pytest.approx(2, abs=0.6)


def test_a_platform_with_no_ffmpeg_is_a_missing_part_of_the_set_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The package of ffmpeg raises a RuntimeError when it has no program."""

    def missing() -> str:
        message = "No ffmpeg exe could be found."
        raise RuntimeError(message)

    monkeypatch.setattr(imageio_ffmpeg, "get_ffmpeg_exe", missing)

    with pytest.raises(SetupMissingError) as caught:
        ffmpeg.probe(tmp_path / "film.mp4")

    assert caught.value.code == "no_ffmpeg"


def test_extract_audio_keeps_the_time_of_a_sound_that_starts_late(
    tmp_path: Path,
) -> None:
    """The model gives its times from the start of the film."""
    late = make(tmp_path / "late.mkv", *PICTURE, "-itsoffset", "2", *TONE, seconds=5)

    ffmpeg.extract_audio(late, tmp_path / "sound.flac")

    assert ffmpeg.probe(tmp_path / "sound.flac").duration == pytest.approx(5, abs=0.1)
