# Google & Search Engine Cheatsheet

A quick-reference for every search operator and technique relevant to lost media research.
Covers Google, Bing, Yandex, and DuckDuckGo.

---

## Google Operators — Complete Working Set (2026)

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
| `related:` | Find similar sites | `related:archive.org` (unreliable) |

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
in 2015 would be found with `after:2015`, not `after:1960`. Use the Tools date filter for more
precise control.

### Other Operators

| Operator | What It Does | Reliability |
|----------|-------------|-------------|
| `AROUND(X)` | Two terms within X words of each other: `"film" AROUND(5) "missing reel"` | Largely non-functional as of 2023 — behaves identically to regular AND. Treat as removed |
| `cache:` | Google's cached copy of a page | **Removed 2024** — no longer functional. Use Wayback Machine instead |
| `define:` | Dictionary definition | Works but rarely useful for lost media |
| `source:` | Results from specific news source (Google News only) | `source:bbc "archive footage"` |

### Deprecated — DO NOT USE

These no longer work:

| Operator | Removed | What It Did |
|----------|---------|-------------|
| `~` (tilde) | 2013 | Synonym matching |
| `+` (plus) | 2011 | Force exact word |
| `link:` | 2017 | Find pages linking to a site |
| `info:` / `id:` | 2017 | Page information |
| `inpostauthor:` | 2011 | Blog search by author |

---

## Google Tools & Features Beyond Operators

### Verbatim Mode

**Access**: Search → Tools → All Results → Verbatim

Disables Google's "helpful" automatic behaviors: spell correction, synonym expansion, related
term substitution, and personalization. **Essential for lost media** — without it, Google may
silently change your query. A search for `"Doraemon '73"` might get rewritten to match modern
Doraemon content.

### Custom Date Range

**Access**: Search → Tools → Any Time → Custom Range

More precise than `before:`/`after:` operators. Set exact start and end dates. Use this to
find **contemporary coverage** — searching the date range when media originally aired/released
finds reviews, TV listings, and ads written at the time.

### Google Image Search Filters

**Access**: Images → Tools

- **Size**: Large, Medium, Icon (or exact dimensions)
- **Color**: Filter by dominant color, or black & white
- **Type**: Photo, Clip art, Line drawing, Animated
- **Time**: Past 24 hours, week, month, year, custom range
- **Usage rights**: Creative Commons and other licenses

**For lost media**: Filter by black & white for pre-color era content. Use "Large" to find
highest-resolution versions of stills. Reverse image search (camera icon) to find the source
of screenshots.

### Google Alerts

**URL**: google.com/alerts

Set up persistent monitoring for search terms. Get email notifications when new results
appear. **Set alerts for**:

- The media title
- Creator names
- Key descriptive phrases
- "found" + media title (to catch discovery announcements)

Invaluable for long-running searches — you can't search every day, but alerts can.

### Google Books Search (books.google.com)

Additional operators in Google Books:

- `inauthor:` — search by author name
- `intitle:` — search book titles
- `inpublisher:` — search by publisher

**Filters**: Full preview / Snippet view / All books, date range, category. Even snippet-view
results confirm a book contains your search term and show context — use this to identify
books, then get them via WorldCat/ILL.

### Google Scholar (scholar.google.com)

Searches academic papers, theses, and institutional publications. Useful for finding
formal research on media preservation, broadcast history, and archival projects. Filter
by year and cited-by count.

---

## Google Limitations & Gotchas

### The 32-Word Query Limit

Google effectively processes ~32 words per query. Words beyond this are silently ignored.

**Workaround**: Put the most specific/important terms first. Remove filler words (a, the, and).
Use operators instead of natural language. Run multiple focused searches rather than one
giant query.

### Silent Query Rewriting

Google will, without telling you:

- **Correct spelling** — `Squarepants` might match `Square Pants`
- **Expand synonyms** — `film` might also match `movie`
- **Drop stop words** — `the`, `a`, `in`, `on` may be ignored
- **Pluralize/singularize** — `episode` might match `episodes`
- **Expand dates** — `1950s` might match `1951`, `1952`, etc.

**Workaround**: Use `"exact quotes"` for any term that must be exact. Enable Verbatim mode.
Use `intext:"exact term"` for critical words.

### Things Google Cannot Find

- Content behind logins/paywalls (not indexed)
- Content blocked by robots.txt
- Pages only reachable through JavaScript rendering (many modern archive interfaces)
- Very recently created pages (not yet crawled)
- Content on the "dark web" (not indexed — and there are **no known instances** of lost media
  being found on the dark web)

### Geolocation Effects

Google.com, Google.co.uk, Google.co.jp etc. return different results. Content popular in one
country may not appear in another country's results. For lost media from a specific region,
search on that region's Google domain, or use the region's native search engine.

---

## Alternative Search Engines

Each engine indexes differently. **Always search at least 2–3 engines** — what one misses,
another may have.

### Bing (bing.com)

| Operator | What It Does | Notes |
|----------|-------------|-------|
| `"phrase"` | Exact match | Same as Google |
| `-word` | Exclude | Same as Google |
| `site:` | Domain restriction | Same as Google |
| `filetype:` | File type | Same as Google |
| `contains:` | Page must contain specific file type | **Bing-only** |
| `feed:` | Search RSS/XML feeds | **Bing-only** — useful for finding abandoned blog feeds |
| `ip:` | Find sites on specific IP | **Bing-only** |
| `language:` | Results in specific language | **Bing-only** — more explicit than Google's language filter |
| `prefer:` | Prefer certain domains | **Bing-only** |

**Why use Bing**: Different index from Google. Often better for document searches (PDFs,
archived documents). Sometimes surfaces older content Google has deprioritized.

### Yandex (yandex.com)

Best for Russian/CIS content, but also indexes Western content independently.

- Standard operators: `"phrase"`, `site:`, `-word`
- **Strongest facial recognition** in reverse image search — Yandex Images is the best tool
  for identifying people in screenshots
- **Deep Eastern European indexing** — content from Russian, Ukrainian, Belarusian, Kazakh
  sites that Google may not index
- Indexes older web content that Google has dropped

**For lost media**: Essential when searching for Soviet-era media, Russian-language content,
or when trying to identify people in screenshots via reverse image search.

### DuckDuckGo (duckduckgo.com)

| Operator | What It Does |
|----------|-------------|
| `"phrase"` | Exact match |
| `-word` | Exclude |
| `site:` | Domain restriction |
| `filetype:` | File type |
| `intitle:` | Word in title |

**Bang commands** (unique to DuckDuckGo — instant redirects to other search engines):

- `!g` → Google
- `!b` → Bing
- `!w` → Wikipedia
- `!gh` → GitHub
- `!ia` → Internet Archive
- `!yt` → YouTube
- `!scholar` → Google Scholar

**Why use DuckDuckGo**: No personalization bubble — everyone gets the same results. Bang
commands make it a quick launcher for other engines. Less aggressive content filtering.

---

## Search Recipes for Lost Media

### Find Contemporary Coverage of Old Media

```
"show title" after:1975-01-01 before:1976-12-31 site:newspapers.com
```

Finds newspaper articles from when it originally aired.

### Find Physical Copies in Libraries

```
"exact title" site:worldcat.org
"exact title" (site:loc.gov OR site:bfi.org.uk OR site:nla.gov.au)
```

### Find Fan Sites Archived on Wayback Machine

```
"show title" (site:angelfire.com OR site:geocities.ws OR site:tripod.com OR site:homestead.com)
```

Then check Wayback Machine for archived versions of any results.

### Find Open Google Drive / Dropbox / MEGA Uploads

```
"title" site:drive.google.com
"title" site:dropbox.com
"title" site:mega.nz
```

People sometimes upload rare media to cloud storage with public links.

### Find Discussions Excluding Major Platforms

```
"lost media title" -site:reddit.com -site:twitter.com -site:youtube.com -site:pinterest.com -site:facebook.com
```

Surfaces niche forums, personal blogs, and obscure sites.

### Find Specific File Types

```
"title" filetype:mp4 OR filetype:avi OR filetype:mkv
"title" filetype:mp3 OR filetype:flac OR filetype:wav
"title" filetype:swf OR filetype:fla
"title" filetype:pdf (production notes, scripts, academic papers)
```

### Find Information About a Person Connected to Lost Media

```
"person name" (resume OR CV OR "worked on" OR credits) filetype:pdf
"person name" site:linkedin.com
"person name" site:imdb.com
```

### Find Auction Listings (Active & Expired)

```
"title" site:ebay.com
"title" (site:ebay.com OR site:catawiki.com OR site:invaluable.com)
"title" "VHS" OR "film reel" OR "16mm" OR "35mm" (auction OR "for sale" OR listing)
```

### Find Contemporaneous Social Media Reactions

When you know the approximate release or broadcast date, search for reactions people posted
in real time. These posts often contain direct links to content that has since been deleted,
or embedded media clips (photos, audio snippets, video clips) that survive on the social
platform even after the original source is gone.

```
"song title" OR "show title" site:twitter.com after:2016-05-14 before:2016-05-17
"artist name" site:instagram.com after:2016-05-14 before:2016-05-17
```

Narrow the date range to the same week as the known release/broadcast. Check Twitter/X,
Instagram, Facebook, and Tumblr. Follow any links in the posts — even dead links are worth
checking on the Wayback Machine.

### Exclude Modern Remakes/Reboots

```
"title" -reboot -remake -"new series" -2020 -2021 -2022 -2023 -2024 -2025 -2026 before:2010-01-01
```

### Search for Error-Prone OCR Content

Old newspaper OCR frequently misreads characters. Try phonetic variations:

```
"show titIe" (with capital I instead of l)
"show tit1e" (with 1 instead of l)
"sh0w title" (with 0 instead of o)
```

Also try searching with and without hyphens, spaces, and punctuation variations.

---

## Quick Decision: Which Engine for What?

| Situation | Best Engine |
|-----------|------------|
| General first search | Google (broadest index) |
| Google returned nothing useful | Bing (different index, better for docs) |
| Russian/Eastern European content | Yandex |
| Identifying a person from a screenshot | Yandex Images (best facial recognition) |
| Korean content | Naver (naver.com) |
| Chinese content | Baidu (baidu.com) |
| Japanese content | Yahoo Japan (yahoo.co.jp) |
| No personalization bias | DuckDuckGo |
| Jumping between engines quickly | DuckDuckGo (bang commands) |
| Academic/research papers | Google Scholar |
| Historical newspapers | Elephind → Newspapers.com → Chronicling America |
| Books and publications | Google Books → HathiTrust |
