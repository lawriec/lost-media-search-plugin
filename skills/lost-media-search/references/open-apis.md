# Open API Quick Reference

Many of the platforms listed in `platform-directory.md` have programmatic APIs that return
structured data (JSON or XML). **Always prefer an API over scraping a website** — it's more
responsible, more reliable, faster, and returns cleaner data. Only fall back to website
scraping (WebFetch, Selenium) when no API exists or the API doesn't expose what
you need.

Read this reference when you need structured metadata about a media item (release dates,
catalog numbers, creator info, authority records), when website scraping is blocked or slow,
or when you want to cross-reference identifiers across databases.

---

## Responsible API Use

These APIs are **public goods** maintained by libraries, nonprofits, and open-source
communities. Treat them with respect:

- **Set a descriptive User-Agent** on every request (e.g.,
  `lost-media-research/1.0 (contact@example.com)`). Many APIs rate-limit or block requests
  with generic or missing User-Agents.
- **Respect rate limits** — most open APIs allow 1 request per second or similar. Don't
  fire off parallel requests.
- **Cache results** in your investigation notes. If you've already looked up an ISBN or
  artist, don't query the API again — check your notes first.
- **Don't bulk-download.** These are for targeted lookups during research, not data
  harvesting.
- **Back off on errors.** If you get a 429 (Too Many Requests) or 503, wait before
  retrying. Don't hammer a failing endpoint.
- **Results don't need to be immediate.** It's fine to make one query, note the result in
  the investigation log, and continue with other research while you process it.
- **Prefer the simplest endpoint** that gets what you need. Don't pull full entity dumps
  when a simple search will do.

---

## How to Call These APIs

**Simple JSON APIs** (Wikipedia, Open Library, LOC, Chronicling America, HathiTrust, Google
Books, GND/lobid): Use **WebFetch** directly. These return clean JSON with simple GET
parameters.

**Complex APIs** (MusicBrainz, Gallica, National Diet Library, VIAF, Wikidata SPARQL): Use
the **helper scripts** in `scripts/`. They handle query syntax, rate limiting, XML parsing,
pagination, and response normalization automatically.

**Example — simple API via WebFetch:**

```
WebFetch: https://openlibrary.org/search.json?q=lost+television+archives&limit=5
```

**Example — complex API via script:**

```bash
uv run "$(find ~ -path '*/lost-media-search/scripts/query_musicbrainz.py' -type f 2>/dev/null | head -1)" chain "artist:radiohead AND recording:creep" --type recording --includes artists,releases
```

## Helper Scripts

For APIs with complex query languages, XML responses, or multi-step workflows, helper
scripts are available in `scripts/`. These handle rate limiting, pagination, response
parsing, and error recovery automatically.

| Script | APIs Covered | When to Use |
|--------|-------------|-------------|
| `query_musicbrainz.py` | MusicBrainz | Always — handles Lucene syntax, 1 req/sec rate limit, search-to-detail chaining |
| `query_gallica.py` | Gallica/BnF | Always — handles CQL queries, XML (SRU) parsing, IIIF manifests |
| `query_ndl.py` | National Diet Library Japan | Always — handles XML (Atom) parsing and Japanese encoding |
| `query_viaf.py` | VIAF | Always for detail/links — simple name search can also use WebFetch |
| `query_wikidata_sparql.py` | Wikidata SPARQL | Only for SPARQL queries — use WebFetch for simple entity lookups (`wbsearchentities`, `wbgetentities`) |
| `trace_authority.py` | VIAF + LOC + MusicBrainz + Wikidata + HathiTrust | Cross-referencing a creator across authority databases |

**Invocation pattern:**

```bash
uv run "$(find ~ -path '*/lost-media-search/scripts/<script_name>.py' -type f 2>/dev/null | head -1)" <args>
```

All scripts output JSON to stdout by default. Add `--format markdown` for human-readable
output. All respect rate limits and set proper User-Agent headers.

---

## Open APIs (No Key Required)

These APIs can be called directly during research without any registration or API keys.

### MusicBrainz

> **Use the helper script** (`query_musicbrainz.py`) instead of WebFetch — it handles
> Lucene query construction, the strict 1 req/sec rate limit, pagination, and
> search-to-detail chaining automatically.

Open music encyclopedia. The most comprehensive open database of music metadata.

- **Base URL:** `https://musicbrainz.org/ws/2/`
- **Rate limit:** 1 request per second (enforced). Set a User-Agent or you'll be blocked.
- **Format:** Append `?fmt=json` to any endpoint for JSON (default is XML).

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `recording?query={lucene}` | Recordings matching search | `recording?query=artist:beatles+AND+recording:"hey jude"&fmt=json` |
| `release?query={lucene}` | Releases (albums, singles) | `release?query=release:"abbey road"+AND+artist:beatles&fmt=json` |
| `artist?query={lucene}` | Artists | `artist?query=artist:"led zeppelin"&fmt=json` |
| `release-group?query={lucene}` | Release groups (album concepts) | `release-group?query=releasegroup:"dark side of the moon"&fmt=json` |
| `recording/{mbid}` | Full recording detail by MBID | `recording/b10bbbfc-cf9e-42e0-be17-e2c3e1d2600d?fmt=json&inc=releases+artists` |

**Use `inc=` parameter** to include related data: `artists`, `releases`, `recordings`,
`labels`, `release-groups`. Combine with `+`: `inc=artists+releases`.

**Linked to AcoustID** — audio fingerprint matches return MusicBrainz IDs.

### Wikidata

> **Simple lookups** (`wbsearchentities`, `wbgetentities`): Call directly via WebFetch.
> **SPARQL queries**: Use `query_wikidata_sparql.py` — it has pre-built templates for
> common lost media research patterns.

Structured knowledge base behind Wikipedia. Contains facts about virtually any notable
entity — films, TV shows, people, companies, songs, games.

- **Base URL:** `https://www.wikidata.org/w/api.php`
- **Rate limit:** Generous (no hard published limit, but be reasonable).
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `?action=wbsearchentities&search={term}&language=en&format=json` | Entity search results | `?action=wbsearchentities&search=lost+in+translation&language=en&format=json&type=item` |
| `?action=wbgetentities&ids={qid}&format=json` | Full entity data | `?action=wbgetentities&ids=Q200874&format=json` |
| `?action=wbgetentities&ids={qid}&props=claims&format=json` | Just the structured claims/properties | Useful for extracting specific facts |

**Key properties for lost media research:**

- `P577` — publication date
- `P495` — country of origin
- `P272` — production company
- `P57` — director
- `P175` — performer
- `P136` — genre
- `P1476` — title
- `P345` — IMDb ID
- `P646` — Freebase ID
- `P1566` — GeoNames ID

**SPARQL** is also available at `https://query.wikidata.org/sparql` for complex queries,
but prefer the simple API endpoints above for basic lookups. SPARQL is powerful but slow
and easy to get wrong.

### MediaWiki / Wikipedia

Full-text search and page content retrieval from any Wikimedia project.

- **Base URL:** `https://{lang}.wikipedia.org/w/api.php` (change `{lang}` for other languages)
- **Rate limit:** Generous. Set User-Agent.
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `?action=query&list=search&srsearch={term}&format=json` | Search results | `?action=query&list=search&srsearch=lost+tapes+television&format=json` |
| `?action=parse&page={title}&format=json` | Parsed page content (HTML) | `?action=parse&page=Lost_media&format=json&prop=wikitext` |
| `?action=query&titles={title}&prop=revisions&rvprop=content&format=json` | Raw wikitext | Useful for extracting structured data from infoboxes |

**Tip:** Use different language Wikipedias for regional media: `ja.wikipedia.org`,
`de.wikipedia.org`, `ru.wikipedia.org`, etc.

### Open Library

Internet Archive's book database. Metadata on millions of editions.

- **Base URL:** `https://openlibrary.org/`
- **Rate limit:** Reasonable (no published hard limit).
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `/search.json?q={query}` | Book search results | `/search.json?q=lost+television+archives&limit=5` |
| `/search.json?author={name}` | Books by author | `/search.json?author=ziggy+cashmere` |
| `/isbn/{isbn}.json` | Edition by ISBN | `/isbn/9780451524935.json` |
| `/works/{olid}.json` | Work (abstract concept of a book) | `/works/OL45883W.json` |
| `/authors/{olid}.json` | Author details | `/authors/OL34184A.json` |

### Library of Congress

One of the world's largest libraries. Digital collections spanning newspapers, photos, maps,
films, audio recordings, manuscripts.

- **Base URL:** `https://www.loc.gov/`
- **Rate limit:** Reasonable. Set User-Agent.
- **Format:** Append `?fo=json` to any loc.gov URL for JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `/{collection}/?fo=json&q={query}` | Collection search | `/film-and-videos/?fo=json&q=lost+television` |
| `/item/{id}/?fo=json` | Single item metadata | `/item/2002695858/?fo=json` |
| `/search/?fo=json&q={query}` | Cross-collection search | `/search/?fo=json&q="lost+media"` |

**Key collections:** `newspapers`, `film-and-videos`, `audio`, `photos`, `maps`,
`manuscripts`, `notated-music`.

### Chronicling America (LOC Newspapers)

Historic US newspapers, 1756–1963. Part of the Library of Congress.

- **Base URL:** `https://chroniclingamerica.loc.gov/`
- **Rate limit:** Reasonable.
- **Format:** Append `&format=json`.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `/search/titles/results/?format=json&terms={query}` | Newspaper title search | `/search/titles/results/?format=json&terms=new+york+times` |
| `/search/pages/results/?format=json&proxtext={text}` | Full-text page search | `/search/pages/results/?format=json&proxtext="television+premiere"&dateFilterType=yearRange&date1=1950&date2=1960` |
| `/lccn/{lccn}.json` | Newspaper metadata by LCCN | `/lccn/sn83030214.json` |

**Supports date range filtering** — essential for narrowing lost media searches to specific
eras.

### HathiTrust Bibliographic API

Lookup by identifier (ISBN, OCLC, LCCN). **Not a keyword search** — you need an identifier
first (get one from WorldCat, Open Library, or Library of Congress).

- **Base URL:** `https://catalog.hathitrust.org/api/volumes/`
- **Rate limit:** Reasonable.
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `brief/oclc/{oclcnum}.json` | Brief record by OCLC number | `brief/oclc/424023.json` |
| `brief/isbn/{isbn}.json` | Brief record by ISBN | `brief/isbn/0451524934.json` |
| `brief/lccn/{lccn}.json` | Brief record by LCCN | `brief/lccn/74180648.json` |
| `full/oclc/{oclcnum}.json` | Full record with all volumes | `full/oclc/424023.json` |

Returns HathiTrust item URLs, rights status (full view / limited), and bibliographic data.

### Gallica (BnF — French National Library)

> **Use the helper script** (`query_gallica.py`) instead of WebFetch — it handles CQL query
> construction, XML (SRU) response parsing, and IIIF manifest retrieval automatically.

10M+ documents: books, newspapers, manuscripts, maps, photos, music, video. The French
national digital library.

- **Base URL:** `https://gallica.bnf.fr/SRU`
- **Rate limit:** Reasonable.
- **Format:** XML (SRU protocol with CQL query language).

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `?version=1.2&operation=searchRetrieve&query=dc.title all "{title}"` | Title search | `?version=1.2&operation=searchRetrieve&query=dc.title all "journal television"` |
| `?version=1.2&operation=searchRetrieve&query=dc.creator all "{name}"` | Creator search | `?version=1.2&operation=searchRetrieve&query=dc.creator all "Victor Hugo"` |

**CQL fields:** `dc.title`, `dc.creator`, `dc.date`, `dc.type`, `dc.subject`,
`dc.description`, `dc.identifier`. Combine with `and`/`or`.

**Also provides IIIF** for image access: `https://gallica.bnf.fr/iiif/ark:/{ark}/manifest.json`

### National Diet Library (Japan)

> **Use the helper script** (`query_ndl.py`) instead of WebFetch — it handles XML
> (Atom/OpenSearch) parsing and Japanese character encoding automatically.

Japanese national library. Books, newspapers, magazines, government documents.

- **Base URL:** `https://iss.ndl.go.jp/api/`
- **Rate limit:** Reasonable.
- **Format:** XML (Atom/OpenSearch).

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `opensearch?any={query}` | Keyword search across all fields | `opensearch?any=テレビ+番組` |
| `opensearch?title={title}` | Title search | `opensearch?title=失われた` |
| `opensearch?creator={name}` | Creator search | `opensearch?creator=宮崎駿` |

**Tip:** Search in Japanese for best results. Combine with `references/foreign-language-search.md`
for translation help.

### Google Books

Largest commercial book scanning project. Works without an API key for basic searches.

- **Base URL:** `https://www.googleapis.com/books/v1/`
- **Rate limit:** ~100 requests/day without key; higher with free key from Google Cloud Console.
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `volumes?q={query}` | Book search | `volumes?q=lost+media+research&maxResults=5` |
| `volumes?q=isbn:{isbn}` | Lookup by ISBN | `volumes?q=isbn:9780451524935` |
| `volumes?q=inauthor:{author}` | Books by author | `volumes?q=inauthor:"stephen king"&maxResults=5` |
| `volumes/{volumeId}` | Full volume detail | `volumes/zyTCAlFPjgYC` |

**Search qualifiers:** `intitle:`, `inauthor:`, `inpublisher:`, `subject:`, `isbn:`, `lccn:`, `oclc:`.

### VIAF (Virtual International Authority File)

> **Use the helper script** (`query_viaf.py`) for lookups and extracting linked identifiers —
> it normalizes VIAF's deeply nested JSON. For cross-referencing a creator across multiple
> databases, use `trace_authority.py` instead (it chains VIAF with LOC, MusicBrainz,
> Wikidata, and HathiTrust).

Links identities across national libraries worldwide. If you find someone in one library
catalog, VIAF tells you their IDs in all others.

- **Base URL:** `https://viaf.org/viaf/`
- **Rate limit:** Reasonable.
- **Format:** JSON (specify via `httpAccept`).

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `search?query=local.names all "{name}"&httpAccept=application/json` | Name search | `search?query=local.names all "Stephen King"&httpAccept=application/json` |
| `{viafId}/` | Authority record (add `viaf.json` for JSON) | `32010620/viaf.json` |

**Use case:** Confirm identity across databases. If you find a creator in MusicBrainz,
check VIAF to find their Library of Congress, BnF, and Deutsche Nationalbibliothek IDs.

### GND / lobid (German Authority Data)

German Integrated Authority File. Useful for identifying German-language media creators,
organizations, and works.

- **Base URL:** `https://lobid.org/gnd/`
- **Rate limit:** Reasonable.
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `search?q={query}&format=json` | Entity search | `search?q=Tatort&format=json` |
| `{gndId}.json` | Full entity record | `118540238.json` |

### Internet Archive (Raw API)

We have a dedicated **Internet Archive MCP** (`ia_search`, `ia_metadata`, `ia_list`,
`ia_download`). **Prefer the MCP tools.** The raw API below is documented for edge cases.

- **Base URL:** `https://archive.org/`
- **Format:** JSON.

| Endpoint | What It Returns | Example |
|----------|----------------|---------|
| `advancedsearch.php?q={lucene}&output=json` | Advanced search | `advancedsearch.php?q=collection:prelinger+subject:television&output=json&rows=10` |
| `metadata/{identifier}` | Item metadata | `metadata/NASA_Voyager_Golden_Record` |

---

## APIs With Keys Required (Future MCPs Planned)

For detailed implementation status, auth flow design notes, and priority rationale for each planned MCP, see `TODO.md` in the repository root.

The following services have APIs that require registration and an API key. We will build
dedicated MCP servers for these rather than calling them ad-hoc. **MCPs are the right
approach here** because they handle key management via environment variables and provide
clean tool interfaces.

Until MCPs are built, use the **website directly** via WebFetch or browser automation for
these services. See `platform-directory.md` for website details.

| Service | Auth Required | Lost Media Use | MCP Status |
|---------|--------------|----------------|------------|
| **TMDB** (The Movie Database) | Free API key (manual approval) | Film/TV identification, cast/crew, release dates | Planned — high priority |
| **IGDB** (Internet Game Database) | Twitch OAuth2 | Game identification, metadata, covers | Planned — high priority |
| **Discogs** | Free personal access token | Music release identification, pressings, label history | Planned — high priority |
| **Europeana** | Free API key (account) | 50M+ European cultural objects | Planned — medium priority |
| **DPLA** | Free API key (email-based) | US library/museum/archive metadata | Planned — medium priority |
| **Deutsche Digitale Bibliothek** | Free API key (portal) | German cultural heritage (CC0 metadata) | Planned — medium priority |
| **Trove** (NLA Australia) | Free API key | Australian newspapers, books, images | Planned — medium priority |
| **AcoustID** | Free client key + Chromaprint | Audio fingerprint lookup | Planned — medium priority |
| **USPTO TSDR** | Free API key | Trademark status and documents | Planned — low priority |
| **Genius** | Free API key | Lyrics database for music identification | Planned — low priority |
| **SauceNAO** | Free API key | Anime/manga reverse image search | Planned — low priority |
| **MobyGames** | API key (since 2023) | Game database, credits, screenshots | Planned — low priority |

---

## Tips

### Chaining API Lookups

APIs are most powerful when chained. A typical research chain:

1. **Search broadly** — `query_musicbrainz.py search artist "led zeppelin"`
2. **Get the ID** — Extract the MusicBrainz ID (MBID) from results
3. **Get detail** — `query_musicbrainz.py lookup <mbid> --type artist --includes aliases,url-rels`
4. **Cross-reference** — `trace_authority.py --name "Led Zeppelin"` to find the same entity
   across VIAF, Library of Congress, Wikidata, and HathiTrust automatically
5. **Verify** — Check results from each database for corroborating records
6. **Log everything** — Record the query, URL, and key findings in your search log

Or use `query_musicbrainz.py chain` to combine steps 1–3 in one command.

### Handling Pagination

Most APIs return limited results per request. Look for these patterns:

- `offset` / `limit` parameters (MusicBrainz, Open Library)
- `startRecord` / `maximumRecords` (SRU/Gallica)
- `start` / `rows` (Internet Archive advanced search)
- `startIndex` / `maxResults` (Google Books)

Don't paginate exhaustively — check the first 1–2 pages and refine your query if needed.

### When the API Isn't Enough

If an API search returns nothing but you know the platform has relevant content:

1. Try different search terms (transliterated, abbreviated, alternate spellings)
2. Fall back to the website via WebFetch for its search interface
3. Use `tavily_search` with `include_domains` to search the site via Tavily
4. Check the Wayback Machine for archived versions of the site's search results
5. As a last resort, use Selenium for JS-rendered search pages
