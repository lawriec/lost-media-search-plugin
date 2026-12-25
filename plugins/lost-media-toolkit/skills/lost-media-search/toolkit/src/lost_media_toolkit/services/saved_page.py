"""The text, the title and the links of web pages that are in files."""

import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from email import message_from_bytes
from pathlib import Path

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.errors import InvalidInputError, Partial
from lost_media_toolkit.services import html_page, pages

COMMAND = "text"
NOT_DONE = "the command wrote no text."
# A larger file is no page, and its links and texts could fill the memory.
MOST_SIZE = 20_000_000
HTML = re.compile(
    r"<(?:!doctype\s+html|/?(?:html|head|title|body|frameset|table|center|font|div|p|br"
    r"|h[1-6]|pre)\b[^<]*>|a\s+(?:href|name)\s*=)",
    re.IGNORECASE,
)
HEAD = 4096
UNKNOWN_TYPE = "application/octet-stream"
WEB_ARCHIVE = b"bplist"
# chardet can take a small gzip file for text in UTF-16.
GZIP = b"\x1f\x8b\x08"


@dataclass(frozen=True)
class SavedPage:
    """One page, with the file of its text. `frames` has the address of each frame."""

    file: str
    title: str
    charset: str
    characters: int
    link_count: int
    frames: list[str]
    path: Path


@dataclass(frozen=True)
class Skipped:
    """A file that has no text to give, and the reason."""

    file: str
    reason: str


@dataclass
class Texts:
    """The pages, and the files that the command did not use."""

    pages: list[SavedPage] = field(default_factory=list)
    skipped: list[Skipped] = field(default_factory=list)

    def data(self) -> dict[str, object]:
        """Give the fields of the JSON result."""
        pages = [{**asdict(page), "path": str(page.path)} for page in self.pages]
        return {"pages": pages, "skipped": [asdict(each) for each in self.skipped]}


def _refusal(body: bytes, charset: str | None) -> str | None:
    """Give the reason why a file is no page, or None.

    With a charset of the user, a file of no known type is a text.
    """
    if not body.strip():
        return "the file is empty."
    whole = "Save the page again as HTML."
    if body.startswith(WEB_ARCHIVE):
        return f"the file is a web archive of Safari. {whole}"
    if message_from_bytes(body[:HEAD]).get_content_type() == "multipart/related":
        return f"the file is MHTML, with a page and its pictures. {whole}"
    if body.startswith(GZIP):
        return "the file is packed with gzip. Unpack it, or use `curl --compressed`."
    kind = pages.binary_type(body)
    if charset is not None and kind == UNKNOWN_TYPE:
        return None
    return kind and f"the file is not text, but {kind}."


def _file_text(page: html_page.Page) -> str:
    parts = [page.title]
    if page.frames:
        head = "The text of these frames of the page is not in this file:"
        parts.append("\n".join([head, *page.frames]))
    if page.text:
        parts.append(page.text)
    links = [f"{address}  {name}".rstrip() for address, name in page.links.items()]
    return "\n\n".join([*parts, "\n".join(["Links:", *links])])


def _convert(
    source: Path, body: bytes, charset: str | None, out: Path | None
) -> SavedPage:
    text, used = (
        pages.decode(body, None) if charset is None else pages.decode_as(body, charset)
    )
    if pages.damaged(text) > pages.MOST_DAMAGED:
        terminal.warn(
            f"many characters of {source} are damaged in the charset {used}. "
            "Give --charset with the charset of its language."
        )
    if HTML.search(text):
        page = html_page.read(text)
        content = _file_text(page)
    else:
        content = pages.plain_text(text)
        page = html_page.Page("", content, {}, [])
    data = file_text(f"{content}\n")
    return SavedPage(
        file=str(source),
        title=page.title,
        charset=used,
        characters=len(page.text),
        link_count=len(page.links),
        frames=page.frames,
        path=files.write_result(COMMAND, source.name, "txt", data, out=out),
    )


def _places(sources: Sequence[Path], folder: Path) -> list[Path]:
    """Give a path in the folder for each text, and never the path of a source."""
    # Windows and macOS see no difference between `A.html` and `a.html`.
    taken = {str(source.resolve()).casefold() for source in sources}
    places = []
    for source in sources:
        place, number = folder / f"{source.name}.txt", 2
        while (key := str(place.resolve()).casefold()) in taken:
            place = folder / f"{source.name}-{number}.txt"
            number += 1
        taken.add(key)
        places.append(place)
    return places


def _check(sources: Sequence[Path], out: Path | None, charset: str | None) -> None:
    """Stop before the work for a wrong charset, a wrong file or a wrong place."""
    if charset is not None and not pages.is_charset(charset):
        message = f"there is no charset with the name '{charset}'."
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step="give a name such as windows-1252, windows-1251, koi8-r, "
            "shift_jis or euc-jp.",
            code="invalid_input",
        )
    for source in sources:
        files.require_file(source, not_done=NOT_DONE)
        size = source.stat().st_size
        if size > MOST_SIZE:
            message = f"{source} has {size} bytes, and the limit is {MOST_SIZE} bytes."
            raise InvalidInputError(
                message,
                not_done=NOT_DONE,
                next_step="give only pages.",
                code="too_large",
            )
    several = len(sources) > 1
    if out is not None and not several and out.exists() and out.samefile(sources[0]):
        message = f"--out names the page itself: {out}."
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step="give --out with another path.",
            code="invalid_input",
        )
    files.check_out(out, folder=several)


def convert(
    sources: Sequence[Path], *, out: Path | None = None, charset: str | None = None
) -> Texts:
    """Write the text of each page to a file.

    `out` is the text file of one page, or the folder for more pages. A file that is
    no page does not stop the others.
    """
    _check(sources, out, charset)
    places: list[Path] | list[None] = [None] * len(sources)
    if out is not None:
        places = [out] if len(sources) == 1 else _places(sources, out)
    result = Texts()
    for source, place in zip(sources, places, strict=True):
        body = source.read_bytes()
        reason = _refusal(body, charset)
        if reason is not None:
            result.skipped.append(Skipped(str(source), reason))
            continue
        try:
            result.pages.append(_convert(source, body, charset, place))
        except InvalidInputError as error:
            paths = [page.path for page in result.pages]
            done = "\n".join(["These texts are complete:", *map(str, paths)])
            error.partial = Partial(result.data(), paths, done if paths else "")
            raise
    if not result.pages:
        reasons = " ".join(f"{each.file}: {each.reason}" for each in result.skipped)
        message = f"no file is a page. {reasons}"
        raise InvalidInputError(
            message,
            not_done=NOT_DONE,
            next_step="give a page that is saved as HTML, or a text file.",
            code="unsupported_format",
        )
    if any(page.frames for page in result.pages):
        terminal.warn(
            "a page has frames, and their text is not in its file. Get each address of "
            "frames with `lmt archive get <address> --text`. A relative address starts "
            "at the address of the page."
        )
    return result
