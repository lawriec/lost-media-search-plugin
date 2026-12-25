# Changelog

## v4.0.0 (2026-12-25)

Version 4.0.0 reads the community sites of lost media, writes a search log for each investigation, and adds three commands for media and pages: `lmt compare`, `lmt sheet` and `lmt text`.
It is a breaking version: each option, each field of a result and each error code now has one form, and the old forms are gone with no second name.
`docs/forms.md` in the repository gives the forms.

### The community sites

- `lmt forum list` lists the threads of the forum of the Lost Media Wiki, and of the Discussions of a wiki of Fandom.
  `--words WORDS` keeps the threads whose title or first words hold each word.
- `lmt forum thread` writes the posts of a thread to one text file, at most 50 pages in one call.
  It reads a thread of the forum, of Fandom, and of Reddit.
  For Reddit, it reads the newest good capture in the Wayback Machine, and no other route.
  A capture can miss some comments, and a warning then tells it.
  When a page of the forum does not open, it takes the page from the Wayback Machine.
- `lmt forum search` searches the forum of the Lost Media Wiki, the Lost Media Archive and r/lostmedia with one command.
  It makes one paid search for each site.
- `lmt wiki comments` writes the comments of articles of `lostmediawiki.com` and of Fandom.
- `lmt doctor` checks the routes to the three community sites.
- New error codes: `form_changed`, `no_comments_interface`, `not_for_this_site`, `not_found`, `unknown_site` and `no_capture`.

### The search log

- `lmt` writes each search and each page of an investigation into `search-log.jsonl`.
  Each command that searches or gets a page has `--investigation DIR`.
- `lmt log` prints this log, and `lmt log add` adds a step that `lmt` does not see, such as a web search of the app.
  With no Kagi key, the web searches are of this kind, so the log has them only when the agent adds them.
- `lmt check-stop` shows the errors and the empty results of the log, with a reminder to compare it with `INVESTIGATION.md`.
- `lmt check-stop` names a page for the user that nobody opened in a browser, and an open lead with no entry.
  With no point, it gives the number of the findings and of the dead ends for the report.
- A paid command warns after 10, 20 and 30 paid calls with no change of `INVESTIGATION.md`.
- An empty `lmt wiki search` with `intitle:` or `insource:` names the probable cause, on a wiki that is not of Wikimedia.
- The name of a result file holds no key, no password and no user name of an address.

### Media and pages

- `lmt compare` finds the parts that two or more recordings share, by their sound and by their picture, and the parts that only one of them has.
  It works on your computer, with no key and no cost.
- `lmt ask QUESTION --source SOURCE[@START-END]...` asks one question about at most 10 files and YouTube videos.
  The `--json` result then has `sources`, and too many sources give the code `too_many_sources`.
- `lmt sheet` puts the preview frames of a video item of the Internet Archive on one picture for each item, with the time of each frame and with no download of the video.
- `lmt text` gives the readable text and the links of an HTML file on the computer.
- `lmt wiki page --titles-file` reads the titles from a file or from the standard input.
- A page that names no charset gets the correct one more often, with the new dependency `chardet`.
- The help of each `lmt` command ends with two or three examples that you can copy.
- The help of `lmt ask` and `lmt transcribe` tells what goes to Google when you give a range.
- `lmt frame --every`, `lmt torrent info --timeout`, `lmt torrent get --idle-timeout` and `lmt browser --wait` also take `MM:SS` and `HH:MM:SS`.
  `lmt torrent get --max-size` also takes a unit, such as `500MB`.

### Breaking: the options

- `lmt torrent get --dest` is `--out`.
- `lmt frame --max` and `lmt find-clip --places` are `--limit`.
- `lmt transcribe --part-minutes 10` is `--part 10:00`, and the least part is `1:00`.
- `lmt search --sites` is `--site`, which also takes the name of a set.
- `--site`, `--not-site`, `--index`, `--crawl` and `lmt doctor --only` take a comma as the mark between two values.
- `--ext`, `--files` and `--at` of `lmt frame` add the values of a repeated option, and do not use only the last one.
- `--from`, `--to` and `--at` of `lmt archive` and `lmt wiki` refuse a number of digits that is not even, such as `20051`.
  They also take the time of a result, such as `2005-06-01T23:33:18Z`.
- A time in media such as `1e3`, `+5` or `1.5:30` is refused.
- An address with text after an `@` at its end stops `lmt ask` and `lmt transcribe` with `invalid_input`.

### Breaking: the error codes

- `file_not_written`, `dest_not_writable` and `folder_not_made` (exit code 2), and `state_not_writable` and `no_temporary_folder` (3), are `not_writable` (2).
- `file_too_large` (3) and `too_long` (2) are `too_large` (2).
- `unknown_format` is `unsupported_format`, and `dest_in_use` is `folder_exists`.
- `setup_missing`, `service_failed` and `network_blocked` are gone, because each error has a more exact code.
- `no_video` and `captions_not_read` have exit code 2.
- `each_archive_failed` has only exit code 4.
  When each archive stops at a rate limit, the code is `rate_limited` (5).
- A path that is no file, or a file that is locked, gives `no_file` (2) in each command.
- A file of a crawl that does not exist gives `crawl_file_missing` (4).
- A local video that cannot be read gives `not_media` (2), and not `video_not_read` (4).
- A period or a range that is empty, starts after its end or is not in the media gives `bad_range` (2), and not `invalid_input`.
- An address that starts with `*.` or ends with `*` gives `not_a_page` (2) in `lmt archive`, and not `invalid_input`.
- An `--investigation` folder that is no investigation gives `no_investigation` (2), also for `lmt ask` and `lmt transcribe` with `--dry-run`.
- A place of `--out` or of `lmt init --in` that cannot take the result gives `not_writable` (2), and a ledger that cannot be written also.
- `lmt find-clip` with no usable recording gives the code of the cause, such as `no_sound`, `not_media` or `invalid_input`, and not always `no_sound`.
- `lmt wiki page` with no title gives `invalid_input`, and not `usage`.

### Breaking: the fields of a result

- A date and time is ISO 8601 in UTC, such as `2005-06-01T23:33:18Z`: in `lmt archive`, `lmt wiki history`, `lmt wiki log`, `attempts` of `lmt torrent get`, and the ledger.
  A period keeps its length, such as `2005` or `2005-06`.
- `lmt frame`: `requested` is `at` and `time`, and `actual` is `picture` with `at` and `time`.
- `lmt find-clip`: `clip_seconds` is `duration`, and a recording that is no media goes into `skipped`.
- `lmt ask`: `start` and `end` of `range` are objects with `at` and `time`, and `attempts` is `attempt_count`.
- `lmt ask` and `lmt transcribe --dry-run`: `source` is a text, and `kind` and `duration` are fields of the result.
- `lmt archive`: `megabytes` in `crawls_not_read` is `size`, in bytes.
  In `lmt archive list`, `truncated` is true or null.
- `lmt archive get`: `charset` names the larger charset that decoded the page, such as `windows-1252` for a page that declares `iso-8859-1`.
- `lmt archive changes`: `longest_gap` is an object with `since` and `until`.
- `lmt wiki page`, and the wiki lists with `--text`: `text_path` is `path`.
  `not_read` of `lmt wiki page` is a list of `{title, code}`.
- `lmt search`: `from` and `to` are `since` and `until`, and they give the period as you typed it: `2005`, and not `2005-01-01`.
  `sites` is gone, and `duration` is a number of seconds.
  `date` is a day, such as `2005-06-01`, when the service gives only a day.
- `lmt torrent get`: `dest` is `path`, and `stopped_reason` is `complete`, `no_metadata` or `no_peers`.
- `lmt torrent info`: `seeds` in `scrape` is `seeders`.
- `lmt torrent search`: `link` in `indexes` is `search_url`.

### Breaking: the behaviour

- `lmt init` makes no `search-log.md`, because `lmt` writes the search log.
  The commands do not read the `search-log.md` of an earlier investigation, and they do not change it.
- The first line of a long result names the file with all rows, and the last line does not.
  A script that reads the path from the last line must change.
- `lmt wiki page` refuses a title with `|`.
  After a request that fails, it continues with the next titles.
  It stops at a limit, at a refusal, at an error of the network set-up, and after three errors in a row.
  The exit code of the partial result is that of the last error.
- The text of `lmt archive get --text` and `lmt archive changes` has the lines of a browser, tabs between the cells of a table, the text of `noscript` and `noframes`, and the names of the pictures.

### Other changes

- A time in an answer about a part of a sound file counts from the start of the file.
  A sound that starts later than the picture keeps its time in `lmt find-clip`, `lmt ask` and `lmt transcribe`.
- `lmt archive get --text` and `lmt archive changes` read more old charsets correctly.
- Control characters of a site do not reach the terminal or a text file.
- A redirect from the Internet Archive or a community site to another site is an error.
  The Gemini key never follows a redirect, and the Kagi key never goes to another site.
- `lmt torrent search` reads no more pages of an index that gives the same page again, and tells it.
- `files` of `lmt torrent get` names the complete files of a download that stopped.
- An incomplete transcript of an earlier version continues after the update.
- The skill asks the agent for one line of the search log for each search outside `lmt`, and to tell a user with no key that the other commands need none.

### BREAKING CHANGE

- each option, each field of a result and each error code has one form, and the old forms are gone with no second name. docs/forms.md gives the forms, and CHANGELOG.md gives each change.
  Examples: lmt torrent get --dest is --out, lmt frame --max and lmt find-clip --places are --limit, lmt search --sites is --site, a date and time in a result is ISO 8601 in UTC, the codes file_not_written and file_too_large are not_writable and too_large, and lmt init makes no search-log.md.

### Feat

- community sites, the search log and one form, for version 4.0.0 (#231)

## v3.2.0 (2026-12-25)

Version 3.2.0 adds options to `lmt torrent search`, `lmt wiki history` and `lmt wiki log`, and it corrects other commands.
The skill has new facts from a test of 333 addresses with a browser.
Each option and each field of version 3.1.0 still works.
One result is different: `lmt browser` now stops with exit code 4 for some pages that gave exit code 0 before.

### The commands

- `lmt torrent search --pages N` reads up to 10 pages of Bitsearch and Filemood.
  The default is 1 page.
  For these two indexes, the new field `total` gives the number of results that the index tells.
  The new field `more` tells if the index has pages that the command did not read.
  For the other indexes, the two fields are null.
  When page 2 or a later page fails, the results of the earlier pages stay, and `reason` tells the failure.
- `lmt wiki history` and `lmt wiki log` read one period with `--from` and `--to`, with the date forms of `lmt archive`.
  The result has the new fields `since` and `until`.
- `lmt game-names` also finds names that end in `.class`, `.jar`, `.wav`, `.au` or `.mid`, which Java games use.
- `lmt archive changes` shows fewer false changes for an old page that declares no charset.
  It now tries UTF-8 and the charset of the capture before it, before it guesses.
- `lmt doctor --only` accepts the name of a check as the doctor prints it, such as `YouTube captions`.
- `lmt browser` stops with `page_refused` and exit code 4 for the check pages of Reddit, Fastly, Anubis, Baidu, DataDome, Imperva and some libraries, archives and shops.
  Before, it gave such a page as a normal page, with exit code 0.

### The skill and the README

- We tried 333 addresses of 272 hosts with `lmt browser` on 2026-12-24, and 107 of them did not work.
  The skill now tells which of these sites a browser cannot read, and gives another route.
- Arctic Shift, an archive of Reddit, was down on 2026-12-24.
  The skill now also gives its data files by month, for posts after 2025-12.
- The agent can now read the boards and the threads of the forum of the Lost Media Wiki, with a request and no browser.
  The search page of the forum still asks for a captcha.
- The part on torrents in the README now also tells that a VPN hides your address from the peers.
- The README tells why the agent cannot search by a picture: of the services that we examined, only Yandex gave good results, and the toolkit does not use it.
- The repository is now `mooseplant/lost-media-toolkit`.
  GitHub sends the old address to the new one, but use the new one for a new install.

### Feat

- small corrections of design 0004, for version 3.2.0 (#221)

## v3.1.0 (2026-12-24)

Version 3.1.0 gives `lmt search` options for a period, for sites and for a type of file.
`lmt` also reads the two keys from one file in the home folder.

### The filters of `lmt search`

- `--from` and `--to` take a year, a month or a day, such as `2005`, `2005-06` or `2005-06-01`.
  The period includes its first and its last day.
  It uses the date of the page, and not of the media, and it can remove a page with no known date.
- `--site` takes a host, a part of a site such as `reddit.com/r/lostmedia`, or the name of a set.
  Give the option again for each site.
  `--not-site` removes a site.
  The search service documents only a host for these options, and a part of a site works.
- `--filetype` takes one type of file, such as `pdf`.
- `--sites` of version 3.0.0 still works, and the help does not show it.
- `before:` or `after:` in the query still goes to the service.
  The search service does not document these two operators, so the result has a warning that names `--to` or `--from`.
- An option and an operator for the same filter in one command stop it before the paid call, with the code `two_date_filters`, `two_type_filters` or `two_site_filters`.
  `site:` in the query also stops it with `--not-site` or `--filetype`.
- The `--json` result has the new fields `from`, `to`, `site`, `not_site` and `filetype`.
- `lmt search --help` lists the syntax of a query and has three examples.

### The keys in one file

- `lmt` reads `KAGI_API_KEY` and `GEMINI_API_KEY` from the file `~/.config/lost-media-toolkit/.env`, where `~` is the home folder on Linux, macOS and Windows.
  An environment variable with the same name wins over the file.
  On Linux and macOS, run `chmod 600` on the file, so that only you can read it.
- The file can also hold `LMT_GEMINI_MODEL` and `LMT_HOME`.
  A proxy variable in the file has no effect.
- `lmt doctor` has the new check `env file`.
  It tells when the file has a wrong line or an unknown name, and when other users of the computer can read it.
  The check of each key tells where the key comes from.
- In a test, Claude Code, Codex CLI and a local chat of the ChatGPT desktop app read the file.
  The documentation of the cloud apps gives no place for a key.

### Other changes

- `lmt archive` also takes a month or a day with hyphens, such as `--at 2003-06-01`.
- `lmt wiki search --help` names the operators `intitle:` and `insource:` of a Wikimedia wiki.
- The description of the skill now names `lmt` and the set-up of the toolkit, so that an agent opens the skill when you name them.

### Feat

- **search**: add options for a period, sites and a type of file (#211)
- read the keys from a .env file in the home folder (#202)

### Fix

- **skill**: open the skill when the user names lmt (#204)

## v3.0.0 (2026-12-24)

Version 3.0.0 adds a paid search and one command for the web archives.
It also adds a method for long investigations, in which the agent works alone.

### The new key

- `KAGI_API_KEY`, from <https://kagi.com/api/keys>, for `lmt search`.
  One search costs 0.012 USD, and there is no free part.
  With no key, `lmt search` stops with the code `no_key`, and the agent uses the web search of its harness.
- `GEMINI_API_KEY` does not change.
- One cost limit for each investigation, 5 USD by default, stops a paid call before it goes to the service.
  The limit counts the list price, also when a free part of the service makes the call free.

### Commands and options that changed from version 2.0.0

`--help` of each command gives its full list of options.

| Command | State | What changed |
| --- | --- | --- |
| `lmt search` | changed | The search uses Kagi and needs a key. New: `--kind web\|images\|videos\|podcasts\|news`, `--sites wikis\|forums\|old-hosts`, `--investigation`. `--region` takes each code of two letters, and `--page` takes 1 to 10. Gone: `--category`, `--engines`, `--time-range`, `--limit`, `--stop`. The fields of the `--json` result changed: for example, `content` is now `snippet`, and `engines` is gone |
| `lmt wayback` | gone | `lmt archive list --in wayback`, and `lmt archive get --in wayback --at TS` in place of `--get TS` |
| `lmt commoncrawl` | gone | `lmt archive list --in commoncrawl`, and `lmt archive get --in commoncrawl --at TS` in place of `--get TS` |
| `lmt archive list\|get\|summary\|changes\|crawls` | new | The Wayback Machine and Common Crawl in one command. With no `--in`, `list` asks the two archives, and `get` asks the Wayback Machine first. Options, not each one for each subcommand: `--in`, `--match`, `--from`, `--to`, `--at`, `--status`, `--mime`, `--ext`, `--word`, `--language`, `--crawl`, `--max-crawls`, `--collapse`, `--limit`, `--resume`, `--text`, `--out` |
| `lmt wiki search\|page\|history\|log\|category\|item` | new | A wiki through its API, and Wikidata |
| `lmt torrent search` | new | Five torrent indexes, with `--index`. It needs no extra |
| `lmt torrent info`, `lmt torrent get` | same options | |
| `lmt browser` | new | One page in a visible Chromium, with the extra `browser`: `--wait`, `--screenshot`, `--full-page`, `--out`. The command refuses an address with a user name or a password |
| `lmt find-clip` | new | Finds a clip in long recordings: `--places`, `--speeds` |
| `lmt game-names` | new | The file names and the addresses in a Flash file, a Shockwave file or a Java `.class` file |
| `lmt cost limit`, `lmt cost total` | new | The cost limit of an investigation, and its total, with `--investigation` |
| `lmt check-stop` | new | Shows the parts of `INVESTIGATION.md` that do not agree with a stop, with `--investigation`. It changes no file and sends no request |
| `lmt ask`, `lmt transcribe` | changed | New: `--investigation`. `--dry-run` also gives `estimated_usd`. A paid call needs an investigation folder, and stops at the cost limit. Gone: `usage` in the `--json` result. `ledger.jsonl` has the tokens of each call |
| `lmt doctor` | changed | New: `--only NAME`, and checks for the Kagi key, the torrent indexes and the browser. Gone: the checks `SearXNG` and `contact address` |
| `lmt init` | same options | The template of `INVESTIGATION.md` has new headings: `Depth`, `Cost limit`, `Stop rule`, `Standing approvals`, `Forms of the target`, `Avenues` and `For the user`. Gone: `Lenses`, `Stop conditions` and `Needs` |
| `lmt frame`, `lmt captions` | same options | |
| each command | changed | With `--json`, an option error also gives the envelope, with the code `usage`. When a command cannot write to the path of `--out`, it stops with `not_writable` before the first request |

The environment variables `LMT_PROXY_<REGION>` and `LMT_CONTACT` are gone.
The base install has two more packages: `defusedxml` and `numpy`.

### The method of the skill

- The agent starts with a scout.
  Then you and the agent agree on one brief.
  The brief gives the target, the avenues, the depth, the cost limit and the approvals.
- After you approve the brief, the skill tells the agent to work alone until the stop rule permits a stop.
  "Known limits" tells what the tests showed.
- The skill names the blind spots: the places that the agent cannot see.

### Steps for a user of version 2

1. Before the update, tell the agent to run `lmt search --stop`.
   The new version cannot stop the old search service.
   If you updated first, the old service can run until the computer starts again.
2. Update the plugin.
3. Delete the folder `searxng/` in the state folder.
   `lmt doctor --local` gives the path.
4. To use `lmt search`, set `KAGI_API_KEY`, and set a spending cap in the account at Kagi.
5. Remove `LMT_PROXY_<REGION>` and `LMT_CONTACT` from the environment.
6. In your own scripts, replace `lmt wayback` with `lmt archive list --in wayback`, and `lmt commoncrawl` with `lmt archive list --in commoncrawl`.
   Replace `--get TS` with `lmt archive get --at TS`, with the same `--in`.
   The names of the fields in the `--json` result also changed.
7. You can continue an investigation folder of version 2.
   The first paid call makes the file `ledger.jsonl` in it.

### Known limits

- In three test runs in Claude Code, the agent stopped a long run while it could still work alone.
  To continue, write "Continue the investigation in this folder" in a new session.
  The agent can stop too early again.
  No run shows yet that the agent stops only for a reason of the stop rule.
- In one of these runs, the agent did not count the sound that it streamed.
  The total was above the approved limit of 2 GB.
- This version has corrections for the early stop and for the download count.
  No run tested the last corrections.
- The usage limit of the plan stopped the long run in Codex CLI, so its result is not known.
- The README of the plugin gives the result of each acceptance scenario.

### BREAKING CHANGE

- `lmt search` needs `KAGI_API_KEY`, and the local SearXNG service is gone.
  `lmt archive` replaces `lmt wayback` and `lmt commoncrawl`.
  A paid call needs an investigation folder.

### Feat

- add paid search, the archive command and long investigations (#167)

### Fix

- take the release notes from the changelog, because the tag does not exist yet (#154)

## v2.0.0 (2026-12-22)

### BREAKING CHANGE

- the plugin and the marketplace have the new name lost-media-toolkit, and the skill files and the scripts of version 1.2.1 are replaced.

### Feat

- replace the plugin with the Lost Media Toolkit (#59)
- start the plugin again from a clean base, and add the development harness (#48)

## v1.2.1 (2026-06-21)

The last full version of the old plugin, with MCP servers and one large skill.
The tag `v1.2.1` holds it.
