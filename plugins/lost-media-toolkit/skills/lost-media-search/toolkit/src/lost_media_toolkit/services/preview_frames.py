"""The preview frames of the items of the Internet Archive, on one sheet for each item.

The Internet Archive makes small frames of a video, and the name of each one ends with
its time in seconds. It gives all of them in one zip file, so a sheet needs only a
request for the data of the item and one for the zip file.
"""

import lzma
import re
import shlex
import zipfile
import zlib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, NoReturn
from urllib.parse import unquote, urlsplit

import numpy as np

from lost_media_toolkit.client import contact_sheet, files, http, terminal
from lost_media_toolkit.models.codes import InputCode
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    ServiceFailedError,
    ToolkitError,
    no_usable_input,
)
from lost_media_toolkit.models.results import count_text
from lost_media_toolkit.models.timestamps import clock

SITE = "https://archive.org"
HOSTS = ("archive.org", "www.archive.org")
PAGES = ("details", "download", "embed", "metadata")
IDENTIFIER = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*")
FRAME = re.compile(r"[^/]+\.thumbs/(?P<video>.+)_(?P<at>[0-9]+)\.jpg")
FORMAT = "Thumbnail"
NOT_DONE = "the command made no sheet."
CHECK_ITEM = (
    f"check the identifiers. The page of an item is {SITE}/details/<identifier>."
)
SMALLER_ITEM = "give an item with fewer frames, or watch the item on its page."
MOST_FRAMES = 300
MEGABYTE = 10**6
MOST_IN_ITEM = 500 * MEGABYTE
MOST_IN_FRAME = 10 * MEGABYTE
# A damaged zip file can give each of these errors, by the place of the damage.
DAMAGED = (
    KeyError,
    EOFError,
    OSError,
    RuntimeError,
    ValueError,
    lzma.LZMAError,
    zipfile.BadZipFile,
    zlib.error,
)


@dataclass(frozen=True)
class Job:
    """The items that the user named, and the form and the place of their sheets.

    `limit` is the most frames on a sheet. `out` is the file of the sheet, or the
    folder when there are several items.
    """

    items: tuple[str, ...]
    columns: int
    limit: int
    out: Path | None


@dataclass(frozen=True)
class Frame:
    """One preview frame of an item: its file, its video and its time in seconds."""

    name: str
    video: str
    at: int
    size: int


@dataclass(frozen=True)
class Video:
    """A video on a sheet, with the number that its frames have there."""

    number: int
    name: str


@dataclass(frozen=True)
class Sheet:
    """A sheet in a file.

    `frame_count` is the number of frames on it, and `of` the number that the item has.
    """

    item: str
    frame_count: int
    of: int
    videos: list[Video]
    path: Path


@dataclass(frozen=True)
class Skipped:
    """An item that gave no sheet, and the reason."""

    item: str
    reason: str


@dataclass
class Made:
    """The sheets, the items with no frames, and the items that the command skipped.

    `problem` is the code of the service when it failed for one of these items.
    """

    sheets: list[Sheet] = field(default_factory=list)
    no_frames: list[str] = field(default_factory=list)
    skipped: list[Skipped] = field(default_factory=list)
    problem: str | None = None

    def heading(self) -> str:
        """Give the number of sheets, and the items that have none."""
        count = count_text(len(self.sheets), "sheet")
        none = [f"{item} has no preview frames." for item in self.no_frames]
        skipped = [f"Skipped {each.item}: {each.reason}" for each in self.skipped]
        return "\n".join([*none, *skipped, f"{count}{':' if self.sheets else '.'}"])

    def lines(self) -> list[str]:
        """Give a line for each sheet, and then the videos of a sheet with more."""
        sheets = [
            f"{sheet.item}: {sheet.frame_count} of {sheet.of} frames: {sheet.path}"
            for sheet in self.sheets
        ]
        videos = [
            f"#{video.number} of {sheet.item}: {video.name}"
            for sheet in self.sheets
            if len(sheet.videos) > 1
            for video in sheet.videos
        ]
        return sheets + videos

    def text(self) -> str:
        """Give the plain text of the result."""
        return "\n".join([self.heading(), *self.lines()])

    def paths(self) -> list[Path]:
        """Give the files of the sheets."""
        return [sheet.path for sheet in self.sheets]

    def data(self) -> dict[str, object]:
        """Give the fields of the JSON result."""
        sheets = [{**asdict(sheet), "path": str(sheet.path)} for sheet in self.sheets]
        skipped = [asdict(each) for each in self.skipped]
        return {"sheets": sheets, "no_frames": self.no_frames, "skipped": skipped}


class _UnusableError(InvalidInputError):
    """An item that can give no sheet. Each other wrong input stops the command."""

    def __init__(self, reason: str, code: InputCode = "invalid_input") -> None:
        """Keep the reason, and the next step for it."""
        step = SMALLER_ITEM if code == "too_large" else CHECK_ITEM
        super().__init__(reason, not_done=NOT_DONE, next_step=step, code=code)


def _not_an_item(text: str) -> NoReturn:
    message = f"{text} is not an item of the Internet Archive."
    raise InvalidInputError(
        message,
        not_done=NOT_DONE,
        next_step="give the identifier of an item, such as DuckandC1951, or its "
        f"address, such as {SITE}/details/DuckandC1951.",
        code="invalid_input",
    )


def identifier(text: str) -> str:
    """Give the identifier of an item from the identifier itself or from an address."""
    name = text
    if "/" in text:
        try:
            address = urlsplit(text if "://" in text else f"https://{text}")
        except ValueError:
            _not_an_item(text)
        page, _, rest = address.path.lstrip("/").partition("/")
        if address.netloc.lower() not in HOSTS or page not in PAGES:
            _not_an_item(text)
        name = unquote(rest.partition("/")[0])
    if not IDENTIFIER.fullmatch(name):
        _not_an_item(text)
    return name


def _bad_answer(message: str) -> ServiceFailedError:
    return ServiceFailedError(
        message, not_done=NOT_DONE, next_step="try again later.", code="bad_answer"
    )


def _frames(client: http.Client, item: str) -> list[Frame]:
    """Give the preview frames of an item, by video and by time."""
    data: Any = http.json_body(client.get(f"{SITE}/metadata/{item}"))
    if data == {}:
        reason = "the Internet Archive has no item with this identifier."
        raise _UnusableError(reason)
    message = f"archive.org gave no list of files for {item}."
    if not isinstance(data, dict):
        raise _bad_answer(message)
    if data.get("is_dark"):
        reason = "the Internet Archive removed the item from the public."
        raise _UnusableError(reason)
    if not isinstance(data.get("files"), list):
        raise _bad_answer(message)
    rows = [
        (row, found)
        for row in data["files"]
        if isinstance(row, dict)
        and row.get("format") == FORMAT
        and (found := FRAME.fullmatch(str(row.get("name"))))
    ]
    public = [
        Frame(
            row["name"],
            str(row.get("original") or found["video"]),
            int(found["at"]),
            int(size) if (size := str(row.get("size"))).isdecimal() else 0,
        )
        for row, found in rows
        if row.get("private") != "true"
    ]
    if rows and not public:
        reason = "the Internet Archive does not give its frames to the public."
        raise _UnusableError(reason)
    size = sum(frame.size for frame in public)
    if size > MOST_IN_ITEM:
        reason = (
            f"its {len(public)} frames have {size} bytes, and the most is "
            f"{MOST_IN_ITEM} bytes."
        )
        raise _UnusableError(reason, "too_large")
    return sorted(public, key=lambda frame: (frame.video, frame.at))


def _selected(frames: list[Frame], limit: int) -> list[Frame]:
    """Give at most `limit` frames at equal distances, with the first and the last."""
    if len(frames) <= limit:
        return frames
    step = (len(frames) - 1) / (limit - 1)
    return [frames[round(place * step)] for place in range(limit)]


def _picture(archive: zipfile.ZipFile, name: str, columns: int) -> np.ndarray | None:
    """Give the picture of one file of the zip file, or None when it is damaged."""
    try:
        with archive.open(name) as file:
            data = file.read(MOST_IN_FRAME)
    except DAMAGED:
        return None
    return contact_sheet.picture(data, columns)


def _pictures(
    client: http.Client, item: str, frames: list[Frame], job: Job, out: Path | None
) -> list[np.ndarray | None]:
    """Get the zip file with all frames of an item, and give the picture of each one.

    The command reads the pictures in the memory and never writes one to the path in
    the zip file, because such a path can lead to another folder.
    """
    with files.part_file(out) as path:
        client.download(
            f"{SITE}/compress/{item}/formats={FORMAT.upper()}", path, most=MOST_IN_ITEM
        )
        try:
            with zipfile.ZipFile(path) as archive:
                return [_picture(archive, frame.name, job.columns) for frame in frames]
        except DAMAGED as error:
            message = f"archive.org gave a damaged zip file for {item}."
            raise _bad_answer(message) from error


def _tell_missing(item: str, *, damaged: int, videos: int, limit: int) -> None:
    if damaged:
        terminal.warn(
            f"{damaged} of the frames of {item} cannot be read: the sheet has a grey "
            "field for each of them."
        )
    if videos:
        terminal.warn(
            f"{videos} of the videos of {item} have no frame on the sheet, because "
            f"--limit is {limit}."
        )


def _sheet(client: http.Client, item: str, job: Job, out: Path | None) -> Sheet | None:
    """Make the sheet of an item, or give None when the item has no frames."""
    frames = _frames(client, item)
    if not frames:
        return None
    selected = _selected(frames, job.limit)
    pictures = _pictures(client, item, selected, job, out)
    damaged = sum(picture is None for picture in pictures)
    if damaged == len(pictures):
        message = f"none of the frames of {item} can be read."
        raise _bad_answer(message)
    names = dict.fromkeys(frame.video for frame in selected)
    videos = {name: Video(number, name) for number, name in enumerate(names, start=1)}
    several = {frame.video for frame in frames}
    cells = [
        contact_sheet.Cell(
            picture,
            (clock(frame.at), f"#{videos[frame.video].number}")
            if len(several) > 1
            else (clock(frame.at),),
        )
        for frame, picture in zip(selected, pictures, strict=True)
    ]
    image = contact_sheet.draw(item, cells, job.columns)
    path = files.write_result("sheet", item, "png", image, out=out)
    left = len(several) - len(videos)
    _tell_missing(item, damaged=damaged, videos=left, limit=job.limit)
    count = len(selected) - damaged
    return Sheet(item, count, len(frames), list(videos.values()), path)


def _nothing(made: Made, errors: list[ToolkitError]) -> ToolkitError:
    """Give the error of a command that could use no item."""
    reasons = " ".join(f"{each.item}: {each.reason}" for each in made.skipped)
    message = f"no item gives a sheet. {reasons}"
    error = no_usable_input(message, errors, not_done=NOT_DONE)
    error.partial = Partial(made.data())
    return error


def _stop(error: ToolkitError, made: Made, left: list[str], out: Path | None) -> None:
    """Add the complete sheets and the other items to an error that stops the work.

    `out` is the file of the next sheet in the folder of --out, or None.
    """
    rest = " ".join(left)
    if out is not None and len(left) == 1:
        # With one item, --out is a file and not the folder.
        rest += f" --out {shlex.quote(str(out))}"
    error.continue_with(
        f"run the command with the same options for the other items: {rest}"
    )
    error.partial = Partial(made.data(), made.paths(), made.text())


def make(job: Job) -> Made:
    """Make a sheet for each item, and go on after an item that gives none.

    An error that stops the work holds the sheets that are complete.
    """
    items = list(dict.fromkeys(identifier(item) for item in job.items))
    several = len(items) > 1
    files.check_out(job.out, folder=several)
    made = Made()
    errors: list[ToolkitError] = []
    with http.Client() as client:
        for place, item in enumerate(items):
            if several:
                terminal.progress(f"item {place + 1} of {len(items)}: {item}")
            out = job.out / f"{item}.png" if job.out and several else job.out
            try:
                sheet = _sheet(client, item, job, out)
            except (_UnusableError, ServiceFailedError) as error:
                errors.append(error)
                made.skipped.append(Skipped(item, error.message))
            except ToolkitError as error:
                _stop(error, made, items[place:], out if several else None)
                raise
            else:
                if sheet is None:
                    made.no_frames.append(item)
                else:
                    made.sheets.append(sheet)
    if not made.sheets and not made.no_frames:
        raise _nothing(made, errors)
    made.problem = next(
        (each.code for each in errors if isinstance(each, ServiceFailedError)), None
    )
    if made.problem is not None:
        terminal.warn(
            "the Internet Archive failed for one or more of the skipped items. Run the "
            "command for them again."
        )
    return made
