"""The one place that starts a process: a list of arguments, a time limit, errors."""

import errno
import os
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import psutil
import pytest
from lost_media_toolkit.client import process
from lost_media_toolkit.models.errors import ServiceFailedError, SetupMissingError

PYTHON = sys.executable
QUICK = 10


def test_run_gives_the_output_of_a_program_that_ends() -> None:
    """The caller gets stdout, stderr and the exit code as text."""
    done = process.run(
        [PYTHON, "-c", "import sys; print('out'); print('err', file=sys.stderr)"],
        timeout=30,
    )

    assert done.code == 0
    assert done.stdout == "out\n"
    assert done.stderr == "err\n"
    assert done.args[0] == PYTHON


def test_run_finds_a_program_on_path_and_gives_its_full_path() -> None:
    """The process gets the full path, so that each platform starts the same file."""
    done = process.run([Path(PYTHON).name, "-c", "pass"], timeout=30)

    assert Path(done.args[0]).is_absolute()


def test_a_program_in_the_current_folder_does_not_start(tmp_path: Path) -> None:
    """Windows looks there first, and an investigation folder can hold downloads."""
    program = tmp_path / "lmt-downloaded.bat"
    program.write_text("echo bad\n", encoding="utf-8")
    program.chmod(0o755)

    with pytest.raises(SetupMissingError) as caught:
        process.run(["lmt-downloaded.bat"], timeout=30)

    assert caught.value.code == "program_missing"


def test_a_program_that_is_not_on_path_gives_a_set_up_error() -> None:
    """The error names the program, and the exit code is the one for set-up."""
    with pytest.raises(SetupMissingError) as caught:
        process.run(["lmt-no-such-program", "--version"], timeout=30)

    assert caught.value.code == "program_missing"
    assert "lmt-no-such-program" in caught.value.message
    assert "PATH" in caught.value.next_step


def test_a_path_to_a_file_that_does_not_exist_gives_a_set_up_error(
    tmp_path: Path,
) -> None:
    """A full path is used as it is, with no search on PATH."""
    with pytest.raises(SetupMissingError) as caught:
        process.run([tmp_path / "ffmpeg"], timeout=30)

    assert caught.value.code == "program_missing"
    assert str(tmp_path / "ffmpeg") in caught.value.message


def test_a_program_that_cannot_start_gives_a_set_up_error(tmp_path: Path) -> None:
    """A file with no permission to run gives the reason of the system."""
    program = tmp_path / "tool"
    program.write_text("not a program", encoding="utf-8")

    with pytest.raises(SetupMissingError) as caught:
        process.run([program], timeout=30)

    assert caught.value.code == "program_not_started"


def test_a_large_output_on_stdout_and_stderr_is_complete() -> None:
    """A program does not wait for the reader of its output."""
    size = 1_000_000
    script = f"import sys; print('o' * {size}); print('e' * {size}, file=sys.stderr)"

    done = process.run([PYTHON, "-c", script], timeout=30)

    assert done.stdout == "o" * size + "\n"
    assert done.stderr == "e" * size + "\n"


def test_the_output_has_one_form_of_line_end_and_no_bad_byte() -> None:
    """A program on Windows writes CR LF, and a program can write another charset."""
    script = r"import sys; sys.stdout.buffer.write(b'one\r\ntwo \xe9\n')"

    done = process.run([PYTHON, "-c", script], timeout=30)

    assert done.stdout == "one\ntwo \ufffd\n"


def test_a_child_that_continues_does_not_hold_the_result(tmp_path: Path) -> None:
    """The child has the output of its parent, and the parent ended."""
    marker = tmp_path / "child"
    script = (
        "import subprocess, sys; "
        "child = subprocess.Popen("
        "[sys.executable, '-c', 'import time; time.sleep(30)']); "
        f"open({str(marker)!r}, 'w').write(str(child.pid)); print('done')"
    )

    start = time.monotonic()
    done = process.run([PYTHON, "-c", script], timeout=20)

    assert time.monotonic() - start < QUICK
    assert done.stdout == "done\n"
    kill_child(marker)


def test_a_child_that_still_writes_does_not_damage_the_output(tmp_path: Path) -> None:
    """The child and the reader do not share one position in the output."""
    marker = tmp_path / "child"
    child = "for _ in range(10**6): print('c' * 50, flush=True)"
    script = (
        "import subprocess, sys; print('HEAD' + 'x' * 300_000, flush=True); "
        f"child = subprocess.Popen([sys.executable, '-c', {child!r}]); "
        f"open({str(marker)!r}, 'w').write(str(child.pid)); sys.stdin.read()"
    )

    try:
        outputs = [process.run([PYTHON, "-c", script], timeout=20).stdout]
        kill_child(marker)
        outputs += [process.run([PYTHON, "-c", script], timeout=20).stdout]
    finally:
        kill_child(marker)

    assert all(output.startswith("HEAD" + "x" * 300_000) for output in outputs)


def test_with_no_temporary_folder_the_error_tells_what_to_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The output goes to a temporary file, and a sandbox can refuse each folder."""

    def refuse() -> str:
        raise FileNotFoundError(errno.ENOENT, "No usable temporary directory found")

    monkeypatch.setattr(tempfile, "gettempdir", refuse)

    with pytest.raises(SetupMissingError) as caught:
        process.run([PYTHON, "-c", "pass"], timeout=30)

    assert caught.value.code == "no_temporary_folder"
    assert "TMPDIR" in caught.value.next_step


def test_a_program_that_fails_gives_the_end_of_its_error_output() -> None:
    """The message holds the exit code and the last lines that the program wrote."""
    script = (
        "import sys; print('line 1', file=sys.stderr); "
        "print('ERROR: the video is private', file=sys.stderr); sys.exit(3)"
    )

    with pytest.raises(ServiceFailedError) as caught:
        process.run([PYTHON, "-c", script], timeout=30)

    error = caught.value
    assert error.code == "program_failed"
    assert "exit code 3" in error.message
    assert error.message.endswith("line 1 / ERROR: the video is private")
    assert "\n" not in error.message


def test_a_program_that_fails_with_no_error_output_gives_its_output() -> None:
    """Some programs write their errors on stdout."""
    script = "import sys; print('bad input'); sys.exit(1)"

    with pytest.raises(ServiceFailedError) as caught:
        process.run([PYTHON, "-c", script], timeout=30)

    assert caught.value.message.endswith("bad input")


def test_an_exit_code_that_the_caller_allows_is_not_an_error() -> None:
    """A program can give a code that is not 0 for a result that is not a failure."""
    done = process.run([PYTHON, "-c", "raise SystemExit(1)"], timeout=30, allow=(1,))

    assert done.code == 1


def kill_child(marker: Path) -> None:
    """Kill the process that a test left, with the pid in the marker."""
    try:
        psutil.Process(int(marker.read_text(encoding="utf-8"))).kill()
    except psutil.NoSuchProcess:
        return


def wait_for(condition: Callable[[], bool]) -> bool:
    """Wait up to 10 s for a condition."""
    end = time.monotonic() + 10
    while time.monotonic() < end:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


def ended(pid: int) -> bool:
    """Tell if no process has this pid, or if only its record stays."""
    try:
        return psutil.Process(pid).status() == psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return True


def test_a_program_that_runs_too_long_is_stopped(tmp_path: Path) -> None:
    """The time limit stops the program and each process that it started."""
    marker = tmp_path / "grandchild"
    script = (
        "import subprocess, sys, time; "
        "child = subprocess.Popen("
        "[sys.executable, '-c', 'import time; time.sleep(60)']); "
        f"open({str(marker)!r}, 'w').write(str(child.pid)); time.sleep(60)"
    )

    with pytest.raises(ServiceFailedError) as caught:
        process.run([PYTHON, "-c", script], timeout=2)

    assert caught.value.code == "program_timeout"
    assert "2 s" in caught.value.message
    grandchild = int(marker.read_text(encoding="utf-8"))
    assert wait_for(lambda: ended(grandchild))


def test_each_secret_is_masked_in_each_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A proxy password in the arguments or in the output does not show."""
    monkeypatch.setenv("LMT_PROXY_JP", "socks5://user:pa55word@host:1080")
    script = "import sys; print(sys.argv[1], file=sys.stderr); sys.exit(2)"

    with pytest.raises(ServiceFailedError) as caught:
        process.run(
            [PYTHON, "-c", script, "socks5h://user:pa55word@host:1080"], timeout=30
        )

    assert "pa55word" not in caught.value.message
    assert "socks5h://user:***@host:1080" in caught.value.message


def test_a_string_is_not_a_list_of_arguments() -> None:
    """A string could become a shell line, so the module refuses it."""
    with pytest.raises(TypeError):
        process.run("echo hello", timeout=30)


def test_the_program_gets_its_folder_its_variables_and_no_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The variables add to the environment, and stdin is empty."""
    monkeypatch.setenv("LMT_KEPT", "kept")
    script = (
        "import os, sys; "
        "print(os.getcwd(), os.environ['LMT_KEPT'], os.environ['LMT_ADDED'], "
        "repr(sys.stdin.read()))"
    )

    done = process.run(
        [PYTHON, "-c", script], timeout=30, cwd=tmp_path, env={"LMT_ADDED": "added"}
    )

    assert done.stdout.split() == [str(tmp_path), "kept", "added", "''"]


def test_a_variable_with_no_value_is_not_in_the_environment_of_the_program(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An empty value would be a value, and a program can refuse it."""
    monkeypatch.setenv("LMT_KEPT", "kept")
    script = "import os; print('LMT_KEPT' in os.environ, 'LMT_NEW' in os.environ)"

    done = process.run(
        [PYTHON, "-c", script], timeout=30, env={"LMT_KEPT": None, "LMT_NEW": None}
    )

    assert done.stdout.split() == ["False", "False"]


SERVER = "import sys, time; print('ready', flush=True); time.sleep(60)"


@pytest.fixture
def server(tmp_path: Path) -> Iterator[process.Running]:
    """Start a long process, and stop it after the test."""
    running = process.start([PYTHON, "-c", SERVER], log=tmp_path / "server.log")
    yield running
    process.stop(running)


def test_start_gives_the_pid_and_the_start_time_of_a_long_process(
    server: process.Running, tmp_path: Path
) -> None:
    """The output of the process goes to its log file, and the process continues."""
    assert process.is_running(server)
    assert server.started == pytest.approx(psutil.Process(server.pid).create_time())
    assert wait_for(lambda: process.log_tail(tmp_path / "server.log") == "ready")


@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows opens a window.")
def test_a_long_process_opens_no_window(tmp_path: Path) -> None:
    """The program of an environment on Windows starts the real Python as its child.

    A child of a process with no console gets a new console with a window.
    """
    window = "import ctypes; print(ctypes.windll.kernel32.GetConsoleWindow())"
    script = (
        f"import subprocess, sys; subprocess.run([sys.executable, '-c', {window!r}])"
    )
    log = tmp_path / "window.log"

    running = process.start([PYTHON, "-c", script], log=log)

    assert wait_for(lambda: not process.is_running(running))
    assert process.log_tail(log) == "0"


@pytest.mark.skipif(sys.platform == "win32", reason="A session is a POSIX idea.")
def test_the_process_has_its_own_session(server: process.Running) -> None:
    """Ctrl-C on the command does not stop the process, so later commands use it."""
    assert os.getsid(server.pid) == server.pid


def test_stop_ends_the_process_and_each_process_that_it_started(
    tmp_path: Path,
) -> None:
    """The stop works from the pid and the start time that a state file keeps."""
    script = (
        "import subprocess, sys, time; "
        "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); "
        "print('ready', flush=True); time.sleep(60)"
    )
    running = process.start([PYTHON, "-c", script], log=tmp_path / "server.log")
    assert wait_for(lambda: process.log_tail(tmp_path / "server.log") == "ready")
    children = psutil.Process(running.pid).children()

    record = process.Running(pid=running.pid, started=running.started)
    assert process.stop(record) is True

    assert not process.is_running(record)
    assert wait_for(lambda: not any(child.is_running() for child in children))


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no zombies.")
def test_stop_accepts_a_process_that_another_command_started(tmp_path: Path) -> None:
    """The process ends, and stays a zombie until the other command reads its code."""
    script = (
        "import subprocess, sys, time; "
        "wait = [sys.executable, '-c', 'import time; time.sleep(60)']; "
        "child = subprocess.Popen(wait); "
        "print(child.pid, flush=True); time.sleep(60)"
    )
    log = tmp_path / "command.log"
    command = process.start([PYTHON, "-c", script], log=log)
    try:
        assert wait_for(lambda: process.log_tail(log).isdigit())
        child = psutil.Process(int(process.log_tail(log)))

        assert process.stop(process.Running(child.pid, child.create_time()), wait=5)
        assert child.status() == psutil.STATUS_ZOMBIE
    finally:
        process.stop(command)


def test_stop_does_nothing_when_the_process_ended(server: process.Running) -> None:
    """A second stop finds no process."""
    process.stop(server)

    assert process.stop(server) is False


def test_a_new_process_with_the_same_pid_is_not_the_process(
    server: process.Running,
) -> None:
    """After a restart of the computer, the pid can belong to another program."""
    other = process.Running(pid=server.pid, started=server.started - 3600)

    assert not process.is_running(other)
    assert process.stop(other) is False
    assert process.is_running(server)


def test_a_pid_that_does_not_exist_is_not_running() -> None:
    """A record of a process that ended long ago."""
    assert not process.is_running(process.Running(pid=2**22 + 1, started=0.0))


def test_a_long_process_that_cannot_start_gives_a_set_up_error(tmp_path: Path) -> None:
    """The errors are the errors of run."""
    with pytest.raises(SetupMissingError) as caught:
        process.start(["lmt-no-such-program"], log=tmp_path / "x.log")

    assert caught.value.code == "program_missing"


def test_the_log_tail_gives_the_last_lines_with_each_secret_masked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A command puts the tail in its error when the process stops at once."""
    monkeypatch.setenv("GEMINI_API_KEY", "key-123456")
    log = tmp_path / "server.log"
    log.write_text("one\ntwo\n\nkey-123456 refused\n", encoding="utf-8")

    assert process.log_tail(log) == "one / two / *** refused"
    assert process.log_tail(tmp_path / "none.log") == ""


def test_a_file_that_cannot_start_as_a_long_process_gives_a_set_up_error(
    tmp_path: Path,
) -> None:
    """The system refuses a file with no permission to run."""
    program = tmp_path / "tool"
    program.write_text("not a program", encoding="utf-8")

    with pytest.raises(SetupMissingError) as caught:
        process.start([program], log=tmp_path / "x.log")

    assert caught.value.code == "program_not_started"


@pytest.mark.parametrize("step", ["children", "terminate"])
def test_stop_accepts_a_process_that_ends_during_the_stop(
    server: process.Running, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    """The process can end between the check and the signal."""

    def gone(_member: psutil.Process, **_options: object) -> None:
        raise psutil.NoSuchProcess(server.pid)

    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, step, gone)
        patch.setattr(psutil, "wait_procs", lambda procs, **_: (procs, []))

        assert process.stop(server) is True


def test_a_process_that_does_not_stop_is_a_failure(
    server: process.Running, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The error names the pid, so that the user can stop it."""
    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, "terminate", lambda _member: None)
        patch.setattr(psutil.Process, "kill", lambda _member: None)
        with pytest.raises(ServiceFailedError) as caught:
            process.stop(server, wait=2 * process.ZOMBIE_POLL)

    assert caught.value.code == "process_not_stopped"
    assert str(server.pid) in caught.value.next_step


def test_a_secret_at_the_cut_of_the_tail_is_masked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The module masks each secret before it cuts the tail to its length."""
    monkeypatch.setenv("GEMINI_API_KEY", "kkkkkkkkkkkkmmmm")
    line = "kkkkkkkkkkkkmmmm" + "y" * (process.TAIL_CHARACTERS - 8)
    script = f"import sys; print({line!r}, file=sys.stderr); sys.exit(1)"

    with pytest.raises(ServiceFailedError) as caught:
        process.run([PYTHON, "-c", script], timeout=30)

    assert "kkkkmmmm" not in caught.value.message


def test_the_log_tail_of_a_large_log_starts_at_a_full_line(tmp_path: Path) -> None:
    """The read starts near the end of the file, and the first line can be a part."""
    log = tmp_path / "server.log"
    log.write_text("a" * process.LOG_READ + "\nlast\n", encoding="utf-8")

    assert process.log_tail(log) == "last"


def test_an_empty_list_of_arguments_is_refused() -> None:
    """A process needs a program."""
    with pytest.raises(TypeError):
        process.run([], timeout=30)


def test_a_relative_path_to_a_program_is_found_from_the_folder_of_the_process(
    tmp_path: Path,
) -> None:
    """The process gets the full path, from its own folder."""
    (tmp_path / "bin").mkdir()
    # Windows starts a file only with the extension of a program.
    tool = Path("bin/tool.bat")
    program = tmp_path / tool
    first = "@echo off" if sys.platform == "win32" else "#!/bin/sh"
    program.write_text(f"{first}\necho tool\n", encoding="utf-8")
    program.chmod(0o755)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()

    done = process.run([tool], timeout=30, cwd=tmp_path)

    assert done.args[0] == str(program)
    assert done.stdout == "tool\n"
    with pytest.raises(SetupMissingError):
        process.run([tool], timeout=30, cwd=elsewhere)


def test_a_time_out_does_not_wait_for_a_process_outside_the_tree(
    tmp_path: Path,
) -> None:
    """A process that left the tree can keep the output open after the kill."""
    marker = tmp_path / "orphan"
    orphan = (
        "import subprocess, sys; "
        "child = subprocess.Popen("
        "[sys.executable, '-c', 'import time; time.sleep(30)']); "
        f"open({str(marker)!r}, 'w').write(str(child.pid))"
    )
    script = (
        "import subprocess, sys, time; "
        f"subprocess.run([sys.executable, '-c', {orphan!r}]); time.sleep(30)"
    )

    start = time.monotonic()
    with pytest.raises(ServiceFailedError):
        process.run([PYTHON, "-c", script], timeout=2)

    assert time.monotonic() - start < QUICK
    psutil.Process(int(marker.read_text(encoding="utf-8"))).kill()
