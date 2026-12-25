# The toolkit

The toolkit is the command line `lmt`.
It is a Python package in the skill folder, at `plugins/lost-media-toolkit/skills/lost-media-search/toolkit/`, so it ships with the skill.
The distribution has the name `lost-media-toolkit`, and the import package is `lost_media_toolkit`.

## Start

An agent starts the toolkit with `uvx`, from the skill folder:

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
uvx --python 3.13 --from "<skill folder>/toolkit[torrent]" lmt torrent <info|get>
uvx --python 3.13 --from "<skill folder>/toolkit[browser]" lmt browser <URL>
```

- `uvx` needs no install step: it builds the package into its cache, and it writes nothing into the skill folder or into the current folder.
  The start command works when the current folder or the skill folder is read-only.
- The package runs on one minor version of Python, the one in the start command, because each package must have a build for it.
  `CONTRIBUTING.md` tells how the upgrade task raises the version.
- `uvx` reads the `pyproject.toml` of the toolkit and no lock file, so a user gets the newest version of each package that agrees with its limits.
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
| `lmt search` | `search.py` | A paid web search with operators, a period, sites, a type of file, a region and five kinds | `docs/search.md` |
| `lmt archive list`, `summary`, `changes`, `get`, `crawls` | `archive.py` | The captures of a page or a site in the Wayback Machine and Common Crawl | `docs/archives.md` |
| `lmt wiki search`, `page`, `comments`, `history`, `log`, `category`, `item` | `wiki.py` | The pages and the lists of a MediaWiki site, and the items of Wikidata | `docs/wiki.md` |
| `lmt forum list`, `thread`, `search` | `forum.py` | The boards and the threads of the community sites, and a paid web search for them | `docs/community.md` |
| `lmt text` | `text.py` | The text, the title and the links of a saved web page | `docs/archives.md` |
| `lmt ask`, `lmt transcribe` | `gemini.py` | A question to the model service about audio or video, and a transcript with times, in parts | `docs/model-service.md` |
| `lmt frame` | `media.py` | Full-size frames at exact times or at an interval | `docs/media.md` |
| `lmt sheet` | `sheet.py` | The preview frames of an item of the Internet Archive on one picture | `docs/sheet.md` |
| `lmt captions` | `captions.py` | Downloaded captions as clean text with times | `docs/media.md` |
| `lmt find-clip` | `find_clip.py` | The places of a short sound in long recordings | `docs/media.md` |
| `lmt compare` | `compare.py` | The parts that recordings share, by their sound and picture | `docs/media.md` |
| `lmt game-names` | `game_names.py` | The addresses and the file names in a game file | `docs/media.md` |
| `lmt torrent search`, `info`, `get` | `torrent.py` | A search in five torrent indexes, the file list of a torrent, and a download with no seeding | `docs/torrent.md` |
| `lmt browser` | `browser.py` | One page in a visible Chromium, as text, links and a screenshot | `docs/browser.md` |
| `lmt cost limit`, `lmt cost total` | `cost.py` | The cost limit of an investigation, and the total of its paid calls | `docs/costs.md` |
| `lmt init` | `investigation.py` | The folder of a new investigation | `docs/investigation.md` |
| `lmt log`, `lmt log add` | `log.py` | The search log of an investigation, and a step that `lmt` does not see | `docs/investigation.md` |
| `lmt check-stop` | `investigation.py` | What in `INVESTIGATION.md` does not agree with a stop, its open leads and entries, and its search log | `docs/investigation.md` |
| `lmt doctor` | `doctor.py` | One real call for each tool and service, or for one of them with `--only` | `docs/doctor.md` |

`lmt <command> --help` gives the options of each command, and the skill does not repeat them.
The help of most commands also gives the fields of the result and the error codes that need a decision.
The help of each command ends with the part "Examples", which has two or three full command lines with real values.

## How a command is made

Each command module defines its click command with `output.command`, and `commands/cli.py` adds it to the group.

```python
class CaptionsOptions(TypedDict):
    file: Path
    ...

@output.command("captions")
@click.argument("file", type=click.Path(...))
@click.option(...)
def captions(**options: Unpack[CaptionsOptions]) -> Result:
    ...
```

- `output.command` adds `--json`, runs the body, and changes each error into its output and its exit code.
  A new command also gets one entry in the table of `log_rules.py`, which tells if it writes a line into the search log, as `docs/investigation.md` tells.
- `output.command` also puts the examples of the command at the end of its help, from the table of `examples.py`, where a new command gets one entry.
  An example names only a free work, or a target that this repo also uses in another place.
  `test_examples.py` fails for a command with no example, and for an example with a command, an option or a value that click does not take, but it does not run the command.
- `short_help` of `output.command` and of a group is the line in the list of `lmt --help`.
  Click cuts the first sentence of the help when it is too long for this line, so such a command needs a `short_help`.
- The body calls a service, and returns a `Result` of `models/results.py`, or raises an error of `models/errors.py`.
- The options arrive as keyword arguments, and a `TypedDict` gives their types.
  An option whose name is a Python keyword, such as `--from`, has a different Python name, such as `since`.
- `commands/params.py` holds the parameter types that several commands share, as `docs/forms.md` tells.
  It also holds `folder_option` for the investigation folder, `investigation_option`, which is the same option for the paid commands, and `period_options` for `--from` and `--to`.
  `refuse` stops a command for options that do not go together, and `check_period` for a period that starts after its end.

## The layers

The package `lost_media_toolkit` has four layers, each one a folder.
A layer imports only the layers below it.

| Layer | Role | Modules |
| --- | --- | --- |
| `commands` | The options and the result of each command | `cli.py`, a module for each command in the table above, `archive_options.py`, `archive_text.py`, `forum_search.py`, `forum_text.py`, `search_options.py`, `search_text.py`, `torrent_text.py`, `wiki_comments.py`, `wiki_options.py`, `wiki_text.py`, `output.py`, `examples.py`, `log_rules.py` and `params.py` |
| `services` | The logic for one external service or one job | `archives.py`, `archived_page.py`, `page_changes.py`, `wayback_machine.py`, `common_crawl.py`, `crawl_reader.py`, `crawl_index.py`, `crawls.py`, `url_keys.py`, `pages.py`, `html_page.py`, `html_text.py`, `saved_page.py`, `records.py`, `wiki.py`, `wikidata.py`, `wiki_pages.py`, `wiki_comments.py`, `wiki_api.py`, `community.py`, `community_checks.py`, `proboards.py`, `proboards_page.py`, `reddit_captures.py`, `reddit_page.py`, `site_captures.py`, `post_html.py`, `fandom_discussions.py`, `fandom_api.py`, `frames.py`, `preview_frames.py`, `captions.py`, `clip_match.py`, `compare.py`, `shared_parts.py`, `recording_rows.py`, `sound_marks.py`, `game_names.py`, `torrent.py`, `investigation.py`, `stop_check.py`, `open_steps.py`, `step_points.py`, `report_count.py`, `entry_file.py`, `local_setup.py`, `video_sites.py`, `web_services.py`, `web_page.py`, `gemini.py`, `asked_media.py`, `transcription.py`, `media_source.py`, `model_service.py`, `kagi.py`, `ledger.py`, `search_log.py`, `torrent_indexes.py` and `torrent_rows.py` |
| `client` | Each boundary to the outside | `http.py`, `policies.py` (the rules for each host), `network.py` (the proxy and the certificates), `ports.py` (a TCP check, and a free port), `process.py`, `ffmpeg.py`, `state.py`, `bittorrent.py` (libtorrent and the swarm), `browser.py` (Playwright and Chromium), `video.py` (PyAV), `contact_sheet.py` (a sheet of pictures with text), `web_file.py` (a video at a URL), `files.py` (the investigation folder) and `terminal.py` (stdin, stdout and stderr) |
| `models` | The data types, the errors and the configuration | `results.py`, `captures.py`, `timestamps.py`, `codes.py`, `errors.py`, `config.py`, `env_file.py`, `clean_text.py`, `torrent_files.py`, `media.py`, `prices.py`, `search.py`, `site_sets.py`, `threads.py` and `transcript.py` |

Where a new module goes:

- A new command goes in `commands/`, with its options, its input checks and its result.
  `commands/cli.py` adds it to the group, in the order of the list of `lmt --help`, and its logic goes in a service.
- The logic for a new external service or a new job goes in `services/`, with the doctor checks of that service.
- A new boundary, for example a new library that connects to a network, goes in `client/`.
- A data type that two layers or two services use goes in `models/`.
  A data type that only one service uses stays in that service.
- A module that two services share, or a part of a long service, goes below the services in the services contract, with the reason in a comment.

The contracts of `[tool.importlinter]` in the `pyproject.toml` at the repo root check these rules in each layer:

- The modules of `commands` do not import each other.
  `cli.py` is above them, `output.py` is below them, and `examples.py`, `log_rules.py` and `params.py` are below `output.py`.
  `archive_options.py` and `archive_text.py` are parts of `archive.py`, `forum_text.py` and `forum_search.py` are parts of `forum.py`, `search_options.py` and `search_text.py` are parts of `search.py` that `forum_search.py` also uses, `torrent_text.py` is a part of `torrent.py`, and `wiki_comments.py`, `wiki_options.py` and `wiki_text.py` are parts of `wiki.py`, because of the file length.
- The services do not import each other, apart from the modules below them.
  `archives.py`, `archived_page.py` and `page_changes.py` are above the two archive services, because they ask the two.
  `pages.py` is the format of a page with its part `html_page.py`, and `url_keys.py` makes the URL key, which the two archive services share.
  `crawl_reader.py`, `crawl_index.py`, `crawls.py` and `records.py` are parts of the Common Crawl service, because of the file length.
  No other service uses these seven modules, but `saved_page.py` uses the two for the format of a page.
  `wiki_api.py` has the calls of the API of a wiki, and `wiki_pages.py` above it reads the pages, and only the wiki services and the readers of Fandom use them.
  `community.py` and `community_checks.py` are above the readers of the community sites, `proboards_page.py` and `reddit_page.py` are the parsers of two of them, and `fandom_api.py` is below the two that read Fandom.
  `site_captures.py` asks `wayback_machine.py` for these two readers, `post_html.py` has the links and the pictures of a post for the two parsers, and `html_text.py` has the text of an element for each HTML reader.
  `model_service.py` and `media_source.py` are the calls of the model service and the media of a question, `asked_media.py` is a part of `gemini.py` because of the file length, and no service other than `gemini.py`, `asked_media.py` and `transcription.py` uses them.
  `torrent_rows.py` is a part of `torrent_indexes.py`, and `shared_parts.py` and `recording_rows.py` are parts of `compare.py`, because of the file length.
  `sound_marks.py` has the marks that `clip_match.py` and `compare.py` share.
  `open_steps.py`, `step_points.py` and `report_count.py` are parts of `stop_check.py`, and `entry_file.py` below them reads the lines of `INVESTIGATION.md`.
  `ledger.py` and `search_log.py` are files of the investigation, and they are below the services that use them.
- In `client`, `ports.py`, `state.py` and `terminal.py` are the lowest modules, then `network.py`, `policies.py`, `process.py` and `web_file.py`, then the others, and `contact_sheet.py` above them.
- In `models`, `transcript.py` and `threads.py` are above the other data types, and those are above `clean_text.py`, which is above `config.py`, `config.py` is above `errors.py`, and `errors.py` is above `codes.py`.

### The shared core

The commands and the services use these modules for each task that two of them share.

| Module | Use |
| --- | --- |
| `models/config.py`, `clean_text.py` | `VERSION`, `gemini_key()`, `require_gemini_key()`, `kagi_key()`, `require_kagi_key()`, `model()`, `mask(url)`, `redact(text)`, `redact_data(data)`, `clean(text)` (a text with no secret, for a file), `KEY_VARIABLES`, `gemini_remedy()`, `kagi_remedy()` and `YT_DLP`, the start command of yt-dlp |
| `models/errors.py`, `models/codes.py` | The error classes, `Partial` for what a command saved before it stopped, and each code |
| `models/results.py` | `Result`, `Shown`, `Check`, `service_problem`, `sentence` and `count_text`, a count with its noun |
| `models/prices.py`, `services/ledger.py` | The cost of a paid call, and the ledger with the check before the call, as `docs/costs.md` tells |
| `models/timestamps.py` | `moment`, the time of a timestamp of 4 to 14 digits, `valid_timestamp`, `in_period`, `distance`, `first_second`, `last_second`, `first_day` and `last_day` of a period, `iso` and `iso_time`, a time as ISO 8601, and for a time in media `clock`, `seconds_of` and `media_time` |
| `client/state.py` | `state_dir`, `ensure`, `held`, `lock`, `pace`, `write_private`, `write_json`, `read_json`, `write_cache`, `read_cache`, `drop_oldest`, `drop_older`, `keep_next_part` and `next_part` (the place of a list that `--resume` continues), and `replace`, which waits up to 1 s while another process has the file open |
| `client/files.py` | `find_investigation`, `selected` (the folder of `--investigation` for all files of a command), `require_investigation` (which stops the command when there is none), `investigation_folder`, `append_line`, `lock_name`, `changed`, `result_path`, `check_out` (the check of the place of a result file), `require_file` (the check of a file that the user names), `write_result` (a file in one step), `part_file` (a hidden file for the bytes that arrive), `slugify` and `now` |
| `client/terminal.py` | `warn`, `progress`, `echo`, `use_utf_8` and `read_input`, the bytes of stdin |
| `client/http.py` | `Client` with `get`, `get_part`, `post` and `download`, `check_ok` and `json_body`: the one client for the services of the web, as `docs/http.md` tells |
| `client/policies.py` | `HostPolicy`, the time limits, the pace, the retries and the temporary errors of one host, `policy_of`, `retry_after` and `check_redirects` |
| `client/ports.py`, `client/network.py` | `refusal`, the reason why a host does not accept a connection, and `free_port`. `session`, the httpx client with the proxy and the certificates, and `check` |
| `client/process.py` | `run`, the one place that starts a process, and `temporary_folder`, as `docs/processes.md` tells |
| `client/ffmpeg.py` | `probe`, the length and the streams of a file, `extract_audio`, `extract_samples`, `extract_for_comparison`, `sound_start` and `cut` |
| `commands/output.py` | `command`, `usage_error`, `partial`, a result with an error, and `saved` for the lines of a saved file and its text |
| `services/pages.py`, `services/sound_marks.py` | The extension, the charset and the text of a page, and `write_text`. `marks`, the marks of a sound for `lmt find-clip` and `lmt compare` |

### The environment

| Variable | Use | Default |
| --- | --- | --- |
| `KAGI_API_KEY` | The key for `search` and `forum search` | None: these two commands stop with exit code 3 and name the web search of the harness |
| `GEMINI_API_KEY` | The key for `ask` and `transcribe` | None: these two commands stop with exit code 3 and `gemini_remedy()` |
| `LMT_GEMINI_MODEL` | The model for `ask` and `transcribe` | `gemini-helium` |
| `LMT_HOME` | The state folder | The state folder of the platform, from `platformdirs` |
| `LMT_ENV_FILE` | The path of the `.env` file, for the tests and for a person who keeps it in another place | `~/.config/lost-media-toolkit/.env` on each system |
| `GOOGLE_API_KEY` | Not used. `lmt doctor` gives a warning when it is set, because the Google library prefers it | None |

An empty variable, or one with only spaces, is the same as no variable.
No output shows the value of a key or the password of a proxy.
`config.redact` changes each key of the environment and of the `.env` file, and each proxy password, to `***` in plain text, in each text value of the JSON envelope before it encodes the JSON, and in each result file.
A file with the content of a source, such as a page or captions, stays as it is.
`config.mask` shows a proxy URL with `***` for the password.

### The `.env` file

`models/env_file.py` reads one file in a fixed place, and `config.variable` uses it when the environment has no value.

- It gives the first four variables of the table, and no proxy or certificate, because yt-dlp and ia do not read the file.
- A line is `NAME=value`, also with `export`, quotes or a comment after a space and `#`.
- A file that cannot be read stops no command: the check `env file` of `lmt doctor` tells the problem, with the number of a wrong line and never its text, because it can be a key.

### The state folder

The state folder is `$LMT_HOME`, with `~` expanded and made absolute, or else the state folder of the platform.
`state.ensure` makes a part of it when a command needs it, and a folder that cannot be made or written stops the command with `not_writable` (2) and the remedy for `LMT_HOME`.

| Path | Content |
| --- | --- |
| `locks/` | The lock files |
| `pace/<host>` | The time of the last request to the host |
| `cache/` | Cached files, with their age from the file time |
| `archive/`, `commoncrawl/` | The next part of an archive command, and the keys of the crawl indexes, as `docs/archives.md` tells |
| `browser/`, `wiki/` | Chromium, and the next part of a list of a wiki, as `docs/browser.md` and `docs/wiki.md` tell |
| `uploads.json`, `transcripts/` | The uploads to the model service, and the transcripts that are not complete |

`held(name)` keeps a lock across processes for a `with` block.
A lock that stays busy for 600 s, or for the `timeout` of the caller, stops the command with exit code 3 and the code `state_locked`.
`write_private` and `write_cache` write a temporary file and replace the old file in one step, and `write_private` gives the file mode 0600.
A record that does not exist or does not parse reads as `None`.

### Result files

- The investigation folder is the nearest folder, from the current folder upward, that holds `INVESTIGATION.md`, or else the current folder.
  The option `--investigation` can name it, and each file of the command then goes there.
  A paid command, `lmt log` and `lmt check-stop` need this folder.
- `files.result_path(command, subject, extension)` gives `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<extension>`, and makes the folder.
  It makes the file empty at once, and adds `-2`, `-3` and so on, so that two processes never get one name.
- With `out=PATH` from the option `--out`, it gives that path with no number, so the user can replace a file.
- A path of `--out` that cannot be written gives the code `not_writable` with exit code 2.
  A command that sends a request calls `files.check_out` before the first one, so no answer, and no paid answer, is lost.
  Only `torrent get` makes its folder later, as `docs/torrent.md` tells.
  The check makes the folder of the path, and the folder must accept a new file.
  It does not change a file that is there, and a file that is read-only also gives this code.
- A slug keeps the letters, the digits and the combining marks of each script in lower case, with hyphens, to 60 characters and 120 bytes.
  A name that Windows reserves for a device, such as `con`, gets `-1`.
- A command that gives a list sets `items` (one line of plain text for each item), `items_field` (the name of the list in `data`) and `subject`.
  When the plain text has more than 4,000 characters or more than 25 items, the full text goes to a `.txt` file, and stdout gives a first line with the count and the path, then the rest of the heading and the first 5 items.
  With `--json`, the full result goes to a `.json` file, the list in `result` keeps the first 5 items, `files` names the file, and `summary` gives the count and the path.
  A command that sets `whole` keeps its text on stdout: `lmt doctor` and `lmt check-stop`, because the agent needs each check and each point, `lmt log` with at most 25 entries, and `lmt archive summary`, which writes its own file.
  A command that sets `shown` always writes the file, and stdout gives the lines and the data of `shown`: `lmt search` with 20 rows and short snippets, `lmt forum search` with 10 such rows for each site, `lmt log` with the last 25 of more entries, and `lmt wiki page`, `item` and `comments` when a list has more than 25 rows.
  `note` of `shown` is the text before the path of the file in the first line, and `more` holds lines that follow the items in the text file.
  `last_line` ends the plain text on stdout, also when the items go to a file.
- When the file cannot be written, for example in a read-only folder, stdout holds the full result, with a warning.
  A command whose result is a file stops with `not_writable` before its work: `archive get`, `summary` and `changes`, `wiki page`, `wiki comments`, `forum thread`, the wiki lists with `--text`, `browser`, `frame`, `sheet`, `captions` and `text`, and `compare`, `log` and `transcribe` with `--out`.

### A partial result

At a rate limit, a daily limit or the cost limit, a command keeps what it saved: it catches the error, adds a `Partial`, and raises the error again.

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

Click finds an incorrect option, a missing argument or an unknown command before the body of the command starts.
With `--json` on the command line, `cli.start` gives such an error as the usual envelope, with the code `usage` and exit code 2.
`command` is then the last command or group that click found, or `lmt` when it found none.
With no `--json`, the text of click stays.

`docs/forms.md` gives each exit code with its error class, and each error code with its one meaning and its one exit code.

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
The live tests of one run share one `LMT_HOME`, because the time of the last request to each host is there: so run live tests in one process, and not in parallel.
Thus a test writes nothing into the state folder of the user, and two test runs at the same time do not share a lock.

- The tests are in four folders of `tests/toolkit/`, one for each layer.
  The shared helpers are at the top: `conftest.py`, `command_lines.py`, `fake_web.py`, `fake_browser.py`, `fake_crawls.py`, `kagi_web.py`, `log_run.py`, `crawl_list.py`, `make_media.py`, `count_film.py`, `compared.py`, `media_server.py`, `local_proxy.py`, `model_web.py`, `recorded.py`, `record.py`, `sheet_run.py`, `trimmed.py`, `trimmed_reddit.py` and `swarm.py`, with tests in `test_recorded.py`, `test_trimmed.py` and `test_crawl_list.py`.
  The folder `recorders/` holds one recorder module for each service.
  The folder `benchmark/` holds the benchmark of the model service, with its tests in `test_benchmark.py`.
  A test of a command goes through the command line, so it is in `commands/`.
- `uv run task test` runs the tests of the harness and of the toolkit in one run, with 100% coverage of lines and branches for each code base.
- `uv run task start`, and `uv run task start-browser` for `lmt browser`, run the tests with the mark `start`: they start `lmt` and yt-dlp with the start commands of the skill, from a copy of the skill folder.
  They get packages from PyPI, `lmt doctor` runs with `--local`, and those of `lmt browser` need a display and download Chromium.
- CI runs the first command on Linux, and no workflow runs a test on macOS.
  The workflow `Systems` runs the tests of the toolkit with no coverage, then the start tests and those of `lmt browser`, on Linux and on Windows.
- `uv run task live` runs the tests with the mark `live`, which call real services, and all start tests, so it needs a display.
  Those of the paid commands cost money, and they find a key only in the environment variables `KAGI_API_KEY` and `GEMINI_API_KEY`, because no test reads the `.env` file of the user.
  CI does not run those with the mark `live`.
  A person starts the workflow `Live on Windows` for those of `lmt frame` and `lmt doctor`, with `gh workflow run live.yml --ref <branch>`, and `Live readers` runs those of the community sites each week.
- A fake answer of a service is a recorded answer of the real service, apart from the cases that `docs/recordings.md` gives.
- ruff and ty check the harness, the toolkit and the tests with one set of rules, and they read the Python version from `requires-python`.
- The hook `unused code` checks the harness and the toolkit, and `CONTRIBUTING.md` tells how it works.
- The hook `import layers` checks the layers of "The layers", and that the harness and the toolkit do not import each other.
- `tests/test_packages.py` checks that each package that the harness or the toolkit imports is in its `pyproject.toml`.
  The environment also holds the packages of the tools, so without this test, an import of one of them fails only for a user.
- The environment holds the toolkit with the extras `browser` and `torrent`.
  `docs/torrent.md` tells how the torrent tests run with no network.
