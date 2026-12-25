# The one form of the options, the fields and the error codes

One thing has one form in all commands of the toolkit `lmt`: one name, one type and one unit.
An agent that knows one command then knows the forms of the others.
A new command uses the forms of this file, with the helpers that the tables name.
A new thing gets a new row here, and no second form.

## The options

The types and the shared options are in `commands/params.py`.
The table has each option for a thing that more than one command can have, and the help of a command gives its other options.

| Option | What it takes | Commands | Helper |
| --- | --- | --- | --- |
| `--out PATH` | The file or the folder of the result | `archive get`, `browser`, `captions`, `compare`, `frame`, `log`, `sheet`, `text`, `torrent get`, `transcribe`, `wiki page`, `wiki comments`, `forum thread` | `files.check_out` before the first request, and `files.result_path`. `torrent get` makes its folder only after the check of the selection. `log` writes only over a file that it wrote itself |
| `--limit N` | The most results, from 1, from 2 for `archive changes`, and from 2 to 300 for `sheet` | `archive list`, `archive changes`, `compare` (for each pair of files), `find-clip`, `frame`, `forum list`, `sheet`, `wiki` | `click.IntRange(min=1)` |
| `--pages N` | The most pages to read | `forum list`, `forum thread`, `torrent search` | `click.IntRange` |
| `--page N` | The page of the results to give, or the first page to read | `forum list`, `forum thread`, `search` | `click.IntRange` |
| `--from DATE`, `--to DATE` | A period of dates | `archive`, `forum list`, `forum search`, `log`, `search`, `wiki history`, `wiki log` | `period_options`, and `check_period`. `search` and `forum search` have the type `DAY` |
| `--at` | A time: of a capture in `archive get`, and in the media in `frame` | `archive get`, `frame` | `CAPTURE_TIME`, `TIMES` |
| `--start T`, `--end T` | A range in media | `ask`, `frame`, `transcribe` | `TIME` |
| `--source SOURCE[@START-END]` | Several sources for one question, each one with its range | `ask` | `SourceList`, a `ListType` that keeps the name of an existing file with a comma, and `media_source.divide` |
| `--every T`, `--part T`, `--timeout T`, `--idle-timeout T`, `--wait T` | A length of time | `frame`, `transcribe`, `torrent info`, `torrent get`, `browser` | `TimeType(least=..., most=...)` |
| `--max-size SIZE` | A size | `torrent get` | `SIZE` |
| `--resume KEY` | The place where a list continues | `archive list`, `wiki` | `state.keep_next_part` and `state.next_part` |
| `--titles-file PATH` | A text file in UTF-8 with one value on each line. `-` reads the standard input | `wiki page` | `files.require_file`, and `terminal.read_input` for `-` |
| `--investigation DIR` | The investigation folder | Each command that writes into the search log, `check-stop`, `cost`, `log` | `output.command` adds it with the table of `commands/log_rules.py`. A paid command and `cost` use `investigation_option`, and `check-stop` and `log` use `folder_option` |
| `--only`, `--index`, `--crawl`, `--site`, `--not-site`, `--ext`, `--files`, `--file` of `log add`, and `--at` of `frame` | One value or more | See the help | `ListType` with `multiple=True` and `callback=join` |
| `--json` | The result as one JSON object | Each command | `output.command` |

- A time in media and a length of time have the type `TIME`: seconds, `MM:SS` or `HH:MM:SS`, such as `90`, `1:30` or `0:01:30`.
  A decimal part of the seconds is permitted.
- A date is a year, a month, a day or a time in UTC, such as `2003`, `2003-06`, `2003-06-01` or `2003-06-01T12:30:00Z`.
  `search` and `forum search` take no time of a day, because their service filters by full days.
  Digits only are also permitted.
  So a time of a result and a time in the address of a capture go into the command as they are.
- A size is a number with `KB`, `MB`, `GB` or `TB`, such as `500MB`, and a number with no unit is in GB.
  A unit is decimal, so 1 GB is 10^9 bytes.
- An option with more than one value takes a list with commas, and the user can also repeat it.
- `--filetype` of `search` takes one type of file, because its service takes only one.
  `--ext` of `archive list` takes one extension or more.
- `--resume` of `archive list` stands alone, and `wiki` needs the arguments of the first command again.
- An option that limits the work, and not the results, has its own name: `--max-size`, `--max-crawls` and `--pages`.
- `--in` names the archive in `lmt archive`, and the parent folder of the new folder in `lmt init`.
- `--word` of `archive list` and `archive summary` takes one text, which the address must hold as it is.
  `--words` of `forum list` takes words, and a thread must hold each one of them.
- An option has one name, and the help shows it.

## The fields of a result

| Field | What it holds | Commands | Helper |
| --- | --- | --- | --- |
| `at` and `time` | A time in media, as a number of seconds and as `HH:MM:SS`. An object that has more than one time has one object with the two fields for each | `find-clip`, `frame` (`picture` is the time of the picture), `ask` (`start` and `end` of `range`), `compare` (`start` and `end` of a part) | `timestamps.media_time` |
| `duration` | The length of media or of a part of it, as a number of seconds | `ask`, `compare`, `find-clip`, `frame`, `search`, `transcribe --dry-run` | None |
| `timestamp`, `first`, `last`, `date`, `created`, `edited`, `last_post`, `requested`, `attempts`, and `time` in the ledger and in the search log | A date and time in UTC in the form of ISO 8601, such as `2026-12-24T19:53:39Z`. A date with no known time is a day, such as `2026-12-24`, and `requested` can be `latest` | `archive`, `forum`, `wiki`, `search`, `torrent get`, `torrent search`, `log`, `check-stop`, and the ledger of the costs | `timestamps.iso` for digits, and `timestamps.iso_time` for a `datetime` |
| `since`, `until` | The period that the user gave, or the period of a gap, in the same form. A year is `2005` and a month is `2005-06` | `archive`, `forum list`, `forum search`, `search`, `wiki history`, `wiki log` | `timestamps.iso` |
| `file` | One of the files that the user gave, in a result about more than one file. `find-clip` names the long one `recording` | `compare`, `game-names`, `text` | None |
| `score` and `verdict` | How well two recordings agree, from about 0 to 1, and what the score proves: `match`, `weak` or `none` | `compare`, `find-clip` | None |
| `speed` | The factor between two recordings. 1.04 means that the clip, or the second file, plays 4% faster | `compare`, `find-clip` | None |
| `source` | The file or the address that the user gave, as a text | `ask`, `captions`, `frame`, `transcribe --dry-run` | None |
| `sources` | The sources of one question. Each row has `name`, such as `source 1`, and the fields `source`, `kind`, `duration` and `range` | `ask`, and the ledger of the costs | `AskedMedia.as_dict` |
| `archive` | The archive that has the page or the capture: `wayback` or `commoncrawl`. In `forum thread`, it is null for a page from the site, and `timestamp` is then also null | `archive`, `forum thread` | None |
| `more` | True when the site has more rows that the command did not read | `forum list`, `forum thread`, `torrent search` (for each index, or null when the index does not tell), `wiki comments` | None |
| `characters` | The number of characters of the text of a page | `browser`, `text`, `wiki page` | None |
| `link_count` | The number of the links of a page | `browser`, `text` | None |
| `frames` of a result | Each frame of a video in a file, with its times and its `path` | `frame` | None |
| `frames` of a row in `pages` | The address of each frame of an HTML page | `text` | None |
| `frame_count`, `of` | The number of preview frames on a sheet, and the number that the item has | `sheet` | None |
| `skipped` | Each input that the command cannot use, as `file`, `recording` or `item`, with its `reason`, which is a sentence. The other inputs still give a result | `compare`, `find-clip`, `sheet`, `text` | None |
| `charset` | The name of the charset that decoded a page, in small letters. For a file that is not text, it is the one of the header, or null | `archive get`, `text` | `pages.decode` |
| `path` | The main file or folder of a result, or of one row | Each command that writes a file | None |
| `seconds` | How long a call to a service took | `ask` | None |
| `stopped_reason` | `complete`, or the code of the error that stopped the work | `torrent get` | None |
| `not_read` | What the command did not read. In `forum search`, it has the sites. In `wiki`, each row has `title` and `code`, which is the code of the error, or null when there was none. In `check-stop`, it has `line` and `text` | `forum search`, `wiki comments`, `wiki page`, `check-stop` | None |
| `text_path`, `screenshot_path`, `diff_path` | A second file of the same result or row, with its kind before `_path` | `archive get`, `browser`, `archive changes` | None |
| `size` | A size in bytes | `archive get`, `archive list` (in `crawls_not_read`), `torrent`, `wiki` | None |
| `truncated` | True for a capture that holds only a part of its file, and null when the archive does not tell | `archive get`, `archive list` | None |
| `attempt_count` | How many times the command sent the request. `attempts` has the dates of the attempts | `ask` | None |
| `reply_count` | The number of the replies of a thread, as the site counts them, or null | `forum list`, `forum thread` | None |
| `search_url` | The search page of an index, for a browser | `torrent search` | None |
| `error` of an archive | The error of one archive as an object with `code`, `message` and `next`, or null | `archive` | None |
| `error` of a line | The code of the error, or null. A line can have a number of results and a code | The search log | `Result.problem` |
| `missing_pages` | Each page of a thread that no source gave, with `number`, `reason` and `code`, which is the code of the error, or null when there was none | `forum thread` | None |
| `resume_key` | The value for `--resume`, or null at the end | `archive list`, `wiki` | `state.keep_next_part` |
| `files` of the envelope | Each file that the command wrote. `files` in the result has the files that the user gave | Each command, and `compare` and `game-names` | `Result.files` |

- A service can give a time in another form.
  The service module of the toolkit changes it, and keeps the digits only where a request needs them.
- The plain text gives a date and a time in the same form as the JSON result.
  Only `frame` gives its times in seconds there, because two pictures can be in the same second.
- The transcript, the captions and the answer of the model hold their times in the text, as `[HH:MM:SS]`.

## The error codes

A code has one meaning and one exit code in all commands.
`models/codes.py` holds the codes, with one type for each error class, and each class of `models/errors.py` takes only the codes of its type.
So ty refuses a code that is not in the list, and a code with the wrong exit code.
A new code goes into `models/codes.py` and into the table below.
`tests/toolkit/models/test_codes.py` fails when a code is in only one of the two, or when no module uses a code.

| Exit code | Error class | Meaning |
| --- | --- | --- |
| 0 | none | Success, also for an empty result, such as an address that no archive has |
| 1 | `DefectError` | A defect of the toolkit |
| 2 | click usage error, `InvalidInputError` | The caller corrects an option, an argument, or a file or folder that the command names |
| 3 | `SetupMissingError` | The computer or the set-up misses something, such as a key, a program or a display |
| 4 | `ServiceFailedError`, `NetworkBlockedError` | A service failed after the retries, or the network stops the request. `ServiceRefusedError` is a subclass of `ServiceFailedError` for a refusal that a retry does not change: the status 401 or 403, a challenge for a browser, a message of a forum in place of a page, and `request_refused` |
| 5 | `RateLimitedError` | A rate limit, a daily limit or the cost limit of the investigation, with the partial result saved |

| Code | Exit code | Meaning |
| --- | --- | --- |
| `defect` | 1 | An exception that the toolkit does not expect |
| `bad_query` | 2 | The search service refuses the query |
| `bad_range` | 2 | A range of times or dates is empty, starts after its end, or is not in the media |
| `captions_not_read` | 2 | A caption file is damaged, or it is not UTF-8 |
| `folder_exists` | 2 | The folder for a new investigation or a new download is in use |
| `invalid_index` | 2 | A number of `--files` is not a file of the torrent, or the file has the flag `pad` or `unsafe path` |
| `invalid_input` | 2 | Options or arguments that do not go together, or an argument that the command cannot use and that has no code of its own |
| `invalid_name` | 2 | The name of an investigation has no letters or digits |
| `invalid_source` | 2 | The source is not a `.torrent` file and not a magnet link |
| `no_comments_interface` | 2 | The wiki has no comments that the command can read |
| `no_file` | 2 | The path is not a file that the command can read: it does not exist, it is a folder, or it is locked |
| `no_investigation` | 2 | No folder upward holds `INVESTIGATION.md`, or `--investigation` names a folder that does not |
| `no_length` | 2 | The length of the media is not known, so the command needs `--end` |
| `no_query` | 2 | The query is empty |
| `no_sound` | 2 | The file has no sound, or only silence |
| `no_video` | 2 | The file has no video, or only a cover picture |
| `no_wiki_api` | 2 | The address is not a wiki with an API |
| `not_a_page` | 2 | The address is not the address of one web page: another scheme, a user name, a `*`, or a file |
| `not_for_this_site` | 2 | The community site has no such command. The next step names another way |
| `not_found` | 2 | The site does not have the thread, the board or the category |
| `not_media` | 2 | A file on this computer that is not audio or video that the command can read |
| `not_writable` | 2 | A file or a folder cannot be written. The message gives the path and the cause |
| `not_youtube` | 2 | The address is not a public video on YouTube |
| `resume_not_found` | 2 | The key of `--resume` is unknown or too old |
| `title_search_off` | 2 | The wiki refuses a search in only the titles |
| `too_large` | 2 | An input is larger or longer than a limit. The message gives the limit and the measured value |
| `too_many_sources` | 2 | A question has more than 10 sources |
| `torrent_busy` | 2 | Another process downloads the same torrent |
| `two_date_filters` | 2 | An option and an operator of the query filter the dates |
| `two_site_filters` | 2 | An option and an operator of the query filter the sites |
| `two_type_filters` | 2 | An option and an operator of the query filter the type of the file |
| `unknown_check` | 2 | `--only` names no check of `lmt doctor` |
| `unknown_index` | 2 | `--index` names no torrent index |
| `unknown_model` | 2 | The model service has no model with this name |
| `unknown_site` | 2 | No reader reads the site of the address |
| `unsupported_format` | 2 | The command does not read this type of file |
| `usage` | 2 | Click refuses the command line |
| `use_http` | 2 | The torrent is an item of the Internet Archive, and its files come faster by HTTP |
| `bad_certificate_file` | 3 | A variable names a certificate file that cannot be used |
| `bad_key` | 3 | A service refuses the key, or the key has characters that no key has |
| `bad_ledger` | 3 | The ledger of the costs cannot be read, or one of its lines is damaged |
| `bad_proxy` | 3 | A variable holds an address that is not a proxy |
| `browser_not_installed` | 3 | The download of Chromium failed |
| `browser_not_started` | 3 | Chromium does not start |
| `checks_failed` | 3 | A check of `lmt doctor` failed |
| `extra_missing` | 3 | The start command misses the extra `torrent` or `browser` |
| `libtorrent_not_loaded` | 3 | The system cannot load libtorrent |
| `no_display` | 3 | The computer has no display for the browser |
| `no_ffmpeg` | 3 | ffmpeg does not run |
| `no_free_port` | 3 | The computer gives no free port |
| `no_key` | 3 | The key of a paid service is not set |
| `program_missing` | 3 | A program is not on `PATH` |
| `program_not_started` | 3 | The system cannot start a program |
| `proxy_not_supported` | 3 | The proxy has a type that the command cannot use |
| `state_locked` | 3 | Another `lmt` process keeps a lock of the state folder |
| `address_refused` | 4 | The search service does not permit the IP address of this computer |
| `bad_answer` | 4 | A service gave an answer with a form that the command does not know, or a message in place of the page |
| `crawl_file_missing` | 4 | A crawl of Common Crawl does not have a file of its index |
| `each_archive_failed` | 4 | The two archives failed, and one cause or more is not a rate limit |
| `each_crawl_failed` | 4 | Each crawl that the command read failed |
| `file_not_ready` | 4 | The model service did not prepare an upload |
| `form_changed` | 4 | A page of a community site or of the comments opened, and the reader does not know its form |
| `http_status` | 4 | A service gave a status of an error |
| `indexes_failed` | 4 | Each torrent index failed |
| `no_answer` | 4 | A service gave no answer in the time limit, or closed the connection |
| `no_answer_text` | 4 | The answer of the model has no text |
| `no_capture` | 4 | The Wayback Machine has no capture that holds the thread |
| `no_metadata` | 4 | No peer gave the metadata of the magnet link in the time limit |
| `no_peers` | 4 | No data arrived in the time limit of a download |
| `no_range` | 4 | A server gave a full file in place of a part |
| `not_json` | 4 | A service that gives JSON gave another type of answer, such as the page of a proxy |
| `page_failed` | 4 | The browser got no page from the address |
| `page_refused` | 4 | The page shows a check for a person |
| `part_not_complete` | 4 | The answer for a part of a transcript stopped before its end |
| `program_failed` | 4 | A program stopped with an error |
| `program_timeout` | 4 | A program did not end in its time limit |
| `recitation` | 4 | The model gave no text, because it is near a published text |
| `request_refused` | 4 | The model service refuses the request, and the message gives its reason |
| `session_stuck` | 4 | libtorrent did not end a step in its time limit |
| `site_excluded` | 4 | The Wayback Machine excludes the site |
| `video_not_read` | 4 | A video at an address cannot be read: the server refuses it, or it cannot be decoded |
| `wiki_error` | 4 | The API of the wiki gave an error |
| `certificate_not_trusted` | 4 | The certificate of a host is not trusted |
| `dead_proxy` | 4 | The proxy of the environment does not answer |
| `proxy_password` | 4 | The proxy refuses the user name or the password |
| `cost_limit` | 5 | The next paid call would go over the cost limit of the investigation |
| `daily_limit` | 5 | The daily limit of the model service is used up |
| `kagi_limit` | 5 | The search service stops the key at its rate limit, or at the limit of its account |
| `rate_limited` | 5 | A service asks for fewer requests |
