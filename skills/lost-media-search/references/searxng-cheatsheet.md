# SearXNG Search Cheatsheet — Operators, Engines & Recipes

Practical reference for using `searxng_search` effectively. Covers search operators for
Google, Bing, and DuckDuckGo, SearXNG-specific syntax, and ready-to-use search recipes
for lost media research.

**Key concept**: `searxng_search` passes your query verbatim to each engine. Engine-native
operators (like Google's `site:` or Bing's `contains:`) work when that engine is in the
query. Use the `engines` parameter to target specific engines, or `categories` to search
across video, file, science, music, social media, or news engines.

---

## SearXNG-Specific Features

### Engine Selection

Target specific engines with the `engines` parameter:

```
searxng_search(query: "lost cartoon", engines: ["google", "bing", "brave"])
```

Omit `engines` to use all default-enabled engines (broadest coverage).

### Category Selection

Search by content type with `categories`:

```
searxng_search(query: "rare VHS rip", categories: ["files"])
searxng_search(query: "deleted broadcast", categories: ["videos"])
searxng_search(query: "media preservation", categories: ["science"])
searxng_search(query: "lost media discussion", categories: ["social_media"])
searxng_search(query: "unreleased album", categories: ["music"])
```

Available categories: `general`, `images`, `videos`, `news`, `music`, `files`,
`social_media`, `science`, `it`, `map`.

### Language Filtering

```
searxng_search(query: "幻のアニメ", language: "ja")
searxng_search(query: "série perdue", language: "fr")
```

### Time Filtering

```
searxng_search(query: "found lost media", time_range: "month")
```

Options: `day`, `month`, `year`.

### Engine Attribution

Results include which engine(s) found each result in the `engines` field. This tells you
whether a result came from Google, Bing, Brave, etc. — useful for assessing reliability
and for follow-up searches on the same engine.

### Query Suggestions — Mine Them

SearXNG returns a `suggestions` array alongside results — alternative search terms that
upstream engines recommend. Treat this as a first-class source of leads, not an afterthought.

**Why they matter**: suggestions are community vocabulary. Engines derive them from what real
users actually typed next, so they surface variant spellings, community-specific terminology,
alternate romanizations, nicknames, and topic adjacencies you would not have guessed. For
non-English queries the suggestions come back in the target language — this is often the
fastest way to bootstrap the correct native vocabulary for a piece of media.

**The mining loop**:

1. Run the initial search.
2. Read both the results *and* the `suggestions` array.
3. Pick the 2–3 suggestions that look genuinely adjacent to the target (not obvious spell
   corrections, not unrelated tangents).
4. Run each as a follow-up search.
5. Stop when a round returns no new unique suggestions, or when suggestions start drifting
   off-topic.

**Anti-pattern**: running every suggestion blindly. That burns queries and pollutes your
working set. Filter first — a suggestion is worth chasing when it contains a new proper
noun, a new keyword, or a new language/romanization.

**Anti-pattern**: ignoring suggestions on English searches because "I already know the
words." Community vocabulary (e.g. "proto-version", "unaired pilot", "rough cut", "in-betweens")
is exactly the kind of thing suggestions surface.

---

## Engine Strategy

Picking engines is not just reactive ("Google returned nothing, try something else"). It is
proactive — different engines have different indexes, different rate-limit behaviours, and
different operator support. Choose the engine *before* you run the query.

### The rate-limit reality

Google is the strongest general index but rate-limits aggressively during intensive research
sessions. After a few dozen queries in a short window you will start hitting CAPTCHAs,
degraded results, or empty responses through SearXNG. During a deep investigation this is a
real constraint.

Practical rule: **reserve Google for queries that genuinely need Google-only operators**
(`before:`/`after:`, `intitle:`, `allintext:`, `source:`, certain `site:` edge cases) or for
the first search of a session where you want the strongest index. For general discovery and
especially for fan-out phases, default to Brave + Bing + Mojeek. You will do an entire
afternoon of research on those engines without being blocked.

Brave, Mojeek, and DuckDuckGo all run their own independent indexes (not Google scrapers).
What Google misses, they often have — especially older content, privacy-respecting sites,
and independent forums.

### Operator availability

Not every operator works on every engine. Pair the operator to the engine:

| Operator class | Use with |
|---|---|
| `"phrase"`, `-word`, `site:`, `filetype:` | Any of `google`, `bing`, `brave`, `duckduckgo` |
| `before:` / `after:` (index date) | `google` only |
| `intitle:` / `allintitle:` / `intext:` | `google` reliably; others inconsistent |
| `contains:`, `feed:`, `ip:`, `language:`, `prefer:` | `bing` only |
| `inurl:`, `allinurl:` | `google` (reliable), `bing` (partial) |
| `OR` / `\|` | `google`, `bing`; uneven on others |

If your query depends on one of these, put only the supporting engine in the `engines`
parameter. If it doesn't, use the discovery stack below.

### Default engine stacks

Keep these in mind as named presets so you pick one explicitly per search:

- **`discovery_stack`** — `["brave", "bing", "mojeek"]`. The workhorse for general searching
  during intensive sessions. No Google rate-limiting exposure. Three independent indexes
  blended.
- **`google_operator_stack`** — `["google"]`. Use when the query contains `before:`,
  `after:`, `intitle:`, `allintext:`, `source:`, or relies on Google's specific `site:`
  behaviour. Expect rate limits — use sparingly and deliberately.
- **`bing_operator_stack`** — `["bing"]`. Use only when the query contains `contains:`,
  `feed:`, `ip:`, `language:`, or `prefer:`.
- **`deep_index_stack`** — `["google", "bing", "brave", "mojeek", "duckduckgo"]`. Widest
  possible coverage. Use when a first pass came back empty and you want to be absolutely
  sure an English-language result isn't hiding in some index.
- **`jp_stack`** — `["yahoo"]` + `language: "ja"`. Yahoo Japan uses a different index than
  Google and dominates Japanese search.
- **`kr_stack`** — `["naver"]` + `language: "ko"`. Naver is the dominant Korean search
  engine by a wide margin; Google is far behind in Korea.
- **`zh_stack`** — `["baidu"]` + `language: "zh"`. Baidu is the dominant Chinese engine.
  Google is blocked in mainland China, so almost all Chinese-language community content
  indexes through Baidu.
- **`ru_stack`** — `["yandex"]` (where enabled). Yandex indexes Russian-language forums,
  VK posts, and Cyrillic content that Google under-indexes. VK content in particular often
  survives on Yandex long after Google drops it.

Pick the stack as an explicit decision, not an accident of defaulting.

---

## Region & VPN Strategy

The `mcp-searxng` server supports routing searches through SearXNG instances that sit behind
VPN exits in different countries. When multi-region mode is configured, every `searxng_search`
call can take a `region` parameter (e.g. `region: "jp"`) that determines which country's
exit IP the upstream search engines see.

### Why region matters

Google and Bing both geo-filter results hard. The same query from a US exit, a UK exit, and
a Japanese exit will return substantively different result sets — different local forums,
different broadcaster references, different fan communities, different archived copies.
This isn't a small effect; for regional media it is often the difference between finding a
lead and finding nothing.

Concrete cases where region pays off:

- **Japanese lost media** — Japanese VPN exit surfaces 2ch/5ch threads, Nico discussions,
  Yahoo Japan Chiebukuro (answers), and regional broadcaster pages that are effectively
  invisible from a US IP.
- **Korean lost media** — Korean exit surfaces Naver cafés, Daum discussions, and tvN/MBC/KBS
  references that don't show up elsewhere.
- **Chinese lost media** — Chinese exit surfaces Baidu Tieba threads, Bilibili discussion
  pages, and Weibo references that are throttled or dropped from US searches.
- **UK/European broadcast media** — UK exit returns BBC archive references, Radio Times
  archive material, and Digital Spy forum threads that Google geo-filters out elsewhere.
- **Russian/CIS content** — Russian exit returns Yandex results, VK references, and Rutube
  pages that are harder to reach otherwise.

### How to use it

At the start of any investigation with a regional angle, call once:

```
searxng_vpn_regions()
```

The response lists configured regions (e.g. `{"uk": "http://localhost:8081", "jp": "http://localhost:8082"}`).
If the response is empty or the tool is not exposed, multi-region is not configured — fall
back to `language` and regional engines without `region`.

If regions are configured, pass the region with the matching engine stack and language:

```
searxng_search(query: "幻のアニメ タイトル", engines: ["yahoo"], language: "ja", region: "jp")
searxng_search(query: "잃어버린 방송",      engines: ["naver"], language: "ko", region: "kr")
searxng_search(query: "失落的节目",         engines: ["baidu"], language: "zh", region: "cn")
searxng_search(query: '"BBC archive" "lost episode"', engines: ["google"],    region: "uk")
```

### When to skip region

- The media has no regional angle (e.g. pure US internet content).
- Multi-region isn't configured (`searxng_vpn_regions` empty or unavailable).
- You are running a large fan-out and don't want the extra dimension — pick the single
  best-matching region rather than crossing region with every other axis.

For users who don't yet have multi-region configured, the setup is documented in the
[mcp-searxng VPN docs](https://github.com/lawriec/mcp-searxng#choosing-vpn-exit-region).

---

## Google Operators (use with `engines: ["google"]`)

These operators work when Google is in the engine list. They are passed through to Google
verbatim by SearXNG.

### Core Operators

| Operator | What It Does | Example |
|----------|-------------|---------|
| `"phrase"` | Exact match — forces this exact string | `"The Magic Door" "1978"` |
| `OR` or `\|` | Match either term | `"lost episode" OR "missing episode"` |
| `-word` | Exclude results containing this word | `"lost media" -anime -reddit` |
| `*` | Wildcard — matches any word(s) | `"the * show" 1980s cartoon` |
| `( )` | Group operators | `("lost episode" OR "missing episode") 1970s` |
| `#..#` | Numeric range | `"TV special" 1975..1985` |

### Site & URL Operators

| Operator | What It Does | Example |
|----------|-------------|---------|
| `site:` | Restrict to domain/subdomain | `site:archive.org "lost cartoon"` |
| `-site:` | Exclude a domain | `"old commercial" -site:pinterest.com` |
| `inurl:` | Word must appear in URL | `inurl:archive "1970s broadcast"` |
| `allinurl:` | All words must appear in URL | `allinurl:lost media wiki` |

### Content Operators

| Operator | What It Does | Example |
|----------|-------------|---------|
| `intitle:` | Word in page title | `intitle:"lost episode" television` |
| `allintitle:` | All words in page title | `allintitle:lost cartoon 1980s` |
| `intext:` | Word in page body text | `intext:"broadcast date" "lost special"` |
| `allintext:` | All words in body text | `allintext:restored digitized archive film` |
| `filetype:` or `ext:` | Search for file type | `filetype:pdf "TV preservation"` |

### Date Operators

| Operator | What It Does | Example |
|----------|-------------|---------|
| `before:YYYY-MM-DD` | Results indexed before date | `"puppet show" before:2000-01-01` |
| `after:YYYY-MM-DD` | Results indexed after date | `"restoration project" after:2020-01-01` |

**Note**: These filter by *index date*, not content date. A 1960s newspaper article digitized
in 2015 would be found with `after:2015`, not `after:1960`.

### Other Google Operators

| Operator | What It Does | Reliability |
|----------|-------------|-------------|
| `source:` | Results from specific news source (Google News only) | `source:bbc "archive footage"` |
| `define:` | Dictionary definition | Works but rarely useful for lost media |

### Deprecated — DO NOT USE

| Operator | Removed | Notes |
|----------|---------|-------|
| `AROUND(X)` | 2023 | Non-functional — behaves like regular AND |
| `cache:` | 2024 | Use Wayback Machine instead |
| `~` (tilde) | 2013 | Synonym matching |
| `+` (plus) | 2011 | Force exact word |
| `link:` | 2017 | Find pages linking to a site |

---

## Google Limitations & Gotchas

### The 32-Word Query Limit

Google effectively processes ~32 words per query. Words beyond this are silently ignored.

**Workaround**: Put the most specific/important terms first. Remove filler words. Run
multiple focused searches rather than one giant query.

### Silent Query Rewriting

Google will, without telling you:

- **Correct spelling** — `Squarepants` might match `Square Pants`
- **Expand synonyms** — `film` might also match `movie`
- **Drop stop words** — `the`, `a`, `in`, `on` may be ignored
- **Pluralize/singularize** — `episode` might match `episodes`

**Workaround**: Use `"exact quotes"` for any term that must be exact. Use `intext:"exact term"`
for critical words.

### Geolocation Effects

Google returns different results by region. For lost media from a specific region, use
SearXNG's `language` parameter or target a regional engine (Yahoo for Japanese content,
Naver for Korean, Baidu for Chinese).

---

## Bing Operators (use with `engines: ["bing"]`)

| Operator | What It Does | Notes |
|----------|-------------|-------|
| `"phrase"` | Exact match | Same as Google |
| `-word` | Exclude | Same as Google |
| `site:` | Domain restriction | Same as Google |
| `filetype:` | File type | Same as Google |
| `contains:` | Page must contain specific file type | **Bing-only** |
| `feed:` | Search RSS/XML feeds | **Bing-only** — useful for finding abandoned blog feeds |
| `ip:` | Find sites on specific IP | **Bing-only** |
| `language:` | Results in specific language | **Bing-only** |
| `prefer:` | Prefer certain domains | **Bing-only** |

**Why use Bing**: Different index from Google. Often better for document searches (PDFs,
archived documents). Sometimes surfaces older content Google has deprioritized.

---

## DuckDuckGo Operators (use with `engines: ["duckduckgo"]`)

| Operator | What It Does |
|----------|-------------|
| `"phrase"` | Exact match |
| `-word` | Exclude |
| `site:` | Domain restriction |
| `filetype:` | File type |
| `intitle:` | Word in title |

**Why use DuckDuckGo**: No personalization bubble — everyone gets the same results. Less
aggressive content filtering.

---

## Google Tools (manual, via Selenium)

These features require a browser and cannot be used via `searxng_search`. Use Selenium
if you need them:

- **Verbatim Mode** — Search → Tools → All Results → Verbatim. Disables spell correction
  and synonym expansion. Essential when Google rewrites your query.
- **Custom Date Range** — Search → Tools → Any Time → Custom Range. More precise than
  `before:`/`after:`.
- **Image Search Filters** — Size, color, type, time, usage rights.
- **Google Alerts** — google.com/alerts. Persistent monitoring for search terms.
- **Google Books** — books.google.com. Extra operators: `inauthor:`, `intitle:`, `inpublisher:`.
- **Google Scholar** — scholar.google.com. Academic papers, theses. Also accessible via
  `searxng_search(categories: ["science"])`.

---

## Search Recipes for Lost Media

Each recipe shows the raw query and the `searxng_search` invocation.

### Find Contemporary Coverage of Old Media

```
searxng_search(
  query: '"show title" after:1975-01-01 before:1976-12-31 site:newspapers.com',
  engines: ["google"]
)
```

### Find Physical Copies in Libraries

```
searxng_search(
  query: '"exact title" site:worldcat.org',
  engines: ["google", "bing"]
)
```

### Find Fan Sites Archived on Wayback Machine

```
searxng_search(
  query: '"show title" (site:angelfire.com OR site:geocities.ws OR site:tripod.com)',
  engines: ["google"]
)
```

Then check Wayback Machine for archived versions of any results.

### Find Open Cloud Storage Uploads

```
searxng_search(
  query: '"title" site:drive.google.com',
  engines: ["google"]
)
```

Also try `site:dropbox.com` and `site:mega.nz`.

### Find Discussions Excluding Major Platforms

```
searxng_search(
  query: '"lost media title" -site:reddit.com -site:twitter.com -site:youtube.com -site:pinterest.com',
  engines: ["google", "bing", "brave"]
)
```

### Find Specific File Types

```
searxng_search(
  query: '"title" filetype:mp4 OR filetype:avi OR filetype:mkv',
  engines: ["google"]
)
```

Or use the files category for torrent/file host searches:

```
searxng_search(query: "title", categories: ["files"])
```

### Find Information About a Person Connected to Lost Media

```
searxng_search(
  query: '"person name" (resume OR CV OR "worked on" OR credits) filetype:pdf',
  engines: ["google", "bing"]
)
```

### Find Auction Listings (Active & Expired)

```
searxng_search(
  query: '"title" (site:ebay.com OR site:catawiki.com OR site:invaluable.com)',
  engines: ["google", "bing"]
)
```

### Find Contemporaneous Social Media Reactions

```
searxng_search(
  query: '"song title" OR "show title" site:twitter.com after:2016-05-14 before:2016-05-17',
  engines: ["google"]
)
```

### Exclude Modern Remakes/Reboots

```
searxng_search(
  query: '"title" -reboot -remake -"new series" before:2010-01-01',
  engines: ["google"]
)
```

### Search for Error-Prone OCR Content

Old newspaper OCR frequently misreads characters. Try phonetic variations:

```
searxng_search(query: '"show titIe"', engines: ["google"])
searxng_search(query: '"show tit1e"', engines: ["google"])
```

### Search Torrents and File Hosts

```
searxng_search(query: "rare anime title", categories: ["files"])
```

Searches Anna's Archive, 1337x, Nyaa, Piratebay, KickassTorrents.

### Search Video Platforms

```
searxng_search(query: "deleted broadcast 1990s", categories: ["videos"])
```

Searches YouTube, PeerTube, Dailymotion, Niconico, Bilibili, Rumble.

### Search Academic Sources

```
searxng_search(query: "television preservation archival digitization", categories: ["science"])
```

Searches arXiv, Google Scholar, Crossref, Semantic Scholar, PubMed.

---

## Parallel Fan-Out Recipes

SearXNG's real power shows when you run multiple searches in parallel along different axes
of variation. This is the signature technique for intensive lost media work: dispatch a
small batch of subagents, each running `searxng_search` with one axis varied, and merge the
results. It exploits the fact that SearXNG queries are cheap, independent, and return
structured results with engine attribution and suggestions.

### When to fan out

- A first pass did not surface the media and you need wider coverage.
- The media spans multiple content types (video + forum discussion + archived fan site).
- The media has a clear regional or linguistic angle and you want coverage in multiple
  languages simultaneously.
- You are stuck on terminology and want to mine suggestions from many parallel searches.

### When NOT to fan out

- A targeted single query is still returning fresh leads — keep going narrow.
- You are on the very first search of an investigation — do one deliberate query first,
  read the results, then decide if fan-out is warranted.
- You already fanned out once on this layer — fanning out again on the same layer without
  new information is usually wasted effort.

**Budget**: 3–5 subagents per fan-out is the sweet spot. Fewer loses the parallelism
benefit. More wastes context and rarely surfaces anything the first 5 didn't.

### Merge rule

Each subagent should return, in a compact form:

- **Top unique URLs** with engine attribution (which engine found each).
- **The `suggestions` array** from its search response.
- **Any notable dead ends** (e.g. "all results were modern reboot references, not the
  original").

The dispatching agent merges results by URL, deduplicates, and queues the most promising
unique suggestions as follow-up queries.

### Axis 1 — Engine-set fan-out

Four subagents, same query, different engine stacks. Best for when you suspect engine-index
variance is hiding a result.

```
Agent A: searxng_search(query: Q, engines: ["google"])                    # operator-rich
Agent B: searxng_search(query: Q, engines: ["brave", "mojeek"])           # independent indexes
Agent C: searxng_search(query: Q, engines: ["bing"])                      # MS index + Bing-only operators
Agent D: searxng_search(query: Q, engines: ["duckduckgo", "startpage"])   # privacy-bubble-free
```

### Axis 2 — Category fan-out

Four subagents, same query, different content categories. Best for when the media type is
ambiguous or you want simultaneous coverage across video/file/forum/academic.

```
Agent A: searxng_search(query: Q)                                 # general web
Agent B: searxng_search(query: Q, categories: ["videos"])         # YT + Bilibili + Nico + PeerTube + Dailymotion + Rumble
Agent C: searxng_search(query: Q, categories: ["files"])          # Anna's Archive + 1337x + Nyaa + Piratebay
Agent D: searxng_search(query: Q, categories: ["social_media"])   # Reddit + Mastodon + Lemmy
```

Extend with `categories: ["science"]`, `["news"]`, or `["music"]` when the media type
indicates.

### Axis 3 — Region fan-out

Three subagents, same query, different VPN regions. Best for media with unclear regional
provenance, or when you want parallel coverage of Asian/European/Americas communities.

```
Agent A: searxng_search(query: Q, region: "jp", engines: ["yahoo"], language: "ja")
Agent B: searxng_search(query: Q, region: "kr", engines: ["naver"], language: "ko")
Agent C: searxng_search(query: Q, region: "uk", engines: ["google"])
```

Requires `searxng_vpn_regions()` to have returned configured regions. Skip regions that
aren't configured rather than erroring.

### Axis 4 — Language fan-out

Three subagents, same concept, different languages/romanizations. Best when you know the
media is foreign but the title has multiple written forms (kanji/hiragana/romaji, Hangul/
romanization, simplified/traditional Chinese, Cyrillic/transliteration).

```
Agent A: searxng_search(query: "幻のアニメ タイトル",   engines: ["yahoo"], language: "ja")
Agent B: searxng_search(query: "maboroshi no anime title", engines: ["google", "brave"])
Agent C: searxng_search(query: '"english approximation"',  engines: ["google", "brave"])
```

### Axis 5 — Temporal fan-out

Two subagents, same query, different time windows. Best for distinguishing historical
discussion from recent rediscovery.

```
Agent A: searxng_search(query: Q)                           # no time filter — all history
Agent B: searxng_search(query: Q, time_range: "year")       # recent year only
```

If a lead appears in Agent B but not Agent A, that indicates a recent find or recent
community post — follow it up, someone else may be working the same problem.

### Combining axes

You can cross two axes for deeper fan-out — e.g. category × engine-set. Don't go past two
axes; the result set gets unmanageable and the context cost outweighs the signal. If you
need a third dimension, run a second fan-out batch after synthesizing the first.

---

## Quick Decision: Which Engine/Category for What?

| Situation | SearXNG Invocation |
|-----------|-------------------|
| First deliberate search of a session | `searxng_search(query: "...")` (all default engines) |
| Intensive discovery (avoiding Google rate-limits) | `searxng_search(query: "...", engines: ["brave", "bing", "mojeek"])` — the `discovery_stack` |
| Need Google-only operators (`before:`/`after:`/`intitle:`) | `searxng_search(query: "... before:...", engines: ["google"])` |
| Stuck — want widest possible English coverage | `searxng_search(query: "...", engines: ["google","bing","brave","mojeek","duckduckgo"])` — the `deep_index_stack` |
| Bing-only operators (`contains:`, `feed:`) | `searxng_search(query: "... contains:mp4", engines: ["bing"])` |
| Japanese content | `searxng_search(query: "...", engines: ["yahoo"], language: "ja", region: "jp")` |
| Korean content | `searxng_search(query: "...", engines: ["naver"], language: "ko", region: "kr")` |
| Chinese content | `searxng_search(query: "...", engines: ["baidu"], language: "zh", region: "cn")` |
| Russian / CIS content | `searxng_search(query: "...", engines: ["yandex"], language: "ru")` |
| UK / BBC archive content | `searxng_search(query: "...", region: "uk")` |
| Check if multi-region VPN is configured | `searxng_vpn_regions()` once at session start |
| Check what engines are available | `searxng_engines()` once at session start |
| Parallel fan-out — stuck after initial pass | Dispatch 3–5 subagents across engine / category / region axes (see Parallel Fan-Out Recipes) |
| Academic/research papers | `searxng_search(query: "...", categories: ["science"])` |
| Historical newspapers | Elephind → Newspapers.com → Chronicling America |
| Books and publications | Google Books (via Selenium) or `searxng_search(query: "...", categories: ["science"])` |
| Torrents / file downloads | `searxng_search(query: "...", categories: ["files"])` |
| Video platforms | `searxng_search(query: "...", categories: ["videos"])` |
| Music platforms | `searxng_search(query: "...", categories: ["music"])` |
| Social media / forums | `searxng_search(query: "...", categories: ["social_media"])` |
| News articles | `searxng_search(query: "...", categories: ["news"])` |
| Recent results only | `searxng_search(query: "...", time_range: "month")` |
