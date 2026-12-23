# 2026-12-23: prototype of Common Crawl from its index files

The report of a prototype for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format and the place of the computer.
A file that the text names by a relative path, such as `raw/061.json` or `scripts/`, was in a temporary folder, and it is not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Common Crawl from the index files, and changed captures of the Wayback Machine

Measured on 2026-12-23 from one home computer.
The pace was 1 second between requests to `data.commoncrawl.org`, and 2.5 to 3 seconds for the Internet Archive.
No request got a 429 or a 503.
Total traffic: 1,489 requests and 297 MB from `data.commoncrawl.org`, and 40 requests and 5 MB from the Internet Archive.
The scripts are in `scripts/` next to this file.
The large downloads are deleted.

### Result in short

1. Use the CDXJ files (route A).
   Do not use the Parquet index.
2. **Do not download `cluster.idx`.**
   A binary search in the remote file costs about 10 small range requests, and then one request for the block.
   A download is 50 to 188 MB for each crawl.
3. Keep in the state folder only the keys that the search saw (about 100 KB for a crawl that is used much).
   A second address of the same host then needs 1 request in `cluster.idx`.
4. A host or a full domain is one contiguous range of the index.
   A summary of `geocities.com` in the crawl of 2008-2009 (106,232 captures) took one request of 7.2 MB and 1.7 seconds, after the position was known.
5. The crawls before 2013 have the same index form as the others.
   The route can include them.
6. `digest` selects changed content only for static pages.
   A page with changing parts has a new digest in each capture.

### A. The CDXJ index files

#### A1. Size of cluster.idx

HEAD requests for all 131 crawls.
Each file exists and gives `Accept-Ranges: bytes`.

| Year of the crawl start | Crawls | Total GB | Smallest and largest MB |
| --- | --- | --- | --- |
| 2008 | 1 | 0.06 | 64 |
| 2009 | 1 | 0.10 | 104 |
| 2012 | 1 | 0.14 | 141 |
| 2013 | 2 | 0.17 | 74, 96 |
| 2014 | 8 | 0.94 | 81, 154 |
| 2015 | 10 | 0.76 | 56, 90 |
| 2016 | 9 | 0.79 | 50, 161 |
| 2017 | 12 | 1.87 | 135, 188 |
| 2018 | 12 | 1.81 | 129, 180 |
| 2019 | 12 | 1.59 | 122, 150 |
| 2020 | 9 | 1.31 | 129, 173 |
| 2021 | 9 | 1.33 | 125, 169 |
| 2022 | 6 | 0.94 | 141, 171 |
| 2023 | 5 | 0.78 | 149, 168 |
| 2024 | 10 | 1.30 | 114, 151 |
| 2025 | 12 | 1.47 | 105, 145 |
| 2026 | 12 | 1.26 | 96, 113 |
| **All** | **131** | **16.6** | 50, 188 |

One year is 0.8 to 1.9 GB.
Issue 156 estimated 19 GB for all crawls.
The measured total is 16.6 GB.
The sizes here are in MB of 1,000,000 bytes.
The 144.1 MB in issue 156 is the same file as 151.1 MB here (MiB).

Two downloads: 112.6 MB in 14.8 s, and 63.9 MB in 10.1 s, so 6 to 8 MB/s.
At that speed, one year of crawls takes about 3 minutes, and all crawls take about 40 minutes (calculated).

#### A2. Lookup with range requests

`scripts/lookup.py`, address `lostmediawiki.com/`, crawl `CC-MAIN-2024-10`:

| Size of each read | Requests in cluster.idx | Bytes from cluster.idx | Block | Network time | Time with a 1 s pace |
| --- | --- | --- | --- | --- | --- |
| 4 KB | 13 | 53 KB | 1 request, 224 KB | 0.68 s | 13.3 s |
| 64 KB | 11 | 721 KB | 1 request, 224 KB | 0.39 s | 11.8 s |
| 512 KB | 9 | 4.3 MB | 1 request, 224 KB | 0.75 s | 10.0 s |

The pace is almost all of the time.
One small range request takes 0.03 s (median of 1,343), and 0.24 s at the 95th percentile.
At the pace that `lmt` has now for this host (0.5 s), one lookup is about 6 s (calculated).
A download of the same file is 151 MB: 12.6 s in issue 156, about 20 s at the speed measured today.

A simulation on two real files, with reads of 64 KB (`scripts/sim.py`):

| Case | Requests in cluster.idx |
| --- | --- |
| First lookup | median 10 (2026), 9 (2008); maximum 11 |
| Kept keys, random addresses, lookups 6 to 20 | 5.8 (2026), 3.5 (2008) |
| Kept keys, random addresses, lookups 151 to 200 | 2.0 (2026), 1.5 (2008) |
| Kept keys, another page of the same host | 1 |

The kept keys after 200 lookups are 100 KB (2026) and 64 KB (2008), and not 113 MB.

#### A3. Fields of an index line

A line is `<SURT key> <14-digit timestamp> <JSON object>`.
I read one block of 3,000 lines in each of the 131 crawls.
So "from" is the first crawl where the block had the field.

| Field | Crawls |
| --- | --- |
| `url`, `filename`, `offset`, `length` | all, in each line |
| `digest` | all. From 2018-39, `warc/revisit` lines (status 304) have none (4,644 of 393,000 lines) |
| `mime`, `status` | all, **but not `CC-MAIN-2015-06` and `CC-MAIN-2015-11`** (measured, and an [erratum](https://commoncrawl.org/errata/missing-fetch-status-fields)) |
| `mime-detected` | from 2017-22 |
| `languages`, `charset` | from 2018-34 in my block. The [erratum](https://commoncrawl.org/errata/missing-language-classification) says 2018-39 |
| `redirect` | from 2019-47 ([announcement](https://commoncrawl.org/blog/november-2019-crawl-archive-now-available)). It [can be a relative address](https://commoncrawl.org/errata/redirect-target-url-in-url-indexes-may-be-a-relative-url) from 2020-34 to 2025-08 |
| `truncated` | not before 2019-47 ([erratum](https://commoncrawl.org/errata/missing-content-truncated-flag-in-url-indexes)). My blocks had it first in 2021-17. It is present only when the body is cut |
| `recordid` | from 2026-30 ([announcement](https://commoncrawl.org/blog/july-2026-crawl-archive-now-available)) |

- The values are strings, also `status`, `offset` and `length`.
- The documentation names the charset field `encoding` ([CDXJ index](https://commoncrawl.org/cdxj-index)).
  The real name is `charset`.
- Redirects, error pages and `robots.txt` (folders `crawldiagnostics` and `robotstxt`) are in the index from `CC-MAIN-2016-36` in my blocks.
  Older crawls gave only the folder `warc`.
- The body limit of the crawler was 1 MiB before `CC-MAIN-2025-13`, and is 5 MiB after it ([erratum](https://commoncrawl.org/errata/content-is-truncated)).

**The crawls before 2013.**
The assumption in issue 156 is wrong.
`CC-MAIN-2008-2009`, `CC-MAIN-2009-2010` and `CC-MAIN-2012` have the same `cluster.idx`, the same `cdx-NNNNN.gz` and the same basic fields.
Only the capture files are different: ARC, not WARC (`crawl-001/2008/10/14/12/1224046440365_12.arc.gz`).
`records.py` reads ARC already.

#### A4. One host, and one domain with its subdomains

The SURT key of `sub.example.com/a` is `com,example,sub)/a`.
The files are in byte order (checked with `sort -c` on two crawls).

- **One host:** the range from `com,example)` to `com,example*`.
  One range.
- **The domain with all subdomains:** the range from `com,example)` to `com,example-`.
  Also one range, because no character of a host name is between `)` and `,`.
  A very large domain continues in the next `cdx` file, so it needs one request for each file.
- `www.` is not in the key.
  `http` and `https` have the same key.
- **Trap:** a host with a port has the key `com,example:8080)/`, and that is outside the two ranges.
- **Trap:** the captures of a key can start at the end of the block before.
  Read from the last block whose key is smaller.

Cost of all blocks, from a local `cluster.idx`:

| Site | 2026-51, host | 2026-51, domain | 2008-2009, host | 2008-2009, domain |
| --- | --- | --- | --- | --- |
| simonhilton.tv | 1 block, 0.3 MB | 1, 0.3 MB | 1, 0.2 MB | 1, 0.2 MB |
| homestarrunner.com | 2, 0.6 MB | 2, 0.6 MB | 1, 0.2 MB | 1, 0.2 MB |
| geocities.com | 1, 0.3 MB | 1, 0.3 MB | 37, 7.2 MB | 101, 19.6 MB |
| angelfire.com | 1, 0.3 MB | 1, 0.3 MB | 34, 6.4 MB | 43, 8.2 MB |
| tripod.com | 1, 0.3 MB | 1, 0.3 MB | 1, 0.2 MB | 194, 34.7 MB |
| youtube.com | 134, 39 MB | 165, 51 MB | 60, 11 MB | 114, 22 MB |
| archive.org | 36, 10 MB | 110, 30 MB | 13, 2.7 MB | 14, 2.9 MB |
| wikipedia.org | 2, 0.6 MB | 943, 300 MB | 3, 0.6 MB | 243, 47 MB |
| blogspot.com | 1, 0.3 MB | 6,940, 2,096 MB | 1, 0.2 MB | 286, 58 MB |

`1 block` can also mean that the crawl has nothing for the site.
One block must be read to know that.
The number of blocks is known before the read, so the command can give the cost first.

#### A5. One address through all crawls

`lostmediawiki.com/Home`, 131 crawls, reads of 64 KB.
The first guess in each crawl is the position in the crawl before (`scripts/a5.py`):

| Route | Requests | Bytes | Time |
| --- | --- | --- | --- |
| Binary search, measured | 828 (697 in cluster.idx, 131 blocks) | 73 MB | 57 s network, 828 s with the 1 s pace |
| Binary search at a pace of 0.5 s | 828 | 73 MB | about 7 minutes (calculated) |
| Download of each cluster.idx | 262 | 16.6 GB | about 40 minutes (calculated) |

The address has captures in 73 of the 131 crawls.
The guess gave a median of 5 requests in `cluster.idx`, not 10.
It is not always so good: for `homestarrunner.com` in 2017 it needed about 10.

Cheaper ways:

- **A larger first read.**
  The position moves by a median of 350 KB from one crawl to the next.
  A first read of 1 MB round the guess would hit in 89 of 130 crawls.
  Estimate: about 200 requests in place of 697, for about 200 MB.
  Not tested.
- **A small key table in the plugin.**
  One key for each 4,096 lines is 4 to 7 KB (gzip) for each crawl, below 1 MB for 131 crawls.
  Then each lookup is 2 requests: about 480 KB of `cluster.idx`, and the block.
  That is 262 requests for 131 crawls, about 2 to 2.5 minutes at a pace of 0.5 s (calculated).
  The maintainer must read each file one time to make the table.
  Build this only if a search through all crawls becomes usual.
- **Fewer crawls.**
  One year is 5 to 12 crawls, about 30 to 65 s at a pace of 0.5 s.

#### A6. Does digest show changed content?

- `digest` is the SHA-1 of the body, in base32.
  I calculated it for one record of `lostmediawiki.com/Home`, and it was equal.
- The Wayback Machine uses the same value.
  The digest `F47LMK7D…` of `lostmarble.com/moho.html` is in Common Crawl from 2008 to 2020, and in 134 of 157 Wayback captures.
  So the two archives can be compared by digest.
  One page tested.
- For `lostmediawiki.com/Home`: 101 captures with status 200, 101 different digests.
  The digest selects nothing.
- For all addresses in my 131 blocks, with status 200:

| Captures of the address | Addresses | Different digests / captures |
| --- | --- | --- |
| 2 to 4 | 41,713 | 96% |
| 5 to 9 | 8,068 | 94% |
| 10 to 19 | 2,758 | 92% |
| 20 or more | 1,243 | 75% (`robots.txt` has a large part in this) |

- For the static site `homestarrunner.com` in 2017: 5,025 captures, 581 addresses, 882 different pairs of address and digest.
  Here the filter is very useful.

So: an equal digest proves equal content.
A different digest does not prove a change that a person can see.

#### The SURT key

The command must make the key itself.
On 66,000 index lines, the package `surt` 0.3.1 gave the same key in 99.98%.
A version of about 30 lines with only the standard library gave 97.0%.
Almost all errors are in addresses with a query part.
`surt` needs `six` and `tldextract`.
Whether `tldextract` sends a network request in this use: not tested.

### B. The columnar index (Parquet)

#### B1. Files, columns, order

`CC-MAIN-2026-51`, `subset=warc`: 300 files, 499 to 769 MB each, 198 GB in total, 2,362 million rows, 1,577 row groups of about 1.5 million rows.
There are 300 more files for `crawldiagnostics` and 300 for `robotstxt`.
`CC-MAIN-2013-20` has 300 files in total, of 419 to 498 MB in my sample.

31 columns in the newest crawl: `url_surtkey`, `url`, 11 columns of host parts, `url_protocol`, `url_port`, `url_path`, `url_query`, `fetch_time`, `fetch_status`, `fetch_redirect`, `content_digest`, `content_mime_type`, `content_mime_detected`, `content_charset`, `content_languages`, `content_truncated`, `warc_record_id`, `warc_filename`, `warc_record_offset`, `warc_record_length`, `warc_segment`.
`CC-MAIN-2013-20` has no redirect, charset, languages, truncated or record ID.

The rows are sorted by `url_surtkey` in each file, and each row group has a minimum and a maximum.
No two files overlap.
**But in 2026-51 the files are not in key order.**
File 0 is `ru,yandex` to `se,…`, file 1 is `com,google`, file 299 is `cn,…`.
In `CC-MAIN-2013-20`, the 4 files that I read agree with a full order.
So for the newest crawl, a reader must read the footer of all 300 files to find the correct one.
The README of `ccrecover` says that the 2013 files have no statistics for the key.
For `CC-MAIN-2013-20` that is not correct.

#### B2. DuckDB over HTTPS

It works with no account.
A wildcard in the path does not work over HTTPS, so the list of files comes from `crawl-data/<crawl>/cc-index-table.paths.gz`.

`homestarrunner.com` in `CC-MAIN-2026-51`:

| Step | Requests | Bytes | Time |
| --- | --- | --- | --- |
| Read all 300 footers, with my script | 301 | 19.7 MB (the footers alone are 8.9 MB) | 300 s at a 1 s pace, 10.7 s network |
| DuckDB count of the rows in the one correct file | 4 | 0.5 MB | 3.1 s |
| DuckDB, 8 columns of the 69 rows | 10 | 1.2 MB | 10.0 s |

DuckDB went through a small local proxy that kept the pace of 1 s and counted the requests.
DuckDB directly on all 300 files was not tested, because it does not keep the pace.
From its reads on one file (one HEAD and 2 reads of 279 KB for the footer), it needs about 900 requests and 84 MB before the first row (calculated).
pyarrow read the footers through my reader.
A full query with pyarrow was not tested.

#### B3. Judgment

Not practical for this tool.

- The first query of a crawl costs 300 or more requests.
  Route A costs about 11.
- The subset `warc` had only the 69 good pages.
  Redirects and errors are in the two other subsets, with 600 more files.
  Route A gave all 153 captures with one block read of 0.55 MB.
- It needs DuckDB or pyarrow.
  The two together used 253 MB of disk.
- It is better for questions over a full crawl, such as "all pages in Welsh with the word X in the path".
  That reads gigabytes, so it is not a task for this tool.

### C. Storage on the computer of the user

One lookup in a local `cluster.idx` of 112.6 MB (958,928 lines), 500 random keys:

| Form | Lookup, median | Lookup, maximum | Build | Size |
| --- | --- | --- | --- | --- |
| Plain file, binary search with seeks (27 reads) | 0.14 ms | 0.50 ms | none | 113 MB |
| Plain file, binary search with mmap | 0.013 ms | 0.075 ms | none | 113 MB |
| SQLite, key as primary key | 0.014 ms | 0.068 ms | 1.9 s | 106 MB |
| Parquet (zstd), read with DuckDB | 178 ms | 234 ms | 0.7 s | 44 MB |

The files were in a memory file system, so a slow disk was not tested.
If a full file is kept, the plain file with seeks is the simplest, and it is fast enough: a network request is 200 times slower.
SQLite gives nothing more for one sorted list that does not change.

But the full file is not necessary.
Compare for one crawl:

| | Full cluster.idx | Kept keys |
| --- | --- | --- |
| First lookup | 113 MB, 15 s | 0.7 MB, about 6 s at a 0.5 s pace |
| Next page of the same host | 0 requests + 1 block | 1 request + 1 block |
| State folder, all crawls | 16.6 GB | 13 MB if each crawl gets 200 lookups (calculated) |

Common Crawl published old index files again (the 2008 to 2012 files are from 2019, and the 2016-36 to 2016-50 files are from 2019-12).
So keep the `ETag` with the keys, and delete the keys when it changes.

### D. Rules and stability of data.commoncrawl.org

- **Rate.**
  "If you're sending small requests for index information or single webpages contained in WARC files … you'll want to stay below 10 per second."
  After a 503: "you should not retry in less than a second, and you should back off to at least 10 seconds per retry" ([blog, 2023](https://commoncrawl.org/blog/oct-nov-2023-performance-issues)).
  The pace of `lmt` (0.5 s) agrees.
- **403.**
  Too many requests can give 403 errors that a retry does not repair ([cc-downloader](https://github.com/commoncrawl/cc-downloader)).
  The status page says that most 4xx on CloudFront are its rate limit rules.
  So `lmt` must treat a 403 of this host as a rate limit, and stop.
- **Threads.**
  "Don't run multiple threads at once on the same IP" is the rule for the index server ([FAQ](https://commoncrawl.org/faq)).
  The official downloader uses 10 threads on the data server.
  One request at a time is safe.
- **User-Agent.**
  The FAQ asks for a correct one, in the section about the index server.
  I found no separate rule for the data server.
- **Status in December 2026** ([status page](https://status.commoncrawl.org/)): in the month before 2026-12-15 there were about 10 days with a steady 20,000 requests each second.
  S3 gave 503 to most requests.
  Large downloads "do not appear to have been affected", but range requests for single documents were.
  The page says that it cleared up by 2026-12-18.
- The page also says of a retry each second: "This retry technique does not work well enough for partial file downloads, such as index lookups".
  So on such a day, route A fails also.
  The only help is a full download, because one accepted request gives the full file.
- Today: 1,489 requests, no failure.

**cdx_toolkit** (231 stars, last push 2026-10, version 0.9.39, now a Common Crawl project): it uses the index server only.
It reads `data.commoncrawl.org` only for the records.
It waits 1 s between index requests, 0.55 s for the data server and 6 s for the Internet Archive.
After 429, 500, 502, 503, 504 and 509 it waits, doubles the wait up to 60 s, and tries with no limit.

**Tools that read the index files:**

| Tool | Size | What it does |
| --- | --- | --- |
| [cpalau/ccrecover](https://github.com/cpalau/ccrecover) | 0 stars, one day of work (2026-11-06) | Python, same route: `cluster.idx`, blocks, records. The nearest to our need |
| [YOLOW92/pagesift](https://github.com/YOLOW92/pagesift) | 327 stars | Only a benchmark script (`benchmarks/history/0.93/cc.py`) does the remote binary search with 64 KB reads |
| [tamnd/ccrawl-cli](https://github.com/tamnd/ccrawl-cli) | 11 stars | Uses the index server, and DuckDB on the Parquet files |
| [commoncrawl/cc-index-server](https://github.com/commoncrawl/cc-index-server) | 71 stars | The server itself (pywb), with local `cluster.idx` files |
| [NationalLibraryOfNorway/warchaeology](https://github.com/NationalLibraryOfNorway/warchaeology) | 51 stars | Reads this index form from local files |

None of them is large and well maintained for this route.
We must write it: the prototype `scripts/lookup.py` is about 120 lines.

### E. The Wayback Machine: each changed capture

#### E1. CDX options

Test page: `lostmediawiki.com/Home`.

| Query | Rows |
| --- | --- |
| All captures | 4,174 |
| `collapse=digest` | 4,126 |
| `filter=statuscode:200` | 3,598 (3,595 different digests) |
| `filter=statuscode:200` and `collapse=digest` | 3,597 |
| `showDupeCount=true` | 4,174, with no new column |

One capture for each year, month or day of the status 200 rows: 12, 124 or 1,650 (counted from the list).

| Page | Captures (200) | Different digests | Rows with `collapse=digest` |
| --- | --- | --- | --- |
| <https://www.simonhilton.tv/> | 34 | 2 | 2 |
| homestarrunner.com/ | 5,078 | 206 | 617 |
| <https://www.spacejam.com/> | 1,060 | 70 | 328 |
| <https://www.zombo.com/> | 4,325 | 301 | 343 |
| lostmediawiki.com/Home | 3,598 | 3,595 | 3,597 |

Traps:

- `collapse=digest` compares only lines that are next to each other ([documentation](https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server)).
  When a page goes A, B, A, B, each one stays in the list.
  Remove the repeats in the tool.
- `showDupeCount` is in the documentation as experimental.
  It changed nothing in the answer.
- `warc/revisit` rows have the status `-` (65 rows here).
  They are copies of an earlier capture.
  The filter `statuscode:200` removes them.
- A redirect, an error page or a bot check has its own digest.
  Without the status filter, it looks like a changed version.
  On 2026-12-22 this page gave 403.

#### E2. Why the digest is not sufficient

I got 9 captures and compared the text.
Six captures of 2023-03-13 and 2023-03-14 have 6 different digests, and also 6 different texts, because the home page shows random articles:

| Pair, hours apart | Changed text lines | Links that came / went | Changed HTML lines |
| --- | --- | --- | --- |
| 5 h | 40 | 1 / 2 | 238 |
| 16 h | 38 | 0 / 0 | 204 |
| 3 h | 22 | 2 / 3 | 138 |
| 3 h | 42 | 0 / 0 | 218 |
| 14 h | 24 | 0 / 0 | 230 |

The set of links is the most quiet signal, and for lost media it is also the most useful one.

#### E3. An API for the difference

- `https://web.archive.org/web/changes/<address>` and `/web/diff/<t1>/<t2>/<address>` are pages for a person, not an API ([tutorial](https://archive.org/developers/tutorial-compare-snapshot-wayback.html)).
- Their script uses `https://wayback-api.archive.org/services/diff/<type>?a=<url>&b=<url>`.
  It answered with JSON: `links_json` (28.8 KB) and `html_text_dmp` (23.9 KB).
  It is the open source [web-monitoring-diff](https://github.com/edgi-govdata-archiving/web-monitoring-diff).
  I found no public documentation from the Internet Archive for this address, so do not build on it.
- The service for similarity (`/services/simhash`, project `wayback-discover-diff`) gave only its version text for my query.
  I got no values.

The comparison in our own code is small: `difflib` and the HTML parser of the standard library did it in the prototype.

#### E4. Proposed form of the result

`lmt wayback <address> --changes [--from Y] [--to Y] [--max N]`:

1. One CDX query: status 200, `collapse=digest`.
   Remove repeated digests.
2. If more than N captures stay (default 12), take captures at equal distances in time.
   Say how many it left out.
3. Get each one with the wait of 2.5 s, and keep the file.
   12 captures take about 30 to 40 s (calculated).
4. Compare each one with the one before, as a set of text lines and a set of links.
   The order of lines does not count.
   Remove the captures with no difference.

```json
{
  "url": "…", "captures": 3598, "different_digests": 3595, "compared": 12,
  "versions": [
    {"timestamp": "20150222084840", "path": "files/…", "lines": 59, "links": 42},
    {"timestamp": "20170206185815", "path": "files/…",
     "links_added": 96, "links_removed": 23, "lines_added": 100, "lines_removed": 28,
     "sample_links_removed": ["…"], "diff_path": "files/….diff"}
  ]
}
```

(The line counts in this example are only an illustration.) The answer gives the links first and a short sample.
The full difference goes to a file.
A second useful form: `--until-gone TEXT`, which finds the last capture that holds a text or a link.
A binary search over 3,598 captures needs about 12 downloads.
It is correct only if the text went away one time.
Not tested.

### F. The ideas in the comment of issue 156

Each idea uses the same data: the blocks of one host or one path.
So the cost is the read of these blocks, and the counts cost almost nothing more.

Measured: `geocities.com` in `CC-MAIN-2008-2009` (`scripts/summary.py`): 1 request, 7.2 MB, 0.7 s network, 1.7 s in total for 106,232 captures with counts by path, status, type, year, language and extension.
`homestarrunner.com` with subdomains through the 12 crawls of 2017 (`scripts/multi.py`): 128 requests, 10.3 MB, 127 s at a 1 s pace (about 65 s at 0.5 s), 5,025 captures of 581 addresses.

| Idea | Cheap with route A? | Large site |
| --- | --- | --- |
| Summary of a host or a path, with counts | Yes. The same read as a list | youtube.com 39 MB for each crawl, wikipedia.org with subdomains 300 MB, blogspot.com 2.1 GB. Needs a limit |
| Counts by status and MIME type | Yes | The same. No data in 2015-06 and 2015-11 |
| Counts by language | Yes, but only from 2018 | The same |
| Counts by year | Yes | One crawl is 2 weeks to some months, so this is useful only over many crawls |
| Word in the path, file extension | Yes, in our own code | All blocks of the site must be read, because the index is sorted by address |
| Filter by language | Yes, from 2018 | The same |
| One capture for each digest | Yes | Static sites only (A6) |
| One host in many crawls | Yes for a small site: about 6 to 11 requests for each crawl | Multiply the size by the number of crawls. youtube.com in 12 crawls is about 470 MB |

A narrow path (`geocities.com/area51/`) reads only the blocks of that path.
So a path costs less than a host.
A word in the path with no host needs the full index of about 240 GB.
That is not possible.

### Recommendation

**Route.**
Read the CDXJ files, as the first and only route for lists.
Remove the use of the index server for captures.
Keep `collinfo.json` with its cache of 7 days: it answered in 0.4 s.
When it fails, use the old cached copy.

**Lookup.**
A binary search in the remote `cluster.idx` with reads of 64 KB.
Start at the position from the crawl before.
Do not download the file.

**Storage.**
One small file for each crawl with the seen keys, their offsets and the `ETag`.
Plain JSON is sufficient.
No SQLite and no Parquet.
A cache limit is almost not necessary: I propose 50 MB in total, and delete the oldest file first.

**Limits and defaults:**

| Setting | Proposal | Reason |
| --- | --- | --- |
| Pace for `data.commoncrawl.org` | 0.5 s, as now, one request at a time | Below the limit of 10 each second |
| After a 503 | Wait 10 s or more, 3 tries, then stop | The rule of Common Crawl |
| After a 403 | Stop, and tell that it is a rate limit | cc-downloader |
| Crawls in one call | 12, about one year, 65 s or less | A larger number only with an explicit option. All 131 are about 7 minutes |
| Blocks for each crawl | 64 blocks (about 16 MB, 190,000 lines) | It includes the hosts geocities.com and archive.org, and stops youtube.com |
| Size of one read | 8 MB | One request for most hosts |
| `--limit` | 1000, as now. Stop the read of blocks when it is full | A summary reads all blocks up to the block limit |

When a search is above the block limit, give the number of blocks and the MB, and tell the agent to use a narrower path.

**On a day with high load** the range requests fail also.
Then give the error, name the crawls that were not searched, and send the agent to `lmt wayback`.
I do not propose a fall-back to the index server, because it is the weaker one.

**Build order, the cheapest first:**

1. The lookup of an exact address, a prefix, a host and a domain in one crawl.
   All four are the same range search.
   Use the package `surt` for the key, or accept errors for addresses with a query.
2. All fields in the result: `digest`, `mime-detected`, `languages`, `redirect`, `truncated`.
   A warning for the two crawls of 2015 with no status and no type.
3. The filters (word in the path, extension, language, one for each digest) and the summary.
   They are only counts and tests on lines that the command already has.
4. Many crawls in one pass, with the first and the last capture of each address.
5. `lmt wayback --changes`.
   It is a separate piece of work, with its own downloads.
6. Only if necessary: the key table in the plugin, for a fast search through all crawls.

**Questions for the maintainer:**

- Is a new dependency (`surt`, with `six` and `tldextract`) correct?
  Version 0.3.1 is small and old, and the rule of `AGENTS.md` asks for a large, well maintained project.
  But [pywb](https://github.com/webrecorder/pywb/blob/main/requirements.txt) uses it, and pywb is the software of the index server, so its keys agree.
  The other choice is our own code, tested against saved index lines.
- Is the summary an option (`--summary`) or a sub-command?
  For the code it makes no difference.
  I prefer an option, because the address, the match type and the crawls are the same.

### Not tested

- DuckDB with no proxy, on all 300 files.
  A full query with pyarrow.
- The first read of 1 MB round the guess, and the key table in the plugin.
- A slow disk.
  A slow connection.
- The failure rate over some days.
  Today is one good day, and the status page shows that bad days occur.
- The answer of the host in a rate limit (403 or 503), because it did not occur.
