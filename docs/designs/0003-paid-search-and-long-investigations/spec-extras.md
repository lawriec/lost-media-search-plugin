# 0003: Paid search and long investigations, technical specification of the extras

Status: Complete

For [PRD 0003](prd.md).

This file gives the structure and the interfaces of part E: `lmt wiki`, `lmt torrent search`, `lmt browser`, `lmt find-clip`, `lmt game-names` and the small corrections of `lmt`.
The PRD holds the decisions, and this file does not change them.
The mark "Proposed:" shows a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
A file name in parentheses is a record in `records/`.

## Rules for each new command

- The output contract, the investigation folder, the result files and the HTTP client stay as `docs/toolkit.md` and `docs/http.md` give them.
- None of these commands costs money, so none writes to the ledger (spec-search.md), and no command runs a text or a file that it reads.
- Proposed: `--limit N` is the most rows, `--resume KEY` continues a list, `--text` also writes the full text to a file, and `--out PATH` names one file.
- Proposed: a time in media has the field `at` in seconds and the field `time` as `HH:MM:SS`.

Proposed: the new modules, and the files that change.

| Layer | New module | Content |
| --- | --- | --- |
| `commands` | `wiki.py` with its parts `wiki_options.py` and `wiki_text.py`, `browser.py`, `find_clip.py`, `game_names.py` | The options and the result of each command. `lmt torrent search` goes into `torrent.py` |
| `services` | `wiki.py`, `wikidata.py`, and `wiki_pages.py` and `wiki_api.py` below them | The lists of a wiki, the item of Wikidata; the text of the pages; the address of the API, the pace, the errors in an answer, the long lists |
| `services` | `torrent_indexes.py` with `torrent_rows.py` below it, `web_page.py`, `clip_match.py`, `game_names.py` | The indexes and the join, the readers of their answers, the files of a page, the score of a clip, the names in a file |
| `client` | `browser.py` | Each call to Playwright, with its import in a `try` block, as `bittorrent.py` has it for libtorrent |

The import contracts in the root `pyproject.toml` get these modules, and no other service uses `wiki_pages.py` and `wiki_api.py`.
The development environment gets the toolkit with its two extras, and `numpy` leaves the list of the development tools.

| Package | Where | Reason |
| --- | --- | --- |
| `numpy` | Base package | The clip finder (question Q32 of 2026-12-23-paid-search-and-long-investigations.md) |
| `playwright` | New extra `browser` | It is from Microsoft, so it agrees with principle 4 (question Q45 of the same record) |
| `defusedxml` | Proposed: base package | RSS from an unknown site. The lint rule S314 refuses the XML reader of Python, and the HTML reader of the toolkit loses the text of `<link>` |

## lmt wiki

It reads a MediaWiki site through its API.

Proposed: `WIKI` is the host of the wiki, with a language part when it has one, such as `lostmedia.fandom.com/es`, or the full address of its `api.php`.
Each result has `wiki`, the host that answered, because an old Fandom address redirects to the new one.

| Subcommand | Synopsis, with proposed names | It replaces the lines for |
| --- | --- | --- |
| `search` | `lmt wiki search WIKI WORDS [--titles or --prefix] [--namespace N] [--text] [--limit 50] [--resume KEY]` | A search in the text or the titles, and the found articles in bulk |
| `page` | `lmt wiki page WIKI TITLE... [--section N] [--revision ID] [--plain] [--out PATH]` | The text of one page or many, a section, an old revision, the names in other languages |
| `history` | `lmt wiki history WIKI TITLE [--newest] [--limit 50] [--resume KEY]` | The list of revisions |
| `log` | `lmt wiki log WIKI TITLE [--type delete] [--limit 50] [--resume KEY]` | The deletion log and the other logs of a title |
| `category` | `lmt wiki category WIKI NAME [--text] [--limit 500] [--resume KEY]` | The members of a category, also with their text |
| `item` | `lmt wiki item NAME [--wiki en.wikipedia.org]` | The Wikidata calls |

### The results of lmt wiki

| Subcommand | Fields (proposed) |
| --- | --- |
| `search` | `query`, `searched` (`text`, `titles` or `prefix`), `total` when the wiki gives it, `pages` (`title`, `url`, `found_as`, `snippet`, `size`, `timestamp`), `resume_key`, `text_path` |
| `page` | `pages` (`title`, `url`, `redirected_from`, `missing`, `revision`, `characters`, `sections`, `external_links`, `languages`), `not_read` for several titles, `text_path` |
| `history` | `title`, `is_redirect`, `revisions` (`revision`, `timestamp`, `user`, `comment`, `size`, `change`), `resume_key` |
| `log` | `title`, `entries` (`type`, `action`, `timestamp`, `user`, `comment`, `moved_to`), `resume_key` |
| `category` | `category`, `pages` (`title`, `url`, `namespace`), `resume_key`, `text_path` |
| `item` | `id`, `url`, `label`, `description`, `names` (`language`, `value`, `kind`), `external_ids` (`property`, `name`, `value`), `matches` |

- `search` reads the text of the articles, and `--titles` reads only the titles.
  With no kind, the Lost Media Wiki searches only the titles, and an agent then records a false dead end.
- `--prefix` gives each title that starts with the words, and in the namespace 14 it reads the list of all categories, because the Lost Dubbing Wiki has 186 categories that start with "Lost" and pages for only 85 of them.
- `title` is the current title and `found_as` is an old one, because the Lost Media Wiki renames an article when its status changes, and each of its searches finds old titles.
- `page` with one title also gives the sections, the external links and the names in other languages.
  Several titles go in requests of at most 50 and give only the text, and the text always goes to a file, as wikitext.
- `--plain` gives text with no markup for one page, and on Fandom, which does not have it, the wikitext with a warning.
- `page` follows a redirect and names it.
  `history` does not, because the old text of a merged article is in the history of the old title.
- `history` starts with the first revision, and `change` is the difference in bytes to the revision before, or null when the list does not have that revision.
- `item` takes the title of an article, or a Q number.
  With no item for the title, it searches Wikidata for the name and gives up to 5 rows in `matches`.
  `names` holds the original title first, then the labels and the other names in each language, for the forms of the target.

### The traps of lmt wiki

| Trap | What the code does |
| --- | --- |
| Two API paths | A Fandom wiki has `/api.php`, after its language part, and Wikipedia and the Lost Media Wiki have `/w/api.php`. For another wiki, the command asks `/w/api.php` and then `/api.php` for the facts of the site. An incorrect path gives 403 on the Lost Media Wiki and a redirect on Fandom, so only the second failure stops the command. Proposed: the state folder keeps the path of each wiki for 30 days, in `cache/wikis.json` |
| Fandom | Its search is a different engine, which gives no snippets and no total. Fandom and Wikipedia refuse a search of the titles only, with the code `search-title-disabled` and the status 200. It can fail with `FailedToCallUnifiedSearch` (2026-12-23-review-lmt-commands.md) |
| An error inside a 200 answer | The body has the field `error`. Three known codes are temporary: `FailedToCallUnifiedSearch` (2026-12-23-review-lmt-commands.md), `cirrussearch-too-busy-error` (2026-12-23-research-direct-routes.md), and `maxlag`, which `sources/wikis.md` names now. For these, the client sends the request again with its usual waits. `HostPolicy.temporary` is a function that reads the field, because the text of an article can also hold these words |
| Long lists | One request gives 500 rows, or 50 with their text. The command follows `continue` up to `--limit`, and `resume_key` names the place of the next part, which the state folder keeps for 30 days with the question. Proposed: with `--text`, the default of `--limit` is 50, which is about 700 KB in `sources/wikis.md` now |
| The pace | Wikipedia gives 429 after about 10 fast requests, so the interval is 5 s for each wiki. A request to a Wikimedia site has `maxlag=5` |
| A deleted article | `page` gives `missing: true` with exit code 0, and a warning names `lmt wiki log` |

| Code (proposed) | Exit code | When |
| --- | --- | --- |
| `no_wiki_api` | 2 | The two paths give no API. The next step is the full address of `api.php` |
| `title_search_off` | 2 | The wiki refuses `--titles`. The next step is `--prefix`, or `intitle:` for a site of Wikimedia |
| `resume_not_found` | 2 | The key is not from this list, or it is too old |
| `wiki_error` | 4 | Another error of the API, or a temporary one after the retries. The message has the code and the text of the wiki |
| `http_status` | 4 | The wiki refuses the client on one path or the two, and no path has an API. Or the server fails after the retries |
| `rate_limited` | 5 | The usual limit. The rows and the text of each complete part are saved, with `resume_key`, or with `not_read` for `page` |

Two `curl` lines stay in the skill, in `sources/wikis.md` and `sources/directories.md`: the queries to `query.wikidata.org/sparql`, because this service is not the MediaWiki API.

## lmt torrent search

It asks each torrent index at the same time and joins the results by info hash.
It works in the base install with no libtorrent.
It sends nothing to a swarm, so no peer sees the IP address of the user.
Proposed synopsis: `lmt torrent search WORDS [--index NAME]...`, and with no `--index` it asks all.
The addresses, the forms and the traps come from one test (2026-12-23-research-direct-routes.md, 2026-12-23-facts-from-saved-answers.md).

| Index | Address | Form | Trap |
| --- | --- | --- | --- |
| `piratebay` | `https://apibay.org/q.php?q=<words>&cat=0` | JSON | With no result it gives one false row, with `id` 0 and a hash of zeros |
| `bt4g` | `https://bt4gprx.com/search?q=<words>&page=rss` | RSS with a magnet | 15 rows, no seeds. The size is a text in the description. `&p=2` gives the same rows |
| `bitsearch` | `https://bitsearch.eu/search?q=<words>` | HTML with a magnet | Two equal magnets for each row, with `=` as `&#x3D;`. The date is month, day, year. It gives the address of the `.torrent` file |
| `nyaa` | `https://nyaa.si/?page=rss&q=<words>` | RSS with a hash | Japanese media. It gives the address of the `.torrent` file |
| `filemood` | `https://filemood.com/result?q=<words>` | HTML | It searches the names of the files inside a torrent, and shows at most five. It takes the hyphens and the quotation marks out of the words. The hash is the end of the page address. A second request can give 429, and the same request got its answer 7 s later in most tests |

| Field (proposed) | Content |
| --- | --- |
| `query`, `count` | The words, and the number of different hashes |
| `torrents` | One row for each hash: `infohash`, `name`, `size` in bytes, `file_count`, `seeders`, `leechers`, `date`, `indexes`, `matched_files`, `torrent_url`, `pages`, `magnet` |
| `indexes` | One row for each index: `name`, `state` (`ok`, `empty`, `refused` or `failed`), `count`, `reason`, and `link`, the search page for the user |

| Part of the join | Rule |
| --- | --- |
| All indexes | For one title, BT4G gave 7 hashes and Bitsearch gave 8 that no other index had, so no index replaces the others |
| Not in the list | Knaben gave no new hash for the same title. Most new results of Torrents-CSV were other films |
| The hash | It comes in large or small letters, so the join uses small letters |
| The size | BT4G and Bitsearch write MB and GB but count in units of 1,024, and Filemood counts in units of 1,000. Their 284.19 MB is 297,994,240 bytes at The Pirate Bay (2026-12-23-facts-from-saved-answers.md) |
| Different values (proposed) | A value that no index gives is null. When two indexes differ, the row takes the size with the most exact last digit, the highest count of seeds and the oldest date |
| The order (proposed) | The first row of each index comes first, then the second ones. The order does not use the seeds: BT4G gives none, and a count of seeds is no proof |
| `magnet` | It has the hash, the name and each tracker that the indexes gave, so the agent gives it to `lmt torrent info` as it is. Plain output shows the hash, and its last line gives the short form `magnet:?xt=urn:btih:<hash>` |
| A failure | An index that fails or refuses does not stop the others, and a warning names it with its `link`. A page with another form is a failure and not an empty result. A dead proxy stops the command. An empty result names the indexes that answered and those that did not |
| The tries (proposed) | Each index gets one retry after 7 s, and not four, so that one dead site does not hold the command. It uses the field for the tries that `HostPolicy` gets (spec-archives.md) |

| Code (proposed) | Exit code | When |
| --- | --- | --- |
| `unknown_index` | 2 | `--index` has a name that is not in the table |
| `indexes_failed` | 4 | No index answered. The partial result holds `indexes` with each link |

## lmt browser

It opens one page one time in a visible Chromium, for an app that has no browser.
It writes the text and the links to a file, and it can save a screenshot for the agent to look at.

- Start: `uvx --python 3.13 --from "<skill folder>/toolkit[browser]" lmt browser <URL>`.
- Proposed synopsis: `lmt browser URL [--screenshot] [--full-page] [--wait 5] [--out PATH]`.
- `--screenshot` saves a PNG of the window, which is 1280 by 720 pixels, after the text and with no second visit.
  Proposed: `--full-page` saves the full height of the page, to at most 10,000 pixels.
- Proposed: the command waits up to 30 s for the document and then `--wait` seconds (0 to 60) for the scripts.
  In the test, each page that opened had its content at the first read, after 4 s (2026-12-23-probe-browser-pages.md).

### The rules in the code of lmt browser

No option changes a rule.

| Rule | In the code |
| --- | --- |
| A visible window | There is no option for a browser with no window, which read 3 of 15 pages against 7 (PRD 0003, "Evidence") |
| The true client name | The command sets no User-Agent, no header, no language and no start script, and `navigator.webdriver` stays `true` |
| An empty profile | The command deletes the profile at the end of each run, so no cookie and no sign-in stays |
| No action on the page | It does not click, type or scroll. A check that passes with no action is permitted, and a check that wants a click is a refusal |
| One page | It opens one `http` or `https` address, follows its redirects, closes each new window and accepts no download |
| Not a way around a refusal | The help says that the command is for an app with no browser, and not for a page that a harness browser refused. The skill holds the order of the routes (spec-skill.md) |
| The sandbox of Chromium | Proposed: it is on, because Playwright turns it off by default and this command opens unknown pages |

### The result of lmt browser

- Proposed fields: `url`, `final_url`, `title`, `status`, `client` (the User-Agent), `characters`, `link_count`, `check_seen`, `path`, `screenshot_path`.
- Proposed: `path` is one text file with the title, the address, the visible text of the main document and the links.
  Each link is there one time, with its text and its full address, and a frame, an audio and a video are also links.
- `status` is the status of the first answer and no proof: WhoSampled gave 403 and then showed its results.
- `check_seen` is true when the page still shows a known check at the end, for example "Just a moment..." or "Let's confirm you are human", or its last answer has the header of a check, and it has at most 1,000 characters, because an article can hold these words.
  The command then stops with `page_refused`, and the text and the screenshot stay as a partial result.
- A sign-in wall and an error page of the site come back as a normal page, and the agent reads them.

| Code (proposed, apart from the first) | Exit code | When |
| --- | --- | --- |
| `extra_missing` | 3 | No Playwright. The next step gives the start line with the extra, and then the next route |
| `no_display` | 3 | On Linux, neither `DISPLAY` nor `WAYLAND_DISPLAY` is set. The next step is the user, and not a virtual display |
| `browser_not_installed` | 3 | The download of Chromium failed. The next step names the host for a closed network |
| `browser_not_started` | 3 | Chromium does not start, for example with a missing system library. The message has the last lines of its error |
| `not_a_page` | 2 | The address is a download or a file such as a PDF, or it is not `http` or `https` |
| `page_refused` | 4 | A check stays on the page. The next step is the user |
| `page_failed` | 4 | A time-out or a network error |

### How Chromium gets onto the computer

| Subject | Rule |
| --- | --- |
| The package | `playwright` on PyPI carries its driver, a program of Node.js, and no browser. The driver downloads Chromium from `cdn.playwright.dev`, which sends the request on to `storage.googleapis.com`, for the exact version of the package |
| What changes in PRD 0002 and its specification | Two rules: "a package from PyPI, or a binary that a PyPI package carries", and "the toolkit downloads no model and no binary at run time". The new text: each tool comes from PyPI, and the optional browser is the one program that the driver of a PyPI package downloads |
| When (proposed) | The first run with the extra downloads it, because the extra in the start line is the choice. The command first checks the display, then says on stderr what it downloads. Each run makes the call, which takes less than half a second when Chromium is there, and repairs a partial download. A lock in the state folder lets one process do it |
| The call (proposed) | `python -I -m playwright install --no-shell chromium`, through `client/process.py`. `-I` keeps the downloaded files of an investigation folder out of the imports, and `--no-shell` leaves out the browser with no window |
| The folder | `$LMT_HOME/browser/`, with `PLAYWRIGHT_BROWSERS_PATH`, so the browsers of other projects stay (question Q45). Chromium has 426 MB on the Linux computer of the test (2026-12-23-facts-from-saved-answers.md), and the command deletes the links of old packages there before a new download, because Playwright keeps the browser of each package with a link |
| The limits of the package (proposed) | One minor version, for example `>=1.66.1,<1.67`. A new version can need a new Chromium, which is a large download for the user |
| The process of the driver | Playwright starts it, and not `client/process.py`. `docs/processes.md` says so, and the gate of our code stays as it is |
| The proxy (proposed) | Chromium gets the proxy of `client/network.py` |

### The tests of lmt browser

| Test | Where | What it proves |
| --- | --- | --- |
| Usual tests | `uv run task test` | Each result and each error, with a false Playwright in place of the library. No Chromium is necessary |
| Tests with the mark `start` | The workflow `Systems`, on Windows and on Linux | The real Chromium opens a page of a server on 127.0.0.1. The test checks the text, the links, the PNG, and that the client name has no "Headless". Run 2 does not send a cookie of run 1 |
| A live test | A person starts it | The 15 pages of the probe (question Q45), as counts and not as a gate |

spec-repo.md gives the workflow `Systems`, and the pull request of `lmt browser` adds its own step to it.
The step has a virtual display on Linux, such as `xvfb-run`, and access to the two hosts of the download on the two systems.

## lmt find-clip

It finds a short sound in one or more long recordings, and it takes the place of the script `find_clip.py` in `techniques/audio-and-video.md`.

- Proposed synopsis: `lmt find-clip CLIP RECORDING... [--speeds 0.90-1.10] [--places 3]`.
- Proposed result: `clip`, `clip_seconds`, `matches` (`recording`, `at`, `time`, `score`, `speed`, `verdict`) and `skipped` (`recording`, `reason`).

| Subject | Rule |
| --- | --- |
| The method | The steps of the speed and the scores stay as in the script, because the skill has tested limits for them |
| `verdict` | `match` is a score of 0.25 or more, `weak` is 0.12 to 0.25, and `none` is below 0.12, as in the skill |
| The length of the clip | Less than 10 s or more than 30 s gives a warning. A very short clip can give 0.30 with no match, and a long clip can give less than 0.12 for a correct match. Less than 1 s gives `invalid_input` (2) |
| The speed | A best speed at the end of the range gives a warning that names a wider `--speeds`, but not for the verdict `none`, whose best speed is chance |
| A recording that is not usable | With no sound, with a sound that ffmpeg cannot decode, or shorter than the clip at the slowest speed, it goes into `skipped`, and the others continue. When no recording is left, the command stops with `no_sound` (proposed, 2), and so does a clip with no sound. A file that is not media gives `not_media` (2), before the long work |
| The memory (proposed) | The script takes 1 GB of memory for 3 hours. So the command reads a recording in parts of one hour that overlap by the length of the clip. `client/ffmpeg.py` writes the sound to a temporary file |
| The questions of issue 105 | The package is `numpy` with the ffmpeg of the toolkit, and not Chromaprint. A weak match has its `verdict`, and `--speeds` is for a wrong tape speed |

## lmt game-names

It gives the addresses and the file names in a `.swf`, Shockwave or `.class` file, and it takes the place of the Python block in `media/games-and-web.md`.

- Proposed synopsis: `lmt game-names FILE...`.
- Proposed result: `files` rows with `file`, `format` (`FWS`, `CWS`, `ZWS` or `other`) and `complete`, and `names` rows with `name`, `kind` (`address` or `file`) and `file`.
- It also reads a file whose end is missing, and the limit of 200 MB of unpacked data stays.
  The field `complete` is false, with a warning, when the limit or damaged data stops the read, or when the file has less data than the size in its head.
- No name is an empty result with exit code 0.
  The text gives the next step: the user opens the file with a program.
- The skill keeps the traps that the code cannot remove: a name that the game makes from parts, a wrong character at an end, and a name with a space.

## The corrections of lmt

Question Q22 has the list, and spec-archives.md owns its points about the two archives.

| Correction | Rule |
| --- | --- |
| `lmt doctor --only NAME` | The name (proposed) is the one that the doctor prints, in small letters with hyphens, such as `youtube-captions`, and the option can repeat. An unknown name gives `unknown_check` (2) with all the names. Each service gives its names with its check functions, and a mark for a check that sends no request. This mark also replaces the separate list for `--local`. `--only` runs no other check, but one run of yt-dlp gives YouTube and its captions. It gives no `network` line, and does not go with `--local` |
| JSON for an option error | With `--json` on the command line, each error of click gives the usual envelope, with `usage` (proposed) and exit code 2. Click finds such an error before the body of the command, so `cli.start` catches it, also for an unknown command. `command` is the last command or group that click found, or `lmt`. With no `--json`, the text of click stays |
| An `--out` path that is not writable | Each command gives `not_writable` with exit code 2 for this path, and never `defect`. Proposed: one function in `client/files.py` makes the path, checks it and changes the `OSError`, and each command that writes a result uses it. The check of `--out` comes before the first request, so a paid answer is not lost. `lmt transcribe` keeps `file_not_written` for a failure after this check. Proposed: the other four codes for "cannot write" stay as they are, and the issue for later holds them (2026-12-23-review-lmt-commands.md) |
| The help of `lmt` | Each command has a short line that `lmt --help` shows with no "...", and the list has the order of `cli.py`. A test checks the two, and the lines of each group |
| A refusal of Google about money | `lmt ask` and `lmt transcribe` give `request_refused` with no retry, and the next step names the billing page of the message. No credit is the status 402, and a spending cap is 429 |
| One issue for later | Its proposed title is "lmt: one form for times, folders, limits and error codes". It holds these small differences of the review: `--every` and `--part-minutes`, the times of `lmt ask` and `lmt frame`, `--out` against `--dest`, and `--max` against `--limit`. It also holds the five codes for "cannot write" and the three codes for "too large". The last part is the exit codes of a damaged caption file and of a file with no picture |

## The hosts, the doctor, the recordings and the docs

Proposed: the new rows of the table of hosts, with the 5 s that the skill gives now for the wikis and for Nyaa.

| Host | Connect and read time limit | Minimum interval |
| --- | --- | --- |
| Each wiki, with Wikidata, as one policy that `wiki_api.py` gives | 10 s and 45 s | 5 s |
| `apibay.org`, `bt4gprx.com`, `bitsearch.eu`, `nyaa.si`, `filemood.com` | 10 s and 30 s | 5 s |
| Each host of `lmt browser`, with `state.pace` and not the HTTP client | 30 s for the document | 5 s |

| Command | Check of `lmt doctor` | Recorded answers and tests | Doc |
| --- | --- | --- | --- |
| `lmt wiki` | The three wiki checks stay, and they move from `web_services.py` to `services/wiki.py` | Recorder `wiki`: each subcommand, an incorrect path, a missing page, a deleted article. The three temporary errors are made by hand | New `docs/wiki.md` |
| `lmt torrent search` | Proposed: one check `torrent indexes` asks each index but Filemood, which can refuse a second request. It is `ok` when one answers, and `detail` names the others | Recorder `torrent_indexes`: the free film `sintel` and a query with no result, for each index | `docs/torrent.md` |
| `lmt browser` | `browser`, a local check: with the extra and Chromium, it opens an empty page. Else the state is `skip` with the reason | The table of tests above, and no recorded answer | New `docs/browser.md` |
| `lmt find-clip`, `lmt game-names` | None: ffmpeg has its check | The made sounds and files of `test_skill_scripts.py`, now through the command line | `docs/media.md` |

- Proposed: a recorded answer of an index or of a history holds names of users, so the recorder writes `***` for them.
  A person reads each new file.
- `docs/toolkit.md` gets the new commands, the option error, the extra and the state folder.
  `docs/doctor.md`, `docs/http.md`, `docs/processes.md` and `docs/recordings.md` change as this file tells, and `AGENTS.md` names the two new docs.
- The text of the skill that these commands replace belongs to spec-skill.md.
- The pull request of `lmt find-clip` closes issue 105, and issue 142 stays open, because `lmt browser` has no sign-in.

## Open points

For a test in the build:

- Settled: with its sandbox on, Chromium starts on Windows, and on Ubuntu when the system permits user namespaces.
  Ubuntu with its default needs an AppArmor profile from the user, and the sandbox of Codex CLI permits no start.
- Does the window open in WSL, which has no test (it opens when only `WAYLAND_DISPLAY` is set)?
- Settled: the download of Chromium 161 has 218 MB on Linux, 332 MB on Windows, and 204 MB on macOS with an Apple processor.
- Does Fandom count the requests to all its wikis together?
  Not settled: 30 fast requests to one wiki and then one to a second wiki met no limit, so one pace for each host is sufficient.
- What does a wiki answer when it refuses `--titles`, and which other temporary errors do the wikis give?
  Answer: `search-title-disabled` with the status 200, and no other temporary error.
- Do BT4G and Bitsearch give a second page, because the first version reads only one page of each index?
  Answer: Bitsearch does, with `&page=2`, and the RSS of BT4G does not.
- Does Knaben v2 give torrents of Rutracker and 1337x, so that it is one more index for Russian media (2026-12-23-research-direct-routes.md)?
  Answer: no. For `sintel` and `big buck bunny` it gave only The Pirate Bay, Nyaa and YTS.
- Does the import of `numpy` make the start of each command slower (the answer is yes, by about 75 ms: from 318 to 393 ms for `lmt --help`)?

For the maintainer:

- Can the first run of `lmt browser` download Chromium with no question, or does the agent ask first (answer: with no question)?
- Is `defusedxml` acceptable as a new base package (the answer is yes)?
- Do the lines for the constant tones and for the closed captions of line 21 stay in the skill (the answer is yes)?
