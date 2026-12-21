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
| `lmt wayback` | `archives.py` | The captures of a page in the Wayback Machine |
| `lmt commoncrawl` | `archives.py` | The captures of a page in the Common Crawl index |
| `lmt ask` | `gemini.py` | A question to the model service about audio or video |
| `lmt transcribe` | `gemini.py` | A transcript with times, in parts |
| `lmt frame` | `media.py` | Full-size frames at exact times or at an interval |
| `lmt captions` | `captions.py` | Downloaded captions as clean text with times |
| `lmt torrent info`, `lmt torrent get` | `torrent.py` | The file list of a torrent, and a download with no seeding |
| `lmt init` | `investigation.py` | The folder of a new investigation |
| `lmt doctor` | `doctor.py` | One real call for each tool and service |

A command that has its options but not its body stops with the code `not_built` and exit code 1.
`lmt <command> --help` gives the options of each command.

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
- `config.py` holds the version and the region table.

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

1. `cli`
2. `doctor`
3. `gemini | search`
4. `archives | captions | investigation | media | searxng | torrent`
5. `http`
6. `output | params`
7. `state`
8. `config`
9. `errors`

## Tests and gates

The tests and the gates of the toolkit are in `toolkit-tests/` at the repo root, so they do not ship.
`toolkit-tests/` is a separate uv project on Python 3.13, with its own `uv.lock`, because the harness uses a newer Python.
It installs the toolkit from its folder as a normal package, not as an editable one, so a test run writes nothing into the plugin folder.

- `uv run task test` runs the tests of the harness, then the tests of the toolkit, each with 100% coverage of lines and branches.
- `uv run task live` runs the tests with the mark `live`, which call real services.
  CI does not run them.
- `uv run task bench` is the command for the audio and the video benchmark.
  The benchmark runner is not built, so the task stops with exit code 1.
- ruff checks the toolkit with the rules of the repo and with Python 3.13 as its target.
- The hook `ty toolkit` checks the types of the toolkit and its tests on Python 3.13, with the packages of `toolkit-tests/`.
  The `ty` hook of the harness does not read these folders.
- The hook `import layers toolkit` checks the layers above.
