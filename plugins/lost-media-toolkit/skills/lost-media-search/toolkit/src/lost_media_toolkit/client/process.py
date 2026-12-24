"""The one place of the toolkit that starts a process.

Each call gives a list of arguments and never a shell, and the program reads no input.
A missing program, a failure and a time-out each give a toolkit error,
and each message shows each secret as ***.
"""

import os
import shlex
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import psutil

from lost_media_toolkit.models.config import redact
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    ServiceFailedError,
    SetupMissingError,
)

Args = Sequence[str | os.PathLike[str]]

TAIL_LINES = 3
TAIL_CHARACTERS = 600


@dataclass(frozen=True)
class Completed:
    """A process that ran to its end: its arguments, its exit code and its output."""

    args: tuple[str, ...]
    code: int
    stdout: str
    stderr: str


def _shown(command: Sequence[str]) -> str:
    return redact(shlex.join(command))


def _has_folder(program: str) -> bool:
    return Path(program).name != program


def _find(program: str, cwd: Path | None) -> str | None:
    if _has_folder(program):
        path = (cwd or Path.cwd()) / program
        return str(path.absolute()) if path.is_file() else None
    # Windows looks in the current folder before PATH, unless this variable is set.
    # The current folder can hold downloaded files.
    os.environ.setdefault("NoDefaultCurrentDirectoryInExePath", "1")
    return shutil.which(program)


def _missing(program: str) -> SetupMissingError:
    where = "does not exist" if _has_folder(program) else "is not on PATH"
    return SetupMissingError(
        f"the program '{redact(program)}' {where}.",
        not_done="the program did not start.",
        next_step=f"install {Path(program).name} and put it on PATH, "
        "then run the command again.",
        code="program_missing",
    )


def _command(args: Args, cwd: Path | None) -> tuple[str, ...]:
    if isinstance(args, str | bytes) or not args:
        message = "give the arguments as a list with the program first."
        raise TypeError(message)
    command = [os.fspath(arg) for arg in args]
    program = command[0]
    found = _find(program, cwd)
    if found is None:
        raise _missing(program)
    return (found, *command[1:])


def _environment(env: Mapping[str, str | None] | None) -> dict[str, str]:
    merged = {**os.environ, **(env or {})}
    return {name: value for name, value in merged.items() if value is not None}


def _not_started(command: Sequence[str], error: OSError) -> SetupMissingError:
    return SetupMissingError(
        f"the program '{_shown(command[:1])}' did not start: {error.strerror}.",
        not_done="the program did not start.",
        next_step="install the program again, then run the command again.",
        code="program_not_started",
    )


def _tail(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return redact(" / ".join(lines[-TAIL_LINES:]))[-TAIL_CHARACTERS:]


def _signal(member: psutil.Process, send: Callable[[psutil.Process], None]) -> None:
    try:
        send(member)
    except psutil.Error:
        return


def _tree(pid: int) -> list[psutil.Process]:
    try:
        parent = psutil.Process(pid)
        return [*parent.children(recursive=True), parent]
    except psutil.Error:
        return []


def temporary_folder() -> tempfile.TemporaryDirectory[str]:
    """Make a temporary folder, which goes away after its use."""
    # Windows does not delete a file that a child of the program still has open.
    try:
        return tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    except OSError as error:
        message = f"the folder for temporary files cannot be written: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="the command did not start its work.",
            next_step="correct the set-up: set TMPDIR to a folder that you can write.",
            code="not_writable",
        ) from error


def _text(output: Path) -> str:
    # A child can still write, so the read stops at the size of this moment.
    with output.open("rb") as file:
        data = file.read(output.stat().st_size)
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n")


def _wait(
    child: subprocess.Popen[bytes], command: Sequence[str], timeout: float
) -> None:
    with child:
        try:
            child.wait(timeout)
        except subprocess.TimeoutExpired as error:
            for member in _tree(child.pid):
                _signal(member, psutil.Process.kill)
            child.kill()
            message = f"'{_shown(command)}' did not end in {timeout:g} s."
            raise ServiceFailedError(
                message,
                not_done="the program was stopped before its end.",
                next_step="run the command again later. "
                "A slow network or a large file can need more time.",
                code="program_timeout",
            ) from error


def run(
    args: Args,
    *,
    timeout: float,
    cwd: Path | None = None,
    env: Mapping[str, str | None] | None = None,
    allow: Collection[int] = (),
) -> Completed:
    """Run a program to its end, and give its output as text.

    The first argument is a program on PATH or a path to a program.
    `env` adds variables to the environment of this process.
    An exit code that is not 0 and not in `allow` is a failure.
    """
    command = _command(args, cwd)
    # A process that left the tree can keep a pipe open for a long time, and then
    # the read of the pipe does not end. A file has no such wait.
    with temporary_folder() as folder:
        out, err = Path(folder, "stdout"), Path(folder, "stderr")
        with out.open("wb") as out_sink, err.open("wb") as err_sink:
            try:
                child = subprocess.Popen(
                    command,
                    stdin=subprocess.DEVNULL,
                    stdout=out_sink,
                    stderr=err_sink,
                    cwd=cwd,
                    env=_environment(env),
                )
            except OSError as error:
                raise _not_started(command, error) from error
            _wait(child, command, timeout)
        stdout, stderr = _text(out), _text(err)
    if child.returncode != 0 and child.returncode not in allow:
        message = (
            f"'{_shown(command)}' stopped with exit code {child.returncode}: "
            f"{_tail(stderr) or _tail(stdout)}"
        )
        raise ServiceFailedError(
            message,
            not_done="the program did not complete its work.",
            next_step="correct the cause that the message gives, "
            "then run the command again.",
            code="program_failed",
        )
    return Completed(command, child.returncode, stdout, stderr)
