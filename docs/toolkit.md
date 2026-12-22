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
- The package runs on one minor version of Python, the one in the start command, because each package must have a build for it.
  `CONTRIBUTING.md` tells how the upgrade task raises the version.
- `uvx` reads the `pyproject.toml` of the toolkit and no lock file.
  So a user gets the newest version of each package that agrees with its limits.
- Each package has an upper limit: the next version that can break the toolkit, by the version scheme of the package.
  The hook `package limits` checks that each package has its two limits, and `CONTRIBUTING.md` tells how the upgrade task raises them.
- `[tool.uv] cache-keys` names `pyproject.toml` and each file under `src/`, so that `uvx` builds again when the code or a template changes with no new version.

## Systems

The toolkit runs on Linux, macOS and Windows.

- On a Mac with an Apple processor, the package `av` needs macOS 14 or later, so the toolkit does not install on an older macOS.
- `cli.start` is the start function of `lmt`, and it writes stdout and stderr as UTF-8 on each system.
  A pipe on Windows has the code page of the system, which does not have the characters of each script.
  It also stops the change of `*`, `?`, `~` and `$NAME` that click does in each argument on Windows.
- Windows has no file mode 0600: the default state folder there is in the user's own folder, which other users cannot read.

## Commands

| Command | Command module | What it does | How it works |
| --- | --- | --- | --- |
| `lmt search` | `search.py` | A web search through a local SearXNG process | `docs/search.md` |
| `lmt wayback` | `wayback.py` | The captures of a page in the Wayback Machine | `docs/archives.md` |
| `lmt commoncrawl` | `commoncrawl.py` | The captures of a page in the Common Crawl index | `docs/archives.md` |
| `lmt ask` | `gemini.py` | A question to the model service about audio or video | `docs/model-service.md` |
| `lmt transcribe` | `gemini.py` | A transcript with times, in parts | `docs/model-service.md` |
| `lmt frame` | `media.py` | Full-size frames at exact times or at an interval | `docs/media.md` |
| `lmt captions` | `captions.py` | Downloaded captions as clean text with times | `docs/media.md` |
| `lmt torrent info`, `lmt torrent get` | `torrent.py` | The file list of a torrent, and a download with no seeding | `docs/torrent.md` |
| `lmt init` | `investigation.py` | The folder of a new investigation | Below |
| `lmt doctor` | `doctor.py` | One real call for each tool and service | Below |

"The layers" below gives the modules of the other layers.

`lmt <command> --help` gives the options, and for `search`, `wayback`, `commoncrawl` and `torrent` also the fields of the result and the error codes that need a decision.

### lmt init

`lmt init <name> [--in DIR]` makes `<DIR>/<slug>/` with `INVESTIGATION.md` from `templates/INVESTIGATION.md`, an empty `search-log.md`, and the folders `contacts/`, `posts/` and `files/`.
The template gives the title, the date and the sections, with a note in each section.
It is the one source of the section headings of the entry file.
The command never writes over a file: a folder that exists gives the code `folder_exists`, a name with no letters or digits gives `invalid_name`, and a folder that cannot be made gives `folder_not_made`, each with exit code 2.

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
| YouTube | Read one video with yt-dlp and `--simulate`, which downloads nothing. `docs/processes.md` tells about this check and the other checks of a program | `local_setup.py` |
| ia | `uvx --from internetarchive ia --version` | `local_setup.py` |
| SearXNG | Start the local SearXNG, and send one query | `searxng_checks.py` |
| `LMT_PROXY_<REGION>`, one check for each variable | A TCP check of the proxy, and one query through it | `searxng_checks.py` |
| contact address | `LMT_CONTACT` is set. If not, the state is `skip` | `searxng_checks.py` |
| Wayback | The availability API and one CDX line for `example.com` | `wayback_machine.py` |
| Common Crawl | The list of crawls, and one search in the newest crawl | `common_crawl.py` |
| Gemini key | `GEMINI_API_KEY` is set, and a warning when `GOOGLE_API_KEY` is also set | `gemini.py` |
| Gemini model | A lookup of the selected model, and the list of models while the default is in use. With no key, the state is `skip` | `gemini.py` |
| torrent | Load `libtorrent`. With no extra, the state is `skip` | `torrent.py` |

A service module adds its own checks with its function `doctor_checks()`, which gives a list of functions that each return a `Check` of `models/results.py`.
`commands/doctor.py` puts them in this order: `local_setup`, `searxng_checks`, `wayback_machine`, `common_crawl`, `gemini` and `torrent`.
A check gives a failure as a `Check` with the state `fail`.
When a check raises a toolkit error, the doctor changes it into a failure with the name of the check function, so the next check still runs.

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
| `services` | The logic for one external service or one job | `wayback_machine.py`, `common_crawl.py`, `crawls.py`, `pages.py`, `records.py`, `frames.py`, `captions.py`, `torrent.py`, `investigation.py`, `local_setup.py`, `gemini.py`, `transcription.py`, `media_source.py`, `model_service.py`, `searxng.py`, `searxng_checks.py`, `searxng_google.py`, `searxng_results.py`, `searxng_server.py` and `searxng_settings.py` |
| `client` | Each boundary to the outside | `http.py`, `network.py` (the proxy and the certificates), `ports.py` (a TCP check, and a free port), `process.py`, `ffmpeg.py`, `state.py`, `bittorrent.py` (libtorrent and the swarm), `video.py` (PyAV), `web_file.py` (a video at a URL), `files.py` (the investigation folder) and `terminal.py` (stdout and stderr) |
| `models` | The data types, the errors and the configuration | `results.py`, `timestamps.py`, `errors.py`, `config.py`, `torrent_files.py`, `media.py` and `transcript.py` |

Where a new module goes:

- A new command goes in `commands/`, with its options, its input checks and its result.
  `commands/cli.py` adds it to the group, and its logic goes in a service.
- The logic for a new external service or a new job goes in `services/`, with the doctor checks of that service.
- A new boundary, for example a new library that connects to a network, goes in `client/`.
- A data type that two layers or two services use goes in `models/`.
  A data type that only one service uses stays in that service.
- A module that two services share, or a part of a long service, goes below the services in the services contract, with the reason in a comment.

The contracts of `[tool.importlinter]` in the `pyproject.toml` at the repo root check these rules in each layer:

- The modules of `commands` do not import each other.
  `cli.py` is above them, and `output.py` and `params.py` are below them.
- The services do not import each other, apart from the modules below them.
  `pages.py` and `records.py` are the formats of an archived page and of a crawl record, which the two archive services share.
  `crawls.py` is the list of crawls: a part of the Common Crawl service in its own module, because of the file length.
  Only the two archive services use these three modules.
  `model_service.py` and `media_source.py` are the calls of the model service and the media of a question, and only `gemini.py` and `transcription.py` use them.
  The search service has six modules, because of the file length, and no other service uses them: `searxng_checks.py` uses `searxng.py`, `searxng_google.py` finds the end of the Google engines, `searxng_results.py` holds the order of the results, `searxng_server.py` holds the processes of SearXNG, and `searxng_settings.py` holds its settings.
- In `client`, `ports.py`, `state.py` and `terminal.py` are the lowest modules, then `network.py`, `process.py` and `web_file.py`, and then the others.
- In `models`, `transcript.py` is above the other data types, and those are above `config.py`, and `config.py` is above `errors.py`.

### The shared core

The commands and the services use these modules for each task that two of them share.

| Module | Use |
| --- | --- |
| `models/config.py` | `VERSION`, `REGIONS`, `gemini_key()`, `require_gemini_key()`, `model()`, `contact()`, `proxies()`, `proxy(region)`, `mask(url)`, `secret_variables()`, `redact(text)`, `redact_data(data)` and `KEY_REMEDY` |
| `models/errors.py` | The error classes, and `Partial` for what a command saved before it stopped |
| `models/results.py` | `Result`, `Check`, `remedy` and `sentence` |
| `models/timestamps.py` | `moment`, the time of an archive timestamp of 4 to 14 digits, `valid_timestamp`, and `clock`, a time in media as `HH:MM:SS` |
| `client/state.py` | `state_dir`, `ensure`, `held`, `lock`, `pace`, `write_private`, `write_json`, `read_json`, `write_cache`, `read_cache`, and `replace`, which waits up to 1 s while another process has the file open |
| `client/files.py` | `investigation_folder`, `result_path`, `write_result` (a file in one step), `slugify` and `now` |
| `client/terminal.py` | `warn`, `progress`, `echo` and `use_utf_8` |
| `client/http.py` | `Client` with `get`, `post` and `download`, `HostPolicy`, `check_ok`, `json_body` and `retry_after` |
| `client/ports.py`, `client/network.py` | `refusal`, the reason why a host does not accept a connection, and `free_port`. `session`, the httpx client with the proxy and the certificates, and `check` |
| `client/process.py` | `run`, `start`, `is_running`, `stop` and `log_tail`: the one place that starts a process, as `docs/processes.md` tells |
| `client/ffmpeg.py` | `probe`, the length and the streams of a file, `extract_audio` and `cut` |
| `commands/output.py` | `command`, and `saved` for the lines of a saved file and its text |
| `services/pages.py` | The extension, the charset and the text of an archived page, and `write_text` |

### The environment

| Variable | Use | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | The key for `ask` and `transcribe` | None: these two commands stop with exit code 3 and `KEY_REMEDY` |
| `LMT_GEMINI_MODEL` | The model for `ask` and `transcribe` | `gemini-helium` |
| `LMT_PROXY_<REGION>` | The proxy for one region, for example `LMT_PROXY_JP` | None. `socks5://` becomes `socks5h://` |
| `LMT_CONTACT` | The contact address of the user for the engines of `lmt search` that need one, as `docs/search.md` tells | None: these engines are off |
| `LMT_HOME` | The state folder | The state folder of the platform, from `platformdirs` |
| `GOOGLE_API_KEY` | Not used. `lmt doctor` gives a warning when it is set, because the Google library prefers it | None |

An empty variable, or one with only spaces, is the same as no variable.
No output shows the value of a key or the password of a proxy.
`config.redact` changes each key and each proxy password of the environment to `***` in plain text, in each text value of the JSON envelope before it encodes the JSON, and in each result file.
`config.mask` shows a proxy URL with `***` for the password.

### The HTTP client

`http.Client` is the one client for the services of the web, and `docs/http.md` tells how it works, also with a proxy and with certificates.

### The state folder

The state folder is `$LMT_HOME`, with `~` expanded and made absolute, or else the state folder of the platform.
`state.ensure` makes a part of it when a command needs it, and a folder that cannot be made stops the command with exit code 3 and the remedy for `LMT_HOME`.

| Path | Content |
| --- | --- |
| `locks/` | The lock files |
| `pace/<host>` | The time of the last request to the host |
| `cache/` | Cached files, with their age from the file time |
| `uploads.json`, `transcripts/` | The uploads to the model service, and the transcripts that are not complete |
| `searxng/` | The local SearXNG: `docs/search.md` gives the content |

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
| 1 | `ToolkitError` | A defect of the toolkit |
| 2 | click usage error, `InvalidInputError` | A usage error |
| 3 | `SetupMissingError` | A missing key, extra, `uv`, ffmpeg or state folder, or a wrong variable for the network |
| 4 | `ServiceFailedError`, `NetworkBlockedError` | A service that failed after the retries, a dead proxy, a certificate that is not trusted, or a refusal that a retry does not change, such as `site_excluded` |
| 5 | `RateLimitedError` | A rate limit or a daily limit, with the partial result saved |

An exception that the toolkit does not expect becomes the code `defect` with exit code 1.

## Tests and gates

The tests of the toolkit are in `tests/toolkit/` at the repo root, so they do not ship.
The repo is one uv workspace with two project files, and `uv.lock` at the root is the one lock file:

- The `pyproject.toml` at the root holds the harness, the tools, and the settings of each gate for the harness, the toolkit and the tests.
- The `pyproject.toml` of the toolkit holds only the package, because it ships.
  It names nothing of the workspace, so the folder of the toolkit builds alone.

The harness and the toolkit run on one Python version, and one environment holds the packages of the two.
The toolkit goes into the environment as a normal package, not as an editable one, so a test run writes nothing into the plugin folder.
Each test runs in a temporary folder with its own `LMT_HOME`.
Thus a test writes nothing into the state folder of the user, and two test runs at the same time do not share a lock.

- The tests are in four folders of `tests/toolkit/`, one for each layer.
  The shared helpers are at the top: `conftest.py`, `fake_web.py`, `fake_searxng.py`, `make_media.py`, `count_film.py`, `media_server.py`, `local_proxy.py`, `model_web.py`, `recorded.py`, `record.py`, `survey.py` and `swarm.py`, with their tests in `test_recorded.py` and `test_survey.py`.
  The folder `recorders/` holds one recorder module for each service.
  The folder `benchmark/` holds the benchmark of the model service, with its tests in `test_benchmark.py`.
  A test of a command goes through the command line, so it is in `commands/`.
- `uv run task test` runs the tests of the harness and of the toolkit in one run, with 100% coverage of lines and branches for each code base.
- `uv run task start` runs the tests with the mark `start`: they start `lmt` and yt-dlp with the start commands of the skill, from a copy of the skill folder.
  `lmt doctor` in these tests calls its real services, and the tests do not read the state of these checks.
- CI runs the first command on Linux.
  The workflow `Systems` runs the tests of the toolkit with no coverage, then the start tests, on Windows, and no workflow runs them on macOS.
- `uv run task live` runs the tests with the marks `live` and `start`, which call real services.
  CI does not run those with the mark `live`.
  The workflow `Live on Windows` runs those of `lmt search` and `lmt frame`, when a person starts it.
- A fake answer of a service is a recorded answer of the real service, and `docs/recordings.md` tells how the recorder works.
- `uv run task survey` asks the search engines of SearXNG one time each, as `docs/search.md` tells.
- `uv run task bench` runs the audio and the video benchmark of the model service, as `docs/model-service.md` tells.
- ruff and ty check the harness, the toolkit and the tests with one set of rules, and they read the Python version from `requires-python`.
- The hook `unused code` checks the harness and the toolkit, and `CONTRIBUTING.md` tells how it works.
- The hook `import layers` checks the layers of "The layers", and that the harness and the toolkit do not import each other.
- `tests/test_packages.py` checks that each package that the harness or the toolkit imports is in its `pyproject.toml`.
  The environment also holds the packages of the tools, so without this test, an import of one of them fails only for a user.
- The environment holds the toolkit with the extra `torrent`.
  The torrent tests use the local swarm of `tests/toolkit/swarm.py`: a seeder and an HTTP tracker on 127.0.0.1, with no DHT, so they use no network.
  The fixture `local_network` gives the settings of `swarm.LOCAL_SETTINGS` to each `lt.session` of the toolkit.
  A torrent test replaces only libtorrent, its import, the clock, or the name of the platform, and not a function of the toolkit.
  For example, a subclass of `lt.session` gives an alert late and moves the clock past the wait, or sends SIGTERM during the download.
  The live tests use the free film Sintel of the Blender Foundation.
- The stub file of libtorrent declares its classes with a metaclass that ty does not accept.
  Thus ty refuses each property of `torrent_status`, `info_hash_t` and `stats_metric`, and the toolkit uses methods in their place, for example `torrent_file()` and `file_progress()`.
