# The processes of the toolkit

The toolkit `lmt` starts other programs: `uv`, `uvx` with yt-dlp and ia, ffmpeg, and the local SearXNG.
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
| `start(args, *, log, cwd=None, env=None)` | Start a long process that continues after the command ends, and give a `Running` with `pid` and `started` |
| `is_running(running)` | Tell if the process still runs |
| `stop(running, *, wait=10.0)` | Stop the process and each process that it started, and give `False` when it did not run |
| `log_tail(log)` | Give the last 3 lines of a log file on one line, with each secret as `***`. It reads only the last 64 KiB, from the first full line |

### A program that runs to its end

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
- A command can catch an error and raise another error with its own `not_done` and `next` text.
  For example, the doctor gives its own remedy for each tool.

### A long process

`start` is for a process that more than one command uses, such as the local SearXNG.

- stdout and stderr go to the end of the log file, which the caller names.
- The process has its own session, so Ctrl-C on the command does not stop it.
  On Windows, it has the flags `CREATE_NEW_PROCESS_GROUP` and `CREATE_NO_WINDOW`, so it has its own console with no window, and its child processes use this console.
  These flags do not move it out of a job object, so a harness that stops its job also stops the process.
- `Running` holds the pid and the start time that the system gives for the process.
  A command keeps the two values in its state file, and a later command makes a `Running` from them.
- `is_running` and `stop` find the process by its pid, and accept it only when the two start times differ by less than 1 s.
  Thus a new program that gets the same pid, for example after a restart of the computer, is never stopped.
  A zombie process does not run, also when another command started it.
- `stop` sends a terminate signal to the process and to each process that it started, waits up to `wait` seconds, then kills each one that still runs.
  A process that does not stop after a second wait gives `process_not_stopped` (4), with the pid in the `next` text.
- The library `psutil` gives the start time, the child processes and the signals on each platform.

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
- The tests of the module start real Python processes with `sys.executable`, so they use no network.

## The checks of the tools in lmt doctor

The checks of uv, ffmpeg, yt-dlp, YouTube and ia each run one real call through `process.run`.

- `uv --version` and `ffmpeg -version` have a time limit of 30 s.
  ffmpeg is the program of `imageio_ffmpeg.get_ffmpeg_exe()`.
- yt-dlp and ia start with `uvx`.
  The first call gets the tool from PyPI, so the time limit is 300 s.
- When `uv` or `uvx` is missing or does not start, the remedy is the install of uv.
  When `uvx` cannot get a tool, the remedy is "Allow access to pypi.org."
- The check of YouTube reads one video with yt-dlp, with the start command of the skill and a time limit of 60 s.
  yt-dlp reads its own configuration file, so the check uses the cookies file of a user who set one there.
  The toolkit itself reads no cookies and has no option for them.
  When the error of yt-dlp has "not a bot", YouTube asks for a sign-in: the remedy gives, in this order, a try with no VPN, `lmt ask` or `lmt transcribe`, and the cookies file of a second account.
  For another error of YouTube, the remedy is the access to YouTube or a newer yt-dlp.
  yt-dlp can repeat a line of the cookies file in a warning and in an error, so the check shows only a line that starts with `ERROR: [youtube]`.
  For each other end with no video, the detail is "yt-dlp gave no video", and the remedy is the configuration file and the cookies file.
- The live test of these checks runs the real programs, so `uvx` uses the uv cache of the user.
