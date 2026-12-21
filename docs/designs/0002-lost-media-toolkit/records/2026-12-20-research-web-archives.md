# 2026-12-20: research on the web archives

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Report: archive routes for lost-media-search (tested 2026-12-20, no account, generic User-Agent)

The probe scripts and logs are in /tmp/claude-1000/s/061605493989/scratchpad/archives/ (scripts/, cc_probe1.txt, cdxt_cc.log).
The two MCP repos are cloned at /tmp/claude-1000/s/061605493989/scratchpad/archives/repos/ and are up to date with origin.

### 1. Capability table

| Capability | Best route | Install level | Key/login | Tested result | Reliability |
|---|---|---|---|---|---|
| IA item search (date, mediatype filters) | `uvx --from internetarchive ia search Q -n / -f / -p rows:N` (v5.13.0, 2026-11-16) | 1 | No | Found 2103 commercials 1985–89, in 4–6 s | High |
| IA full-text search (OCR) | `ia search --fts "..."` (be-api.us.archive.org) | 1 | No (`auth: None`) | Works, 11–17 s. It covers OCR of texts. It does **not** cover video ASR: an exact ASR phrase gave 0 hits | Medium (slow) |
| IA metadata, file list, download | `ia metadata`, `ia list -c name,size,format`, `ia download ID FILE` / `--glob` / `--dry-run` | 1 | No for public files. Lending-library files (`inlibrary`) give 401/302 | All worked | High |
| IA video transcripts | Direct download of `<id>.asr.srt` | curl | No | Full ASR transcript of "Duck and Cover" | High; hidden feature |
| Wayback capture list (prefix, mime, status, collapse) | CDX `web.archive.org/cdx/search/cdx` | curl or script | No | Works, but prefix queries take 26–50 s. Seen: 503 "Temporarily Offline" HTML, 504 at 60 s, then 200 on retry | Medium |
| Wayback availability | `archive.org/wayback/available` | curl | No | 200. **`web.archive.org/wayback/available` now returns 404** | High on the correct host |
| Wayback raw capture | `web.archive.org/web/<ts>id_/<url>` | curl | No | Original bytes come back. A loose timestamp redirects to the nearest capture | High |
| Wayback in WebFetch | none | – | – | **"Claude Code is unable to fetch from web.archive.org"** (both CDX and playback). archive.org itself works | Blocked |
| Wayback library | `wayback` (EDGI) 0.5.1, 2026-06 | 1 | No | search + get_memento OK in 9 s | High; maintained |
| CC index (CDX) | `index.commoncrawl.org/<crawl>-index` | script | No | 16 queries over 11 crawls (2008 to 2026): 13×200, 3×504 at about 10 s, and all 3 passed on retry. Times 3.6–11 s. No capture gives **404** | Medium |
| CC record fetch | Range GET `data.commoncrawl.org` + `warcio` | 1 (script) | No | 2008 GeoCities ARC record (3 KB, 0.4 s) and 2016 vine.co WARC both parsed. Anonymous S3 HTTPS gives 403 | High |
| CC columnar (Parquet) | DuckDB httpfs over `data.commoncrawl.org` | 1 | HTTPS no; **s3:// gives 403 without AWS credentials** | 1 of 300 part files per crawl: count in 1 s, domain filter 21 s | Not for agents |
| cdx_toolkit 0.9.39 | PyPI | 1 | No | IA OK (14 s). CC: it ignored from/to, queried all 131 crawls from newest first, and looped on 504 backoff for over 5 min with no result | Low for CC |
| Memento Time Travel | – | – | – | **DNS does not resolve.** Sources say it was sunset in 2025 | Dead |
| archive.today | – | – | – | curl gets a reCAPTCHA page. WebFetch: "unable to fetch from archive.ph" | Blocked |
| Arquivo.pt | `arquivo.pt/textsearch` (full-text) and `arquivo.pt/wayback/cdx` | curl | No | Both JSON, 0.3–3.4 s. Full-text search holds 34,855 hits for "homestar runner" | High |
| UK Web Archive | `www.webarchive.org.uk/archive/cdx` (pywb) | curl | No | CDX 200 in 0.7 s (the old `/wayback/archive/cdx` path gives 302) | High |
| Ghostarchive | `ghostarchive.org/search?term=` (HTML) | WebFetch | No | Works in curl and WebFetch. No API | Medium |
| oocities (GeoCities mirror) | `www.oocities.org/<path>` (directory index) | WebFetch/curl | No | Directory 200 in 14 s. A specific path gave 404 in 27 s; the mirror is partial | Low–medium |

### 2. Prose, script or CLI for each archive

**Internet Archive: prose only.**
The `ia` CLI does all four old MCP tools, plus full-text search, with no login.
Read operations need no login.
Login is needed only for lending-library files (the `inlibrary` collection), upload and edit.
There is no published rate limit.
`ia` obeys `Retry-After`.
The skill should give the syntax facts the agent cannot guess:

- `-p KEY:VALUE` (not `page=1&rows=5`).
- `-n` gives the count.
  `ia search` streams the full result set, so pipe it to `head` or set `rows`.
- `--fts` searches OCR text only.
- `<id>.asr.srt` is the speech-to-text of a video and is worth reading.
- `ia list -c name,size,format`.

**Wayback: a small script, kept.**
WebFetch is blocked for web.archive.org, so curl or a script is the only path. curl is enough for one raw capture.
These edge cases justify a script:

- 503 and 504 responses come with HTML bodies (not JSON), and prefix CDX queries take up to 60 s and time out at the gateway.
  You need retry with backoff, and a time limit.
- Since September 2026, IA blocks high-volume automated traffic with HTTP 429.
  EDGI `wayback` 0.5.1 says the hard limit is about 24 CDX requests a minute and no longer retries 429 by itself.
  The script must obey `Retry-After` and pace calls, which an agent in a loop will not do.
- The availability host moved.
  Use `archive.org/wayback/available`.
- `id_` playback for raw bytes, plus removal of the Wayback toolbar when it is not `id_`.
- Duplicate `filter=` parameters (mime and status together).
- `showResumeKey` pagination for large prefixes.
  One page-1 query took 40 s, so use resume keys, not `offset`.

**Common Crawl: a script, confirmed.**
The maintainer's suspicion is correct.
The evidence:

1. A dead domain needs a **loop over many crawls**: GeoCities only in CC-MAIN-2008-2009, 2009-2010 and 2012; vine.co in 2014–2017.
   The old MCP queried one crawl (latest by default), so it misses dead sites. cdx_toolkit loops, but it ignored the date range and hung for minutes.
2. 504 at about 10 s is the index server's query timeout.
   Some timeouts are transient (3 of 3 passed on retry).
   One timeout repeated: `CC-MAIN-2026-51 url=vine.co/*` gave 504 three times, but **the same query with `page=0` returned 200 in 7 s**.
   Exact URLs also pass.
   So the script must use paged queries.
3. 404 means "no captures", not an error.
4. CC uses `status:`/`mime:` filter names, but the Wayback CDX uses `statuscode:`/`mimetype:`.
5. Fetch: Range GET, then gzip, then 2008–2012 records in **ARC** format (`warcio arc2warc=True` handles it), then the charset (windows-1252 in the GeoCities test), then binary bodies (save to a file, do not print), then truncated records.
6. Pure `curl -r | gunzip` works for a quick look, but leaves the agent to parse ARC, WARC and HTTP headers by hand.

Smallest robust script (a `uv run` single file; dependencies httpx, warcio, beautifulsoup4):

```text
cc.py crawls [--from 2008] [--to 2012]                 # collinfo.json, cached
cc.py find URL|PREFIX/* [--from Y --to Y | --crawl ID] [--mime M] [--status 200] [--limit N]
      # loops crawls oldest->newest in range, page=0.., retry 503/504/429 with backoff,
      # 404 = none, stops at --limit, prints JSONL incl. crawl,filename,offset,length
cc.py fetch (URL [--timestamp TS] | --filename F --offset O --length L) [--text|--raw|--save DIR]
      # Range GET data.commoncrawl.org, warcio arc2warc, charset sniff, binary -> file
```

Wayback could share this script as `wb find/fetch/available`, with the same retry and pacing layer.
Two archives with the same CDX shape is a reason for one module.

**Other archives: prose only.**
List the no-key APIs: Arquivo.pt (CDX and full-text search; the full-text search is unusual and valuable), UK Web Archive CDX, Ghostarchive search (HTML) and oocities.
Drop Memento Time Travel (dead) and archive.today (captcha for scripts and WebFetch; give it as a link for the user to open).

### 3. What to carry from the old tools

- **query_wayback.py**:
  - Keep: its command shape (`cdx`/`available`/`fetch`), backoff on 429/5xx with `Retry-After`, the fetch fallback chain (availability, then CDX, then `id_`), toolbar removal, the `--max-length` truncation flag, and JSON output.
  - Bugs:
    - `available` calls the old host.
      The script now runs (cdx and fetch OK), but `available` **silently reports "not available"** on the 404.
    - `--sort closest` never sends `closest=`, so it returns the newest capture.
    - There is no resume-key pagination.
    - The pacing interval is 1.5 s; to match 24 requests a minute it must be about 2.5 s.
- **mcp-common-crawl**:
  - Keep: retry with jitter and a cap, a pipeline-level retry, "no captures" as a final answer, the ARC/WARC split, the binary-content guard, `batch_check` (dead links from a forum thread; up to 100 URLs, 0.5 s apart) and the `domain_summary` idea (mime, status and date counts).
  - Bugs:
    - `searchParams.set("filter")` twice, so the status filter replaces the mime filter.
    - One crawl per call.
    - `cc_fetch` uses limit 1, so the timestamp argument has no effect.
    - It decodes the body as UTF-8 for every charset.
    - No `page=` parameter.
- **mcp-internet-archive**: a thin `ia` wrapper.
  Its value was Windows `ia.exe` resolution and input validation.
  Neither is needed when `uvx` runs `ia`.
  Its `total_results` gave the page size, not numFound.
  Nothing to carry except the workflow: search, then metadata, then list, then `--dry-run`, then download.

### 4. Sandbox domains (question E)

`uv` itself needs `pypi.org` and `files.pythonhosted.org`.

| Route | Domains |
|---|---|
| IA | `archive.org`, data nodes `*.archive.org` (download redirects, for example to `dn790001.ca.archive.org`), and `be-api.us.archive.org` for full-text search |
| Wayback | `web.archive.org` (CDX and playback) and `archive.org` (availability) |
| CC | `index.commoncrawl.org` and `data.commoncrawl.org` (S3 needs credentials) |
| Others | `arquivo.pt`, `www.webarchive.org.uk`, `ghostarchive.org`, `www.oocities.org` |

### 5. Not tested, and confidence

Not tested:

- I did not trigger a 429 on purpose.
  The 24-per-minute figure comes from the EDGI library notes.
  IA's September 2026 blog post gives no numbers.
- The IA lending and borrow flow (only 401/302 seen).
- A full-crawl columnar query (one part file only).
- Library of Congress, Archive-It, Trove/PANDORA and other national archives.
- WebFetch on Arquivo.pt and the UK Web Archive (curl only).
- I did not run the old MCP servers; I read their code.
- The `waybackpy` library: its last release is 2022-03, so it is unmaintained and I skipped it.

Confidence: high for IA, the WebFetch block, the Wayback endpoint facts and the CC fetch chain.
Medium for CC index reliability (one session, small sample; 504s are common but most pass on retry).
Medium for the size of the rate limits.

Sources: [IA blog, 2026-09-15](https://blog.archive.org/2026/09/15/an-update-on-wayback-machine-access/), [wayback release history](https://wayback.readthedocs.io/en/latest/release-history.html), [Memento Project](https://www.wikiwand.com/en/articles/Memento_Project), [SciCrunch SCR_002634](https://scicrunch.org/resolver/SCR_002634).
