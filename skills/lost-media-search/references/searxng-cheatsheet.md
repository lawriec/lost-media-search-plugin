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

### Query Suggestions

SearXNG returns query suggestions alongside results — alternative search terms that upstream
engines recommend. These are especially valuable for lost media research because they surface
related terms, variant spellings, and community-specific vocabulary you may not have thought
of. For non-English searches, suggestions come back in the target language, providing leads
into how native speakers discuss the topic.

Check the suggestions in every response and use promising ones as follow-up queries.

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

## Quick Decision: Which Engine/Category for What?

| Situation | SearXNG Invocation |
|-----------|-------------------|
| General first search | `searxng_search(query: "...")` (all default engines) |
| Google returned nothing useful | `searxng_search(query: "...", engines: ["bing", "brave", "mojeek"])` |
| Need Google operators specifically | `searxng_search(query: "... site:... filetype:...", engines: ["google"])` |
| Bing-only operators (contains:, feed:) | `searxng_search(query: "... contains:mp4", engines: ["bing"])` |
| Korean content | `searxng_search(query: "...", engines: ["naver"], language: "ko")` |
| Chinese content | `searxng_search(query: "...", engines: ["baidu"], language: "zh")` |
| Japanese content | `searxng_search(query: "...", engines: ["yahoo"], language: "ja")` |
| Identifying a person from a screenshot | Yandex Images (use Selenium — best facial recognition, not available via SearXNG text search) |
| Academic/research papers | `searxng_search(query: "...", categories: ["science"])` |
| Historical newspapers | Elephind → Newspapers.com → Chronicling America |
| Books and publications | Google Books (via Selenium) or `searxng_search(query: "...", categories: ["science"])` |
| Torrents / file downloads | `searxng_search(query: "...", categories: ["files"])` |
| Video platforms | `searxng_search(query: "...", categories: ["videos"])` |
| Music platforms | `searxng_search(query: "...", categories: ["music"])` |
| Social media / forums | `searxng_search(query: "...", categories: ["social_media"])` |
| News articles | `searxng_search(query: "...", categories: ["news"])` |
| Recent results only | `searxng_search(query: "...", time_range: "month")` |
