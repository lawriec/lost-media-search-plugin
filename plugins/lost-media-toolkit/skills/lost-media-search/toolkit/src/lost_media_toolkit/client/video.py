"""The pictures of a video, with the decode and the image encoders of PyAV."""

import contextlib
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Literal

import av
import av.error
import av.filter
import certifi
from av.container import InputContainer
from av.stream import Discard, Disposition
from av.video.stream import VideoStream

from lost_media_toolkit.client import network
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    SetupMissingError,
    ToolkitError,
)

type EncoderName = Literal["png", "mjpeg"]

ENCODERS: dict[str, tuple[EncoderName, str]] = {
    "png": ("png", "rgb24"),
    "jpg": ("mjpeg", "yuvj444p"),
}
# A seek in some containers gives only pictures after the time or no picture, so
# the next try starts this number of seconds earlier.
MARGINS = (0, 2, 10, 60)
# For a time this near, the decode continues. A seek can need more than one try,
# and it is a new request to a web server.
NEAR = 5
TOLERANCE = 1
TIMEOUT = 60
NO_TIMES = "its pictures have no times"


@dataclass(frozen=True)
class Picture:
    """A decoded picture, with its time from the start of the file and its length."""

    time: float
    length: float
    image: av.VideoFrame


@dataclass(frozen=True)
class Shot:
    """The picture that the video shows at a time, and the next picture.

    `pixel_shape` is the width of a pixel divided by its height.
    """

    now: Picture
    after: Picture | None
    pixel_shape: float


@dataclass(frozen=True)
class ImageFile:
    """The bytes of an image file, and the size of the image."""

    data: bytes
    width: int
    height: int


def is_url(source: str) -> bool:
    """Tell if a source is a web address, and not a file."""
    return source.lower().startswith(("http://", "https://"))


def _proxy(url: str) -> str:
    """Give the proxy for the option of PyAV, or an empty text for no proxy.

    PyAV itself reads only `http_proxy`, and an empty option turns this off.
    It ignores a proxy with another scheme, and then sends the request directly.
    """
    proxy = network.proxy_for(url)
    if proxy is None:
        return ""
    if proxy.url.scheme != "http":
        message = (
            f"this command cannot use the proxy of {proxy.variable}, because its "
            f"address starts with {proxy.url.scheme}:// and not with http://."
        )
        raise SetupMissingError(
            message,
            code="proxy_not_supported",
            not_done="the command sent no request.",
            next_step="download the file, and run the command on the file.",
        )
    return proxy.address


def _opened(source: str, user_agent: str) -> InputContainer:
    if not is_url(source):
        # A full path, because ffmpeg takes a name with a colon as a protocol.
        return av.open(str(Path(source).resolve()))
    options = {"user_agent": user_agent, "http_proxy": _proxy(source)}
    if sys.platform == "linux":
        # The ffmpeg of PyAV has no CA bundle there, so it refuses each https server.
        # On macOS and Windows, it uses the certificates of the system. On macOS, it
        # also refuses each https address with this option.
        options["ca_file"] = network.ca_file() or certifi.where()
    return av.open(source, options=options, timeout=TIMEOUT)


def _size(stream: VideoStream) -> int:
    context = stream.codec_context
    return context.width * context.height if context is not None else 0


class Video:
    """An open video, which gives the picture that it shows at a time.

    The times start at 0, also when the first time in the file is not 0.
    """

    def __init__(self, source: str, *, user_agent: str) -> None:
        """Open the file or the URL, and find its largest video stream."""
        self._source = source
        self._user_agent = user_agent
        self._shot: Shot | None = None
        try:
            self._open()
            self.duration = self._length()
        except av.error.FFmpegError as error:
            raise self._failure(error) from error

    def close(self) -> None:
        """Close the file."""
        self._container.close()

    def shot(self, time: float) -> Shot:
        """Give the picture that the video shows at a time.

        Each call has a later time than the call before.
        """
        shot = self._shot
        try:
            if shot is None or time - shot.now.time > NEAR:
                shot = self._find(time)
            while shot.after is not None and shot.after.time <= time:
                shot = self._from(shot.after)
        except av.error.FFmpegError as error:
            raise self._failure(error) from error
        self._shot = shot
        return shot

    def ended(self, time: float) -> bool:
        """Tell if a time is after the last picture, with a tolerance."""
        shot = self.shot(time)
        end = shot.now.time + shot.now.length + TOLERANCE
        return shot.after is None and time > end

    def _failure(self, error: av.error.FFmpegError) -> ToolkitError:
        if not isinstance(error, av.error.HTTPTooManyRequestsError):
            dead = network.dead_proxy(self._source) if is_url(self._source) else None
            return dead or self._unreadable(str(error.strerror))
        message = f"the server of {self._source} limits the requests (429)."
        return RateLimitedError(
            message,
            code="rate_limited",
            not_done="the command stopped before the next frame.",
            next_step="wait, then download the file, and run the command on the file.",
        )

    def _unreadable(self, reason: str) -> ServiceFailedError:
        message = f"the video in {self._source} cannot be read: {reason}."
        step = "check the URL, or download the file, and run the command on the file."
        if not is_url(self._source):
            step = (
                "convert the file first, for example with "
                "`ffmpeg -i <file> -c:v libx264 -crf 16 converted.mp4`, "
                "and run the command on the new file."
            )
        return ServiceFailedError(
            message,
            code="video_not_read",
            not_done="the command stopped before the next frame.",
            next_step=step,
        )

    def _open(self) -> None:
        self._container: InputContainer = _opened(self._source, self._user_agent)
        videos = [
            stream
            for stream in self._container.streams.video
            if not stream.disposition & Disposition.attached_pic
        ]
        if not videos:
            message = f"{self._source} has no video stream."
            raise SetupMissingError(
                message,
                code="no_video",
                not_done="the command wrote no frame.",
                next_step="give a file that has a video. For a file with only sound, "
                "use lmt ask or lmt transcribe.",
            )
        self._stream = max(videos, key=_size)
        # The data of another stream can be far away in the file. To read it
        # between two pictures is a new request to a web server each time.
        for stream in self._container.streams:
            if stream is not self._stream:
                stream.discard = Discard.all
        if self._stream.codec_context is not None:
            self._stream.codec_context.thread_type = "AUTO"
        self._origin = (self._container.start_time or 0) / av.time_base
        self._pictures = self._decoded()

    def _length(self) -> float:
        if self._container.duration is not None:
            return self._container.duration // 1000 / 1000
        ends = [
            (packet.pts + (packet.duration or 0)) * packet.time_base
            for packet in self._container.demux(self._stream)
            if packet.pts is not None
        ]
        if not ends:
            raise self._unreadable(NO_TIMES)
        return int((max(ends) - Fraction(self._origin)) * 1000) / 1000

    def _decoded(self) -> Iterator[Picture]:
        """Decode from the place of the last seek, and skip each damaged part."""
        for packet in self._container.demux(self._stream):
            images: list[av.VideoFrame] = []
            with contextlib.suppress(av.error.InvalidDataError):
                images = packet.decode()
            for image in images:
                if image.time is None:
                    raise self._unreadable(NO_TIMES)
                length = float((image.duration or 0) * image.time_base)
                yield Picture(round(image.time - self._origin, 3), length, image)

    def _seek(self, time: float) -> Picture | None:
        place = (time + self._origin) / float(self._stream.time_base)
        try:
            self._container.seek(int(place), stream=self._stream)
            self._pictures = self._decoded()
            return next(self._pictures, None)
        except av.error.FFmpegError:
            return None

    def _from(self, now: Picture) -> Shot:
        pixel_shape = float(self._stream.sample_aspect_ratio or 1)
        return Shot(now, next(self._pictures, None), pixel_shape)

    def _find(self, time: float) -> Shot:
        for start in [time - margin for margin in MARGINS if time > margin]:
            first = self._seek(start)
            if first is not None and first.time <= time:
                return self._from(first)
        self._container.close()
        self._open()
        first = next(self._pictures, None)
        if first is None:
            reason = "no picture in it can be decoded"
            raise self._unreadable(reason)
        return self._from(first)


def _drawn(shot: Shot, pixels: str) -> av.VideoFrame:
    """Give the picture with square pixels and with no comb lines."""
    image = shot.now.image
    chain = av.filter.Graph()
    steps = [
        chain.add_buffer(
            width=image.width,
            height=image.height,
            format=image.format,
            time_base=image.time_base,
        )
    ]
    if image.interlaced_frame:
        steps.append(chain.add("yadif"))
    steps += [
        chain.add("scale", f"{round(image.width * shot.pixel_shape)}:{image.height}"),
        chain.add("format", pixels),
        chain.add("buffersink"),
    ]
    chain.link_nodes(*steps).configure()
    chain.vpush(image)
    after = shot.after.image if shot.after is not None else image
    if (after.width, after.height) == (image.width, image.height):
        # With the next picture, yadif finds the parts that move.
        chain.vpush(after)
    chain.vpush(None)
    return chain.vpull()


def image_file(shot: Shot, image_format: str) -> ImageFile:
    """Give the picture of a shot as the bytes of a PNG or JPEG file."""
    name, pixels = ENCODERS[image_format]
    image = _drawn(shot, pixels)
    encoder = av.CodecContext.create(name, "w")
    encoder.width, encoder.height = image.width, image.height
    encoder.pix_fmt, encoder.time_base = pixels, image.time_base
    # The best quality of a JPEG image.
    encoder.options = {"qmax": "2"}
    packets = [*encoder.encode(image), *encoder.encode(None)]
    data = b"".join(bytes(packet) for packet in packets)
    return ImageFile(data, image.width, image.height)
