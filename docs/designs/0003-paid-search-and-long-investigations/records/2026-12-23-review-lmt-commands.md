# 2026-12-23: a review of the commands of `lmt`

A review report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format and the path of the repo, which shows a home folder as `~`.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Review of the command line surface of `lmt`

Date: 2026-12-23.
State of the repo: `main` at `b6db449`.

### How this review was done

- I ran `lmt --help` and the `--help` of each command.
  I read the code, the tests, the docs and the skill.
- I ran no command that calls a service, no test and no linter.
  Thus each finding about behaviour comes from the code, not from a run.
- I changed no file in the repo.
- The words "about" and "my count" show a number that is not exact.

Short names for paths:

- `REPO` = `~/dev/lost-media-toolkit`
- `K` = `REPO/plugins/lost-media-toolkit/skills/lost-media-search`
- `S` = `K/toolkit/src/lost_media_toolkit`
- `T` = `REPO/tests/toolkit`

### The answer in short

- **Is it consistent?**
  The frame is good.
  The edges are not equal, mostly between `lmt wayback` and `lmt commoncrawl`, which do the same job.
- **Does it look good?**
  Yes in most commands.
  The top help is the weak part: it cuts 8 of 10 lines.
- **What is missing?**
  A stop notice in `lmt commoncrawl`, a filter by file extension, a wiki command, one check of `lmt doctor`, a count of paid calls, and a list of crawls.

These parts are good, and I would keep them:

- One JSON envelope for all commands.
- Errors with three parts: what failed, what was not done, and what to do next.
- Shared option definitions in `S/commands/params.py`.
- Large results go to a file, and stdout keeps 5 items.
- Secrets are masked in the output.
- `--dry-run` for the paid commands.
- Partial results when a command stops in the middle.

---

## 1. The surface

Each command also has `--json` and `--help`.
`lmt --version` exists.
`T` is a time in media: seconds, `MM:SS` or `HH:MM:SS`.
`TS` is an archive timestamp of 4 to 14 digits.

| Command | Arguments | Options (default) | What it writes |
| --- | --- | --- | --- |
| `lmt ask` | `SOURCE QUESTION` | `--start T`, `--end T`, `--high-detail`, `--model M` (the help does not name the default), `--dry-run` | The answer on stdout. A long answer goes to `files/`. It uploads a local file to Google. |
| `lmt transcribe` | `SOURCE` | `--start T`, `--end T`, `--part-minutes N` (10), `--model M`, `--dry-run`, `--out PATH` | A transcript in `files/`. The state of the parts is in the state folder, and the same command continues. |
| `lmt captions` | `FILE` | `--out PATH` | A text file in `files/`. |
| `lmt frame` | `SOURCE` | `--at T[,T...]`, `--every SECONDS`, `--start T`, `--end T`, `--max N` (200), `--format png\|jpg` (png), `--out DIR` | Images in `files/`. |
| `lmt wayback` | `URL` | `--from TS`, `--to TS`, `--match exact\|prefix\|host\|domain` (exact), `--mime M`, `--status N`, `--limit N` (1000), `--collapse urlkey\|digest`, `--resume KEY`, `--get TS\|latest`, `--text`, `--out PATH` | A list on stdout, or a long list in `files/`. `--get` writes one capture, and `--text` also writes its text. |
| `lmt commoncrawl` | `URL` | `--from YEAR`, `--to YEAR`, `--crawl ID` (repeat it), `--match` (exact), `--mime M`, `--status N`, `--limit N` (1000), `--get TS`, `--text`, `--out PATH` | The same as `lmt wayback`. |
| `lmt search` | `[QUERY]` | `--region CODE` (41 codes), `--category general\|videos\|files\|images\|news\|music` (general), `--engines NAME[,NAME...]`, `--time-range day\|week\|month\|year`, `--page N` (1), `--limit N` (none), `--stop` | Results on stdout or in `files/`. It starts a local SearXNG that continues to run. |
| `lmt torrent info` | `TORRENT` (a file or a magnet link) | `--timeout SECONDS` (90) | The file list on stdout. |
| `lmt torrent get` | `TORRENT` | `--files N[,N...]` (necessary), `--dest DIR` (necessary), `--idle-timeout SECONDS` (600), `--max-size GB` (10) | The files in `DIR`, with `.lmt-torrent.json` and `.lmt-torrent.resume`. |
| `lmt init` | `NAME` | `--in DIR` (the current folder) | A folder with `INVESTIGATION.md`, `search-log.md`, `contacts/`, `posts/` and `files/`. |
| `lmt doctor` | none | `--local` | The checks on stdout, always complete. |

Exit codes: 0 success (also an empty result), 1 a defect, 2 incorrect use, 3 a missing set-up, 4 a service failed or the network is blocked, 5 a rate limit.

---

## 2. Consistency

The findings are in order of importance.
A to D can give an agent a wrong conclusion or a dead end.

### A. `lmt commoncrawl` stops at `--limit` and does not say so

- `S/services/common_crawl.py:181-182` stops the loop over the crawls when the list is full.
  `query()` cuts the rows at line 161.
- There is no warning and no resume key.
  `crawls_not_searched` stays empty, because only the stop after 3 failures fills it (line 184).
- The only trace is the number of crawls in the summary line and in `crawls_searched`.
- The oldest crawl comes first.
  So the captures that are missing are the newest ones.
- `--get` uses the same loop with `GET_LIMIT = 1000` (lines 24 and 229).
  When a page has more than 1000 captures in the year, the nearest capture can be missing.
- `lmt wayback` gives `resume_key` in the same case.
- The test `T/commands/test_commoncrawl.py:132` fixes the stop at the limit, but not a notice.

Why it matters: an agent can record a false dead end.
Correction: put the crawls that the command did not reach in `crawls_not_searched`, and give a warning.
This is a small change, and the new design with the index files must keep it.

### B. `--out` on a path that is not writable is a "defect" in the archive commands

- `S/client/files.py:104-108` handles `OSError`, but only for `write_result`.
  `lmt captions` and `lmt frame` use it.
- `lmt wayback --get --out` writes in `S/services/wayback_machine.py:330-344` and `S/client/http.py:255-280`.
  `lmt commoncrawl --get --out` writes in `S/services/common_crawl.py` (`save`).
  `--text` writes in `S/services/pages.py:91`.
  None of these handles `OSError`.
- So the error goes to `S/commands/output.py:70-77`.
  It gives exit code 1, "an unexpected error", and tells the agent to report it to the maintainer.
- This comes from the code.
  I did not run it.

Correction: use one function to write a result file in all commands.

### C. An incorrect option with `--json` gives no JSON

- `S/commands/output.py:66-67` passes each click error on.
  Click finds a bad type before the body of the command runs.
- So stdout is empty, and stderr has the plain text of click.
  The exit code is 2.
- `InvalidInputError` also has exit code 2, but it gives the JSON envelope.
- The test `T/commands/test_output.py:142-148` accepts this.

So exit code 2 has two forms, and a script that reads JSON fails on one of them.

### D. The two archive commands use different field names

| Idea | `lmt wayback` | `lmt commoncrawl` | Option in both |
| --- | --- | --- | --- |
| Address | `original` | `url` | none |
| Type | `mimetype` | `mime` | `--mime` |
| Status | `statuscode` | `status` | `--status` |
| Address to open it | `playback_url` | none | none |

- Places: `S/commands/wayback.py:180-182`, `S/services/wayback_machine.py:20`, `S/commands/commoncrawl.py:147-159`, `S/services/common_crawl.py:106-115`.
- The status is text in a list and a number in a `--get` result (`wayback_machine.py:58`, `S/services/records.py:25,64`).
- `length` is the compressed size of the record in a list, and the size of the body in a `--get` result.

Correction: use the names of the options (`url`, `mime`, `status`) in both commands, a number for the status, and two different names for the two sizes.

### E. Other differences between the archive commands

| Idea | `lmt wayback` | `lmt commoncrawl` | Place |
| --- | --- | --- | --- |
| `--from`, `--to` | `TS`, 4 to 14 digits | a year only | `wayback.py:53-64`, `commoncrawl.py:43-56` |
| `--get latest` | yes | no | `wayback.py:77-81`, `commoncrawl.py:65-69` |
| Continue a long list | `--resume KEY` | nothing | `wayback.py:72` |
| URL form | "with no http:// and no www." | the help says nothing | `wayback.py:86` |

- `--get` with no capture gives `result: null` in both (`wayback.py:172-174`, `commoncrawl.py:142-144`).
  An empty list gives `count: 0`.
  In `lmt commoncrawl`, the names of the searched crawls are lost.
- 14 lines of the skill give `lmt wayback` an address with `http://` or `https://`, against the help.
  Examples: `K/regions/china-and-korea.md:203-248`, `K/media/commercials-and-bumpers.md:148-149`.
  If both forms work, make the help less strict.
  If not, correct the skill.

### F. Times

- `T` is the form for times (`S/commands/params.py:26-50`), but `--every` takes only seconds (`S/commands/media.py:32`) and `--part-minutes` takes minutes.
- Output: `lmt captions` and `lmt transcribe` write `[HH:MM:SS]`.
  `lmt ask` asks the model for `MM:SS` (`S/services/gemini.py:33`).
  `lmt frame` writes plain seconds, such as `48.0 s` (`S/services/frames.py:61`).
- An agent moves times between these commands, so one output form is useful: `HH:MM:SS`.
- `--start`/`--end` for media and `--from`/`--to` for archives are two ideas.
  I would keep both pairs.

### G. Where a command writes

| Option | Command | Place |
| --- | --- | --- |
| `--out PATH` (a file) | `transcribe`, `captions`, `wayback --get`, `commoncrawl --get` | `gemini.py:146`, `captions.py:22`, `params.py:167` |
| `--out DIR` | `frame` | `media.py:56` |
| `--dest DIR` | `torrent get` | `torrent.py:191` |
| `--in DIR` | `init` | `investigation.py:23` |
| none | `ask`, `search`, a list of the archives | |

Correction: use `--out` for a file and `--dest` for a folder, or `--out` for both.

### H. Limits, continuation and lists

- The largest number of items is `--limit` with 1000 (`params.py:144`), `--limit` with no default in search (`search.py:73`), and `--max` in frame (`media.py:40`).
  `--limit` for all is clearer.
- There are five ways to continue: `--resume KEY`, `--page N`, the same command again (`transcribe`, `torrent get`), a new `--start` by hand (`frame`), and nothing (`commoncrawl`).
- Values with commas in `--at`, `--files` and `--engines`, but a repeated option for `--crawl` (`commoncrawl.py:57`).
- `M` means a MIME type (`params.py:135`) and a model (`gemini.py:54,140`).
  `N` means a count, a status, minutes and an index.

### I. Error codes and exit codes

- "Cannot write" has five codes: `not_writable` (`S/client/files.py:108`), `file_not_written` (`S/services/transcription.py:249`), `dest_not_writable` (`S/services/torrent.py:196`, `S/client/bittorrent.py:255`), `folder_not_made` (`S/services/investigation.py:60`) and `state_not_writable` (`S/client/state.py:52,69`).
- "Too large" has three codes: `too_large` (`S/services/torrent.py:161`), `file_too_large` (`S/services/model_service.py:234`) and `too_long` (`S/services/gemini.py:108`).
- A caption file with bad content gives exit code 4, "a service failed" (`S/services/captions.py:150`).
  It is a local file.
- A file with no picture gives exit code 3, "a missing set-up" (`S/client/video.py:176-182`).
  Its input is incorrect, so 2 is better.
- A missing file gives a plain click error in `captions` and `init --in` (`captions.py:21`, `investigation.py:26`).
  In `frame`, `ask` and `transcribe` it gives the code `no_file` with an envelope (`frames.py:162`, `media_source.py:108-110`).

### J. JSON fields

- `count` is only in the lists of the archives.
- `source` is an object in `ask` and `transcribe`, and text in `frame` and `captions`.
- `path` in the result repeats `files` of the envelope.
- `lmt torrent info` has a `files` field for the rows of the torrent, and the envelope has a `files` field for paths.
  The two have the same name and a different meaning.
- `seconds` in `lmt ask` is the time of the request, not a time in the media.

### K. Help

- `lmt --help` cuts 8 of 10 command lines with "...", because no command has a `short_help`.
  This is the first thing that an agent reads.
  The correction is one short line for each command.
- The list is in alphabetical order, although `S/cli.py:29-40` has a more useful order.
- The help of `search`, `wayback`, `commoncrawl` and `torrent` names result fields or error codes.
  The help of the other commands does not.
- No help tells the exit codes, and no help has a full example line.
- `ask` and `transcribe` do not name `GEMINI_API_KEY`, `LMT_GEMINI_MODEL` or the default model in their help.
  They send the reader to a file of the skill (`S/commands/gemini.py:64`).
- `torrent` says that it needs the extra `torrent`, and does not give the start line (`S/commands/torrent.py:98`).
- `doctor` does not name its states (`S/commands/doctor.py:109`).
  `init` does not tell which files it makes.
- The help of search says to use single quotation marks, but its own error message uses double ones (`S/commands/search.py:118`).
  So do 5 lines of the skill: `K/sources/video-sites.md:327`, `K/regions/canada-australia-new-zealand.md:274`, `K/regions/china-and-korea.md:48,78,172`.

### L. Small points in the code

- Three modules do not have the name of their command: `gemini.py` holds `ask` and `transcribe`, `media.py` holds `frame`, `investigation.py` holds `init`.
- Two functions do the same work: `count_text` (`torrent.py:27`) and `_count` (`commoncrawl.py:108`).
- Plain rows use different separators: ` | ` in search, a space in the archives, columns in torrent, a sentence in frame.

---

## 3. Manual work in the skill

The rule of `AGENTS.md`: start with prose, then a script in the skill for code that agents use again or code with edge cases, then a command only when a script is not sufficient.

My counts: about 120 lines with `curl` in 25 files, and `jq` in 18 files.

| Job | Places | My judgment |
| --- | --- | --- |
| MediaWiki API | 25 `curl` lines in 10 files | A command |
| Filter captures by file extension | 2 places | A new option |
| `find_clip.py` | 1 place, about 25 lines of Python | A script file |
| Arctic Shift | 8 `curl` lines in 1 file | Prose now, code later |
| Other blocks of Python | about 12 blocks | 3 script files, the others stay |
| Other web archives | a table of 7 archives, 1 `curl` line | Prose now, a script later |
| All versions of one page | 1 place (`waybackpack`) | An option, later |
| Internet Archive with `ia` | 38 lines in 13 files | Prose |
| Deleted YouTube video | 1 procedure of 7 steps | Prose |
| Wikidata | about 5 lines | Prose |

### MediaWiki API: a command

- `K/sources/wikis.md` has 13 of the lines, and `K/sources/directories.md` has 3.
  The others are in the files for media and regions.
  About 17 files name `api.php`.
- Edge cases:
  - The path is `/w/api.php` or `/api.php`.
    The incorrect one gives 403 or a redirect.
  - Fandom needs redirects and a language part in the path.
  - The default of `srwhat` is different on each wiki, and Fandom refuses `srwhat=title`.
  - A search can fail with an error in an answer of 200 (`FailedToCallUnifiedSearch`).
  - Long lists need `continue`, with 50 titles or 500 results for each request.
  - About 10 fast requests give 429, so the skill asks for 5 seconds between requests.
  - Fandom has no `extracts`.
  - A renamed page is a redirect.
- Why a script is not sufficient: it needs a pace that several processes share, retries, result files and the JSON envelope.
  `http.Client`, `state` and `output` already have them.
  A script would copy them.
- `lmt doctor` already calls three of these wikis (`S/services/web_services.py`).
- A small form: `lmt wiki search WIKI WORDS`, `lmt wiki page WIKI TITLE`, `lmt wiki history WIKI TITLE`, `lmt wiki category WIKI NAME`.
  Start with `search` and `page`.

### Filter captures by file extension: a new option

- `K/media/games-and-web.md:289` uses `curl` to `web.archive.org/cdx` with a filter on the address, because `lmt wayback` has none.
  This request goes around the shared pace, and the skill itself warns about that at line 286.
- `K/sources/web-archives.md:101-106` lists a full host, then uses `grep` for the extension.
  With `--limit 1000`, a large host does not fit.
- To find a media file on a dead site is the central job of this toolkit.
- Proposal: `--ext mov,mp4` in `lmt wayback` and `lmt commoncrawl`.

### `find_clip.py`: a script file

- `K/techniques/audio-and-video.md:326-363`.
  The agent must copy the code into a new file each time.
- Edge cases: a speed from 0.90 to 1.10, a short clip with a false score up to 0.30, a long clip, a file with no sound, and about 1 GB of memory.
- The test `T/commands/test_skill_scripts.py:71-102` reads the code from the prose.
  A file is easier to test and to lint.
- It runs well with `uv run --with numpy --with imageio-ffmpeg`, so it does not need to be a command.

### Arctic Shift: prose now

- All 8 lines are in `K/sources/lost-media-community.md`, from line 102 to line 158.
- Edge cases: 422 on a long range, 429 with `X-RateLimit-Reset`, an old answer from a cache, nested replies, times in epoch seconds, no permalink, and removed text.
- This is sufficient for a script by the rule.
  But the skill says that the service had failures and that its last post is from 2026-12-17.
  Do not write code for a service that can go away.
  When it is stable, use the same client as the wiki command.

### Other Python in the skill

- Good script files: constant tones (`audio-and-video.md:241`), closed captions in line 21 (`audio-and-video.md:311`), and the names in a game file (`K/media/games-and-web.md:326` and after).
  Each one is long and has edge cases.
- Keep as prose: the comparison of images (`audio-and-video.md:141`), encodings (`K/techniques/foreign-language.md:157-245`), and the metadata lines (`K/techniques/media-forensics.md:157-181`).
- The line that finds the ffmpeg of the toolkit (`audio-and-video.md:155`) is used 14 times in that file.
  A field in `lmt doctor --local --json` could give the path.

### The others

- **Other web archives** (`K/sources/web-archives.md:173-193`): a page in HTML can mean a refusal, a list can have 50 MB, and some archives give a captcha.
  A script that asks all timemaps is useful later.
- **All versions of a page** (`web-archives.md:71-75`): `waybackpack` is a small tool of other people, outside the shared pace.
  This is against the rule for tools from other people.
- **Internet Archive**: `ia` does this well.
  The one trap is the count of results, which needs `-p page:1`, and the skill tells it (`K/sources/internet-archive.md:37`).
  One line uses `curl` to `advancedsearch.php` (`K/sources/video-sites.md:253`), and `ia search` can do it.
- **Deleted YouTube video** (`video-sites.md:205-256`): seven different sources, with judgment between the steps.
  Prose is correct.

---

## 4. Missing functions

| Function | Value | Reason |
| --- | --- | --- |
| Notice and continuation at `--limit` in `lmt commoncrawl` | High | See finding A. Without it, an agent can record a false dead end. |
| `--ext` in the archive commands | High | See part 3. It is the central job, and the skill goes around the toolkit for it. |
| `lmt doctor --only NAME` | High | `SKILL.md` tells the agent to run the doctor when a command fails. A full run sends about 30 requests. A service that refuses gets more requests, and the agent waits. |
| Count of paid calls and their cost | High | Search becomes a paid service. Now `ask` and `transcribe` give tokens for one call, but no USD and no total. `--dry-run` gives no USD. A user who sets a limit of 5 cents depends on the arithmetic of the agent. A small file in the state folder or in the investigation can hold each paid call. |
| `lmt wiki` | High | See part 3. |
| List of the crawls of Common Crawl | High with the new design, medium now | `--crawl ID` needs an ID, but the toolkit gives no list. The error gives only a raw address (`S/services/crawls.py:87`). |
| `--out` for `search`, `ask` and a list | Medium | An agent wants a file name that it can put in the search log. |
| `--get` of all versions of a page | Medium | It takes the place of `waybackpack`. |
| A search of the other web archives | Medium | See part 3. |
| `--dry-run` for `lmt commoncrawl` | Medium | A search costs one or more requests for each crawl. The new design can read large files, so a size first is useful. |
| A command for the state of an investigation | Low | The files are prose, and the agent reads them. `lmt init` already writes the headings. Wait for evidence. |
| Commands around `yt-dlp`, `ia` or `ffmpeg` | None | These tools do the job well. |

**The new design for Common Crawl.**
The code reads the list of crawls from `collinfo.json` on `index.commoncrawl.org` (`S/services/crawls.py`), which is the host of the index server.
If the toolkit must not depend on that server, the list needs another source.
I did not look for one.
The doctor check (`check_common_crawl`), the count of pages (`_pages`) and the host list also use the server.

---

## 5. The removal of SearXNG

Size: about 1,090 lines of source, about 2,820 lines of tests, and 9 recordings (about 527 KB).
`docs/search.md` has 260 lines, and almost all of it changes.

### Source that goes

| File in `S` | Lines |
| --- | --- |
| `services/searxng.py` | 392 |
| `services/searxng_server.py` | 323 |
| `services/searxng_settings.py` | 126 |
| `services/searxng_checks.py` | 115 |
| `services/searxng_google.py` | 68 |
| `services/searxng_results.py` | 65 |
| `commands/search.py` (write it again) | 188 |

### Source that gets smaller

- `client/process.py`: about 115 lines for a long process go.
  These are `start`, `stop`, `is_running`, `log_tail`, `Running` and their helpers and constants (about lines 28-39 and 217-329).
  Only `searxng_server.py` uses them.
  `run` stays, and `psutil` stays with it.
- `models/config.py`: `CONTACT_VARIABLE`, `PROXY_PREFIX`, `contact()`, `proxies()`, `proxy()` and `secret_variables()` go (lines 19-20, 76-96, 125).
  `_secrets()` (line 114) must get the new search key, or the key can appear in output.
  `REGIONS` stays only if the new search keeps `--region`.
- `commands/params.py`: the type `NAMES` (line 116), because only `--engines` uses it.
- `commands/doctor.py`: the call of the SearXNG checks and the contact check.
- `services/web_services.py:58`: it tells the user to use `lmt search` when the Internet Archive search fails.
  That advice then needs a key.

These parts stay, because other code uses them: `client/ports.py` (torrent and the network check), `http.Client.download` (`lmt wayback`), `closed_network`, and the functions of `client/state.py`.

`vulture` finds unused code, so the gates help to find what remains.

### Options, fields and error codes

- Options that go: `--engines` and `--stop`.
  `LMT_PROXY_<REGION>` and `LMT_CONTACT` go.
- Options to decide again: `--region`, `--category` (`files` and `music` have no direct equal in most search APIs), `--time-range` and `--page`.
- Result fields that go: `answered_engines`, `empty_engines`, `unresponsive_engines`, `suggestions`, `magnet`, `proxy`.
- Error codes that go: `unknown_engine`, `engine_without_region`, `option_without_engine`, `query_is_a_command`, `engines_failed`, `searxng_not_installed`, `searxng_not_started`, `process_not_stopped`, `proxy_failed`.
- Doctor checks that go: `SearXNG`, one for each `LMT_PROXY_<REGION>`, and `contact address`.
  New checks are necessary for the key and the service of the new search.

### Old installs

- The state folder keeps `searxng/`, about 150 MB, on the disk of each user of version 2.0.0.
  A SearXNG process can also continue to run.
- `lmt search --stop` is the only command that stops it, and it goes.
  Decide if the first new version cleans up, or if the release notes tell the user how.

### Tests

| File in `T` | Lines |
| --- | --- |
| `commands/test_search.py` | 598 |
| `services/test_searxng_server.py` | 564 |
| `services/test_searxng_checks.py` | 323 |
| `survey.py` | 243 |
| `commands/test_search_google.py` | 230 |
| `commands/test_search_region.py` | 213 |
| `test_survey.py` | 195 |
| `commands/test_live_search.py` | 139 |
| `fake_searxng.py` | 111 |
| `services/test_searxng_network.py` | 93 |
| `services/test_searxng_settings.py` | 59 |
| `recorders/searxng.py` | 52 |

- Recordings: the 9 files in `T/recordings/searxng/`.
- Changes in: `commands/test_doctor.py`, `commands/test_live_doctor.py`, `commands/test_help.py`, `commands/test_output_files.py:180,192`, `commands/test_params.py`, `models/test_config.py`, `client/test_process.py` (about 200 lines on the long process), `client/test_state.py:43-45`, `client/test_http.py:108`, `conftest.py:25`, `test_recorded.py:82`, `recorded.py:30` and `record.py`.

### Development files

- `Taskfile.yml`: the task `survey` goes, and the example of `record` changes.
- Root `pyproject.toml`: the import contracts that name the SearXNG modules (lines 186, 193-196, 208-213, 234-239 and 250-272).
- `.github/workflows/live.yml`: its first test step runs `test_live_search.py`.

### Docs and user text

- `docs/search.md`: write it again.
- `docs/doctor.md`: lines 7, 29-34, 66-68, 82-87.
- `docs/toolkit.md`: lines 41, 105, 129, 159-160, 184, 258, 269, 272.
- `docs/processes.md`: line 3 and the section on a long process (from about line 50).
- `docs/http.md`: lines 12, 43, 77. `docs/recordings.md`: line 8 and the text on a local service.
- `AGENTS.md:84`, `CONTRIBUTING.md:231`.
- `README.md`: lines 16, 43 (search needs no key), 89 (700 MB), 123-130 (cost), 173, 196-204 (contact address), 213-216.
- `INSTALL.md`: lines 14, 23, 106-108, 122-123, 157-161, 214, 222.
- `plugins/lost-media-toolkit/README.md`: the section "The Gemini key" says "All other commands work with no key".
  This becomes false.
- `acceptance/README.md:27,87-88`, `acceptance/hand-tests.md:49`, and the first-use scenario, which has the same promise.

### The skill

- `K/sources/web-search.md` (229 lines): write almost all of it again.
- `K/SKILL.md`: lines 4, 18, 49, 114 and 190-192.
  The money rule has one exception, the Gemini key.
  It must also cover the search key.
- 13 other files name `lmt search` or its options:
  - `regions/`: `china-and-korea.md`, `russia-and-cis.md`, `middle-east-and-africa.md`, `europe.md`, `japan.md`, `latin-america.md`, `uk-and-ireland.md`, `canada-australia-new-zealand.md`, `south-and-southeast-asia.md`
  - `sources/`: `file-hosts-and-torrents.md:114,182`, `video-sites.md:327`, `lost-media-community.md:81,194`, `marketplaces.md:69`

**What users lose.**
This is the largest risk of the change:

- The engines of a region: Baidu, Sogou, Quark and 360search for China, and also Naver, Seznam, Yandex with its date operators, and Pixiv.
- The search of torrent indexes (`--category files`).
- The search through a proxy in a region.
- A search with no key and no cost.
  `AGENTS.md` asks for few keys and low friction.

I did not examine the Kagi API.
Before the PRD is final, test it with real queries in Chinese, Korean, Russian and Czech.
Decide also what an agent does with no key.
The search tool of the harness is a possible fallback, and the skill can say so in one line.

### Windows code that exists only because of SearXNG

- `S/services/searxng_server.py`: lines 41-48 (`WINDOWS_PACKAGES`, `STAND_IN`), 53, 71, 88-96, 129-130, 138-139, 185-194.
- `S/client/process.py`: lines 32-35 and 252 (`WINDOWS_OWN_CONSOLE`).
- Tests: `test_searxng_server.py:172-200,230,257-295`, `test_process.py:312-327`, `fake_searxng.py:108-111`.
- Docs: `docs/search.md:165-175,201`, `docs/processes.md:57`.

Windows code that stays, for other reasons: `cli.py:47-48`, `terminal.py` (`use_utf_8`), `process.py:64-66,129`, `state.py:129-142`, `files.py:46`, `ports.py:10-13`, `network.py:39`, `ffmpeg.py:22`, `services/torrent.py:57-59,169-171`, `video_sites.py:63`, and the remedy for the key in `config.py`.

---

## 6. The removal of the Windows jobs

### Files

- `.github/workflows/systems.yml` (45 lines, workflow `Systems`): it runs on each pull request and on `main`.
- `.github/workflows/live.yml` (43 lines, workflow `Live on Windows`): a person starts it.

### Do not lose the start tests

`Systems` is the only CI job that runs `uv run task start` (`systems.yml:43-45`).
This task starts the toolkit with `uvx` from a copy of the skill folder, as a user gets it.
It also tests the yt-dlp options.
`ci.yml` on Linux runs only the checks and the tests that are not `live` and not `start`.
So if `systems.yml` goes with no other change, CI no longer tests that the plugin starts.
Move this step to a Linux job.

### Text that names the jobs or the Windows tests

- `CONTRIBUTING.md:95`: "and the tests and a start of the toolkit on Windows".
- `README.md:208-212`: "The automatic tests run on Linux and on Windows".
- `docs/toolkit.md`: the section "Systems" (lines 27-35), and lines 266 and 269.
- `docs/search.md:172,259-260`.
- `docs/skill.md:94`.

### Related, but not these jobs

- `REPO/harness/checks/trial.py:13-17` checks that the packages have a build for Windows.
  Keep it if Windows users stay supported.
- `prek.toml:23` (`check-illegal-windows-names`), `CONTRIBUTING.md:221`, `INSTALL.md:146,188-189`, `docs/torrent.md:17-28,77`.
- `docs/designs/` is history and stays.

### Two things for the maintainer

- A branch rule on GitHub can demand the check `toolkit on windows-latest`.
  Then no pull request can merge after the removal.
  I did not look at the settings.
- Decide what the README promises for Windows: "it can work, but no automatic test runs there" is true after the change.

---

## What I did not verify

- The behaviour in findings A to D with a real run.
- The Kagi API: its price, its options and its results in other languages.
- Another source for the list of crawls.
- The branch rules on GitHub.
- Whether `lmt wayback` gives different results with and without `http://`.
