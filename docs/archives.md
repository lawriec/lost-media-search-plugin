# The archive commands

`lmt archive` is a group of commands of the toolkit `lmt`, for the Wayback Machine and Common Crawl.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the archive commands work, and it is the home of the facts about the two services.
It also tells how the toolkit makes the text of a page, for these commands and for `lmt text`.

## The commands

| Command | Result |
| --- | --- |
| `lmt archive list <url>` | The captures of a page, a folder or a site |
| `lmt archive summary <url>` | The counts of a folder or a site: paths, statuses, types, years, extensions and languages |
| `lmt archive changes <url>` | The versions of one page, with the links and the text that came and went |
| `lmt archive get <url>` | The original bytes of one capture in a file |
| `lmt archive crawls` | Each crawl of Common Crawl, with its ID and its period |

- `list`, `summary` and `changes` ask the two archives at the same time, in two threads.
  `--in wayback` or `--in commoncrawl` asks only one.
- An option that only Common Crawl has (`--crawl`, `--language`, `--max-crawls`) needs `--in commoncrawl`.
  Without it, the command stops with `invalid_input`, so the Wayback Machine does not go out of the search with no notice.
- `--crawl` does not go with `--from` and `--to`.
- A time of `--from`, `--to` and `--at`, and each time of a result, has the form that `docs/forms.md` gives.
  The archives take and give digits, such as `20030601120000`, so `playback_url` and the files of `--resume` keep them.
  A digit time that is not a real time, such as the day 30 of February, gets the nearest real one in the result.
- `services/archives.py` tests each row again with the filters of the question, so a filter works in the same way for the two archives.
  `--ext` agrees with the end of the path or of the full address.
  `--word` is plain text in the path or in the query, and the name of the host does not count.
- `--collapse urlkey` gives the first capture of each address.
  `--collapse digest` gives one capture for each pair of address and digest, inside each archive.
  A row with no digest is equal to no other row.
  The two work inside one part, so a repeat can come in the next part.
- No capture is a result with exit code 0, and it names what each archive covered.

### The rows and the states

Each row has `archive`, `timestamp`, `url`, `mime`, `status`, `digest` and `record_size`, which is the compressed size in the archive.
The Wayback Machine adds `playback_url`.
Common Crawl adds `crawl`, `filename` and `offset`, and the fields that only some crawls have: `mime_detected`, `languages`, `charset`, `redirect`, `truncated` and `record_id`.
A field with no value is null.
`truncated` is true or null, because the index names only the captures that are cut.
The rows of the two archives are in one list, in the order of the URL key and then of the time.

`archives` has one object for each archive, with `count`, `error` and `state`:

| State | Meaning |
| --- | --- |
| `complete` | The command read all that can answer the question |
| `more` | A limit stopped the read, or a crawl is too large or has a damaged file |
| `stopped` | The archive refused or did not answer, and the rows before that are in the result |
| `failed` | The archive gave nothing |
| `excluded` | The Wayback Machine hides the site |
| `not_asked` | The command did not ask this archive |

For Common Crawl, `crawls_read` gives each crawl with its number of captures and of addresses.
`crawls_not_read` gives each other crawl with a reason: `later` (a limit), `too_large` (with `blocks` and `size`, in bytes), `refused`, `failed` (a missing or damaged file) or `no_language` (the crawl is older than the language field).

### The next part

- `list` stops at `--limit` rows of one archive, which is 1000 by default.
  `list` and `summary` also stop at the number of crawls and of blocks of one call.
  Each stop is in the state, in `crawls_not_read`, in a warning and in the summary line.
  A part with only large or damaged crawls still gives the key of the next part.
  The state of a `list` tells about its own part, and the state of a `summary` tells about each part until now.
- `--resume KEY` gives the next part, also after a refusal.
  The key names the file `archive/<key>.json` in the state folder, with the question, the resume key of the CDX server, the crawls that are left and the place in the present crawl.
  Only `--limit` and `--max-crawls` go with it.
- The command never changes the file of a key, so the same key gives the same part again.
  It deletes a file after 30 days, and a key with no file or a damaged file gives `resume_not_found`.
- A continued `summary` adds its counts to the parts before.
- A URL that starts with `*.` or ends with `*` stops with `not_a_page`, because only the CDX server knows this form, and `--match` gives the same.
- `changes` and `get` have no `--resume`: a shorter period, `--at` or `--crawl` gives more.

### The errors

| Case | Exit code and code |
| --- | --- |
| One archive failed, refused or hides the site, and the other one answered | 0, with a warning and the state |
| Common Crawl refused, and it is the only selected archive | 5, `rate_limited`, with the rows before the refusal and the key of the next part. `changes` gives no rows. `get` gives a capture that it found before the refusal, with a warning |
| The site is excluded, and the Wayback Machine is the only selected archive | 4, `site_excluded` |
| The two archives failed | 4, `each_archive_failed`. When the two causes are a rate limit, 5, `rate_limited` |
| Each selected crawl failed, and the question has one part | 4, `each_crawl_failed` |
| Each selected crawl is too large, and the question has one part | 2, `too_large` |

## The Wayback Machine

- `list` sends one CDX query to `web.archive.org/cdx/search/cdx`, with `showResumeKey`.
  A `summary` reads 50,000 lines in one part, which is about 9 MB and took 29 s (checked 2026-12).
- The type and the status go out as `filter=mimetype:` and `filter=statuscode:`.
  `--ext` and `--word` go out as `filter=urlkey:`, with an alternation for more than one value.
  Such a filter is slow for a full host: it took from 45 s to 94 s (checked 2026-12).
- `collapse=digest` of the server compares only lines that are next to each other.
  Thus it goes to the server only for one exact address, and `Collector` removes the other repeats.
- For a site that the Wayback Machine excludes, the CDX server gives 403 with the header `x-archive-wayback-runtime-error` that holds `Blocked Site Error`.
  A retry does not help, so the message names Common Crawl and the other web archives that list captures.
  The skill gives the address of each of these archives, so the two must agree.
- `get` finds the time of the nearest capture with the availability API on `archive.org`, then with a CDX query with `sort=closest`.
  An empty availability answer is not proof, because the API can time out inside a 200 answer.
  The API gives only captures with status 200.
  So when the timestamp of the API capture is outside the period of `--at`, the CDX query comes next.
- `get` writes the original bytes from the `id_` playback URL, and gives the time of the capture that came back, because a timestamp with fewer than 14 digits redirects.
  When the CDX query fails, the `id_` URL with the requested time is the last step.
  A 404 with no `Memento-Datetime` header then means no capture, and one with this header is an archived error page.
- A redirect capture is a redirect with a `Memento-Datetime` header.
  Its `id_` URL goes to the capture of the target address.
  The command follows it, and warnings name the redirect capture and the capture in the file.
  When the target has no capture, the result is empty, and a warning names the target address to search next.
- An error page of the playback with no `Memento-Datetime` header is not a capture: a 404 means that there is none, and a refusal is an error.

## Common Crawl

The toolkit asks the index server `index.commoncrawl.org` only for `collinfo.json`, the list of the crawls.
All captures come from the files of `data.commoncrawl.org`, because the index server often fails.

### The crawls

- The sources of the list, in order, are a cached file of less than 7 days, the server, an older cached file, and the copy `data/collinfo.json` in the toolkit.
  A warning names the last two with the date of the newest crawl.
  `uv run task crawls` writes the copy again, and `uv run task upgrade` runs it.
- The first crawl of each year comes first, and then the others, the oldest first.
  One call reads 12 crawls, but the first call with no period reads one crawl of each year.
  `--max-crawls` changes this number.
- One address in the two archives with no period took 68 s for 17 crawls with no kept keys (checked 2026-12).
- A period with no crawl, such as 2011, gives no capture and a warning.
  An unknown ID gives `invalid_input`, and the message names the crawls of the same year.

### The search in an index

- Each crawl has one `cluster.idx`, with one line for each block of 3,000 captures: the first URL key, and the file, the offset and the length of the block.
  The lines are in byte order, and the blocks are gzip members in files with the names `cdx-NNNNN.gz`.
- `crawl_index.py` does a binary search in `cluster.idx` with range requests of 64 KB.
  It starts at the relative position of the crawl before, or between two kept keys.
  Then it reads the blocks of the range, with one request of at most 8 MB for blocks that are together.
- Trap: the captures of a key can start in the block before, so the read starts with the last block whose key is smaller.
- Trap: a host with a port, such as `example.com:8080`, is outside the ranges for `host` and `domain`.
- Trap: the index has the page of a folder with no slash at its end.
  So `prefix` for `example.com/a/` gives what is in the folder, and `prefix` for `example.com/a` also gives the page of the folder.
- `commoncrawl/<crawl>.json` in the state folder holds the `ETag` and the size of `cluster.idx`, and each seen key.
  A second address of the same host then needs few requests.
  When an answer has another `ETag`, the command starts the search again one time with no kept keys.
  The folder has at most 50 MB, and the oldest file goes first.
- One crawl gives at most 64 blocks, and one call reads at most 256.
  The command knows the number of blocks before it reads one, and above the limit it reads no block of that crawl.
  The message gives an example of a narrower path.

### The URL key

- `url_keys.py` makes the key of an address, in the form of the two archives: `http://www.example.com/B?z=1&a=2` is `com,example)/b?a=2&z=1`.
  The host is in reverse order and in punycode, with no `www.` and no default port.
- The later crawls write a byte that is not UTF-8 in another form (`%C0` is `%25c0`), so such an address has two ranges of keys.
- An incorrect key looks like no capture.
  So when an exact address with a query gives no line, the command reads the range of its path, and compares the addresses with their parameters in any order.
  When that range is above the limit of blocks, a warning says that the key can be wrong.

### Refusals and special crawls

- A 403 of `data.commoncrawl.org` is a rate limit with no retry, and a file that does not exist gives 404.
  After a refusal, or when the host does not answer, the part stops.
  After a missing or damaged file, it continues with the next crawl.
- `CC-MAIN-2015-06` and `CC-MAIN-2015-11` have no status and no type in their index.
  `--status` and `--mime` keep their rows, and a warning says so.
  `changes` reads the status in the record, and leaves out a redirect or an error page.
- `get` takes a page before a redirect or an error page of the same period, and of the same crawl for `latest`, because a redirect to `https` or `www` has the same URL key.
  When only the redirect is there, a warning names its target.
- The crawls before `CC-MAIN-2018-34` have no languages.
- `get` reads the crawls that hold a full timestamp, the crawls of the year for a shorter one, and at most 12 crawls from the newest one for `latest`.
  It takes the nearest line that has a body, so not a `warc/revisit` line.
- `records.py` reads ARC records for the crawls of 2008 to 2012, and WARC records for the others.
  A body is truncated when `WARC-Truncated` says so, or when it is shorter than its `Content-Length`.
  The crawler kept at most 1 MiB of a body before `CC-MAIN-2025-13`, and at most 5 MiB after it.

## The choice of an archive in get

With no `--in`, `get` asks the Wayback Machine first.
It asks Common Crawl when the Wayback Machine has no capture inside the period of `--at`, hides the site or fails.
The nearer capture is the result, and a warning names its archive when it is Common Crawl.
A capture outside the period gives a warning with the distance to the nearer edge of the period.
With no capture, `path` is null, and `archives` tells what the command asked.

The bytes go to a hidden file first, so no capture and no error leave a file, and a file at `--out` changes only when a capture arrives.
A path that cannot be written gives `not_writable`, before the first request.
The name of a file holds the archive and the address.
With `--text`, the command also writes the text of the page, as "The text of a page" tells.
A binary capture gives a warning and no text file.

## The changes of a page

- `changes` lists the captures with status 200 and keeps one for each digest over the two archives.
  When more than `--limit` are left (12 by default), it takes the first, the last, and others at equal distances in time.
- It compares each capture with the one before: first the set of links, and then the set of text lines.
  The order does not count, and neither does the scheme, `www.` or the default port of a link.
  A capture with no difference goes out of the list, because a page can have a new digest at each visit.
- When a capture declares no charset, the command tries UTF-8 and then the charset of the capture before it.
  The header, a byte order mark or the page can declare the charset.
  Detection comes last, because it can give two charsets for two captures of one text.
  Each line with an accent then looks like a change.
  A capture of ASCII bytes does not tell its charset, so the command keeps the earlier one.
  UTF-16 and ISO-8859-1 decode almost each page, also a page in another charset.
  So the command does not use UTF-16 for the next capture, and it refuses an earlier charset that gives control characters.
- A line of the text is a line that a browser shows, so other markup or other line ends in the HTML are no change.
- The links are those of "The text of a page".
- Each version gives up to 5 examples of each kind, and `diff_path` names a file with the full difference, the links first.
- The result gives the longest period with captures that are left out, for the next call.
  A page can change and change back in it, also when the two captures at its ends have no difference.
- A truncated body gives a warning, because its end looks like links that went away.
  An address that is not text gives its versions with no comparison.

## The text of a page

`lmt archive get --text`, `lmt archive changes` and `lmt text` use one code: `pages.py` for the charset, and `html_page.py` for the HTML.

- **The charset.**
  A byte order mark comes first, then the charset of the header, then a meta element, then UTF-8, then detection with `chardet`.
  A declared charset with no damaged character wins over one with some, and one with more than 10% of them is wrong.
  UTF-8 with three correct characters for each damaged one wins over both, because another charset can decode each body.
  - Many old pages name a small charset, and use characters of the larger one that holds it.
    So the command always uses the larger one, as a browser does: `windows-1252` for `iso-8859-1`, `cp932` for `shift_jis`, and `euc_jis_2004` for `euc-jp`.
    `charset` in the result then has the name of the larger one.
  - A page that names `windows-1252` or a charset inside it, and that is correct UTF-8, is UTF-8.
  - The detection looks only for the charsets of the web, because others, such as `cp852`, fit a short text too easily.
    From the older charsets of ISO, it uses only `iso-8859-2` and `iso-8859-5`, for the same reason.
  - Trap: some words with an accent can give a wrong charset, so `--charset` of `lmt text` wins over all.
- **The lines.**
  A block element, such as a `p`, a `br` or a row of a table, starts a new line.
  An inline element, such as a `b`, does not.
  Thus a search for a phrase finds it.
  A tab is between two cells of a row, and a `pre` element keeps its lines.
- **What the text has.**
  It has all the text of the page, also at the side, in a menu, in `noscript` and in `noframes`.
  Many old pages have their headings and their menu in pictures, so the `alt` text of a picture is there in brackets.
  A script, a style and a comment are not in the text.
- **The links.**
  A link is the address of an `a` or `area` element, a frame, a player, an audio, a video, or the page of a refresh.
  An image, a script, a style, or an address with `about:`, `data:` or `javascript:` is no link.
- Trap: the HTML parser of some versions of Python gives the content of `noframes`, `noembed` and `iframe` as one text with its markup.
  So `html_page.py` reads this text again as HTML.

## lmt text

`lmt text FILE...` gives the text of a page that is in a file, for example from `curl` or from "Save as" of a browser.

- The text file has the title, the addresses of the frames, the text, and each link with its address and its name.
  For a plain text file, it has only the text.
- A title with no end tag holds the rest of the page, so the command removes its start tag, and the title goes into the text.
  A longer title is cut at 500 characters.
- `pages` has for each page `file`, `title`, `charset`, `characters`, `link_count`, `frames` and `path`.
  The links are only in the file, because a page can have hundreds.
- A file has no address, so a relative link stays relative, if the page has no `base` element.
- The text of a frame is not in the file, and a warning names `lmt archive get` for each frame.
- The bytes tell the type of a file, and not its extension, because people save pages as `.asp`, `.txt` or with no extension.
  A file with no element of HTML is plain text.
  With `--charset`, a file with an unknown type is also a page, because an old charset can look like data.
- A file that is empty, binary, MHTML or a web archive of Safari is in `skipped` with its reason, and does not stop the others.
  When no file is a page, the command stops with `unsupported_format`.
- An unknown charset, a missing file, a file of more than 20 MB or a wrong place for the text stops the command before its work.
- With more than one file, `--out` is a folder.
  Each text has the name of its page with `.txt`, and a number when the name is in use by a source or by another text.

## The modules

| Module | Use |
| --- | --- |
| `commands/archive.py` | The group with its commands and their results |
| `commands/archive_options.py`, `commands/archive_text.py` | The shared options with their checks, and the plain text of the results |
| `services/archives.py` | The question to the two archives, the join of the rows, the errors, and the files of `--resume` |
| `services/archived_page.py` | One capture of the two archives in a file |
| `services/page_changes.py` | The choice of the captures, the comparison and the difference file |
| `services/wayback_machine.py` | The CDX query, the nearest capture, its bytes, and the check `Wayback` |
| `services/common_crawl.py` | The choice of the crawls, the nearest capture, the record, and the check `Common Crawl` |
| `services/crawl_reader.py` | The loop over the crawls, with its limits and its place |
| `services/crawl_index.py` | The search in the files of one crawl, and the kept keys |
| `services/crawls.py`, `services/url_keys.py` | The list of crawls. The URL keys and their ranges |
| `services/records.py` | One ARC or WARC record |
| `services/pages.py`, `services/html_page.py` | The extension and the charset of a page. The text and the links of its HTML |
| `commands/text.py`, `services/saved_page.py` | `lmt text`: its options and its result, and the reader of saved pages |
| `models/captures.py` | The question, the row, the answer of one archive, the filters and the counts |
| `models/timestamps.py` | A timestamp of 4 to 14 digits, its period, its form in a result, and the distance between a capture and a period |

`docs/http.md` gives the time limits, the pace and the retries of each host.

## Tests

The tests use the fake web of `tests/toolkit/fake_web.py`, with no network and no real wait.
Its answers are the recorded answers of the two services.
`tests/toolkit/fake_crawls.py` makes a small index for the edges of the search, which a real answer cannot give.
`tests/toolkit/services/url_keys.json` holds pairs of an address and its key from five real crawls.
The live tests in `tests/toolkit/commands/test_live_archives.py` use the real archives.
