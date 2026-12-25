"""The media of a question: a file, or a public video on YouTube."""

import re
import shlex
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from lost_media_toolkit.client import ffmpeg, files
from lost_media_toolkit.models.codes import InputCode
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.timestamps import media_time, seconds_of

AUDIO, VIDEO = "audio", "video"
# The service takes these formats. It also takes Matroska, which its docs do not say.
TYPES = {
    AUDIO: {
        ".aac": "audio/aac",
        ".aif": "audio/aiff",
        ".aiff": "audio/aiff",
        ".flac": "audio/flac",
        ".m4a": "audio/m4a",
        ".mp3": "audio/mp3",
        ".oga": "audio/ogg",
        ".ogg": "audio/ogg",
        ".opus": "audio/opus",
        ".wav": "audio/wav",
    },
    VIDEO: {
        ".3gp": "video/3gpp",
        ".avi": "video/avi",
        ".flv": "video/x-flv",
        ".m4v": "video/mp4",
        ".mkv": "video/x-matroska",
        ".mov": "video/mov",
        ".mp4": "video/mp4",
        ".mpeg": "video/mpeg",
        ".mpg": "video/mpeg",
        ".webm": "video/webm",
        ".wmv": "video/wmv",
    },
}
# Tokens for each second, as the service counted them. The automatic mode of a
# long video can use fewer.
AUDIO_RATE, VIDEO_RATE, HIGH_RATE = 30, 100, 310
# Between these two rates, the service read the sound of a film and no picture: sound
# alone uses about 33 tokens a second, and a silent film about 70. A lower rate shows
# that the length of the file is wrong.
SOUND_ONLY = (20, 50)
# The most tokens that the automatic mode loaded in the tests.
AUTOMATIC_TOKENS = 85_000
YOUTUBE_HOSTS = frozenset(
    {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"}
)
YOUTUBE_ID = re.compile(r"[\w-]{11}")
YOUTUBE_FOLDERS = frozenset({"embed", "live", "shorts", "v"})
# A part after an @ that a user can mean as a range. The @ of a channel comes after a
# slash or an equals sign.
LIKE_A_RANGE = re.compile(r"(?<![/=])@[^@/&=]*$")
RANGE_OPTIONS = "with --start and --end"
RANGE_FORM = "SOURCE@START-END, such as film.mp4@0:10-0:40"
NOTHING_SENT = "nothing went to the model service."
FLAC = "audio/flac"


@dataclass(frozen=True)
class Source:
    """One media file or one YouTube video. `duration` is None when it is unknown.

    `given` is the path or the address as the user gave it.
    """

    kind: str
    duration: float | None = None
    path: Path | None = None
    url: str = ""
    has_audio: bool = True
    given: str = ""

    @property
    def name(self) -> str:
        """Give the file name or the URL, for messages and file names."""
        return self.path.name if self.path else self.url

    @property
    def mime(self) -> str | None:
        """Give the type of the file, or None when the service does not take it."""
        return TYPES[self.kind].get(self.path.suffix.lower()) if self.path else None

    def as_dict(self) -> dict[str, object]:
        """Give the fields of the source for the JSON result."""
        return {"source": self.given, "kind": self.kind, "duration": self.duration}


@dataclass(frozen=True)
class Span:
    """The part of the media that a question is about, in seconds."""

    start: float | None = None
    end: float | None = None

    def __bool__(self) -> bool:
        """Tell if the span is only a part of the media."""
        return self.start is not None or self.end is not None

    def as_dict(self) -> dict[str, object] | None:
        """Give the two times of the span for the JSON result."""
        if not self:
            return None
        edges = {"start": self.start, "end": self.end}
        return {
            name: None if edge is None else media_time(edge)
            for name, edge in edges.items()
        }

    def seconds(self, duration: float | None) -> float | None:
        """Give the length of the span, or None when it is unknown."""
        ends = [end for end in (self.end, duration) if end is not None]
        return min(ends) - (self.start or 0) if ends else None


def resolve(text: str, *, how: str = RANGE_OPTIONS) -> Source:
    """Give the source that a command line names, or stop when it is not usable.

    `how` tells how the form of the command gives a range.
    """
    like_a_range = LIKE_A_RANGE.search(text)
    if "://" in text:
        if like_a_range:
            # YouTube ignores this end, so the service would read the full video.
            message = f"the end of {text} after the @ is not a part of an address."
            step = f"remove this end, or give a range {how}."
            raise _unusable(message, step, "invalid_input")
        return Source(kind=VIDEO, url=_youtube(text), given=text)
    path = Path(text).resolve()
    more = f" Give a range {how}." if like_a_range else ""
    files.require_file(
        path, not_done=NOTHING_SENT, next_step=f"check the path of the file.{more}"
    )
    media = ffmpeg.probe(path)
    kind = VIDEO if media.has_video else AUDIO
    return Source(
        kind=kind,
        duration=media.duration,
        path=path,
        has_audio=media.has_audio,
        given=text,
    )


def divide(text: str) -> tuple[str, Span]:
    """Give the source and the range of a text in the form SOURCE[@START-END].

    A file name can also hold an @, so only two times after the last one are a range,
    and a text that is the name of a file has no range.
    """
    if files.is_file(Path(text)):
        return text, Span()
    source, _, ends = text.rpartition("@")
    first, _, last = ends.partition("-")
    start, end = seconds_of(first), seconds_of(last)
    if not source or start is None or end is None:
        return text, Span()
    return source, Span(start, end)


def names_a_file(text: str) -> bool:
    """Tell if a text SOURCE[@START-END] names a file, whose name can have a comma."""
    return files.is_file(Path(divide(text)[0]))


def resolve_range(text: str) -> tuple[Source, Span]:
    """Give the source and the range that a text SOURCE[@START-END] names."""
    given, span = divide(text)
    try:
        return resolve(given, how=f"in the form {RANGE_FORM}"), span
    except InvalidInputError as error:
        if error.code == "no_file":
            error.next_step += (
                " A comma divides two sources, so a file with a comma in its name "
                "needs its own --source."
            )
        raise


def check_span(source: Source, span: Span) -> None:
    """Stop when the start is not before the end, or not inside the media."""
    length = span.seconds(source.duration)
    if length is not None and length <= 0:
        message = "the range is empty, or it starts after the end of the media."
        if source.duration is not None:
            message += f" The media has {source.duration:.0f} s."
        next_step = "give a --start that is before the --end and inside the media."
        raise _unusable(message, next_step, "bad_range")


def check_format(source: Source) -> None:
    """Stop at a video format that the service does not take."""
    if source.path and source.kind == VIDEO and source.mime is None:
        message = f"the model service does not take a video such as {source.name}."
        next_step = f"convert the video, then give the new file: {conversion(source)}"
        raise _unusable(message, next_step, "unsupported_format")


def conversion(source: Source) -> str:
    """Give the ffmpeg line that makes a file which the service can read."""
    path = source.path or Path(source.name)
    old, new = str(path), str(path.with_name(f"{path.stem}-h264.mp4"))
    fixed = ["-nostdin", "-n", "-i"]
    streams = ["-map", "0:V", "-map", "0:a?"]
    codecs = ["-c:v", "libx264", "-crf", "18", "-c:a", "aac"]
    return shlex.join([ffmpeg.program(), *fixed, old, *streams, *codecs, new])


def tokens(source: Source, span: Span, rate: int) -> int | None:
    """Estimate the input tokens at `rate` a second, or None with no known length."""
    length = span.seconds(source.duration)
    return None if length is None else round(length * rate)


def block(
    source: Source,
    uri: str,
    mime: str | None,
    processing: str | dict[str, object] | None,
) -> dict[str, object]:
    """Give the media part of a question, in the form of the service."""
    fields = {
        "type": source.kind,
        "uri": uri,
        "mime_type": mime,
        "processing": processing,
    }
    return {name: value for name, value in fields.items() if value is not None}


def static(span: Span) -> dict[str, object]:
    """Give the static mode, the only one that takes offsets."""
    offsets = {"start_offset": span.start, "end_offset": span.end}
    given = {name: f"{time:.1f}s" for name, time in offsets.items() if time is not None}
    return {"type": "static", **given}


def _youtube(url: str) -> str:
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    folder, _, name = parts.path.strip("/").partition("/")
    found = ""
    if host == "youtu.be":
        found = folder
    elif host in YOUTUBE_HOSTS:
        found = (
            name
            if folder in YOUTUBE_FOLDERS
            else parse_qs(parts.query).get("v", [""])[0]
        )
    if not YOUTUBE_ID.fullmatch(found):
        message = (
            f"{url} is not a video on YouTube, the one site that the service reads."
        )
        next_step = "download the media with yt-dlp, then give the file."
        raise _unusable(message, next_step, "not_youtube")
    return f"https://www.youtube.com/watch?v={found}"


def _unusable(message: str, next_step: str, code: InputCode) -> InvalidInputError:
    return InvalidInputError(
        message, not_done=NOTHING_SENT, next_step=next_step, code=code
    )


def sound_file(path: Path, folder: Path) -> Path:
    """Write the sound of a file as FLAC into a folder, and give its path."""
    target = folder / "sound.flac"
    ffmpeg.extract_audio(path, target)
    return target
