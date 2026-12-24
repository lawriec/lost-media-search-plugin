"""The state folder: pacing across processes, lock files, records and cached files.

Results go to the investigation folder, and state goes here.
The toolkit writes nothing into the plugin folder.
"""

import contextlib
import json
import os
import re
import secrets
import tempfile
import time
from collections.abc import Callable, Generator, Iterator
from contextlib import contextmanager
from pathlib import Path

import platformdirs
from filelock import FileLock, Timeout

from lost_media_toolkit.models.config import HOME_VARIABLE, variable
from lost_media_toolkit.models.errors import SetupMissingError

APP_NAME = "lost-media-toolkit"
LOCK_TIMEOUT = 600
REPLACE_TRIES = 11
REPLACE_WAIT = 0.1
STATE_REMEDY = (
    "set LMT_HOME to a folder that you can write, "
    'for example `export LMT_HOME="$PWD/.lmt"`.'
)
NEXT_PART_SECONDS = 30 * 24 * 3600
KEY = re.compile(r"[0-9a-f]{8}")
KEY_BYTES = 4
UNSAFE_IN_A_NAME = re.compile(r"[^A-Za-z0-9.-]")


def state_dir() -> Path:
    """Give the state folder: LMT_HOME, or else the state folder of the platform."""
    home = variable(HOME_VARIABLE)
    if home is not None:
        return Path(home).expanduser().resolve()
    return Path(platformdirs.user_state_dir(APP_NAME, appauthor=False))


def ensure(*parts: str) -> Path:
    """Make a folder in the state folder if it does not exist, and give its path."""
    folder = state_dir().joinpath(*parts)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        message = f"the state folder {folder} cannot be made: {error.strerror}."
        raise SetupMissingError(
            message,
            not_done="the command did not start.",
            next_step=STATE_REMEDY,
            code="state_not_writable",
        ) from error
    return folder


def check_writable() -> Path:
    """Write and delete a file in the state folder, and give the folder."""
    folder = ensure()
    try:
        with tempfile.NamedTemporaryFile(dir=folder):
            pass
    except OSError as error:
        raise _not_writable(folder, error) from error
    return folder


def safe_name(key: str) -> str:
    """Give a file name for a key such as a host with a port."""
    return UNSAFE_IN_A_NAME.sub("_", key)


def lock(name: str) -> FileLock:
    """Give the lock file of one name. `held` is the usual way to keep it."""
    return FileLock(ensure("locks") / f"{safe_name(name)}.lock", timeout=LOCK_TIMEOUT)


def _not_writable(folder: Path, error: OSError) -> SetupMissingError:
    return SetupMissingError(
        f"the state folder {folder} is not writable: {error.strerror}.",
        not_done="the command did not start.",
        next_step=STATE_REMEDY,
        code="state_not_writable",
    )


@contextmanager
def held(name: str, *, timeout: float | None = None) -> Generator[None]:
    """Keep the lock of one name for a `with` block, across processes.

    `timeout` is the longest wait for the lock, or None for `LOCK_TIMEOUT`.
    """
    limit = LOCK_TIMEOUT if timeout is None else timeout
    file_lock = lock(name)
    try:
        file_lock.acquire(timeout=limit)
    except Timeout as error:
        message = f"the lock {file_lock.lock_file} stayed busy for {limit:g} s."
        raise SetupMissingError(
            message,
            not_done="the command did not send its request.",
            next_step="end the other lmt process that keeps the lock, "
            "or wait and run the command again.",
            code="state_locked",
        ) from error
    except OSError as error:
        raise _not_writable(state_dir(), error) from error
    try:
        yield
    finally:
        file_lock.release()


def pace(
    key: str,
    interval: float,
    *,
    clock: Callable[[], float] = time.time,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Wait until `interval` seconds passed since the last request for `key`.

    Each `lmt` call is a new process, so the time of the last request is in a file.
    """
    path = ensure("pace") / safe_name(key)
    with held(f"pace-{key}"):
        try:
            last = float(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            last = None
        if last is not None:
            wait = last + interval - clock()
            if wait > 0:
                sleep(wait)
        try:
            path.write_text(repr(clock()), encoding="utf-8")
        except OSError as error:
            raise _not_writable(state_dir(), error) from error


def replace(temporary: Path, path: Path) -> None:
    """Put a finished file or folder in its place in one step.

    Windows refuses this while another process has a file of the two open, so the
    function tries again for a short time.
    """
    for _ in range(REPLACE_TRIES - 1):
        try:
            temporary.replace(path)
        except PermissionError:
            time.sleep(REPLACE_WAIT)
        else:
            return
    temporary.replace(path)


def _replace(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    temporary = Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(data)
        replace(temporary, path)
    except BaseException:
        temporary.unlink()
        raise


def write_private(path: Path, text: str) -> None:
    """Write a file that only the user can read, and replace it in one step."""
    _replace(path, text.encode("utf-8"))


def write_json(path: Path, data: object) -> None:
    """Write a record as JSON, with mode 0600."""
    write_private(path, json.dumps(data, ensure_ascii=False, indent=2))


def read_json(path: Path) -> object | None:
    """Read a JSON record, or give None when it is missing or damaged."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write_cache(
    name: str, data: bytes, *, clock: Callable[[], float] = time.time
) -> Path:
    """Keep a file in the cache of the state folder."""
    path = ensure("cache") / safe_name(name)
    _replace(path, data)
    now = clock()
    os.utime(path, (now, now))
    return path


def read_cache(
    name: str, max_age: float, *, clock: Callable[[], float] = time.time
) -> bytes | None:
    """Give a cached file while it is newer than `max_age` seconds, or else None."""
    path = state_dir() / "cache" / safe_name(name)
    try:
        if clock() - path.stat().st_mtime > max_age:
            return None
        return path.read_bytes()
    except OSError:
        return None


def drop_oldest(folder: Path, most_bytes: int) -> None:
    """Delete the oldest files of a folder until it has at most `most_bytes`."""
    total = 0
    for _time, size, path in sorted(_kept(folder), reverse=True):
        total += size
        if total > most_bytes:
            path.unlink(missing_ok=True)


def drop_older(
    folder: Path, max_age: float, *, clock: Callable[[], float] = time.time
) -> None:
    """Delete the files of a folder that are older than `max_age` seconds."""
    for changed, _size, path in _kept(folder):
        if clock() - changed > max_age:
            path.unlink(missing_ok=True)


def keep_next_part(folder_name: str, data: object) -> str:
    """Keep the place of the next part of a list, and give its key.

    The older ones of the same folder go away after 30 days.
    """
    folder = ensure(folder_name)
    drop_older(folder, NEXT_PART_SECONDS)
    key = secrets.token_hex(KEY_BYTES)
    write_json(folder / f"{key}.json", data)
    return key


def next_part(folder_name: str, key: str) -> object | None:
    """Give the place that a key names, or None when there is none."""
    if KEY.fullmatch(key) is None:
        return None
    return read_json(state_dir() / folder_name / f"{key}.json")


def _kept(folder: Path) -> Iterator[tuple[float, int, Path]]:
    """Give the time, the size and the path of each file of a folder.

    Another command can delete a file at the same time.
    """
    for path in folder.glob("*.json"):
        with contextlib.suppress(FileNotFoundError):
            facts = path.stat()
            yield facts.st_mtime, facts.st_size, path
