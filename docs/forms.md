# The one form of the options, the fields and the error codes

One thing has one form in all commands of the toolkit `lmt`: one name, one type and one unit.
An agent that knows one command then knows the forms of the others.
A new command uses the forms of this file, with the helpers that the tables name.
A new thing gets a new row here, and no second form.

## The options

The types and the shared options are in `commands/params.py`.

| Option | What it takes | Commands | Helper |
| --- | --- | --- | --- |
| `--out PATH` | The file or the folder of the result | `archive get`, `browser`, `captions`, `frame`, `torrent get`, `transcribe`, `wiki page` | `files.check_out` before the first request, and `files.result_path` |
| `--limit N` | The most results, from 1 | `archive list`, `archive changes`, `find-clip`, `frame`, `wiki` | `click.IntRange(min=1)` |
| `--pages N` | The most pages to read | `torrent search` | `click.IntRange` |
| `--page N` | The page of the results to give | `search` | `click.IntRange` |
| `--from DATE`, `--to DATE` | A period of dates | `archive`, `search`, `wiki history`, `wiki log` | `period_options` for a time, `DAY` for a day, and `check_period` |
| `--at` | A time: of a capture in `archive get`, and in the media in `frame` | `archive get`, `frame` | `CAPTURE_TIME`, `TIMES` |
| `--start T`, `--end T` | A range in media | `ask`, `frame`, `transcribe` | `TIME` |
| `--every T`, `--part T`, `--timeout T`, `--idle-timeout T`, `--wait T` | A length of time | `frame`, `transcribe`, `torrent info`, `torrent get`, `browser` | `TimeType(least=..., most=...)` |
| `--max-size SIZE` | A size | `torrent get` | `SIZE` |
| `--resume KEY` | The place where a list continues | `archive list`, `wiki` | `state.keep_next_part` and `state.next_part` |
| `--investigation DIR` | The investigation folder | `ask`, `check-stop`, `cost`, `search`, `transcribe` | `investigation_option` or `folder_option` |
| `--only`, `--index`, `--crawl`, `--site`, `--not-site`, `--ext`, `--files`, and `--at` of `frame` | One value or more | See the help | `ListType` with `multiple=True` and `callback=join` |
| `--json` | The result as one JSON object | Each command | `output.command` |

- A time in media and a length of time have the type `TIME`: seconds, `MM:SS` or `HH:MM:SS`, such as `90`, `1:30` or `0:01:30`.
  A decimal part of the seconds is permitted.
- A time of a capture or of a list is a year, a month, a day or a time in UTC, such as `2003`, `2003-06`, `2003-06-01` or `2003-06-01T12:30:00Z`.
  The same number with digits only is also permitted, so a time of a result and a time in the address of a capture go into the command as they are.
- A size is a number with `KB`, `MB`, `GB` or `TB`, such as `500MB`, and a number with no unit is in GB.
  A unit is decimal, so 1 GB is 10^9 bytes.
- An option with more than one value takes a list with commas, and the user can also repeat it.
- An option that limits the work, and not the results, has its own name: `--max-size`, `--max-crawls` and `--pages`.
- `--in` names the archive in `lmt archive`, and the parent folder of the new folder in `lmt init`.
- An option has one name, and the old name of an option gives the usual error for an unknown option.

## The fields of a result

| Field | What it holds | Commands | Helper |
| --- | --- | --- | --- |
| `at` and `time` | A time in media, as a number of seconds and as `HH:MM:SS`. An object that has more than one time has one object with the two fields for each | `find-clip`, `frame` (`picture` is the time of the picture), `ask` and `transcribe` (`start` and `end` of `range`) | `timestamps.media_time` |
| `duration` | The length of media, as a number of seconds | `ask`, `find-clip`, `frame`, `search` | None |
| `timestamp`, `first`, `last`, `date`, `time` of a cost or of an attempt | A date and time in UTC in the form of ISO 8601, such as `2026-12-24T19:53:39Z` | `archive`, `wiki`, `search`, `torrent get`, and the ledger of the costs | `timestamps.iso` for digits, and `timestamps.iso_time` for a `datetime` |
| `since`, `until` | The period that the user gave, or the period of a gap, in the same form. A year is `2005` and a month is `2005-06` | `archive`, `search`, `wiki history`, `wiki log` | `timestamps.iso` |
| `path` | The main file or folder of a result, or of one row | Each command that writes a file | None |
| `text_path`, `screenshot_path`, `diff_path` | A second file of the same result or row, with its kind before `_path` | `archive get`, `browser`, `archive changes` | None |
| `size` | A size in bytes | `archive get`, `torrent`, `wiki` | None |
| `resume_key` | The value for `--resume`, or null at the end | `archive list`, `wiki` | `state.keep_next_part` |
| `files` of the envelope | Each file that the command wrote | Each command | `Result.files` |

- A service can give a time in another form.
  The service module of the toolkit changes it, and keeps the digits only where a request needs them.
- The plain text gives a date and a time in the same form as the JSON result.
- The transcript, the captions and the answer of the model hold their times in the text, as `[HH:MM:SS]`.

## The error codes

A code has one meaning and one exit code in all commands.
`models/codes.py` holds the codes, with one type for each exit code, and each error class of `models/errors.py` takes only the codes of its type.
So ty refuses a code that is not in the list, and a code with the wrong exit code.
A new code goes into `models/codes.py` and into the table below.
`tests/toolkit/models/test_codes.py` fails when a code is in only one of the two, or when no module uses a code.

| Exit code | Error class | Meaning |
| --- | --- | --- |
| 0 | none | Success, also for an empty result, such as an address that no archive has |
| 1 | `DefectError` | A defect of the toolkit |
| 2 | click usage error, `InvalidInputError` | The caller corrects an option, an argument, or a file or folder that the command names |
| 3 | `SetupMissingError` | The computer or the set-up misses something, such as a key, a program or a display |
| 4 | `ServiceFailedError`, `NetworkBlockedError` | A service failed after the retries, or the network stops the request. `ServiceRefusedError` is a subclass of `ServiceFailedError` for a refusal that a retry does not change: the status 401 or 403, a challenge for a browser, and `request_refused` |
| 5 | `RateLimitedError` | A rate limit, a daily limit or the cost limit of the investigation, with the partial result saved |

| Code | Exit code | Meaning |
| --- | --- | --- |
| `defect` | 1 | An exception that the toolkit does not expect |
| `bad_query` | 2 | The search service refuses the query |
| `bad_range` | 2 | A range of times or dates is empty, starts after its end, or is not in the media |
| `captions_not_read` | 2 | A caption file is damaged, or it is not UTF-8 |
| `folder_exists` | 2 | The folder for a new investigation or a new download is in use |
| `invalid_index` | 2 | A number of `--files` is not a file of the torrent, or it is a pad file |
| `invalid_input` | 2 | Options or arguments that do not go together, or an argument that the command cannot use and that has no code of its own |
| `invalid_name` | 2 | The name of an investigation has no letters or digits |
| `invalid_source` | 2 | The source is not a `.torrent` file and not a magnet link |
| `no_file` | 2 | A file that the user names does not exist |
| `no_investigation` | 2 | No folder upward holds `INVESTIGATION.md`, or `--investigation` names a folder that does not |
| `no_length` | 2 | The length of the media is not known, so the command needs `--end` |
| `no_query` | 2 | The query is empty |
| `no_sound` | 2 | The file has no sound, or only silence |
| `no_video` | 2 | The file has no video, or only a cover picture |
| `no_wiki_api` | 2 | The address is not a wiki with an API |
| `not_a_page` | 2 | The address is not the address of one web page: another scheme, a user name, a `*`, or a file |
| `not_media` | 2 | A file on this computer that is not audio or video that the command can read |
| `not_writable` | 2 | A file or a folder cannot be written. The message gives the path and the cause |
| `not_youtube` | 2 | The address is not a public video on YouTube |
| `resume_not_found` | 2 | The key of `--resume` is unknown or too old |
| `title_search_off` | 2 | The wiki refuses a search in only the titles |
| `too_large` | 2 | An input is larger or longer than a limit. The message gives the limit and the measured value |
| `torrent_busy` | 2 | Another process downloads the same torrent |
| `two_date_filters` | 2 | An option and an operator of the query filter the dates |
| `two_site_filters` | 2 | An option and an operator of the query filter the sites |
| `two_type_filters` | 2 | An option and an operator of the query filter the type of the file |
| `unknown_check` | 2 | `--only` names no check of `lmt doctor` |
| `unknown_index` | 2 | `--index` names no torrent index |
| `unknown_model` | 2 | The model service has no model with this name |
| `unsupported_format` | 2 | The command does not read this type of file |
| `usage` | 2 | Click refuses the command line |
| `use_http` | 2 | The torrent is an item of the Internet Archive, and its files come faster by HTTP |
| `bad_certificate_file` | 3 | A variable names a certificate file that cannot be used |
| `bad_key` | 3 | A service refuses the key, or the key has characters that no key has |
| `bad_ledger` | 3 | The ledger of the costs is damaged, or the command cannot read or write it |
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
| `no_temporary_folder` | 3 | The folder for temporary files cannot be used |
| `program_missing` | 3 | A program is not on `PATH` |
| `program_not_started` | 3 | The system cannot start a program |
| `proxy_not_supported` | 3 | The proxy has a type that the command cannot use |
| `state_locked` | 3 | Another `lmt` process keeps a lock of the state folder |
| `address_refused` | 4 | The search service does not permit the IP address of this computer |
| `bad_answer` | 4 | A service gave an answer with a form that the command does not know |
| `crawl_file_missing` | 4 | A crawl of Common Crawl does not have a file of its index |
| `each_archive_failed` | 4 | The two archives failed, and one cause or more is not a rate limit |
| `each_crawl_failed` | 4 | Each crawl that the command read failed |
| `file_not_ready` | 4 | The model service did not prepare an upload |
| `http_status` | 4 | A service gave a status of an error |
| `indexes_failed` | 4 | Each torrent index failed |
| `no_answer` | 4 | A service gave no answer in the time limit, or closed the connection |
| `no_answer_text` | 4 | The answer of the model has no text |
| `no_metadata` | 4 | No peer gave the metadata of the magnet link in the time limit |
| `no_peers` | 4 | No data arrived in the time limit of a download |
| `no_range` | 4 | A server gave a full file in place of a part |
| `not_json` | 4 | A service gave an answer that is not JSON |
| `page_failed` | 4 | The browser got no page from the address |
| `page_refused` | 4 | The page shows a check for a person |
| `part_not_complete` | 4 | The answer for a part of a transcript stopped before its end |
| `program_failed` | 4 | A program stopped with an error |
| `program_timeout` | 4 | A program did not end in its time limit |
| `recitation` | 4 | The model gave no text, because it is near a published text |
| `request_refused` | 4 | The model service refuses the request |
| `session_stuck` | 4 | libtorrent did not end a step in its time limit |
| `site_excluded` | 4 | The Wayback Machine excludes the site |
| `video_not_read` | 4 | A video at an address cannot be opened or decoded |
| `wiki_error` | 4 | The API of the wiki gave an error |
| `certificate_not_trusted` | 4 | The certificate of a host is not trusted |
| `dead_proxy` | 4 | The proxy of the environment does not answer |
| `proxy_password` | 4 | The proxy refuses the user name or the password |
| `cost_limit` | 5 | The next paid call would go over the cost limit of the investigation |
| `daily_limit` | 5 | The daily limit of the model service is used up |
| `kagi_limit` | 5 | The search service stops the key at its rate limit, or at the limit of its account |
| `rate_limited` | 5 | A service asks for fewer requests |
