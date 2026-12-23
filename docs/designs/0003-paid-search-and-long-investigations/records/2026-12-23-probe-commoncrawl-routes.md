# 2026-12-23: probe of two routes to the Common Crawl index

The report of a probe for PRD 0003, from the design session.
The maintainer asked if the read of the index files is stable, and asked for a test that runs some times.
The design session wrote this report from the data file of the probe.
The data file and the script were in a temporary folder, and they are not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## 1. Conditions

- Date: 2026-12-23.
  Three rounds, which started at 12:43, 12:57 and 13:11 UTC.
  The script waited 240 seconds between the end of one round and the start of the next one.
- One home computer.
- Each round did the same 6 lookups on each route: the root page of three hosts in two crawls.
  The hosts are `homestarrunner.com`, `lostmediawiki.com` and `example.com`.
  The crawls are `CC-MAIN-2024-10` and `CC-MAIN-2019-22`.
- Route A, the index files: the prototype of `2026-12-23-prototype-commoncrawl-index.md`.
  It reads parts of `cluster.idx` and of the index blocks of one crawl from `data.commoncrawl.org`, with range requests.
  It sent one request at a time, with 0.5 seconds between the starts of two requests.
  It read `cluster.idx` in parts of 64 KiB.
  It asked for each capture of the exact address.
- Route B, the index server: the command `lmt commoncrawl <address> --crawl <crawl> --limit 5 --json` of toolkit 2.0.0.
  The process had a time limit of 170 seconds.
- A lookup is good when the route gave the captures and no crawl failed.

## 2. Results

Route A gave the same captures, the same number of requests and the same number of bytes in each round.

| Address | Crawl | A: captures | A: requests | A: bytes | A: seconds in rounds 1, 2, 3 |
| --- | --- | --- | --- | --- | --- |
| `homestarrunner.com/` | `CC-MAIN-2024-10` | 1 | 12 | 913,174 | 5.6, 5.8, 5.7 |
| `homestarrunner.com/` | `CC-MAIN-2019-22` | 1 | 7 | 596,069 | 3.7, 3.5, 3.6 |
| `lostmediawiki.com/` | `CC-MAIN-2024-10` | 2 | 12 | 944,761 | 5.8, 6.0, 5.8 |
| `lostmediawiki.com/` | `CC-MAIN-2019-22` | 1 | 12 | 922,264 | 6.0, 6.0, 6.2 |
| `example.com/` | `CC-MAIN-2024-10` | 141 | 12 | 914,950 | 6.1, 5.8, 5.8 |
| `example.com/` | `CC-MAIN-2019-22` | 238 | 12 | 899,013 | 6.8, 6.0, 6.0 |

Route B gave at most 5 captures, because of `--limit 5`.

| Address | Crawl | B: round 1 | B: round 2 | B: round 3 |
| --- | --- | --- | --- | --- |
| `homestarrunner.com/` | `CC-MAIN-2024-10` | good, 1 capture, 101.0 s | good, 1 capture, 108.6 s | good, 1 capture, 44.9 s |
| `homestarrunner.com/` | `CC-MAIN-2019-22` | failed, 88.5 s | failed, 86.2 s | failed, 84.0 s |
| `lostmediawiki.com/` | `CC-MAIN-2024-10` | good, 2 captures, 93.8 s | failed, 83.3 s | good, 2 captures, 58.9 s |
| `lostmediawiki.com/` | `CC-MAIN-2019-22` | failed, 90.4 s | failed, 85.8 s | failed, 86.4 s |
| `example.com/` | `CC-MAIN-2024-10` | good, 5 captures, 98.0 s | failed, 88.1 s | good, 5 captures, 52.4 s |
| `example.com/` | `CC-MAIN-2019-22` | good, 5 captures, 106.5 s | failed, 86.9 s | good, 5 captures, 60.2 s |

Each failed lookup of route B ended with exit code 4 and the error code `each_crawl_failed`.
Its summary was "each crawl failed", with the name of the crawl.

## 3. Counts

- Route A: 18 of 18 lookups were good.
  A lookup took 3.5 to 6.8 seconds, and the median is 5.8 seconds.
  The network took 0.3 to 2.4 seconds of a lookup, and the wait between the requests took the remainder.
  The 18 lookups sent 201 requests and read 15.6 MB.
- Route B: 9 of 18 lookups were good.
  A good lookup took 44.9 to 108.6 seconds, and the median is 93.8 seconds.
  A failed lookup took 83.3 to 90.4 seconds.
  The median of all 18 lookups is 86.7 seconds.
- Route B by round: 4 of 6, 1 of 6 and 4 of 6.
- Route B by crawl: 7 of 9 for `CC-MAIN-2024-10`, and 2 of 9 for `CC-MAIN-2019-22`.
- Route B did not give the capture of `homestarrunner.com/` or of `lostmediawiki.com/` in `CC-MAIN-2019-22` in a round.
  Route A gave it in each round.

## 4. Limits

- The probe ran on one computer, on one day, for about 40 minutes.
- It asked only for the root page of three hosts, in two crawls.
- It did not save the HTTP status of a call that failed on route B.
  Thus the cause of a failure is not known.
- Route B had a limit of 5 captures, and route A read each capture of the address.
  Thus the two routes give different counts for `example.com/`.
- Route A used a wait of 0.5 seconds, which is the larger part of its time.
