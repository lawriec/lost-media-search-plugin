# 0002: Lost Media Toolkit, technical specification of the toolkit

Status: Active

For [PRD 0002](prd.md).

This file gives the structure and the interfaces of the toolkit `lmt`, so that several agents can build parts that fit together.
The PRD holds the decisions, and this file does not change them.
A line or a table that starts with "Proposed:" holds a detail that neither the PRD nor a record decides.
A detail with the mark "Proposed:" is as binding for the build as each other line.
The mark shows that the detail comes from this file, so the build can change it and give the reason.
A file name in parentheses is a record in [records/](records/).

## Layout

```text
plugins/lost-media-toolkit/skills/lost-media-search/toolkit/
├── pyproject.toml        distribution lost-media-toolkit, script lmt, extra torrent, cache-keys
└── src/lost_media_toolkit/
    ├── commands/         the options and the result of each command
    │   ├── cli.py, output.py   the click group and each command in it; the command wrapper, plain text, the JSON envelope, large results
    │   ├── params.py     the click parameters that several commands share: times, lists, timestamps, regions, archive options
    │   └── search.py, wayback.py, commoncrawl.py, gemini.py (ask, transcribe), media.py (frame), captions.py, torrent.py, investigation.py (init), doctor.py
    ├── services/         the logic for one external service or one job, and its doctor checks
    │   ├── searxng.py, searxng_checks.py, searxng_google.py, searxng_results.py, searxng_server.py, searxng_settings.py, gemini.py   the proxy check, the search and the checks of its answer; the checks for lmt doctor; the end of the Google engines; the order of the results; the install and the processes of SearXNG; its engines and its other settings; the question of lmt ask, and the model checks; below the services: model_service.py (the key, upload, request, daily limit) and media_source.py (a file or a YouTube URL), and transcription.py (parts, resume)
    │   ├── wayback_machine.py, common_crawl.py, crawls.py, pages.py, records.py   the CDX list and one capture; the crawl loop and one record; the list of crawls; the charset and the text of a page; one ARC or WARC record
    │   ├── frames.py, captions.py   the times and the files of lmt frame; the conversion of captions to clean text
    │   ├── torrent.py    the torrent jobs: the checks before a download, the attempts, the end of a download
    │   └── investigation.py, local_setup.py, video_sites.py, web_services.py   the folder of a new investigation; the doctor checks of the state folder and of the programs, of the sites that yt-dlp reads, and of the services that the skill reads with one plain request
    ├── client/           each boundary to the outside
    │   ├── http.py       one HTTP client: User-Agent, time limits, retries, Retry-After, pacing for each host
    │   ├── process.py    the one place that starts a process (ruff TID251 bans it elsewhere): a list of arguments, no shell, a time limit, errors 3 and 4, secrets masked; a program to its end, or a long process
    │   ├── ports.py      a TCP check of a host and a port, and a free local port
    │   ├── state.py      the state folder, lock files, process records, cached files
    │   ├── files.py, terminal.py   the investigation folder and the result files; stdout and stderr, with each secret masked
    │   └── bittorrent.py, video.py, ffmpeg.py   the optional import of libtorrent, and each call to it; each call to PyAV, which reads a URL through web_file.py on network.py; each call to ffmpeg: the length and the streams of a file, cut, audio extraction
    ├── models/           the data types, the errors and the configuration
    │   ├── results.py, errors.py   the result of a command and of a doctor check; the error classes: code, exit code, and the three parts of the message
    │   ├── media.py, transcript.py   the length and the streams of a file; the lines of a transcript, and the join of two parts
    │   └── config.py, torrent_files.py, timestamps.py   the environment variables, the region table, the default model, the masking of secrets; the file list of a torrent, its flags and its text; the time of an archive timestamp
    └── templates/        INVESTIGATION.md
```

- A Python file has at most 400 lines, because of the repo gate `python-file-length`.
- The import layers are `commands`, `services`, `client` and `models`, and a layer imports only the layers below it.
  The modules of `commands` do not import each other, apart from `cli.py` above them and `output.py` and `params.py` below them.
  The services do not import each other, apart from `crawls.py`, `pages.py` and `records.py` below them, which the archive services share, `searxng.py`, `searxng_google.py`, `searxng_results.py`, `searxng_server.py` and `searxng_settings.py`, which only the search service with `searxng_checks.py` uses, and `model_service.py` and `media_source.py`, which `gemini.py` and `transcription.py` share.
- `client/bittorrent.py` imports `libtorrent` at the top of the module in a `try` block, and keeps the `ImportError`, so that the base install does not need the extra; a torrent command then stops with exit code 3.

## Start and state

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
uvx --python 3.13 --from "<skill folder>/toolkit[torrent]" lmt torrent <info|get>
```

- The Python version is 3.13, because `libtorrent` has no wheel for 3.14 or later (2026-12-21-research-torrents.md).
- `uvx` writes nothing into the skill folder, so a read-only plugin cache works; `uv run --project` writes `.venv` and `uv.lock` there (2026-12-21-research-other-harnesses.md).
  A test shows that the start command works from a read-only current folder and from a read-only skill folder.
- The repo is one uv workspace on Python 3.13, with the harness at the root and the toolkit as its member, one lock file, and the settings of each gate in the root `pyproject.toml`; the toolkit tests are in `tests/toolkit/`, and `uv run task upgrade` tries the next Python version.
- `uvx` keeps a stale build when the code changes and the version does not, and `[tool.uv] cache-keys = [{file = "pyproject.toml"}, {file = "src/**/*.py"}]` corrects this (tested in the same record).
- Proposed: `requires-python = ">=3.13,<3.14"`, the build backend is `uv_build` as in the repo, and the second cache key is `src/**/*`, so that a change to a template also causes a new build.
- Proposed: the base packages are `click`, `httpx`, `warcio` (ARC and WARC), `beautifulsoup4` (charset and page text), `imageio-ffmpeg` (ffmpeg, no ffprobe), `av` (the frames of `lmt frame`), `certifi` (the CA bundle), `platformdirs`, `filelock` (a lock across processes for the pacing) and `psutil` (the start time, the children and the stop of a long process, by its pid); the `torrent` extra holds only `libtorrent`, which also reads a `.torrent` file; the calls of the model service go through `client/http.py` and not through `google-genai`, which adds 1.1 s to the start of each command and does its own retries in silence.
  The maintainer confirmed `psutil`.
- The toolkit downloads no model and no binary at run time, and it writes nothing into the plugin folder: results go to the investigation folder, and state goes to the state folder.

Proposed: the state folder is `$LMT_HOME`, or else `platformdirs.user_state_dir("lost-media-toolkit")`, with this content.

| Path | Content |
| --- | --- |
| `searxng/src/<commit>/` | the SearXNG source at the pinned commit, from the GitHub archive file, so git is not necessary |
| `searxng/venv/` | the environment of SearXNG, made with the `uv` on PATH |
| `searxng/<name>.yml`, `.json`, `.log`, `.tmp/` | for one process (`default` or a region code): the settings with mode 0600, as JSON, which is also YAML, so the toolkit needs no YAML package; the pid, port, start time and a hash of the commit, the settings, the contact address and the proxy; the log; its temporary folder, because another user can own the SearXNG cache in the shared one |
| `cache/collinfo.json` | the list of Common Crawl crawls, read again after 7 days |
| `pace/<host>`, `locks/` | the time of the last request to the host, under a lock file in `locks/`; a character that is not safe in a file name, such as `:`, becomes `_` |
| `uploads.json`, `transcripts/` | the uploads to the model service: hash of the file, name at the service, expiry; the finished parts of each transcript that is not complete |

| Variable | Purpose | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | the key for `ask` and `transcribe` | none: these two commands stop |
| `LMT_GEMINI_MODEL` | the model for `ask` and `transcribe` | `gemini-helium` |
| `LMT_PROXY_<REGION>` | the proxy for one region, for example `LMT_PROXY_JP=socks5h://user:pass@host:port` | none: no proxy |
| `LMT_CONTACT` | the contact address of the user, for the search engines that need one | none: these engines are off, and `doctor` says so |
| `LMT_HOME` | Proposed: the state folder | the platformdirs folder |
| `GOOGLE_API_KEY` | not read; the Google library prefers it to `GEMINI_API_KEY` (2026-12-21-research-gemini-setup.md) | none |

Proposed: the toolkit gives `GEMINI_API_KEY` to the client explicitly, and `doctor` gives a warning when `GOOGLE_API_KEY` is also set.

## Conventions for each command

Proposed: all details in this section, apart from the facts that have a record name.

- Plain text for a person goes to stdout; progress, retries and warnings go to stderr.
- With `--json`, stdout holds one JSON object with the fields `ok`, `command`, `version`, `summary` (one line), `result` (the fields below, or null), `files` (absolute paths), `warnings` and `error`.
- `ok` is true when the command did its work, also for an empty result; `error` is null or holds `code`, `exit`, `message`, `not_done` and `next`.
- Exit codes: 0 success, also an empty result such as "no captures"; 1 a defect of the toolkit; 2 a usage error (the click default); 3 missing set-up (key, extra, `uv`, ffmpeg, a state folder that is not writable); 4 a service that failed after the retries, or a dead proxy; 5 a rate limit or a daily limit, with the partial result saved.
- An error message has three lines, and it never holds a key or a proxy password (the password shows as `***`).

```text
error: the proxy for region 'us' (socks5h://host:port) does not answer: Connection refused.
not done: no search was sent.
next: start the proxy, remove LMT_PROXY_US, or search with no region.
```

- The investigation folder is the nearest folder, from the current folder upward, that holds `INVESTIGATION.md`, or else the current folder, and a result file goes to `<investigation folder>/files/<YYYYMMDD-HHMMSS>-<command>-<slug>.<ext>`, or to `--out PATH`.
- A result, but not the one of `lmt doctor`, goes to a file when its plain text has more than 4,000 characters or more than 25 items, and stdout then gives the path, the count and the first 5 items; with `--json`, the file holds the full result and the list in `result` keeps the first 5 items; captures, binary bodies, transcripts, frames and downloads always go to files.
- The User-Agent is `lost-media-toolkit/<version>`, with no name, address or e-mail of a person.
- Retries apply to 429, 500, 502, 503, 504, connection errors, time-outs, and the one temporary error that the policy of a host names: the wait doubles from 2 s with jitter, to 60 s, for at most 4 retries, and each retry is one line on stderr, but an untrusted certificate or a dead proxy stops the command at once.
- The client obeys `Retry-After`, and when it is more than 120 s the command stops with exit code 5.
- An error body can be HTML, so `http.py` checks the status and the content type before it parses a body (2026-12-20-research-web-archives.md).
- Pacing works across processes, because each `lmt` call is a new process.

| Host | Connect / read time limit | Minimum interval |
| --- | --- | --- |
| `web.archive.org`, `archive.org` | 10 s / 70 s (the gateway stops a CDX query at 60 s) | 2.5 s, from the limit of about 24 CDX requests a minute (2026-12-20-research-web-archives.md) |
| `index.commoncrawl.org` | 10 s / 30 s (the server gives 504 at about 10 s) | 1 s |
| `data.commoncrawl.org` | 10 s / 60 s | 0.5 s |
| the model service | 120 s for each request, as in the benchmark | 13 s inside one `transcribe`, as in the benchmark |
| the local SearXNG | 120 s for the first start, then 30 s | 2 s |

## Commands

`T` is a time in seconds, `MM:SS` or `HH:MM:SS`, each command also has `--json`, and the number after an error is its exit code.

### lmt search

A web search through a local SearXNG process.

- Synopsis: `lmt search "<query>" [--region CODE] [--category general|videos|files|images|news|music] [--engines a,b] [--time-range day|week|month|year] [--page N] [--limit N]`.
- Proposed: `lmt search --stop` ends each SearXNG process that the toolkit started, by the pid in its state file.
- Proposed: `--region` takes a lower-case code from a table in `config.py` (for example `jp` gives `ja-JP`), and an unknown code is a usage error; `--engines` does not go with `--category`, because SearXNG adds the engines of the category to the named ones.
- An engine is on when it needs no key, its answers go with the query and it helps to find lost media, also when it refused one address; `uv run task survey` asks each engine again (2026-12-22-survey-search-engines.md gives the decision for each engine); the limit is at most 8 s, because SearXNG waits for the slowest engine, and a plain search usually takes 1 to 7 s; one page is one result, with the best score first; a region sets `language` for each engine and adds its own engines, such as `naver` for `kr`, and `LMT_PROXY_<REGION>` adds a separate process for that region (2026-12-21-research-region-proxies.md).
- Result: `query`, `region`, `language`, `proxy` (masked or null), `results` (`title`, `url`, `content`, `engines`, `published`, `magnet`), `answered_engines`, `empty_engines` (they answered with no result), `unresponsive_engines` (name and reason), `suggestions`; `magnet` is the link that `lmt torrent info` reads, or null.
- Errors: install failure, or a proxy variable that is not an address (3); the process does not start, the proxy is dead, or each engine failed, or for a plain search each large index (4); an engine name that SearXNG does not have, `bing` with a region, an option that no engine has, or a query that SearXNG reads as its command, such as `!!w`, `!bing`, `:fr`, `<3` and `sum 41` (2).
- Known traps (2026-12-20-research-web-search.md, 2026-12-21-research-region-proxies.md):
  - On Windows, Python has no module `pwd`, which SearXNG imports, so the install writes an empty `pwd.py` into the environment and the source stays unchanged; only `searx/` and `requirements.txt` come out of the archive, because Windows refuses other names in it; the CA file has a relative path, because the network library cannot open each user name (found in the build).
  - The first start takes up to about one minute (a download of 7 MB, an install of 150 MB), so the command shows progress.
  - The settings need a secret key, `formats: [html, json]`, `valkey.url: false` and `limiter: false`; Wikipedia, Wikidata and OpenStreetMap need `contact_url`, and the settings give it only from `LMT_CONTACT`, so without it these engines do not load; Wikipedia and Wikidata also need `display_type: [list]` to be in the results (found in the build).
  - An `engines=` value with only unknown names gives the default engines with no error, so the command checks each name against `/config`; a suspended engine gives an empty list and the reason `Suspended: ...`; SearXNG leaves out an engine with no paging, no time range or no such page and says nothing, so the command reads the engines that answered from the header `Server-Timing`; Yahoo has no filter for a year and does not tell it, so the command does not ask Yahoo then (checked 2026-12-21).
  - Upstream disables google, bing and yahoo; "google cse" gives the Google results and passes `before:` and `after:`, but it is a scraper that can break, and Google ends the kind of search that it uses on 2027-01-01, so the settings turn yahoo and more indexes on, an empty answer of it gets one control query, and a failure of it gives a warning with this date; yandex reads `-site:` as `site:`, so it gets no query with it; brave gives addresses with no host, so it is off, and its videos, images and news are on; the code of some engines, such as Mojeek and Startpage, solves the captcha or the challenge of the site, so they do not load; the plugin of SearXNG that cleans an address removes the topic from the address of some old forums, so no plugin loads; Bandcamp and BTDigg refuse with a page that SearXNG reads as an empty answer, so `empty_engines` names each engine that answered with no result (checked 2026-12-22).
  - Bing web gives a "no results" page when `cc` or `mkt` names a country that is not the country of the IP address, and junk results with no country, so it stays off and the command refuses it for a region; Bing videos, images and news work with a language (checked 2026-12-21).
  - Each proxy goes in the global `outgoing.proxies` of its own process, because a proxy for each engine leaks in a category search, and `socks5://` becomes `socks5h://`, so that DNS also goes through the proxy; `NO_PROXY` in the environment sends a request around this proxy, so the region process does not get it; the engine `radio browser` looks up a host name directly at the start, so it does not load (checked 2026-12-21).
  - A TCP check of the proxy runs before each region search; during a search, 0 results with "connection error" or "proxy error" in each reason means a proxy failure, because the SearXNG log does not name the proxy.
  - Public SearXNG instances give 429 or 403, and the toolkit never uses one.

### lmt wayback

The captures of a page in the Wayback Machine, and the bytes of one capture.

- Synopsis: `lmt wayback <url> [--from TS] [--to TS] [--match exact|prefix|host|domain] [--mime M] [--status N] [--collapse urlkey|digest] [--limit N] [--resume KEY]`.
- Synopsis: `lmt wayback <url> --get <TS|latest> [--text] [--out PATH]`.
- List result: `url`, `count`, `captures` (`timestamp`, `original`, `mimetype`, `statuscode`, `digest`, `length`, `playback_url`), `resume_key`; `--get` result: `requested`, `timestamp` of the capture that came back, `original`, `statuscode`, `mimetype`, `length`, `path`, `text_path`.
- Proposed: `--get` tries the availability API, then the CDX query with `closest`, then the `id_` URL; `--text` also writes the page text; `--limit` is 1000 in both archive commands, and one call is one CDX query, with `--resume KEY` for the `resume_key` of the call before.
- Errors: no capture (0, empty result), a site that the Wayback Machine excludes (4, `site_excluded`), service failure (4), rate limit (5).
- Known traps (2026-12-20-research-web-archives.md, 2026-12-20-research-web-search.md):
  - The availability host is `archive.org/wayback/available`; `web.archive.org/wayback/available` gives 404, which the old script reported as "not available"; the API can give 200 with an empty result and the error `timeout`, so an empty answer is not proof (2026-12-21-probe-web-archives.md); the API gives only captures with status 200, so for `geocities.com` at `20090108185234`, a 301 capture, it gave a capture of 13 months before, and the CDX query must follow when the capture of the API is outside the requested time, with a warning for a capture outside it, with the distance to the nearer edge of the requested period (checked 2026-12-21).
  - The CDX query needs `sort=closest` and `closest=<TS>`, or it gives the newest capture.
  - The hard limit is about 24 CDX requests a minute, with 429 since September 2026, so pace and obey `Retry-After`; an excluded site such as `dramafever.com` gives 403 with `x-archive-wayback-runtime-error: AdministrativeAccessControlException: Blocked Site Error`, which is permanent, so the command stops with `site_excluded` and names `lmt commoncrawl` and then the other web archives of `sources/web-archives.md`, and not "try again later" (checked 2026-12-21).
  - 503 and 504 come with HTML bodies, a prefix query can take 26 to 60 s, and a large prefix needs `showResumeKey`, not `offset`.
  - Two `filter=` parameters (mime and status) must both go out, with the Wayback names `mimetype:` and `statuscode:`, and `id_` gives the original bytes, other playback URLs add the Wayback toolbar, and a loose timestamp redirects to the nearest capture; `id_` gives 404 with `Memento-Datetime` for a capture of a 404 page, and 404 without it for no capture (2026-12-21-probe-web-archives.md); `id_` of a redirect capture gives the 3xx with `Memento-Datetime` and a `location` to the `id_` URL of the target address, so the command that follows it names the redirect in a warning, also when the target has no capture, because an empty result alone is a false dead end (checked 2026-12-21).
  - The availability API found nothing for a URL with parentheses where a CDX wildcard query found it, and one page has forms with and without `www`, with `:80`, and encoded or not, so use `collapse=urlkey`.

### lmt commoncrawl

The captures of a page in the Common Crawl index, and the record of one capture.

- Synopsis: `lmt commoncrawl <url> [--from YEAR] [--to YEAR] [--crawl ID]... [--match exact|prefix|host|domain] [--mime M] [--status N] [--limit N]`.
- Synopsis: `lmt commoncrawl <url> --get <TS> [--crawl ID] [--text] [--out PATH]`.
- List result: `url`, `crawls_searched`, `crawls_failed`, `crawls_not_searched`, `count`, `captures` (`crawl`, `timestamp`, `url`, `mime`, `status`, `filename`, `offset`, `length`); `--get` result: `crawl`, `timestamp`, `url`, `format` (`warc` or `arc`), `status`, `mime`, `charset`, `length`, `truncated` (true or false), `path`, `text_path`.
- Errors: no capture (0), each crawl failed (4), rate limit (5).
- Proposed: when some crawls fail, the command gives the other results and names the failed crawls in `warnings`; after 3 crawls that fail one after the other, the loop stops and names the crawls that it did not search, because each failed crawl takes about 80 s; `--crawl` does not go with `--from` or `--to`; `--get` takes the capture of the exact URL nearest to `TS` in the crawls of its year, or of `--crawl`, and a year with no crawl gives no capture (0) with a warning.
- Known traps (2026-12-20-research-web-archives.md):
  - A dead site is only in old crawls, so the command loops over each crawl in the range, oldest first, and stops at `--limit`.
  - A query can give 504 again and again while the same query with `page=0` passes, so always use paged queries; each search of a crawl first asks for `showNumPages`, which has no page number, because also the captures of one address can start on the second page.
  - 404 is one page with no capture that agrees with the query, not an error, and a later page can have one, and a 504 at about 10 s often passes on retry; the index also gives 404 for a crawl ID that does not exist, so each `--crawl` is checked against `collinfo.json` (2026-12-21-probe-web-archives.md).
  - The filter names are `status:` and `mime:`, not the Wayback names, and the data comes from `data.commoncrawl.org` with a Range GET, because anonymous S3 gives 403.
  - Records of 2008 to 2012 are ARC, not WARC, the charset can be windows-1252, so do not decode each body as UTF-8, a binary body goes to a file, and a truncated record is reported.
  - `cdx_toolkit` ignored the date range and looped for more than 5 minutes, so the toolkit does not use it.

### lmt ask

A question to the model service about one audio or video file, or a YouTube URL.

- Synopsis: `lmt ask <file|youtube-url> "<question>" [--start T] [--end T] [--high-detail] [--model M] [--dry-run]`.
- Proposed: `--dry-run` sends nothing and gives the estimated input tokens, for a cost estimate before a large job, and another URL is a usage error whose `next` line names `yt-dlp`, because the toolkit does not wrap it; the `next` of `--dry-run` tells the agent to give the user the privacy facts and the cost before the first upload.
- Result: `answer`, `model`, `source` (`path` or `url`, `kind`, `duration`), `range`, `detail`, `usage` (input, cached, thought and output tokens), `seconds`, `attempts`, and a warning with the ffmpeg line for a new file when the tokens show that the service read only the sound of a video file.
- Errors: no key (3, with the key text of "Doctor"), file too large (3), service failure (4), an answer near to a published text (`recitation`, 4), daily limit (5).
- Known traps (2026-12-21-prototype-gemini-benchmark.md, 2026-12-21-research-gemini-video.md, 2026-12-21-research-gemini-setup.md):
  - A request with no time limit can wait for ever, and the library waits in silence after a refusal with a long wait, so each request has 120 s, and the toolkit does visible retries with its own HTTP client.
  - The free tier allowed 20 requests a day for `gemini-helium`, and a retry cannot help, so at the daily limit the command stops and says so.
    The `next:` line says that billing on the key removes the limit, and gives the measured cost: about half a cent for an audio question and 2 to 9 cents for a video question (measured in 2026-12-21-probe-model-service.md).
  - The field for high detail is `resolution`, as in the `VideoContent` type of google-genai 3.12.0; a time range sets static mode, because `start_offset` and `end_offset` work only there, and high detail also sets it; and a video question with no range names the mode `auto`, because a REST request with no mode loads the full video in static mode (56,664 tokens for 9 minutes).
  - A YouTube URL goes to the service directly, with no upload: public videos only, up to 8 hours a day on the free tier.
  - The Files API takes 2 GB for each file and keeps it 48 hours, the docs give 20 MB or 100 MB for inline requests, and the command waits while a file is `PROCESSING`.
  - Proposed: a file over 2 GB with a time range gets a stream-copy cut of that range first, and the model gets the real start of the cut, which is at a key picture; with no range, the command stops and gives the ffmpeg line.
  - High detail for 60 minutes is more than the 1M-token context, so a long file needs a time range; newer models ignore `temperature`, so the command does not send it.
  - Proposed: the system instruction is the one of the benchmark (use only the media, say plainly when a thing is not in it, do not guess, give times as MM:SS), and an upload is used again for 47 hours, by the hash of the file, so that more questions on one file need no new upload.

### lmt transcribe

A transcript with times, from one audio or video file, in parts.

- Synopsis: `lmt transcribe <file|youtube-url> [--start T] [--end T] [--part-minutes N] [--model M] [--dry-run] [--out PATH]`.
- The transcript always goes to a file, with one line for each utterance: `[HH:MM:SS] Speaker: text`.
- Proposed: `--part-minutes` is 10; the command extracts the audio with ffmpeg, uploads it once, and sends one request for each part with offsets; a YouTube URL needs `--end`, because its length is unknown, and only its sound goes to the model; the speech model is not an option in version 2.0 (a decision of the maintainer, 2026-12-22).
- Result: `path`, `parts_done`, `parts_total`, `model`, `usage`, `complete`.
- Errors: as `ask`; at a daily limit the command keeps the finished parts, and the same command continues later (5); at `recitation` the message gives the range from the refused part on, with shorter parts (2026-12-22-probe-recitation.md).
- Known traps: the traps of `ask`, and these.
  - The command saves each part when it arrives and continues from the saved parts, because of the daily limit (2026-12-21-prototype-gemini-benchmark.md).
  - When a part gets no answer after the retries, the command stops and does not skip the part, and the times in a part answer count from the start of the full media, also with offsets, so the command adds nothing.
  - Proposed: parts overlap by 5 s, and the command removes the lines that repeat.
  - The accuracy of the model's times is not documented, so the agent checks a time with `lmt frame`.

### lmt frame

Full-size frames from a video file at exact times or at an interval, with no model.

- Synopsis: `lmt frame <file|url> (--at T[,T...] | --every SECONDS [--start T] [--end T]) [--max N] [--format png|jpg] [--out DIR]`.
- `--max` is 200, and a warning gives the number and the first time of the frames that are left out; the end of an interval, `--end` or the end of the file, also gets a frame.
- Result: `source`, `duration`, `frames` (`requested`, `actual` time from the pts, `path`, `width`, `height`).
- Errors: a time after the end (2), a file that does not exist or cannot be written (2), no video stream or only a cover picture (3), decode failure or pictures with no times (4), a 429 for a URL (5).
- Known traps (2026-12-20-research-media-tools.md):
  - Use the pts for each time and never a frame count, because archive.org MP4 files give an average frame rate that is not the base rate, and use the largest video stream of a file that is not a cover picture (`attached_pic`).
  - Non-square pixels (NTSC SAR 40/33) distort a frame, so scale by the sample aspect ratio, and interlaced material needs `yadif` with the next picture, because one picture alone keeps some comb lines (found in the build).
  - A seek in MPEG-PS, MPEG-TS and AVI usually gives a picture after the time, and near the end it hits the end of the file, so try again from an earlier time and decode forward (found in the build: also in a file that was not cut), and PyAV could not demux a RealMedia SureStream file that the ffmpeg CLI read.
  - The HTTP client of PyAV has its own rules for proxies and certificates, so PyAV reads a URL through a Python object on the httpx client of the toolkit (2026-12-22-research-optional-settings.md), and a 1.7 GB file at a URL took 215 s for 16 seeks, so download first for more than a few frames (the object has no retry and no pacing), and discard the other streams: with the hint tracks of an archive.org MP4, two frames were not complete after 180 s, and took 27 s without them (found in the build).
  - An interval always adds a frame near the end of the file, because the sample tool missed the last seconds (2026-12-21-research-gemini-video.md).
  - The picture can end before the sound or before the end of a download that is not complete, so a warning tells it, and the later times get no frame (found in the build).

### lmt captions

The conversion of downloaded captions to clean text with times.

- Synopsis: `lmt captions <file.json3|file.vtt|file.srt> [--out PATH]`.
- Result: `source`, `format`, `lines` (the number), `path`, with lines in the file of the form `[HH:MM:SS] text`.
- Errors: unknown format (2), a file that does not parse or is not UTF-8 (4).
- Known traps (2026-12-20-research-yt-dlp.md):
  - Auto-caption VTT has rolling duplicate lines and inline word tags, so a simple conversion doubles the lines (1306 against 654); a program that changes it to SRT removes the tags and keeps the duplicates, and the speech captions of the Internet Archive have only two digits after the comma (found in the build).
  - `json3` is the better input, and the skill tells the agent to download it with `--sub-format json3`.

### lmt torrent info and lmt torrent get

The file list and the health of a torrent with no download of content, and the download of selected files with no seeding after completion.

- Synopsis: `lmt torrent info <file.torrent|magnet> [--timeout SECONDS]`, where the time limit is 90 s, inside the suggested 60 to 120 s.
- Synopsis: `lmt torrent get <file.torrent|magnet> --files 0,2 --dest DIR [--idle-timeout SECONDS] [--max-size GB]`, where `--dest` is a new folder or the folder of an earlier attempt.
- Proposed: `--idle-timeout` is 600 s and `--max-size` is 10 GB.
- `info` result: `name`, `infohash`, `metadata` (true only when it arrived), `private`, `total_size`, `files` (`index`, `path`, `size`, `flag`), `trackers`, `web_seeds`, `scrape`, `archive_item`, `downloaded` (bytes of content, 0).
- `get` result: `dest`, `files` (`index`, `path`, `size`, `done`), `progress`, `complete`, `attempts` (the date of each attempt), `stopped_reason`.
- Errors: size over the limit, an index that is not a file, a folder with other files, or an Internet Archive torrent (2, with the HTTP URLs); a folder that cannot be written, a disk error, or a second run for the same torrent (2); no extra, or no port that is free for TCP and for UDP (3); no metadata before the time limit or no peers before the idle limit (4, "no peers now, try again later"); no confirmation that the metadata torrent was removed (4).
- Known traps (2026-12-21-research-torrents.md):
  - Without the `upload_mode` flag the info step downloads content (68 MB in about 9 s).
  - `unchoke_slots_limit=0` makes the metadata take 14 to 50 s and not 1.5 s, so `info` does not set it.
  - No DHT bootstrap nodes means no metadata from a magnet, and a dead magnet gives no error, only a time-out, and spy peers on the DHT look like life, so only metadata is proof.
  - A scrape of an Internet Archive torrent says "dead", its direct web seeds are stale, and selected files stalled at 96 to 98% with its web seeds, so the command gives the HTTP URL of the item; edge-piece bytes of neighbour files go into the `.parts` file.
  - A peer with `upload_mode` or `default_dont_download` wants no data, so a seed closes the connection (found in the build); `get` gets the metadata of a magnet first, then adds the download with the priorities set, and it clears the executable bit that libtorrent sets from the torrent; the metadata step makes each empty file, so it uses a temporary folder; the idle limit counts bytes, because one piece can take longer than the limit.
  - `flag` marks executables (`.exe`, `.scr`, `.bat`, `.lnk`, `.js`, `.cmd`, `.com`, `.msi`, `.ps1`, `.vbs`), archives, double extensions such as `x.mp4.exe`, and pad files; file indexes start at 0, as in libtorrent.
  - Save the resume data before the process exits, also on Ctrl-C and SIGTERM, keep the date of each attempt in a state file in `DEST` for the seven-day rule, remove the torrent at completion so that it does not seed, and use a free listen port, because two runs can collide on one port.
  - Reject a path with `..` or an absolute path, cap the total size, and never run or extract a downloaded file.
  - libtorrent wheels need macOS 15 or later, and on Windows the module imports `MSVCP140.dll`, which the wheel does not hold, so the remedy names the Microsoft Visual C++ Redistributable; on a Mac with an Apple processor, `av` needs macOS 14 or later.

### lmt init

- Synopsis: `lmt init <name> [--in DIR]`.
- The command makes the folder `<DIR>/<slug>/` with `INVESTIGATION.md` from the template, a `search-log.md` that holds only the form of a line, and the folders `contacts/`, `posts/` and `files/`.
- `DIR` is the current folder by default.
- Result: `path`, `slug` and `next`, which is the next step of the agent; error: the folder exists (2), because the command never writes over a file.
- The skill specification gives the sections of the template.

## Doctor

`lmt doctor` runs the checks of the local set-up, then all the others at the same time, and it continues after a failure; `lmt doctor --local` runs only the checks that send no request to a service, for a closed network and for CI; each service module gives its own checks with `doctor_checks()`.
The result is a list of checks with `name`, `state`, `detail` and `remedy`, and the state is `ok`, `fail` (a defect that the user can correct on this computer), `refused` (the service refuses this client or this address), `down` (an error or no answer) or `skip`; the exit code is 3 when a check has the state `fail`, and a service that refuses or is down gives only a warning, with what to do in its place.
A check of a service sends each request one time, and a run takes less than 30 s on a normal connection; in a closed sandbox, each network check names the host that it cannot reach, and the check `network` fails when no service on the web answers.
Proposed: the calls and the remedy texts.

| Check | Real call | Remedy |
| --- | --- | --- |
| State folder | write and delete a file in it | "Set LMT_HOME to a folder that you can write, for example `export LMT_HOME=\"$PWD/.lmt\"`." |
| uv | `uv --version` | "Install uv with the command on `https://docs.astral.sh/uv/`." |
| ffmpeg | `ffmpeg -version`, with the program of `imageio_ffmpeg.get_ffmpeg_exe()` | "This platform has no imageio-ffmpeg wheel. Tell the maintainer the platform." |
| Contact address | `LMT_CONTACT` is set, or else `skip` | "To turn them on, set `LMT_CONTACT` to an e-mail address or a web page of the user." |
| SearXNG | start the default process, then one JSON query to three large indexes: `google cse`, `yahoo` and `yandex` | the next step of the error, for example "Allow access to github.com and pypi.org, then run the command again." |
| Each `LMT_PROXY_<R>` | a TCP check only: a search for each region would ask many engines at the start of each session | the next step of the error, for example "Start the proxy, remove `LMT_PROXY_<R>`, or search with no region." |
| Wayback | the availability API and one CDX line for `example.com` | "Use `lmt commoncrawl`", and the hosts to allow when there is no answer |
| Common Crawl | the number of pages for `example.com` in the newest crawl | "Use `lmt wayback`", and the hosts to allow when there is no answer |
| Key | `GEMINI_API_KEY` is set, or else `skip`, because the key is optional; a warning when `GOOGLE_API_KEY` is also set | the key text below |
| Model | a model lookup for the selected model, which uses no generation request | "Set `LMT_GEMINI_MODEL` to a model that your key can use." |
| Torrent | import `libtorrent` | "Start the torrent commands with `toolkit[torrent]`." |
| yt-dlp and ia | `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --version` and `uvx --from internetarchive ia --version` | "Allow access to pypi.org.", or the uv remedy when `uvx` does not start |
| YouTube, YouTube captions | one run of yt-dlp reads one video and downloads its captions, with the configuration file of the user | when YouTube asks for a sign-in: no VPN, then `lmt ask` or `lmt transcribe`, then a cookies file of a second account in the configuration file of yt-dlp; or else `lmt ask` or `lmt transcribe`, and a later try |
| Dailymotion, Vimeo, Niconico, Bilibili; Internet Archive search, Wikipedia, Lost Media Wiki, Lost Media Archive, Reddit archive | yt-dlp reads one video, with no cookies; one search with the interface of each service | `lmt search`, an archived copy, the browser of the harness, or the link for the user |

The key text gives the page `https://aistudio.google.com/apikey`, and tells the user not to give the key in the conversation.
It gives the line `export GEMINI_API_KEY=<key>` for `~/.bashrc` or `~/.zshrc`, and `"env": {"GEMINI_API_KEY": "<key>"}` for `~/.claude/settings.json`, and it names the settings of Windows for environment variables.
The model check reports which model answers, and while the default is in use, it names each newer general model.

## Open points

Codex CLI needs no settings line for `GEMINI_API_KEY`, because it gives a command the environment of the shell: version 0.177.3 did so in a test of 2026-12-22, unless the user sets `ignore_default_excludes = false`; the points about the model service are settled in 2026-12-21-probe-model-service.md.
