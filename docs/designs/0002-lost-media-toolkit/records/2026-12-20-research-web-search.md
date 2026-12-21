# 2026-12-20: research on web search

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Web search research report (tested 2026-12-20, from one home IP)

All scripts and logs are in /tmp/claude-1000/s/061605493989/scratchpad/search/ : ddgs_diag.py (calls each engine directly and shows the HTTP status), ddgs_rate.py and rate.log (30 queries), diag_features.log, diag_cats.log, the sx/ folder (SearXNG settings.yml and source), html/ (raw engine responses), usp_test.py and pw_test.py.
I checked the files from the earlier run and found a defect in its ddgs test, described in section 4.

### 1. Options table

| Option | Install level | Key/account | Time window | Regions | Operators | Rate limit found | Tested result |
|---|---|---|---|---|---|---|---|
| Claude Code WebSearch | built in | none | none. It ignored `before:`/`after:` and gave 2019+ results for a 2015–2017 window | US only ("US-only" in the tool description). A Japanese query gave mostly English results | `site:` worked. `allowed_domains`/`blocked_domains` worked | 200 calls a session, refills about 100/h (docs) | Good English results. No engine choice, no categories, no suggestions |
| Claude Code WebFetch | built in | none | n/a | n/a | n/a | 15-min cache | reddit.com: "unable to fetch". lostmediawiki.com: 403 |
| ddgs 9.16.1 (PyPI, Oct 2026) | 1 | none | d/w/m/y only. A custom range was ignored without an error | `region` is sent, but Yahoo ignores it | phrase, `site:`, `filetype:` pass through. `intitle:` gave 0 on Yahoo | 30/30 queries in 4.5 min passed. Brave gave 429 on all of them, DDG gave 202 (challenge) on all of them | In practice only Yahoo (Bing index) answered. Google, Bing and Yandex are disabled in this release. Brave hrefs are broken (`/go/v1/...`). Videos (DDG) gave 403. Images (Bing) gave wrong results ("Rose Petals" for "Clockman Pinwheel"). Yahoo gave 0 results for Japanese and Korean |
| SearXNG from git, local process, no Docker | 1 install + local server (6 in effect) | none | day/week/month/year; `before:`/`after:` worked through "google cse" | per engine (`language=ja` on Yahoo gave Japanese results) | full pass-through on "google cse": `site:`, `intitle:`, `filetype:`, `before:/after:` all worked | "google cse": 25+ queries, 0 blocks | Worked. Default general engine = google cse (Google results, no key). Yandex OK (RU), Yahoo JP OK, videos category 109 results (DDG/Brave/Bing videos, YouTube, Dailymotion), files category gave a bt4g magnet. Google, DDG and Qwant: "access denied". Bing: junk results. Baidu: parse error. Naver: weak |
| Public SearXNG instances | none | none | — | — | — | 11/12 gave 429, 1 gave 403 | 0 of 12 top instances gave JSON |
| Tavily | API | key, 1,000 credits/month, no card | start_date/end_date, time_range | `country` boost (general topic only) | include/exclude domains | 20/min (old notes) | Not run (no key). Map = 1 credit per 10 pages |
| Brave Search API | API | key + card, $5 credit/month (~1,000 queries) | yes | yes | yes | 50 qps | Not run. Brave HTML scraping now gives 429 or a captcha |
| Exa | API | key, $10/month credit (~2,500 lite searches), no card | yes (spec) | limited | domains | — | Not run |
| Serper (Google SERP) | API | key, 2,500 free queries, no card (expiry not confirmed) | tbs | gl/hl | Google operators | — | Not run |
| Jina r.jina.ai | HTTP | none (20 RPM). A free key gives 500 RPM | — | — | — | — | Gives the Cloudflare page for lostmediawiki and a 403 for Reddit |
| Jina s.jina.ai | HTTP | key required | — | — | — | — | 401 with no key |
| Marginalia API | HTTP | "public" shared key, or a free key by email | no | no | few | "QPM Limit Exceeded" on the first call | Blocked |
| Mojeek | API (pay as you go) / HTML | HTML: none | — | — | — | — | HTML: JavaScript captcha |
| Google Programmable Search JSON | API | closed to new users since Jan 2026, ends 2027-01-01 | — | — | — | — | Dead |
| Bing Search API | API | retired Aug 2025 | — | — | — | — | Dead. Bing HTML gives junk results to scripts |
| Yandex Search API | API | Yandex Cloud account, ~480 ₽/1,000 | yes | RU | yes | — | Not run. HTML endpoint: captcha |
| Naver Search API | API | Naver developer account, about 25,000/day free (sources conflict) | sort by date | KR | — | — | Not run. Naver HTML gave 200 with results |
| Kagi API | API | paid, $12/1,000 | — | — | — | — | Not run |
| Baidu / Sogou / Yahoo JP HTML | — | — | — | — | — | — | Captcha / captcha / 403 |
| trafilatura 2.4.0 | 1 | none | — | — | — | — | Got 6.2 KB of clean Markdown from a Wayback `id_` copy in 7 s |
| Playwright 1.66.1 (PyPI) | 1 + 3 (Chromium download, ~300 MB) | none | — | — | — | — | Rendered archive.org in 6 s. Not used on Cloudflare challenges (rules) |
| Wayback CDX | HTTP | none | from/to | — | prefix match | — | Works, but needs edge handling (section 4) |
| ultimate-sitemap-parser | 1 | none | — | — | — | — | 0 URLs: Fandom 403, forums 406 |
| Fandom MediaWiki api.php | HTTP | none | — | — | — | — | Works (follow the 301) even when the HTML pages give a Cloudflare challenge |

### 2. Recommendation

**Baseline (zero keys):**

- WebSearch for general English discovery.
  Use `allowed_domains` in place of `site:` lists.
- WebFetch first for reading pages.
- A small plugin script over ddgs that names its backends explicitly (`yahoo` for text, `duckduckgo,yahoo` for news) as a second index and for news.
  The script reports which engines answered.
- Wayback CDX plus trafilatura for blocked or dead pages.
- The site's own API (MediaWiki api.php, Reddit .json if it allows it) for site mapping.

This gives no real regional search and no arbitrary date windows.
These are the two real gaps.

**Optional upgrade A (no key, more setup):** SearXNG as a local process installed with uv.
It is the only zero-key path that gave arbitrary date windows (Google `before:/after:` through google cse), regional engines (Yandex, Yahoo JP), a video category and a files category.
Setup is about 1 minute plus a 10-line settings.yml.

**Optional upgrade B (one key):** Tavily (no card) for start/end date and domain filters, map and crawl.
Or Serper (2,500 free queries) for Google with `gl`/`hl`/`tbs`.
Brave API needs a card.

### 3. Verdicts

**SearXNG.**
It is still the strongest zero-key tool, and Docker is not necessary.
In about 1 minute (clone 23 s, `uv pip install` 12 s, 176 MB) it ran as `python -m searx.webapp` with json enabled, limiter off and valkey off.
That is a local server (level 6 in effect), not a level-1 tool.
It needs git and a process that stays alive (start/stop/port handling).
Public instances are not an option: 0 of 12 gave JSON.

Upstream now disables google, bing and yahoo by default.
They work only because of "google cse", and that is a scraper that can break.

A VPN per region is not necessary for Yandex and Yahoo JP results.

My verdict: keep it as an optional upgrade, started by a script and not by Docker.
It is not a good baseline because of the server process.

**ddgs.**
It is not a SearXNG replacement now.
From this IP it gave one working index (Yahoo/Bing) and no video search.
Each `auto` query sends about 8 requests to blocked engines.

**Tavily.**
It has no free zero-key replacement for its date and domain filters.
Its other functions have partial replacements:

- extract: WebFetch, then a Wayback copy with trafilatura (jina did not get past Cloudflare).
- map: Wayback CDX prefix queries, or the MediaWiki API (sitemaps were blocked).
- crawl: a small script.

Keep Tavily as an optional key.
The free tier (1,000 credits, no card) is enough for occasional use.

### 4. Script or prose

**Script (edge cases found):**

- **ddgs wrapper.**
  - A disabled or unknown backend (`google`, `bing`, `yandex`) logs a warning and falls back to `auto` without an error.
    The earlier run's test was wrong because of this: four "backends" gave the same results.
  - `auto` queries all engines.
  - Custom date ranges are dropped without an error.
  - Brave URLs are relative `/go/v1/`.
  - Bing returns wrong but valid-looking results.
  - Yahoo returns 0 for Japanese and Korean and sometimes gives HTTP 500.
  - The script must name its backends, report which engines answered, and remove junk results.
- **Wayback CDX lookup.**
  - The `available` endpoint returned nothing for a URL with parentheses, but CDX with a wildcard found it.
  - Wiki pages are renamed (the title had `;_1977-1990` added).
  - The same page appears with and without `www`, with `:80`, and in encoded and unencoded forms.
  - Use `id_` for raw HTML and `collapse=urlkey`.
- **SearXNG launcher (if used).**
  - Settings needs: secret key, `formats: [html, json]`, `valkey.url: false`, `limiter: false`.
  - Wikipedia and Wikidata engines need `contact_url`.
  - An `engines=` value for a suspended engine falls back to the default engines without an error.
    Check `engines` in each result and read `unresponsive_engines`.
- **Page reader.**
  - Detect a challenge page ("Just a moment...", Anubis, DDG 202, Yandex showcaptcha, Baidu bioc) and treat it as a block, not as content.
  - Then go to Wayback plus trafilatura.

**Prose only:** engine choice per region, operator support per engine, WebSearch limits (no dates, US only, 200 a session), use of the Fandom api.php, respect for blocks.

**Note for the maintainer:** forums.lostmediawiki.com robots.txt blocks ClaudeBot, Claude-Web and anthropic-ai by name. lostmediawiki.com and lostmedia.fandom.com HTML pages give a Cloudflare challenge.
This is a policy decision for the plugin.

### 5. Not tested, and confidence

Not tested:

- The paid and keyed APIs (Tavily, Brave, Exa, Serper, Yandex, Naver, Kagi).
  Their figures come from vendor pages or web search.
  Naver's quota sources conflict, and Serper's expiry is not confirmed.
- A full crawler.
- Playwright on challenge pages.
  The rules forbid it.
- Other IPs.
  This IP can be flagged from the earlier run: DDG and Brave blocks can be IP-specific, so the ddgs results can be better on other machines.
- Rate limits over a full session (more than 30 queries).
- Korean and Chinese regional results in depth: Baidu failed, Naver was weak.

Confidence:

- High for the WebSearch/WebFetch behaviour, ddgs defects, SearXNG no-Docker setup and public-instance results.
- Medium for engine availability over time, because scrapers change monthly.
- Medium-low for the API quotas.
