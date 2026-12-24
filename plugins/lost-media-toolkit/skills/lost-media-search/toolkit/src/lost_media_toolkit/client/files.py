"""The investigation folder, and the result files that commands write in it."""

import hashlib
import os
import unicodedata
import uuid
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from lost_media_toolkit.client import state
from lost_media_toolkit.models.clean_text import clean
from lost_media_toolkit.models.errors import InvalidInputError

ENTRY_FILE = "INVESTIGATION.md"
RESULT_FOLDER = "files"
MAX_SLUG = 60
MAX_SLUG_BYTES = 120
RESERVED_NAMES = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"{port}{number}" for port in ("com", "lpt") for number in range(1, 10)}
)

_selected: list[Path] = []


def now() -> datetime:
    """Give the local time, for the names of result files."""
    return datetime.now().astimezone()


def _is_file(path: Path, *, or_pipe: bool = False) -> bool:
    """Tell if a file is there, also when the system does not permit the question."""
    try:
        return path.is_file() or (or_pipe and path.is_fifo())
    except OSError:
        return False


@contextmanager
def selected(folder: Path | None) -> Generator[None]:
    """Make `folder` the investigation folder for a `with` block, when there is one.

    Each function of this module that looks for the current investigation then gives
    this folder, so a service does not have to know the option --investigation.
    """
    if folder is None:
        yield
        return
    _selected.append(folder)
    try:
        yield
    finally:
        _selected.pop()


def find_investigation(start: Path | None = None) -> Path | None:
    """Give the nearest folder upward that holds INVESTIGATION.md, or None.

    With no start folder, the function gives the folder of `selected`, or else it
    starts in the current folder.
    """
    if start is None and _selected:
        return _selected[-1]
    first = (start or Path.cwd()).resolve()
    return next(
        (each for each in (first, *first.parents) if _is_file(each / ENTRY_FILE)),
        None,
    )


def investigation_folder(start: Path | None = None) -> Path:
    """Give the investigation folder, or else the start folder."""
    return find_investigation(start) or (start or Path.cwd()).resolve()


def require_investigation(folder: Path | None, *, not_done: str) -> Path:
    """Give the investigation in `folder`, or the current one, or stop the command."""
    if folder is None:
        found = find_investigation()
        message = "the current folder is not in an investigation folder: "
        message += f"no folder upward has the file {ENTRY_FILE}."
    else:
        found = folder.resolve() if _is_file(folder / ENTRY_FILE) else None
        message = f"{folder} is no investigation folder: it has no {ENTRY_FILE}."
    if found is None:
        raise InvalidInputError(
            message,
            not_done=not_done,
            next_step="run the command in the investigation folder, or give "
            "`--investigation DIR`. `lmt init <name>` makes a new folder.",
            code="no_investigation",
        )
    return found


def changed(path: Path) -> datetime:
    """Give the time in UTC of the last change of a file."""
    return datetime.fromtimestamp(path.stat().st_mtime, UTC)


def lock_name(kind: str, path: Path) -> str:
    """Give the name of the lock of one file, such as the ledger of a folder."""
    return f"{kind}-{hashlib.sha256(os.fsencode(path)).hexdigest()[:32]}"


def append_line(path: Path, line: bytes) -> None:
    """Add one line at the end of a file in one write. The caller keeps its lock."""
    with path.open("a+b") as file:
        # An editor can remove the end of the last line.
        file.seek(max(0, file.tell() - 1))
        start = b"" if file.read() in {b"", b"\n"} else b"\n"
        file.write(start + line + b"\n")


def _kept(char: str) -> bool:
    return char.isalnum() or unicodedata.category(char).startswith("M")


def slugify(text: str) -> str:
    """Give a short name for a file: letters and digits of each script, and hyphens.

    The name has at most 60 characters and 120 bytes, and it is never a name
    that Windows reserves for a device.
    """
    words = "".join(char if _kept(char) else " " for char in text.lower()).split()
    slug = "-".join(words)[:MAX_SLUG]
    slug = slug.encode()[:MAX_SLUG_BYTES].decode(errors="ignore").strip("-")
    return f"{slug}-1" if slug in RESERVED_NAMES else slug


def require_file(
    path: Path,
    *,
    not_done: str,
    next_step: str = "check the path of the file.",
    or_pipe: bool = False,
) -> None:
    """Stop when the user names a path that is no file, or a file that is locked.

    `or_pipe` also permits a pipe, for a command that reads its file only one time.
    """
    if not _is_file(path, or_pipe=or_pipe):
        message = f"there is no file {path}."
    elif not os.access(path, os.R_OK):
        message = f"you do not have the permission to read the file {path}."
    else:
        return
    raise InvalidInputError(
        message, not_done=not_done, next_step=next_step, code="no_file"
    )


def result_path(
    command: str,
    subject: str,
    extension: str,
    *,
    out: Path | None = None,
    investigation: Path | None = None,
) -> Path:
    """Give a new path for a result file, and make its folder.

    The path is `out` when the user gave it, or else
    `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<extension>`.
    `investigation` is the folder of --investigation, or None for the nearest one.
    A default path never names a file that exists: the function makes the file
    empty, so that another process gets another name. The name holds no secret of the
    subject.
    """
    if out is not None:
        path = out.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    folder = (investigation or investigation_folder()) / RESULT_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    parts = [now().strftime("%Y%m%d-%H%M%S"), slugify(command), slugify(clean(subject))]
    stem = "-".join(part for part in parts if part)
    path = folder / f"{stem}.{extension}"
    number = 2
    while True:
        try:
            path.open("x").close()
        except FileExistsError:
            path = folder / f"{stem}-{number}.{extension}"
            number += 1
        else:
            return path


@contextmanager
def part_file(
    out: Path | None = None, *, not_done: str = "the result is not saved."
) -> Generator[Path]:
    """Give a hidden file next to the result, for the bytes that arrive in parts.

    The folder is the one of `out`, or else the one for the result files. The file
    is gone at the end, so a command that stops leaves no file that looks complete.
    A folder that cannot be written stops the command.
    """
    folder = (
        investigation_folder() / RESULT_FOLDER if out is None else out.resolve().parent
    )
    temporary = folder.resolve() / f".{uuid.uuid4().hex}.part"
    try:
        temporary.parent.mkdir(parents=True, exist_ok=True)
        try:
            yield temporary
        finally:
            temporary.unlink(missing_ok=True)
    except OSError as error:
        message = f"a file in {folder} cannot be written: {error.strerror}."
        raise InvalidInputError(
            message,
            code="not_writable",
            not_done=not_done,
            next_step="run the command from a folder that you can write."
            if out is None
            else "give --out with a path that you can write.",
        ) from error


def check_out(out: Path | None, *, folder: bool = False) -> None:
    """Stop before the work when the result file cannot be written.

    `out` is the file of --out, or the folder of the result files with `folder`. With
    None, the function tests the folder of the usual result files. It makes the
    folder, so that no request goes out for a result that has no place. It also opens
    the file itself, because the system can refuse only its name.
    """
    file = out / "result" if out is not None and folder else out
    with part_file(file, not_done="the command did not start its work.") as temporary:
        temporary.touch()
        if file is not None and not folder:
            is_new = not file.exists()
            file.open("ab").close()
            if is_new:
                file.unlink()


def write_result(
    command: str, subject: str, extension: str, data: bytes, *, out: Path | None = None
) -> Path:
    """Write a result file at the path of `result_path`, and give the path.

    The data goes to a hidden `.part` file first, so a command that stops leaves
    no file that looks complete.
    """
    with part_file(out) as temporary:
        temporary.write_bytes(data)
        path = result_path(command, subject, extension, out=out)
        state.replace(temporary, path)
    return path
