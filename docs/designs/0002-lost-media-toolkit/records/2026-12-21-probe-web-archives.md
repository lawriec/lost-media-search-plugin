# 2026-12-21: probes of the web archives during the build

A record of the requests that the build session of `lmt wayback` and `lmt commoncrawl` sent by hand with `curl`, with the User-Agent of the toolkit and a pause of 1 to 3 s between requests.
It gives each request and the answer word for word, apart from long bodies.
The PRD holds the decisions that are in force.

## The Wayback Machine

| Request | Answer |
| --- | --- |
| `archive.org/wayback/available?url=example.com&timestamp=2005` | 200 `application/json`: `{"url": "example.com", "archived_snapshots": {}, "timestamp": "2005", "error": {"code": "timeout", "message": "client timeout at 5.0 seconds"}}` |
| `archive.org/wayback/available?url=example.com` | 200, the same empty result with the same `timeout` error |
| `web.archive.org/cdx/search/cdx?url=example.com&output=json&limit=3&from=2005&to=2006&filter=statuscode:200&filter=mimetype:text/html&showResumeKey=true&fl=...` | 200: the field names, 3 rows of `http://www.example.com:80/`, then `[]`, then `["eJxLzs_VSa1I..."]`, the resume key |
| the same CDX with `sort=closest&closest=20050601&limit=2` | 200: `20050601233318 http://example.com:80/` first |
| the same CDX with `limit=-1` | 200: one row, the newest capture, `20261220230712` |
| CDX for a URL with no capture | 200: `[]` |
| CDX prefix queries on `example.com/` | 503 "Temporarily Offline" in HTML, two times |
| `web.archive.org/web/2005id_/http://example.com/` | 302 to `/web/20060101064348id_/http://www.example.com/` |
| `web.archive.org/web/20050601233318id_/http://example.com:80/` | 200 `text/html`, `memento-datetime: Wed, 01 Jun 2005 23:33:18 GMT`, the original page with no toolbar |
| `web.archive.org/web/20100707213616id_/http://www.example.org/favicon.ico`, a capture with status 404 | 404 `text/html; charset=iso-8859-1`, `memento-datetime: Wed, 07 Jul 2010 21:36:16 GMT` |
| `web.archive.org/web/2005id_/http://lost-media-toolkit.invalid/never-captured` | 404 `text/html`, no `memento-datetime` |

## Common Crawl

| Request | Answer |
| --- | --- |
| `index.commoncrawl.org/collinfo.json` | 200: 131 crawls, newest first, from `CC-MAIN-2026-51` to `CC-MAIN-2008-2009` ("2008 - 2009 ARC Files Index") |
| `index.commoncrawl.org/CC-MAIN-2009-index?...`, a crawl ID that does not exist | 404 `application/json`: `"No index found for collection 'CC-MAIN-2009'"` |
| Each index query of a real crawl, with `page=0`, from about 14:30 to 15:40 UTC | 504 "Gateway Time-out" in HTML from nginx, after 10.3 to 10.4 s |
| `CC-MAIN-2016-07-index?url=vine.co/&output=json&limit=1&page=0` at about 15:50 UTC | 200 after 9.8 s |
| `data.commoncrawl.org/crawl-data/CC-MAIN-2016-07/warc.paths.gz` with `Range: bytes=0-2000000` | 206, 102657 bytes, 0.29 s |
| `data.commoncrawl.org/crawl-data/CC-MAIN-2008-2009/arc.paths.gz` and `segment.paths.gz` | 404 |

## What the build took from this

- An empty answer of the availability API is not proof that there is no capture, so `--get` goes on to the CDX query.
- `--get` gives the time of the capture that came back, from the URL after the redirect.
- A 404 from `id_` with `Memento-Datetime` is a capture of a 404 page; a 404 without it means no capture.
- A 404 of the index can also mean an unknown crawl ID, so the command checks `--crawl` against `collinfo.json`.
- The index can fail for each query for an hour, so the loop over crawls needs a stop.
