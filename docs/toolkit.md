# The toolkit

The toolkit is the command line `lmt`.
It is a Python package in the skill folder, at `plugins/lost-media-toolkit/skills/lost-media-search/toolkit/`, so it ships with the skill.
The distribution has the name `lost-media-toolkit`, and the import package is `lost_media_toolkit`.

## Start

An agent starts the toolkit with `uvx`, from the skill folder:

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
uvx --python 3.13 --from "<skill folder>/toolkit[torrent]" lmt torrent <info|get>
```

- There is no install step.
  `uvx` builds the package into its cache, and it writes nothing into the skill folder or into the current folder.
  The start command works when the current folder or the skill folder is read-only.
- The package runs on Python 3.13 only, because `libtorrent` has no wheel for a newer version.
- `[tool.uv] cache-keys` names `pyproject.toml` and each file under `src/`, so that `uvx` builds again when the code or a template changes with no new version.

## Commands

| Command | Command module | What it does |
| --- | --- | --- |
| `lmt search` | `search.py` | A web search through a local SearXNG process |
| `lmt wayback` | `wayback.py` | The captures of a page in the Wayback Machine |
| `lmt commoncrawl` | `commoncrawl.py` | The captures of a page in the Common Crawl index |
| `lmt ask` | `gemini.py` | A question to the model service about audio or video |
| `lmt transcribe` | `gemini.py` | A transcript with times, in parts |
| `lmt frame` | `media.py` | Full-size frames at exact times or at an interval |
| `lmt captions` | `captions.py` | Downloaded captions as clean text with times |
| `lmt torrent info`, `lmt torrent get` | `torrent.py` | The file list of a torrent, and a download with no seeding |
| `lmt init` | `investigation.py` | The folder of a new investigation |
| `lmt doctor` | `doctor.py` | One real call for each tool and service |

"The layers" below gives the modules of the other layers.

A command that has its options but not its body stops with the code `not_built` and exit code 1.
`lmt <command> --help` gives the options of each command.

### lmt init

`lmt init <name> [--in DIR]` makes `<DIR>/<slug>/` with `INVESTIGATION.md` from `templates/INVESTIGATION.md`, an empty `search-log.md`, and the folders `contacts/`, `posts/` and `files/`.
The template gives the title, the date and the sections, with a note in each section.
It is the one source of the section headings of the entry file.
The command never writes over a file: a folder that exists gives the code `folder_exists`, a name with no letters or digits gives `invalid_name`, and a folder that cannot be made gives `folder_not_made`, each with exit code 2.

### lmt wayback, lmt commoncrawl, lmt frame and lmt captions

`docs/archives.md` tells how the two archive commands work, and `docs/media.md` tells how `lmt frame` and `lmt captions` work.

### lmt doctor

`lmt doctor` runs each check, and a failure does not stop the next check.
Each check gives `name`, `state` (`ok`, `fail` or `skip`), `detail` and `remedy`.
When a check fails, the exit code is 3, the code is `checks_failed`, and the result still holds each check.

| Check | Call | Service module |
| --- | --- | --- |
| state folder | Write and delete a file in the state folder | `local_setup.py` |
| uv | `uv --version` | `local_setup.py` |
| ffmpeg | `ffmpeg -version`, with the program of `imageio_ffmpeg.get_ffmpeg_exe()` | `local_setup.py` |
| yt-dlp | `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --version` | `local_setup.py` |
| ia | `uvx --from internetarchive ia --version` | `local_setup.py` |
| Wayback | The availability API and one CDX line for `example.com` | `wayback_machine.py` |
| Common Crawl | The list of crawls, and one index query on the newest crawl | `common_crawl.py` |
| Gemini key | `GEMINI_API_KEY` is set, and a warning when `GOOGLE_API_KEY` is also set | `gemini.py` |
| torrent | Load `libtorrent`. With no extra, the state is `skip` | `torrent.py` |

A service module adds its own checks with its function `doctor_checks()`, which gives a list of functions that each return a `Check` of `models/results.py`.
`commands/doctor.py` puts them in this order: `local_setup`, `searxng`, `wayback_machine`, `common_crawl`, `gemini` and `torrent`.
A check gives a failure as a `Check` with the state `fail`.
When a check raises a toolkit error, the doctor changes it into a failure with the name of the check function, so the next check still runs.
The checks of uv, ffmpeg, yt-dlp and ia run each program through `process.run`, as `docs/processes.md` tells.

### lmt torrent info and lmt torrent get

`docs/torrent.md` tells how the two torrent commands work.

## How a command is made

Each command module defines its click command with `output.command`, and `commands/cli.py` adds it to the group.

```python
class WaybackOptions(TypedDict):
    url: str
    ...

@output.command("wayback")
@click.argument("url")
@click.option(...)
def wayback(**options: Unpack[WaybackOptions]) -> Result:
    ...
```

- `output.command` adds `--json`, runs the body, and changes each error into its output and its exit code.
- The body calls a service, and returns a `Result` of `models/results.py`, or raises an error of `models/errors.py`.
- The options arrive as keyword arguments, and a `TypedDict` gives their types.
  An option whose name is a Python keyword, such as `--from`, has a different Python name, such as `since`.
- `commands/params.py` holds the parameter types that several commands share: `TIME` (seconds, `MM:SS` or `HH:MM:SS`), `TIMES`, `INDEXES`, `NAMES`, `WAYBACK_TIMESTAMP` and `REGION`.
  It also holds the options of the two archive commands, `check_range`, and `refuse`, which stops a command when the command line gives options that do not go together.

## The layers

The package `lost_media_toolkit` has four layers, each one a folder.
A layer imports only the layers below it.

| Layer | Role | Modules |
| --- | --- | --- |
| `commands` | The options and the result of each command | `cli.py`, a module for each command in the table above, `output.py` and `params.py` |
| `services` | The logic for one external service or one job | `wayback_machine.py`, `common_crawl.py`, `crawls.py`, `pages.py`, `records.py`, `frames.py`, `captions.py`, `torrent.py`, `investigation.py`, `local_setup.py`, `gemini.py` and `searxng.py` |
| `client` | Each boundary to the outside | `http.py`, `process.py`, `state.py`, `bittorrent.py` (libtorrent and the swarm), `video.py` (PyAV), `files.py` (the investigation folder) and `terminal.py` (stdout and stderr) |
| `models` | The data types, the errors and the configuration | `results.py`, `timestamps.py`, `errors.py`, `config.py` and `torrent_files.py` |

Where a new module goes:

- A new command goes in `commands/`, with its options, its input checks and its result.
  `commands/cli.py` adds it to the group, and its logic goes in a service.
- The logic for a new external service or a new job goes in `services/`, with the doctor checks of that service.
- A new boundary, for example a new library that connects to a network, goes in `client/`.
- A data type that two layers or two services use goes in `models/`.
  A data type that only one service uses stays in that service.
- A module that two services share, or a part of a long service, goes below the services in the services contract, with the reason in a comment.

The contracts of `[tool.importlinter]` in `toolkit-tests/pyproject.toml` check these rules in each layer:

- The modules of `commands` do not import each other.
  `cli.py` is above them, and `output.py` and `params.py` are below them.
- The services do not import each other, apart from three modules below them.
  `pages.py` and `records.py` are the formats of an archived page and of a crawl record, which the two archive services share.
  `crawls.py` is the list of crawls: a part of the Common Crawl service in its own module, because of the file length.
  Only the two archive services use these three modules.
- In `client`, `state.py` and `terminal.py` are below the other modules.
- In `models`, `results.py`, `timestamps.py` and `torrent_files.py` are above `config.py`, and `config.py` is above `errors.py`.

### The shared core

The commands and the services use these modules for each task that two of them share.

| Module | Use |
| --- | --- |
| `models/config.py` | `VERSION`, `REGIONS`, `gemini_key()`, `require_gemini_key()`, `model()`, `proxies()`, `proxy(region)`, `mask(url)`, `secrets()`, `redact(text)`, `redact_data(data)` and `KEY_REMEDY` |
| `models/errors.py` | The error classes, and `Partial` for what a command saved before it stopped |
| `models/results.py` | `Result`, `Check` and `sentence` |
| `models/timestamps.py` | `moment`, the time of an archive timestamp of 4 to 14 digits, `valid_timestamp`, and `clock`, a time in seconds as `HH:MM:SS` |
| `client/state.py` | `state_dir`, `ensure`, `held`, `lock`, `pace`, `write_private`, `write_json`, `read_json`, `write_cache` and `read_cache` |
| `client/files.py` | `investigation_folder`, `result_path`, `write_result` (a file in one step), `slugify` and `now` |
| `client/terminal.py` | `warn`, `progress` and `echo` |
| `client/http.py` | `Client` with `get` and `download`, `HostPolicy`, `check_ok`, `json_body` and `retry_after` |
| `client/process.py` | `run`, `start`, `is_running`, `stop` and `log_tail`: the one place that starts a process, as `docs/processes.md` tells |
| `commands/output.py` | `command`, and `saved` for the lines of a saved file and its text |
| `services/pages.py` | The extension, the charset and the text of an archived page, and `write_text` |

### The environment

| Variable | Use | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | The key for `ask` and `transcribe` | None: these two commands stop with exit code 3 and `KEY_REMEDY` |
| `LMT_GEMINI_MODEL` | The model for `ask` and `transcribe` | `gemini-helium` |
| `LMT_PROXY_<REGION>` | The proxy for one region, for example `LMT_PROXY_JP` | None. `socks5://` becomes `socks5h://` |
| `LMT_HOME` | The state folder | The state folder of the platform, from `platformdirs` |
| `GOOGLE_API_KEY` | Not used. `lmt doctor` gives a warning when it is set, because the Google library prefers it | None |

An empty variable, or one with only spaces, is the same as no variable.
No output shows the value of a key or the password of a proxy.
`config.redact` changes each value of `config.secrets()` to `***` in plain text, in each text value of the JSON envelope before it encodes the JSON, and in each result file.
`config.mask` shows a proxy URL with `***` for the password.

### The HTTP client

`http.Client` is the one client for the services of the web.

- The User-Agent is `lost-media-toolkit/<version>`.
- `HostPolicy` gives the connect time limit, the read time limit and the minimum interval for one host.
  `POLICIES` holds the archive hosts, and a caller can give its own policy, for example for the local SearXNG.
- Before each request to a host with an interval, `state.pace` waits for the rest of the interval.
  The time of the last request is in a file of the state folder, under a lock, so the pacing works across processes.
- The client sends a request again after 429, 500, 502, 503, 504, a network error, a protocol error of the server, or a time-out, also while the body arrives.
  Another transport error, for example a proxy error, stops the command at once with exit code 4.
  The wait starts at 2 s, doubles, has up to 25% jitter, and stops at 60 s.
  There are at most 4 retries, and each retry is one line on stderr.
- `Retry-After`, in seconds or as a date, replaces the wait.
  A `Retry-After` of more than 120 s stops the command at once with exit code 5.
- After the last retry, 429 gives exit code 5, and another status or no answer gives exit code 4.
- Another status, such as 404, comes back to the command, because it can mean "no captures".
  `check_ok` stops at a status that the command does not allow, and `json_body` also stops when the body is not JSON, for example an error page in HTML.
- `download` writes a body to a temporary file a part at a time, and puts it at its path only when the full body arrived.
  Its `allow` names statuses that are not a success but still have a body to keep, such as an archived 404 page.
  After an error, there is no file.

### The state folder

The state folder is `$LMT_HOME`, with `~` expanded and made absolute, or else the state folder of the platform.
`state.ensure` makes a part of it when a command needs it, and a folder that cannot be made stops the command with exit code 3 and the remedy for `LMT_HOME`.

| Path | Content |
| --- | --- |
| `locks/` | The lock files |
| `pace/<host>` | The time of the last request to the host |
| `cache/` | Cached files, with their age from the file time |

`held(name)` keeps a lock across processes for a `with` block.
A lock that stays busy for 600 s stops the command with exit code 3 and the code `state_locked`.
`write_private` and `write_cache` write a temporary file and replace the old file in one step, and `write_private` gives the file mode 0600.
A record that does not exist or does not parse reads as `None`.

### Result files

- The investigation folder is the nearest folder, from the current folder upward, that holds `INVESTIGATION.md`, or else the current folder.
- `files.result_path(command, subject, extension)` gives `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<extension>`, and makes the folder.
  It makes the file empty at once, and adds `-2`, `-3` and so on, so that two processes never get one name.
- With `out=PATH` from the option `--out`, it gives that path with no number, so the user can replace a file.
- A slug keeps the letters, the digits and the combining marks of each script in lower case, with hyphens, to 60 characters and 120 bytes.
  A name that Windows reserves for a device, such as `con`, gets `-1`.
- A command that gives a list sets `items` (one line of plain text for each item), `items_field` (the name of the list in `data`) and `subject`.
  When the plain text has more than 4,000 characters or more than 25 items, the full text goes to a `.txt` file, and stdout gives the heading, the first 5 items and the path.
  With `--json`, the full result goes to a `.json` file, the list in `result` keeps the first 5 items, `files` names the file, and `summary` gives the count and the path.
- When the file cannot be written, for example in a read-only folder, stdout holds the full result, with a warning.

### A partial result

At a rate limit or a daily limit, a command keeps what it saved: it catches the error, adds a `Partial`, and raises the error again.

```python
try:
    part = client.get(url)
except RateLimitedError as error:
    error.partial = Partial(result={"parts_done": done}, files=[path], text=f"{done} parts are done.")
    raise
```

The output then gives the partial text on stdout, or the partial result and files in the envelope, with the error.

## Output and errors

- Plain text for a person goes to stdout.
  Warnings go to stderr, and `terminal.warn` also keeps each warning for the JSON envelope.
- With `--json`, stdout holds one JSON object with the fields `ok`, `command`, `version`, `summary`, `result`, `files`, `warnings` and `error`.
- An error gives three lines on stderr, or the `error` field with `code`, `exit`, `message`, `not_done` and `next`:

```text
error: <what went wrong>
not done: <what the command did not do>
next: <what to do now>
```

| Exit code | Error class | Meaning |
| --- | --- | --- |
| 0 | none | Success, also for an empty result |
| 1 | `ToolkitError`, `NotBuiltError` | A defect of the toolkit, or a command that is not built |
| 2 | click usage error, `InvalidInputError` | A usage error |
| 3 | `SetupMissingError` | A missing key, extra, `uv`, ffmpeg or state folder |
| 4 | `ServiceFailedError` | A service that failed after the retries, a dead proxy, or a refusal that a retry does not change, such as `site_excluded` |
| 5 | `RateLimitedError` | A rate limit or a daily limit, with the partial result saved |

An exception that the toolkit does not expect becomes the code `defect` with exit code 1.

## Tests and gates

The tests and the gates of the toolkit are in `toolkit-tests/` at the repo root, so they do not ship.
`toolkit-tests/` is a separate uv project on Python 3.13, with its own `uv.lock`, because the harness uses a newer Python.
It installs the toolkit from its folder as a normal package, not as an editable one, so a test run writes nothing into the plugin folder.
Each test runs in a temporary folder with its own `LMT_HOME`.
Thus a test writes nothing into the state folder of the user, and two test runs at the same time do not share a lock.

- The tests are in four folders of `toolkit-tests/tests/`, one for each layer.
  The shared helpers are at the top: `conftest.py`, `fake_web.py`, `recorded.py`, `record.py`, `swarm.py`, `make_media.py`, `count_film.py` and `media_server.py`, with their tests in `test_recorded.py`.
  The folder `recorders/` holds one recorder module for each service.
  A test of a command goes through the command line, so it is in `commands/`.
- `uv run task test` runs the tests of the harness, then the tests of the toolkit, each with 100% coverage of lines and branches.
- `uv run task live` runs the tests with the mark `live`, which call real services.
  CI does not run them.
- A fake answer of a service is a recorded answer of the real service.
  The tests of the Wayback Machine use recorded answers, and the tests of the other services still make their answers by hand.
  `uv run task record -- <module>` sends the requests of one module of `tests/recorders/`, and with no module it does each module.
  It writes each answer to `toolkit-tests/recordings/<folder>/<name>.json`, with its service, its request and its date.
  CI and `uv run task test` do not run it, and a service that costs money gets one module at a time.
  The task does not follow a redirect, so a redirect and its target are two requests.
  It keeps only the headers in `recorded.KEPT_HEADERS`, and writes `~` for the home folder and `***` for each secret of `config.secrets()` and `recorded.SECRET_PARAMS`.
  A new secret goes into one of these two lists, and you read each new file for personal details before you commit it.
- A recorder module gives `RECORDER = Recorder(service, folder, requests)`, where the folder is the service name in lower case with hyphens.
  Its requests use subjects that do not change, and its docstring names them.
  A `Request` is a GET with parameters and headers: the first recorder that needs another method or a body adds it to `Request` and `recorded.as_record`.
- A test gets a recorded answer with `recorded.answer("<folder>/<name>")`, also for a request with other parameters when it does not check the parts that are different.
  A test reads a value that a new recording can change, such as the newest capture, with `recorded.json_of`.
  A test of a damaged or rare answer, for example a time-out, a 429, a 504 page or a cut body, can make its answer by hand, and its docstring says so.
- `uv run task bench` is the command for the audio and the video benchmark.
  The benchmark runner is not built, so the task stops with exit code 1.
- ruff checks the toolkit with the rules of the repo and with Python 3.13 as its target.
  The settings are in the `pyproject.toml` of the repo, so the `pyproject.toml` of the toolkit holds only the package.
- The hook `ty toolkit` checks the types of the toolkit and its tests on Python 3.13, with the packages of `toolkit-tests/`.
  The `ty` hook of the harness does not read these folders.
- The hook `import layers toolkit` checks the layers of "The layers".
- `toolkit-tests/` installs the toolkit with the extra `torrent`.
  The torrent tests use the local swarm of `tests/swarm.py`: a seeder and an HTTP tracker on 127.0.0.1, with no DHT, so they use no network.
  The live tests use the free film Sintel of the Blender Foundation.
- The stub file of libtorrent declares its classes with a metaclass that ty does not accept.
  Thus ty refuses each property of `torrent_status`, `info_hash_t` and `stats_metric`, and the toolkit uses methods in their place, for example `torrent_file()` and `file_progress()`.
