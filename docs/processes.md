# The processes of the toolkit

The toolkit `lmt` starts other programs: `uv`, `uvx` with yt-dlp and ia, ffmpeg, and the install of Chromium.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the toolkit starts a process, and the gate that keeps each process call in one module.

## The module process.py

`client/process.py` is the one module of the toolkit that starts a process.
It is in the layer `client`, so each service can use it.

- The arguments are a list, and never a shell line.
  A string in place of a list, or an empty list, gives a `TypeError`.
- The first argument is a program on PATH or a path to a program.
  The module finds the full path with `shutil.which`, so each platform starts the same file.
  It does not start a program that only the current folder holds, also on Windows, because an investigation folder can hold downloaded files.
  A relative path starts from `cwd`, or from the current folder when there is no `cwd`.
- The program reads no input: stdin is empty.
- `cwd` gives the folder of the process, and `env` adds variables to the environment of this process, or removes a variable whose value is None.
- Each message of an error goes through `config.redact`, which shows each secret as `***`, also in the arguments and in the output of the program.

| Function | Use |
| --- | --- |
| `run(args, *, timeout, cwd=None, env=None, allow=())` | Run a program to its end, and give a `Completed` with `args`, `code`, `stdout` and `stderr` as text |

`run` gives stdout and stderr as UTF-8 text.
A byte that is not UTF-8 becomes a replacement character, and CR LF becomes one line end.
The output goes to temporary files and not to pipes, because the read of a pipe ends only when each process that has it ends.
Thus a process that continues after the program does not hold the result, and what it writes later is not in the result.

| Event | Error class | Code |
| --- | --- | --- |
| The program is not on PATH, or its path does not exist | `SetupMissingError` (3) | `program_missing` |
| The system has no folder for temporary files | `SetupMissingError` (3) | `no_temporary_folder` |
| The system does not start the program, for example with no permission to run | `SetupMissingError` (3) | `program_not_started` |
| The exit code is not 0 and not in `allow` | `ServiceFailedError` (4) | `program_failed` |
| The program does not end in `timeout` seconds | `ServiceFailedError` (4) | `program_timeout` |

- The message of `program_failed` gives the command, the exit code, and the last 3 lines of stderr on one line, or of stdout when stderr is empty.
  The module masks each secret before it cuts these lines to 600 characters, so no part of a secret shows.
- At the time limit, the module kills the program and each process that it started, so no child stays.
  The library `psutil` finds the child processes on each platform.
- A command can catch an error and raise another error with its own `not_done` and `next` text.
  For example, the doctor gives its own remedy for each tool.

## The gate

- The ruff rule S603 fails each process call with arguments that are not fixed.
  The toolkit finds its programs at run time, so `client/process.py` has a per-file ignore of S603.
- The ruff rule TID251 bans `subprocess`, `os.system`, `os.popen`, `asyncio.create_subprocess_exec`, `asyncio.create_subprocess_shell` and `pty.spawn` in each module of the repo.
  The rule S606 already stops `os.exec*` and `os.spawn*`.
- The settings are in the `pyproject.toml` of the repo, which does not ship.
  Each module that can start a process has a per-file ignore of TID251 there, with its reason:
  - `client/process.py` in the toolkit.
  - `harness/models/process.py` in the harness, which calls `git` and `uv`.
  - `tests/harness/test_branch_name.py`, which calls `git`.
  - `tests/toolkit/commands/test_start.py`, the test of the start command, which calls `uvx`.
- The library Playwright starts its driver, a program of Node.js, and the driver starts Chromium.
  These two processes do not go through `process.py`, and the gate sees only our code.
  Chromium ends when the command closes the browser, and the driver ends directly after it.
- The tests of the module start real Python processes with `sys.executable`, so they use no network.

## The checks of the tools in lmt doctor

The checks of uv, ffmpeg, yt-dlp, ia and each video site run one real call through `process.run`.
`docs/doctor.md` tells about the video sites and about the states.

- `uv --version` and `ffmpeg -version` have a time limit of 30 s.
  ffmpeg is the program of `imageio_ffmpeg.get_ffmpeg_exe()`.
- yt-dlp and ia start with `uvx`.
  The first call gets the tool from PyPI, so the time limit is 300 s.
- When `uv` or `uvx` is missing or does not start, the remedy is the install of uv.
  When `uvx` cannot get a tool, the remedy is "Allow access to pypi.org."
- The start tests run the checks of uv, ffmpeg, yt-dlp and ia with the real programs, so `uvx` uses the uv cache of the user.
