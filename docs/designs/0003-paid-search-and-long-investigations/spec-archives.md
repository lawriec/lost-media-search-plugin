# 0003: Paid search and long investigations, technical specification of the web archives

Status: Active

For [PRD 0003](prd.md).

This file gives part C of the design: the command `lmt archive`, its Wayback Machine part and its Common Crawl part.
The PRD holds the decisions, and this file does not change them.
"Proposed:" marks a detail that neither the PRD nor a record decides, also when it stands before a list or a table.
Such a detail is binding for the build, and the build can change it with a reason.
A file name in parentheses is a record in `records/`.

## The commands

The group `lmt archive` has the four commands of the PRD, and `lmt wayback` and `lmt commoncrawl` go with no alias and no message for an old name.

```text
lmt archive list <url>    [--in A] [--match M] [filters] [--limit N] [Common Crawl options]
lmt archive summary <url> [--in A] [--match M] [filters] [Common Crawl options]
lmt archive changes <url> [--in A] [--from TS] [--to TS] [--limit N] [Common Crawl options]
lmt archive get <url>     [--at TS|latest] [--in A] [--crawl ID] [--text] [--out PATH]
lmt archive list|summary --resume KEY [--max-crawls N], and [--limit N] for list
lmt archive crawls
```

- `A` is `wayback` or `commoncrawl`, and with no `--in`, `list`, `summary` and `changes` ask the two archives at the same time.
- `TS` is a timestamp of 4 to 14 digits, and the filters are the options from `--from` to `--collapse` in the table.
- Proposed: a fifth command, `lmt archive crawls`, gives the list of the crawls that question Q22 accepted (2026-12-23-paid-search-and-long-investigations.md), with the ID and the period of each one.

| Option | Commands | Meaning |
| --- | --- | --- |
| `--match exact\|prefix\|host\|domain` | `list`, `summary` | As now. The default of `list` is `exact`. Proposed: the default of `summary` is `prefix` for an address with a path, and `host` for another one |
| `--from TS`, `--to TS` | `list`, `summary`, `changes` | The period. Each part removes the captures outside it, also inside a crawl |
| `--ext EXT[,EXT...]` | `list`, `summary` | Proposed: the path or the full address ends in one of the extensions, with no regard to capitals |
| `--word TEXT` | `list`, `summary` | Proposed: the text is in the path or in the query of the address, with no regard to capitals. It is plain text and not a pattern |
| `--mime M`, `--status N` | `list`, `summary` | As now. Proposed: for Common Crawl, `--mime` agrees with the type of the server or with the type that the crawler found |
| `--collapse urlkey\|digest` | `list`, `summary` | The first capture of each address, or one capture for each digest. The name stays, and it is now for the two archives. Proposed: a row with no digest, such as a `warc/revisit` row of Common Crawl, is equal to no other row, so it stays |
| `--limit N` | `list`, `changes` | Proposed: the most rows of each archive, 1000 in `list`. In `changes`, the most captures to compare, 12 in total |
| `--crawl ID` | all, Common Crawl only | Read only this crawl. Repeat it for more. As now, it does not go with `--from` and `--to` |
| `--language CODE` | `list`, `summary`, Common Crawl only | Proposed: a code of three letters, such as `jpn`, that is in the languages of the capture |
| `--max-crawls N` | `list`, `summary`, `changes`, Common Crawl only | Proposed: the most crawls that one call reads. With no number, it is 12, or one crawl of each year for the first call with no period. A given number always applies |

- Proposed: an option of Common Crawl needs `--in commoncrawl`.
  Without it, the command stops with `invalid_input`, so the Wayback Machine does not go out of the search with no notice.
- A filter works in the same way for the two archives, because the shared layer tests each row again after the answer.
- One capture for each digest means one for each pair of address and digest, inside each archive.
  Proposed: a digest that is in the two archives gives two rows, because each one is a copy.

## The form of a capture

Each row has the same shared fields, and each archive adds its own, and a field with no value is null.

| Field | Archive | Meaning |
| --- | --- | --- |
| `archive` | the two | `wayback` or `commoncrawl` |
| `timestamp`, `url`, `mime`, `digest` | the two | `url` and `mime` take the place of `original` and `mimetype` |
| `status` | the two | A number. It is null for a `warc/revisit` row of the Wayback Machine, and for two crawls of 2015 |
| `record_size` | the two | Proposed: the compressed size in the archive. The size of a body in a `get` result is `size` |
| `playback_url` | `wayback` | The address of the original bytes, with `id_` |
| `crawl`, `filename`, `offset` | `commoncrawl` | The crawl, and the position of the record |
| `mime_detected`, `languages`, `charset`, `redirect`, `truncated`, `record_id` | `commoncrawl` | The other fields of an index line. `languages` is a list. The first crawl that has each field is in the record (2026-12-23-prototype-commoncrawl-index.md) |

The result of `list` has these fields.

| Field | Content |
| --- | --- |
| `url`, `match`, `since`, `until`, `count` | The question, and the number of rows |
| `captures` | The rows of the two archives in one list. Proposed: the order is the URL key, then the timestamp |
| `archives` | One object for each archive: `state`, `count` and `error` |
| `state` | Proposed values: `complete`, `more` (a limit stopped the read, or a crawl is too large or damaged), `stopped` (the archive refused, and the rows before that are in the result), `failed` (it gave nothing), `excluded` (the Wayback Machine hides the site) and `not_asked` (`--in` selected the other archive) |
| `crawls_read`, in the Common Crawl object | For each crawl: `id`, `captures` and `addresses`. So the agent sees the years that have captures |
| `crawls_not_read`, in the same object | For each crawl: `id` and `reason`. Proposed values: `later` (the call reached a limit, and `--resume` reads this crawl, or a period or `--crawl` for `changes` and `get`), `too_large` (with `blocks` and `megabytes`), `refused` (the host refused this crawl or one before it), `failed` (a missing or damaged file) and `no_language` (the crawl is older than the language field, and the call has `--language`) |
| `resume_key` | The key of the next part, or null |

The heading of the plain text has one line for each archive.
It gives the count, the state, the number of crawls read and not read, and the command for the next part.
An empty result has the same lines, so "no capture" always says what it covers.

## A stop at a limit, and the next part

- `list` stops at `--limit` rows of one archive, and `list` and `summary` stop at the number of crawls and of blocks.
  Each stop is in `state`, in `crawls_not_read`, in a warning and in the summary line.
- `--resume KEY` gives the next part of each archive that has more, also after a refusal.
  A continued `summary` adds its counts to the parts before.
- Proposed: the key has 8 characters and names a file in the state folder, `archive/<key>.json`.
  The file holds the command, the address, the options, the resume key of the CDX server, the crawls that are left and the place (block and line).
- Proposed: only `--limit` and `--max-crawls` go with `--resume`.
  The same key gives the same part again, and each part gives a new key.
  The command deletes a file after 30 days, and a key that does not exist gives `resume_not_found` (exit 2).
- Trap: `--collapse` works inside one part, so an address or a digest can come again in the next part.
- Proposed: `changes` and `get` have no `--resume`: the agent continues with a shorter period, with `--at` or with `--crawl`.

## The Common Crawl part

The base address is `https://data.commoncrawl.org/cc-index/collections/<crawl>/indexes/`.
Each crawl, also before 2013, has one `cluster.idx` with a line for each block, and files `cdx-NNNNN.gz` with blocks of 3,000 lines.
The facts of this section are in 2026-12-23-prototype-commoncrawl-index.md, if a line names no other record.
The route worked in 18 of 18 lookups, in 3.5 to 6.8 seconds each (2026-12-23-probe-commoncrawl-routes.md).

### The crawls

- `collinfo.json` of `index.commoncrawl.org` is the only request to the index server.
  The sources, in order, are the cached file of less than 7 days, the server, an older cached file, and the copy in the toolkit.
  For the last two, a warning gives the date of the newest crawl in the list.
- Proposed: the copy is `data/collinfo.json` in the package, and `uv run task upgrade` writes it again.
- Proposed: the command selects the first crawl of each year (by its first date), and then the others, the oldest first.
  The rule is for a call with no period, and for a period with more crawls than one call reads.
- One call reads 12 crawls, but the first call with no period reads one of each year (17 of 131 crawls on 2026-12-23).
  One address took 68 seconds for the two archives and 17 crawls with no kept keys (measured in the build).
- A period with no crawl, such as 2011, gives no capture and a warning.
  An unknown ID gives `invalid_input`, and the message names the crawls of the same year.

### The search in `cluster.idx`

- A line holds the URL key with a timestamp, and the file, the offset and the length of the block.
  The lines are in byte order.
- The command does a binary search with range requests of 64 KB: 1 to 13 for a crawl, with a median of 5 (2026-12-23-facts-from-saved-answers.md).
  It starts at the relative position of the crawl before, or between two kept keys.
  So one call reads the crawls that it selected in the order of time.
- Each answer must have the status 206, and its `Content-Range` gives the size of the file.
  A status 200 stops the read at once, because the full file has 50 to 188 MB.
- For `example.com/a`, `exact` reads from `com,example)/a` with a space to the same key with `!`, and `prefix` reads each key that starts with `com,example)/a`.
  `host` reads from `com,example)` to `com,example*`, and `domain` reads from `com,example)` to `com,example-`, with all subdomains.
- Trap: the captures of a key can start in the block before, so the read starts with the last block whose key is smaller.
- Trap: a host with a port has the key `com,example:8080)/`, which is outside the ranges for `host` and `domain`.
- Blocks that are together in one `cdx` file come with one range request of at most 8 MB, and each is its own gzip member.
- `commoncrawl/<crawl>.json` in the state folder holds the `ETag` and the size of `cluster.idx`, and each seen key with its offset.
  A second address of the same host then needs 1 request in `cluster.idx`, and not about 10.
  When an answer has another `ETag`, the command deletes these keys and starts the search again one time.
  Proposed: the folder has at most 50 MB, and the oldest file goes first.

### The URL key

- The toolkit makes the key with the standard library, and it adds no package.
  The host is in reverse order with commas, with no `www.` and no default port.
  The path has single slashes and no slash at its end (but `prefix` keeps it, and so leaves out the page of the folder), the parameters of the query are in order, and all letters are small.
- On 393,000 saved lines, function 2 of the prototype is correct for 99.9% of the addresses with no query, and for 86.9% with one (2026-12-23-probe-commoncrawl-url-keys.md).
  The build started from function 2 and corrected it: one key of 195,000 lines of five crawls was wrong, for an address with a session parameter.
- The later crawls write a byte that is not UTF-8 in another form (`%C0` is `%25c0`), so such an address has two ranges of keys.
- An incorrect key gives a false dead end.
  Proposed: when an exact address with a query gives no line, the command reads the range of its path.
  It then compares the addresses with their parameters in any order.
  When that range is above the limit of blocks, as the path of the YouTube videos is, a warning says that the key can be wrong.

### Limits and refusals

- The command sends one request at a time, and one crawl gives at most 64 blocks, about 16 MB and 190,000 lines.
  Proposed: one call reads at most 256 blocks, about 64 MB, and the next crawls have the reason `later`.
- The command knows the number of blocks before it reads one, and above the limit it reads no block of that crawl.
  The message gives the blocks, an estimate of the MB and an example of a narrower path.
- A 403 of this host is a rate limit with no retry, and a 503 gets at most 3 tries, 10 seconds or more apart.
- After a refusal, or when the host does not answer, the part stops, and each crawl that is left has the reason `refused`.
  After a missing or damaged file, the part continues with the next crawl.
- There is no way back to the index server, because it is the weaker route: it worked in 9 of 18 lookups (2026-12-23-probe-commoncrawl-routes.md).
- `CC-MAIN-2015-06` and `CC-MAIN-2015-11` have no status and no type.
  `--status` and `--mime` keep their rows with a warning, and `changes` reads the status in the record.

## The Wayback Machine part

- `list` is one CDX query, as now, with `showResumeKey`, the pace of 2.5 seconds, the retries and `site_excluded`.
- Proposed: `--ext` and `--word` go out as a `filter=` on the URL key, and the shared layer tests the rows again.
  So a part can have fewer rows than `--limit` and still have a next part.
- `collapse=digest` of the server compares only lines that are next to each other, so the shared layer removes the repeats.
  It goes to the server only for one exact address.
- When the site is excluded and the call asks the two archives, the result has the state `excluded`, a warning and the Common Crawl rows.
  The warning names the other web archives of `sources/web-archives.md`, as the error does now.
- Each list option of `lmt wayback` is now a shared option.
  This part keeps the nearest capture, the redirect capture, the file with no toolbar and the 404 page of a capture.

## get

- Proposed: `--at` takes the place of `--get`, with `latest` as the default.
- Proposed: with no `--in`, the command asks the Wayback Machine first.
  It asks Common Crawl when the Wayback Machine has no capture inside the period of `--at`, hides the site or fails.
  The nearer capture is the result, and a warning names its archive when it is Common Crawl.
- For Common Crawl, a full timestamp selects only the crawls that hold that time.
  A shorter one selects the crawls of its year, and `latest` starts with the newest crawl and reads at most 12.
  The command reads the full range of the address, so the present limit of 1000 captures goes.
- One range request to `data.commoncrawl.org` gets the record, and `records.py` reads ARC for the crawls of 2008 to 2012 and WARC for the others.
  Proposed: a `warc/revisit` line of Common Crawl has no body, so `get` takes the nearest line that has one.
- The result has `archive`, `requested`, `timestamp`, `url`, `status`, `mime`, `charset`, `size`, `truncated`, `path`, `text_path` and `archives`.
  The Wayback Machine adds `playback_url`, and Common Crawl adds `crawl` and `format`.
  With no capture, `path` is null and `archives` names what the command asked, so the result is never null.
- Trap: the crawler kept at most 1 MiB of a body before `CC-MAIN-2025-13`, and at most 5 MiB after it.
- A capture has the name of its archive in its file name, and a path that cannot be written gives `not_writable` (spec-extras.md).

## summary

- The result has one object for each archive, because one page can be in the two, with `captures`, `addresses`, `first`, `last` and these counts: `by_path`, `by_status`, `by_mime`, `by_year`, `by_extension` and `by_language`.
  `by_language` is null for the Wayback Machine, and it starts with the crawls of 2018 for Common Crawl.
- `by_path` counts the first folder below the address, and with `domain` also the host.
  To see the next level, the agent gives that folder as the address.
- Proposed: the plain text shows the 20 largest values of each count, and a JSON file in `files/` holds all values.
- The limit of 64 blocks applies, because `blogspot.com` with its subdomains has 2.1 GB in one crawl.
  All blocks of `geocities.com` in 2008 were one request of 7.2 MB with 106,232 captures (2026-12-23-prototype-commoncrawl-index.md).
- Trap: with one crawl of each year, `by_year` of Common Crawl is a sample, and the text says which crawls it counts.
- Proposed: for the Wayback Machine, one part reads at most 50,000 lines of the CDX server, about 9 MB, and `--resume` counts the next part.

## changes

1. The command lists the captures of the period with status 200 in the two archives.
   A redirect, an error page and a check for a browser have their own digest, so they look like a change.
2. It keeps one capture for each digest over the two archives, which gave the same value for the one page of the test.
3. When more than 12 are left, it takes the first, the last and the others at equal distances in time.
4. It gets each body with the pace of its archive, and keeps the files, which takes 30 to 40 seconds for 12 captures (calculated).
5. It compares each capture with the one before, first the set of links and then the set of text lines.
   The order does not count, and a capture with no difference goes out of the list.

- A digest is not sufficient: `lostmediawiki.com/Home` has 3,598 captures and 3,595 different digests, because a part of the page changes at each visit.
  The set of links is the quietest signal (2026-12-23-prototype-commoncrawl-index.md).
  An equal digest proves equal content, and a different one does not prove a change that a person can see.
- Proposed: a link is the absolute address, with no fragment, of an `a` or `area` element, a frame, a player, an audio or a video.
  An image, a script or a style is no link.
  The comparison leaves out the scheme, `www.` and the default port, because an archive changes these.
- The result has `captures`, `different_digests`, `compared`, `left_out`, `no_difference`, `archives` and `versions`.
  The text says how many captures the command left out, and it gives `--from` and `--to` for the longest gap between two versions.
- Proposed: a version has `archive`, `crawl`, `timestamp`, `path`, `truncated`, `links_added`, `links_removed`, `lines_added` and `lines_removed`, with up to 5 examples of each kind.
  `diff_path` names a text file with the full difference, the links first.
- Trap: a cut body looks like links that went away, so a version with `truncated` gives a warning.
  An address that is not text gives its versions with their dates and digests, and no comparison.

## Errors

| Case | Exit code and code |
| --- | --- |
| No capture, with an answer of each selected archive | 0 |
| One archive failed, refused or hides the site, and the other one answered | 0, with a warning and the state of the archive |
| Common Crawl refused, and it is the only selected archive | 5, `rate_limited`, with the rows before the refusal |
| The site is excluded, with `--in wayback` | 4, `site_excluded`, and the next step is `--in commoncrawl` |
| Each selected archive failed | The code of the archive when it is the only one. Proposed: for the two, 4 with `each_archive_failed`, or 5 when one cause is a rate limit |
| Each crawl is too large, with `--in commoncrawl` | Proposed: 2, `too_large` |

## The modules

| Module (Proposed) | Use |
| --- | --- |
| `commands/archive.py`, `commands/archive_options.py`, `commands/archive_text.py` | The group. The shared options with their checks, and the plain text of the results, below the command modules as `output.py` is |
| `services/archives.py` | The shared layer: it asks the two services in two threads, tests and joins the rows, gives the states, and keeps the resume files |
| `services/archived_page.py`, `services/page_changes.py` | One capture of the two archives in a file. The choice of the captures, the comparison and the difference file |
| `services/wayback_machine.py`, `services/common_crawl.py` | The CDX query and one capture. The choice of the crawls and one record. Each one has its doctor check |
| `services/crawl_reader.py`, `services/crawl_index.py`, `services/crawls.py`, `services/url_keys.py` | The loop over the crawls. The search in `cluster.idx`, the kept keys and the blocks. The list and the order of the crawls. The URL key |
| `services/records.py`, `services/pages.py` | As now, and `pages.py` also gives the links of a page |
| `models/captures.py`, `client/policies.py` | The question, the row, the answer of one archive, the filters and the counts. The rules for each host |

`archives.py`, `archived_page.py` and `page_changes.py` are above the two services in the contract of the import layers.
The two services do not import each other, and the shared layer knows of Common Crawl only the crawls that a summary of more parts adds up.
`commands/commoncrawl.py` and `commands/wayback.py` go, and `params.py` loses the options of the archives.

In the table of hosts, no host is new, and all time limits and paces stay (0.5 s for `data.commoncrawl.org`).
Proposed: for that host, `HostPolicy` gets fields for the first wait (10 s), the number of tries (3), and 403 as a rate limit.
`index.commoncrawl.org` loses its temporary error 400, because only `collinfo.json` uses this host.

The check `Common Crawl` of `lmt doctor` reads the list of crawls and the first 64 KB of the newest `cluster.idx`.
The remedies of the two archive checks and of `web_services.py` name `lmt archive`.

## Tests and recorded answers

- The recorder of Common Crawl keeps `collinfo.json` and the two records of `www.gnu.org` in ARC and in WARC.
  One full lookup takes the place of the queries of the index server.
  It uses reads of 4 KB, which gave 6 requests and one block, because the size of a read is a parameter of `crawl_index.py`.
- Proposed: a small index that a test makes gives the edges of the search, and `docs/recordings.md` gets this case.
  A real answer cannot give each edge (the first and the last block, a key at the end of a block, two `cdx` files, a port, a new `ETag`, a status 200, a range above the limit).
- A test of the key function uses about 1,800 saved pairs of address and key in three groups, with a lowest share for each group.
- The recorder of the Wayback Machine gets a query with `--ext`, one with `--word`, and two captures of one page for `changes`.
- A test shows for each limit that the result names it, and that two parts give the same rows as one large call.

## The files that change

| File | Change |
| --- | --- |
| `docs/archives.md` | New text. It is the home of the facts of the two services |
| `docs/toolkit.md`, `pyproject.toml` | The command table, the example of a command, the layers with their contracts, and the state folder |
| `docs/http.md`, `docs/doctor.md`, `docs/recordings.md` | The policy of the two hosts, the check, and the cases of a made answer |
| `docs/skill.md`, `harness/checks/command_addresses.py` | The pattern `lmt wayback` or `lmt commoncrawl` becomes the commands of `lmt archive` that take an address |
| `AGENTS.md`, `docs/designs/0002-lost-media-toolkit/prd.md` | The line of `docs/archives.md`, and the line on the two commands |

The skill names the old commands 78 times, on 77 lines of 22 files: `lmt wayback` 74 times and `lmt commoncrawl` 4 times.
`sources/web-archives.md` and `regions/china-and-korea.md` have 12 of the lines each, `sources/video-sites.md` has 11, and `SKILL.md` has 2.
These places use the old functions with no old name, or go around the toolkit:

- `sources/web-archives.md`: `waybackpack` (lines 70 to 75), the `grep` for media files (103 to 106), and the crawl fields (139 to 151).
- `media/games-and-web.md`, the `curl` line to the CDX server (283 to 290), `media/music-and-audio.md` (205 and 214) and `techniques/intake-and-records.md` (166).

`changes` takes the place of `waybackpack`, and `--ext` that of `grep` and `curl`.

## The issues

This part closes 106 with `changes`, and 155 because the toolkit does not use the index server for captures.
It closes 156, because the index files are the only route, with the filters and the summary of its comment.
Issue 99 closed on 2026-12-23 with no crawler, and this part builds the summary and the `--ext` that its decision names.

## The open points and their answers (2026-12-23)

- The CDX server accepts a filter on the URL key with an alternation, and it gave 50,000 lines in one answer (9 MB in 29 seconds).
- Such a filter for a full host is slow: 45 seconds for a word, and 94 seconds for an extension on a large host, with the first byte after 20 seconds.
- `data.commoncrawl.org` gives 404 for a file that does not exist, and the build met no rate limit.
- `list` for one address with no period took 68 seconds, which is below the limit of 120 seconds of Claude Code for one command.
- The path of the videos of YouTube has 11,562 blocks in `CC-MAIN-2012` and less than 64 in `CC-MAIN-2024-10`, but the exact key finds a video.
- The URL key of a host with characters outside ASCII has the punycode form.
- The maintainer accepted the proposals for `get`, for `lmt archive crawls` and for `changes` with no `--resume`.
