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

| Command | Module | What it does |
| --- | --- | --- |
| `lmt search` | `search.py` | A web search through a local SearXNG process |
| `lmt wayback` | `archives.py`, `wayback_machine.py` | The captures of a page in the Wayback Machine |
| `lmt commoncrawl` | `archives.py`, `common_crawl.py`, `crawls.py` | The captures of a page in the Common Crawl index |
| `lmt ask` | `gemini.py` | A question to the model service about audio or video |
| `lmt transcribe` | `gemini.py` | A transcript with times, in parts |
| `lmt frame` | `media.py` | Full-size frames at exact times or at an interval |
| `lmt captions` | `captions.py` | Downloaded captions as clean text with times |
| `lmt torrent info`, `lmt torrent get` | `torrent.py`, `bittorrent.py`, `torrent_files.py` | The file list of a torrent, and a download with no seeding |
| `lmt init` | `investigation.py` | The folder of a new investigation |
| `lmt doctor` | `doctor.py` | One real call for each tool and service |

A command that has its options but not its body stops with the code `not_built` and exit code 1, and `lmt <command> --help` gives the options of each command.

### lmt init

`lmt init <name> [--in DIR]` makes `<DIR>/<slug>/` with `INVESTIGATION.md` from `templates/INVESTIGATION.md`, an empty `search-log.md`, and the folders `contacts/`, `posts/` and `files/`.
The template gives the title, the date and the sections, with a note in each section.
It is the one source of the section headings of the entry file.
The command never writes over a file: a folder that exists gives the code `folder_exists`, a name with no letters or digits gives `invalid_name`, and a folder that cannot be made gives `folder_not_made`, each with exit code 2.

### lmt wayback and lmt commoncrawl

`docs/archives.md` tells how the two archive commands work.

### lmt doctor

`lmt doctor` runs each check, and a failure does not stop the next check.
Each check gives `name`, `state` (`ok`, `fail` or `skip`), `detail` and `remedy`.
When a check fails, the exit code is 3, the code is `checks_failed`, and the result still holds each check.

| Check | Call | Module |
| --- | --- | --- |
| state folder | Write and delete a file in the state folder | `doctor.py` |
| uv | `uv --version` | `doctor.py` |
| ffmpeg | `ffmpeg -version`, with the program of `imageio_ffmpeg.get_ffmpeg_exe()` | `doctor.py` |
| yt-dlp | `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --version` | `doctor.py` |
| ia | `uvx --from internetarchive ia --version` | `doctor.py` |
| Wayback | The availability API and one CDX line for `example.com` | `archives.py` |
| Common Crawl | The list of crawls, and one index query on the newest crawl | `archives.py` |
| Gemini key | `GEMINI_API_KEY` is set, and a warning when `GOOGLE_API_KEY` is also set | `doctor.py` |
| torrent | Load `libtorrent`. With no extra, the state is `skip` | `torrent.py` |

A command module adds its own checks with its function `doctor_checks()`, which gives a list of functions that each return an `output.Check`.
`doctor.checks()` puts them in this order: the state folder, uv, ffmpeg, yt-dlp and ia, then `searxng`, `archives`, the key, `gemini` and `torrent`.
A check gives a failure as a `Check` with the state `fail`.
When a check raises a toolkit error, the doctor changes it into a failure with the name of the check function, so the next check still runs.
The checks of the tools run each program through `process.run`, and the first `uvx` call gets the tool from PyPI, so its time limit is 300 s; with no `uvx`, the remedy is the install of uv, and else it is "Allow access to pypi.org."

### lmt torrent info and lmt torrent get

`torrent.py` holds the two commands, and `bittorrent.py` holds each call to libtorrent.
`torrent_files.py` holds the file list, the flags and the text, with no libtorrent.

- `libtorrent` comes from the extra `torrent`.
  `bittorrent.py` imports it at the top of the module in a `try` block and keeps the `ImportError` in `LOAD_ERROR`, so each other command works in the base install.
- With no libtorrent, a torrent command stops with exit code 3, and the code `extra_missing` gives the start command with the extra.
  The code `libtorrent_not_loaded` is for a library that does not load on the platform, for example when `MSVCP140.dll` is missing on Windows.
- `load_torrent_file` reads a `.torrent` file, and `parse_magnet_uri` reads a magnet.
  Another source gives `invalid_source` with exit code 2.
- The libtorrent wheels need macOS 15 or later, so uv cannot install the extra on an older macOS.
- The session listens on port 0, so the system gives a free port and two runs do not collide.
  The DHT has fixed bootstrap nodes, because an empty DHT gives no metadata for a magnet with no tracker.
  The settings `enable_lsd`, `enable_upnp` and `enable_natpmp` are off, so the session does not announce itself on the local network or open a port on the router.

`lmt torrent info <FILE.torrent|MAGNET> [--timeout 90]`:

- The torrent has the flag `upload_mode`, so no content arrives, and its folder is a temporary folder.
  The field `downloaded` gives the bytes of content, which is 0.
  The setting `unchoke_slots_limit` stays at its default, because 0 makes the metadata slow.
- A magnet waits for its metadata until the time limit.
  With no metadata, the command stops with `no_metadata` and exit code 4, and the result holds what the magnet gives.
  A dead magnet gives only this time-out, and spy peers on the DHT look like life, so only metadata is proof.
- The scrape asks each tracker for its seeds and leechers, for up to 10 s.
  A tracker gives one answer for each local address, so only a reply ends the wait, and a failure stays in the result as `error`.
- When a tracker or a web seed is on `archive.org`, the result names the item in `archive_item`, and the text tells the agent to get the files over HTTP.
  There is no scrape, because a scrape of such a torrent says "dead", and its direct web seeds are stale.
  A `.torrent` file of the Internet Archive needs no swarm.
- The result has `name`, `infohash` (version 1, or the first 20 bytes of the version 2 hash), `metadata`, `private`, `total_size`, `files`, `trackers`, `web_seeds`, `scrape`, `archive_item` and `downloaded`.
  Each file has `index` (from 0, as in libtorrent), `path` (where libtorrent changes each `..` to `_`), `size` and `flag`.
- `flag` is `pad`, `unsafe path` (absolute, or with `..`), `double extension` (for example `x.mp4.exe`, but not `Setup 1.2.exe`), `executable` (`.exe`, `.scr`, `.bat`, `.lnk`, `.js`, `.cmd`, `.com`, `.msi`, `.ps1`, `.vbs`), `archive` (`.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.tgz`, `.bz2`, `.xz`, `.zst`, `.cab`) or null.

`lmt torrent get <FILE.torrent|MAGNET> --files 0,2 --dest DIR [--idle-timeout 600] [--max-size 10]`:

- `DIR` is a new folder, or the folder of an earlier attempt for the same torrent.
  A folder with other files gives `dest_in_use`.
- The command checks the selection before the download.
  An index that is not in the list, or a pad file, gives `invalid_index`.
  A torrent of the Internet Archive gives `use_http` with the HTTP URL of each selected file, because its web seeds stop a download of selected files at 96 to 98%.
  More than `--max-size` GB (10^9 bytes) gives `too_large`.
  Each of these has exit code 2.
  A `.torrent` file gets the check before the swarm, and a magnet after its metadata.
- A magnet gets its metadata for up to `--idle-timeout` seconds, in a torrent with the flag `upload_mode` and a temporary folder, because libtorrent makes each empty file when the metadata arrives.
  The command then removes that torrent, or stops with `session_stuck` and exit code 4 when libtorrent does not confirm the removal in 10 s.
  The download is a new torrent with the file priorities from the start.
  A seed closes the connection to a peer that wants no data, so `upload_mode` and `default_dont_download` cannot stay during the download.
- A lock in the state folder lets one `get` run for each torrent, and a second run gives `torrent_busy` with exit code 2.
- After the check, the command writes `.lmt-torrent.json` in `DIR` with the infohash, the indexes and the date of each attempt, so that the agent calls a torrent dead only after attempts over 7 days.
  A `DIR` that cannot be written, or a disk error during the download, gives `dest_not_writable` with exit code 2.
- When no byte arrives for `--idle-timeout` seconds, the command saves the resume data in `.lmt-torrent.resume` and stops with `no_peers` and exit code 4.
  It counts bytes and not pieces, because one large piece can take longer than the idle time.
  A magnet with no metadata stops with `no_metadata`, and Ctrl-C and SIGTERM also save the resume data.
  The next attempt with the same `DIR` uses the resume data, and it ignores a damaged file.
- At completion, the command writes the disk cache to the files, then removes the torrent with no resume data, so it does not seed.
  Then it removes the executable bits of each downloaded file, because libtorrent sets them for a file that the torrent marks as executable.
  It deletes the `.parts` file, which holds the bytes of the edge pieces of the other files, and the resume file.
  It never runs or extracts a file.
- Both commands announce to the trackers and the DHT, so other peers can see the IP address, and during a download the client also uploads.
  A progress line goes to stderr each 10 s.
- The result has `dest`, `files` (`index`, `path`, `size`, `done`), `progress`, `complete`, `attempts` and `stopped_reason` (`complete`, `no peers` or `no metadata`), and the envelope `files` give the absolute paths.

## How a command is made

Each command module defines its click command with `output.command`, and `cli.py` adds it to the group.

```python
class WaybackOptions(TypedDict):
    url: str
    ...

@output.command("wayback")
@click.argument("url")
@click.option(...)
def wayback(**options: Unpack[WaybackOptions]) -> output.Result:
    ...
```

- `output.command` adds `--json`, runs the body, and changes each error into its output and its exit code.
- The body returns an `output.Result`, or raises an error of `errors.py`.
- The options arrive as keyword arguments, and a `TypedDict` gives their types.
  An option whose name is a Python keyword, such as `--from`, has a different Python name, such as `since`.
- `params.py` holds the parameter types that several commands share: `TIME` (seconds, `MM:SS` or `HH:MM:SS`), `TIMES`, `INDEXES`, `NAMES`, `WAYBACK_TIMESTAMP` and `REGION`.

## The shared core

The command modules use these modules for each task that two commands share.

| Module | Use |
| --- | --- |
| `config.py` | `VERSION`, `REGIONS`, `gemini_key()`, `require_gemini_key()`, `model()`, `proxies()`, `proxy(region)`, `mask(url)`, `secrets()` and `KEY_REMEDY` |
| `errors.py` | The error classes, and `Partial` for what a command saved before it stopped |
| `state.py` | `state_dir`, `ensure`, `held`, `lock`, `pace`, `write_private`, `write_json`, `read_json`, `write_cache` and `read_cache` |
| `output.py` | `command`, `Result`, `Check`, `warn`, `progress`, `investigation_folder`, `result_path` and `slugify` |
| `http.py` | `Client` with `get` and `download`, `HostPolicy`, `check_ok`, `json_body` and `retry_after` |
| `process.py` | `run`, `start`, `is_running`, `stop` and `log_tail`: the one place that starts a process, as `docs/processes.md` tells |
| `pages.py` | The extension, the charset and the text of an archived page, and `write_text` |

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
`output` changes each value of `config.secrets()` to `***` in plain text, in each text value of the JSON envelope before it encodes the JSON, and in each result file.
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
- `output.result_path(command, subject, extension)` gives `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<extension>`, and makes the folder.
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
  Warnings go to stderr, and `output.warn` also keeps each warning for the JSON envelope.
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
| 4 | `ServiceFailedError` | A service that failed after the retries, or a dead proxy |
| 5 | `RateLimitedError` | A rate limit or a daily limit, with the partial result saved |

An exception that the toolkit does not expect becomes the code `defect` with exit code 1.

## Import layers

A module imports only the modules of the layers below it.
Modules in one layer with `|` between them do not import each other.

From the top: `cli`, `doctor`, `gemini | search`, `archives | captions | investigation | media | searxng | torrent`, `common_crawl | wayback_machine`, `crawls | pages | records`, `bittorrent | http | process`, `output | params | torrent_files`, `state`, `config`, `errors`.

## Tests and gates

The tests and the gates of the toolkit are in `toolkit-tests/` at the repo root, so they do not ship.
`toolkit-tests/` is a separate uv project on Python 3.13, with its own `uv.lock`, because the harness uses a newer Python.
It installs the toolkit from its folder as a normal package, not as an editable one, so a test run writes nothing into the plugin folder.
Each test runs in a temporary folder with its own `LMT_HOME`, so it writes nothing into the state folder of the user, and two test runs do not share a lock.

- `uv run task test` runs the tests of the harness, then the tests of the toolkit, each with 100% coverage of lines and branches.
- `uv run task live` runs the tests with the mark `live`, which call real services, and CI does not run them.
- `uv run task bench` is the command for the audio and the video benchmark, and its runner is not built, so it stops with exit code 1.
- ruff checks the toolkit with the rules of the repo and with Python 3.13 as its target.
- The hook `ty toolkit` checks the types of the toolkit and its tests on Python 3.13, with the packages of `toolkit-tests/`, and the `ty` hook of the harness does not read these folders.
- The hook `import layers toolkit` checks the layers above.
- `toolkit-tests/` installs the toolkit with the extra `torrent`.
  The torrent tests use the local swarm of `tests/swarm.py`: a seeder and an HTTP tracker on 127.0.0.1, with no DHT, so they use no network.
  The live tests use the free film Sintel of the Blender Foundation.
- The stub file of libtorrent declares its classes with a metaclass that ty does not accept.
  Thus ty refuses each property of `torrent_status`, `info_hash_t` and `stats_metric`, and the toolkit uses methods in their place, for example `torrent_file()` and `file_progress()`.
