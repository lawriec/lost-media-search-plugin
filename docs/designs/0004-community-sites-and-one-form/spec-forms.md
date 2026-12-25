# 0004: Community sites, the search log and one form, technical specification of the forms and the corrections

Status: Complete

For [PRD 0004](prd.md).

This file gives the one form of issue #189, the rules for each new command, and the small corrections of version 3.2.0.
The PRD holds the decisions, and this file does not change them.
The mark "Proposed:" shows a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
A file name in parentheses is a record in `records/`.

## The one form

The rule of the PRD: the form that most commands use now wins, and the old form goes with no second name.
The counts are from `main` at `8a09ee2`.

### Options

| Thing | Now | The one form |
| --- | --- | --- |
| The file or the folder of a result | `--out` in `frame`, `captions`, `transcribe`, `wiki`, `archive get`, `browser`. `--dest` in `torrent get` | `--out`. `lmt torrent get --dest` becomes `--out` |
| The most results | `--limit` in `wiki` and `archive`. `--max` in `frame` | `--limit`. `lmt frame --max` becomes `--limit` |
| A length of time | `lmt frame --every SECONDS`, `lmt transcribe --part-minutes N`, `lmt torrent get --idle-timeout SECONDS`, `lmt torrent info --timeout SECONDS`, `lmt browser --wait SECONDS` | Each one takes the type `TIME` of `commands/params.py`, which is seconds, `MM:SS` or `HH:MM:SS`. `--part-minutes` becomes `--part`, with the default `10:00`. The other four keep their names |
| A time in media | `--start`, `--end` and `--at` have the type `TIME` | No change of the options |
| A period of dates | `--from` and `--to` in `search` and `archive` | The same names and the same date forms in each new option for a period |
| The most results | `lmt find-clip --places N` | `--limit` |
| One set of sites | `lmt search --site NAME`, and the hidden second name `--sites NAME` | `--site` |
| More than one value | `--site`, `--not-site`, `--index`, `--crawl` and `lmt doctor --only` repeat. `--ext`, `--files` and `lmt frame --at` take a list with commas | Each one takes a list with commas, and the user can also repeat it |
| A date and time | `--from`, `--to` and `--at` of `lmt archive` and `lmt wiki` take 4 to 14 digits, and hyphens only in a day | They also take the form of a result, such as `2003-06-01T12:30:00Z`. A number of digits that is not even is no time |
| The investigation folder | `--investigation DIR` | No change. Each command that writes to the search log gets it, in package L4 |

- An option that limits the work, and not the results, keeps its own name: `--max-size` of `lmt torrent get`, `--max-crawls` of `lmt archive`, and `--pages`.
- `--pages N` is the most pages to read, in `lmt torrent search` and in `lmt forum`.
  `--page N` is the first page.
- A size takes a number with a unit, such as `500MB` or `2GB`, and a number with no unit is in GB, as before.
- Each new command of this design uses these forms.
- `--filetype` of `lmt search` stays next to `--ext` of `lmt archive`, because Kagi takes one type of file only, and a list would be an error.
  `--from` and `--to` of `lmt search` take days, because Kagi filters by full days.
- `--in` keeps its two uses: the archive in `lmt archive`, and the parent folder in `lmt init`.
  `--wiki` of `lmt wiki item` stays, because the other wiki commands take the wiki as an argument and `item` takes a title.
- `docs/forms.md` has the table of each option for a thing that more than one command can have, with the helper that a new command uses for each one.
  `tests/toolkit/commands/test_forms.py` reads each option of each command and stops a second name, a hidden option, and a list that does not take commas and repeats.

### The fields of a result

- A time in media has the field `at` in seconds and the field `time` as `HH:MM:SS`.
- A date and time of a page, a post or a capture is ISO 8601 in UTC, such as `2026-12-24T19:53:39Z`.
- The path of a result file is `path`, and a list of them is `files`.
- `docs/forms.md` has the table of the fields.
  The build found these fields with another form:

| Command | Now | The one form |
| --- | --- | --- |
| `lmt frame`, each row of `frames` | `requested` and `actual`, in seconds | `at` and `time` for the time of the user, and `picture` with the `at` and the `time` of the picture |
| `lmt find-clip` | `clip_seconds` | `duration` |
| `lmt ask`: `range` | `start` and `end` as numbers | `start` and `end`, each one with `at` and `time` |
| `lmt archive`: `timestamp`, `first`, `last`, `since`, `until`, `requested` | 4 to 14 digits | ISO 8601 |
| `lmt archive changes`: `longest_gap` | A list of two times | An object with `since` and `until` |
| `lmt wiki history` and `log`: `since`, `until` | Digits | ISO 8601 |
| `lmt ask`, `lmt transcribe --dry-run`: `source` | An object with `path` or `url`, `kind` and `duration` | `source` is a text as in `frame` and `captions`, and `kind` and `duration` are fields of the result |
| `lmt search`: `from`, `to`, `sites` | Two days, and the set of `--sites` | `since` and `until`, as in the other commands. `sites` goes, because `site` has the set |
| `lmt search`: `date` of a row | A time, also when the service gives only a day | A day when the service gives only a day |
| `lmt find-clip` with no usable recording | `no_sound` | The common code of the recordings, or `invalid_input` |
| `lmt search`: `duration` of a row | A text, such as `45:02` | A number of seconds, as in the other commands |
| `lmt wiki page`, and the wiki lists with `--text` | `text_path` | `path`, because it is the only text file of the result |
| `lmt torrent get` | `dest` | `path` |
| `lmt ask`: `attempts` | A number | `attempt_count`, because `attempts` has dates in `lmt torrent get` |
| `lmt torrent info`: `seeds` of `scrape` | A number | `seeders`, as in `lmt torrent search` |
| `lmt torrent search`: `link` of `indexes` | The search page of the index | `search_url`, because an address with a role has the form `<role>_url` in all commands |
| `lmt archive list`: `megabytes` of `crawls_not_read` | A size in MB | `size`, in bytes |
| `lmt archive list`: `truncated` | A text of the index, or null | True or null, as in `lmt archive get` |
| `attempts` of `lmt torrent get`, and `time` of the ledger | The end `+00:00` | The end `Z` |

### Error codes

The facts of the column "Now" are from the code at `8a09ee2`.

| Meaning | Now | The one form |
| --- | --- | --- |
| A file or a folder cannot be written | Five codes: `not_writable`, `file_not_written`, `dest_not_writable`, `folder_not_made`, `state_not_writable` | `not_writable`, with exit code 2. The message names the path and the cause. For the state folder, the next step names the set-up |
| An input is larger or longer than a limit | Three codes: `too_large`, `file_too_large`, `too_long`, and two of them have two meanings or two exit codes | `too_large`, with exit code 2. The message names the limit and the measured value |
| The archives failed | `each_archive_failed` has exit code 4, and 5 when one cause is a rate limit | `each_archive_failed` with exit code 4. When each cause is a rate limit, the code is the one of a rate limit, with exit code 5 |
| A file does not exist | `no_file` has two meanings: a path of the user that does not exist, with exit code 2, and a file of a Common Crawl crawl that does not exist, with exit code 4 | `no_file` for the path of the user, also for `lmt captions`, `find-clip`, `game-names` and `torrent`, where click gave `usage` or the code was `invalid_source`, and `crawl_file_missing` for the file of a crawl |
| A file has no picture | `no_video`, with exit code 3 | `no_video`, with exit code 2, because the remedy is another input |
| A damaged caption file | Exit code 4 | The same code, with exit code 2 |
| A video that cannot be read | `video_not_read`, with exit code 4, for a file of the user and for a URL | `not_media` (2) for a file, and `video_not_read` (4) for a URL |
| A type of file that a command does not read | `unknown_format` and `unsupported_format` | `unsupported_format` |
| A folder that is in use | `dest_in_use` and `folder_exists` | `folder_exists` |
| A range that is empty or starts after its end | `bad_range` and `invalid_input` | `bad_range`, for times in media and for dates |
| An address with a `*` that is no page | `invalid_input` and `not_a_page` | `not_a_page` |
| An answer of a service in an unknown form | `bad_answer`, `no_file` and the default code `service_failed` | `bad_answer`. `not_json` stays for an answer of another type, because this is often the page of a proxy and the remedy is different |
| A folder of `--investigation` that does not exist | `usage` | `no_investigation` |
| An error with no code of its own | The default codes `setup_missing`, `service_failed` and `network_blocked` | No default: each error names its code |

- An address that no archive has is an empty result with exit code 0, as now, and it is no error.
- `bad_ledger` (3) is for a ledger of the costs that is damaged or cannot be read, and a ledger that cannot be written gives `not_writable`.
- `kagi_limit` stays next to `rate_limited`, because Kagi gives one answer for its rate limit and for the spending limit of the account.
  The command cannot tell which one it is, and the user must look at both.
- `request_refused` has more than one cause, and the message and the next step name the cause.
- `video_not_read` stays for a server that refuses a video, because each cause has one remedy: check the address, or download the file.
- `stopped_reason` of `lmt torrent get` holds `complete` or the code of the error: `no_metadata` or `no_peers`.
- The key of an incomplete transcript keeps its form, so a transcript that has paid parts continues after the update.
- `models/codes.py` lists each code, with one type for each error class, and `docs/forms.md` has the table with the meanings.
  A test fails when a code is in only one of the two, and when no module uses it.
  ty refuses a code that is not in the list.
- A code has one meaning and one exit code in all commands.

### lmt doctor --only

`--only` accepts the name that `lmt doctor` prints, such as `YouTube captions`, and the same name in small letters with hyphens.
The work in progress on the branch `feat/small-lmt-corrections` has this change.

### What changes with the forms

- The help of each command, `docs/`, the skill, the README files, `INSTALL.md` and `acceptance/` use the new forms.
  The test that checks each `lmt` line of the skill finds an old option.
- `CHANGELOG.md` names each removed option and each removed code under `BREAKING CHANGE`, with the new form.

## Rules for each new command

- The output contract, the investigation folder, the result files and the HTTP client stay as `docs/toolkit.md` and `docs/http.md` give them.
- A command that sends a request keeps the pace of its host.
- A command that searches or gets a page writes one line to the search log ([spec-investigation.md](spec-investigation.md)).
- No command runs a text or a file that it reads.
- The help of a new command is complete alone, and it ends with two or three example lines.
- A new module goes into the import contracts of the root `pyproject.toml`.
- A new command has tests with recorded answers or saved pages, and a live test when it calls a real service.
- The file for the part at the root of `docs/` tells how the command works, and `AGENTS.md` lists each new file.

## The small corrections of version 3.2.0

The branch `feat/small-lmt-corrections` holds work in progress for the first four rows, in the commit `b0221c6`, from version 3.0.0.
The package moves it to the new base, compares it with each issue, and completes the tests.

| Issue | The change | Done when |
| --- | --- | --- |
| #187 | `lmt torrent search --pages N` reads up to N pages of Bitsearch and Filemood. The result has `total` and `more` for an index | The result tells when an index has more results than the command read |
| #188 | `lmt game-names` reads the extensions `.class`, `.jar`, `.wav`, `.au` and `.mid` | A test has a Java file with these names, and a longer word such as `ui.audio` is no name |
| #190 | For a capture that declares no charset, `lmt archive changes` first tries UTF-8 and then the charset of the capture before it | A test has two captures of one page with no charset, and it shows no false change |
| #189, one point | `lmt doctor --only` accepts the printed name | A test runs the check with `--only "YouTube captions"` |
| #194 | The environment of the hook `actionlint` gets `shellcheck-py` | The local check fails for a shell error in a workflow |
| #209 | `lmt wiki history` and `lmt wiki log` get `--from` and `--to`, with the date forms of `lmt archive` and `lmt search` | One call gives the revisions, or the log entries, of one period |
| #210 | No filter. The issue closes with the evidence of (2026-12-24-research-messages.md), section 4 | The pull request names the decision |
| #191 | The lines on Arctic Shift in `sources/lost-media-community.md` say that the service can be down, and they name the capture in the Wayback Machine and the data files | The skill agrees with the state of the service on the day of the package |
| None | `sources/lost-media-community.md` and the row "Forums with a block for scripts" of `sources/blind-spots.md` lose the wrong sentence that the forum of the Lost Media Wiki refuses a script. The sentence that it gave a browser no answer stays, with its date, because the test of #198 gave the same result. The new text says that a plain request reads its threads and its boards, with the date of the test | The skill agrees with the record of the research. Package L3 writes the text for the new commands |
| #198 | See below | Each line has a result with its date |

### The test of the addresses with a browser (#198)

- The package finds each line of the skill with the advice to use a browser for a site that refuses a script.
  Design 0003 changed about 150 lines in 32 reference files.
- It opens each address one time with `lmt browser`, on the real screen of the computer, and also the search of the site where the line needs one.
  It keeps the pace of the command, and it sends at most 3 requests to one host.
- It does not try to pass a captcha, a check or a sign-in wall.
  Such a page counts as "does not work".
- The session reads the text and the screenshot of each page, and does not trust `check_seen` alone.
  On 2026-12-24, `lmt browser` gave `check_seen: false` for the page "Prove your humanity" of Reddit (2026-12-24-research-community-sites.md, section 4.1).
- For each check page that the command does not know, the package adds its words or its header to the test in `services/web_page.py`, with a test.
- Where the page works, the line stays.
  Where it does not work, the line says so and sends the step to the user, and an important site goes into `sources/blind-spots.md`.
- The record `records/<date>-test-browser-addresses.md` has one row for each address: the address, the result, and the date.
  The record says that all tests came from one home address with no VPN.

### The README texts

| File | The change |
| --- | --- |
| `README.md`, "Good to know", the bullet "Torrents" | Add: "A VPN hides your address from the peers." |
| `plugins/lost-media-toolkit/README.md` | The same sentence, where the file tells about torrents |
| The skill, the warning before the first command that connects to a swarm | The warning also says that a VPN hides the address |
| `README.md`, "What the agent cannot read" | The text "A search by picture" of the PRD replaces the bullet "A search by picture, such as Google Lens" |

The lines on Reddit and on the forum in "What the agent cannot read" change in version 4.0.0, with the readers.

## Open points

None.
The table "Error codes" has each code with two meanings that the build found.
The default of `--part` stays 10 minutes, a value that is not a full minute is permitted, and the least value is 1 minute, so that `--part 10` does not mean 10 seconds.
