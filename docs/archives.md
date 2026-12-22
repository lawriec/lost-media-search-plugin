# The archive commands

`lmt wayback` and `lmt commoncrawl` are commands of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the two archive commands work.

## The commands

The two commands list the captures of a page, or get one capture with `--get`.
`--text` and `--out` go only with `--get`, and the options of a list do not go with `--get`: a different combination gives the code `invalid_input`.
No capture is an empty result with exit code 0.
`--limit` is 1000 by default.

- `lmt wayback` sends one CDX query to `web.archive.org/cdx/search/cdx`, with `showResumeKey`.
  When there are more captures, the result gives `resume_key`, and `--resume KEY` gets the next part.
  The mime and status filters go out as two `filter=` parameters, with the names `mimetype:` and `statuscode:`.
- For a site that the Wayback Machine excludes, the CDX server gives 403 with the header `x-archive-wayback-runtime-error` that holds `Blocked Site Error`.
  Then the list and `--get` stop with the code `site_excluded` and exit code 4.
  `next` names `lmt commoncrawl` and the other web archives that list captures, because a retry does not help.
  The skill gives the address of each of these archives, so the two must agree.
- `lmt wayback --get TS|latest` takes only a real date and time.
  It finds the time of the nearest capture with the availability API on `archive.org`, then with a CDX query with `sort=closest`.
  An empty availability answer is not proof, because the API can time out inside a 200 answer.
  The API gives only captures with status 200.
  So when the timestamp of the API capture does not start with the digits of `TS`, the CDX query comes next.
  It writes the original bytes from the `id_` playback URL, and gives the time of the capture that came back, because a timestamp with fewer than 14 digits redirects.
  The digits of `TS` are a period, such as a year.
  A capture outside the period gives a warning with the distance to the nearer edge of the period.
  When the CDX query fails, the `id_` URL with the requested time is the last step, and a 404 with no `Memento-Datetime` header means no capture.
  The bytes go to a temporary file first, so no capture and no error leave a file, and a file at `--out` changes only when a capture arrives.
- A redirect capture is a redirect with a `Memento-Datetime` header.
  Its `id_` URL goes to the capture of the target address.
  The command follows it, and warnings name the redirect capture and the capture in the file.
  When the target has no capture, the result is empty, and a warning names the redirect capture and the target address to search next.
- `lmt commoncrawl` reads the list of crawls from `collinfo.json` in `crawls.py`, with a cache of 7 days, and searches each crawl of `--crawl` or of the years, the oldest first, until `--limit`.
  `--crawl` does not go with `--from` or `--to`.
  For each crawl, the command first asks for the number of pages, and then it reads each page.
  An address with no captures usually has 0 pages, and then it costs one request for each crawl.
  The captures of one address can be on two pages, or only on the second one.
  The index counts the pages from the address only, before it uses the filters.
  Thus a 404 is a page with no capture that agrees with the query, and the command reads the next page.
  A crawl with a 404 for each page gives no captures.
  A crawl that fails is a warning and a name in `crawls_failed`, and the code `each_crawl_failed` comes when no crawl answered.
  After 3 crawls that fail one after the other, the loop stops and puts the other crawls in `crawls_not_searched`, because a failed crawl takes about 80 s.
  At a rate limit, the error holds the captures of the crawls before.
- `lmt commoncrawl --get TS` takes the capture nearest to `TS` among the first 1000 captures in the crawls of that year, or of `--crawl`, and gets its record with a Range request to `data.commoncrawl.org`.
  A year with no crawl gives no capture and a warning.
  `records.py` reads ARC and WARC records, and finds a truncated body from `WARC-Truncated` or from a body shorter than its `Content-Length`.

A capture goes to `files/` with the extension of its MIME type.
With `--text`, `pages.py` decodes the body with the charset of the header, then of a meta element, then of detection, and writes the text of the page next to it.
A binary capture gives a warning and no text file.

## The modules

| Module | Use |
| --- | --- |
| `commands/wayback.py` | The options of `lmt wayback`, the checks of the option combinations, and its results |
| `commands/commoncrawl.py` | The options of `lmt commoncrawl`, the checks of the option combinations, and its results |
| `commands/params.py` | The options that the two commands share, `refuse` and `check_range` |
| `services/wayback_machine.py` | The CDX list, the lookup, the bytes of one capture in a file, and the doctor check `Wayback` |
| `services/common_crawl.py` | The loop over crawls, the record fetch into a file, and the doctor check `Common Crawl` |
| `services/crawls.py` | The list of crawls from `collinfo.json`, and the choice of crawls by ID or by year |
| `services/records.py` | One ARC or WARC record: its status, its type, its body and its truncation |
| `services/pages.py` | The extension, the charset and the text of an archived page, and the text file |
| `models/timestamps.py` | The time of a timestamp of 4 to 14 digits, and the check for a real date, which the two commands and the two services use |

Each request goes through `http.Client`, with the time limits and the pacing of each host in `http.POLICIES`: 2.5 s for `web.archive.org` and `archive.org`, 1 s for `index.commoncrawl.org`, and 0.5 s for `data.commoncrawl.org`.

## Tests

The tests use the fake web of `tests/toolkit/fake_web.py`, with no network and no real wait.
It records each request, each wait and each pacing call.
Its answers are the recorded answers in `tests/toolkit/recordings/wayback-machine/` and `tests/toolkit/recordings/common-crawl/`, except a damaged or rare answer, which a test makes by hand.
The live tests in `tests/toolkit/commands/test_live_archives.py` use the real archives.
