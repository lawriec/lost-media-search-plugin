# 2026-12-20: research on the audit of version 1.2.1

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Lost-media-search v1.2.1 audit (bounded, read-only)

I read everything you listed: SKILL.md, the 17 reference files, TODO, README, CLAUDE.md, docker/README, and PRs 44/45/46 (bodies and added lines).
I ran the six scripts and sent one request each to 10 APIs from open-apis.md.
The earlier run had left PR dumps and script copies in /tmp/claude-1000/s/061605493989/scratchpad/legacy/.
I checked them before reuse: the script copies differ from the originals only in a generic User-Agent.
Test output is in /tmp/claude-1000/s/061605493989/scratchpad/legacy/out/.

### 1. Inventory

Classes: a = durable knowledge, b = directory data, c = bound to an old tool, d = process opinion, e = filler.
The shares are my estimates per section.

| File | Lines | Main topics | a | b | c | d | e |
|---|---|---|---|---|---|---|---|
| SKILL.md | 923 | triggers, planning, search maturity, subagent provenance, check existing research, classification, 3 traits, media-type and region notes, 8 search layers (SearXNG-led), contact, report, mistakes | 48% | 9% | 26% | 9% | 8% |
| audio-techniques | 197 | fingerprinting, spectrogram signatures, format dating, transcoding detection, lyrics/humming, restoration | 55 | 35 | 0 | 0 | 10 |
| copyright-and-legal | 221 | DMCA practice, wrong takedowns, fair use, enforcement by country, US PD chart, sound recordings | 85 | 5 | 0 | 0 | 10 |
| foreign-language-search | 274 | translate terms, regional engines/platforms, scripts, title differences, variant hunting via dubs, pitfalls | 55 | 25 | 15 | 0 | 5 |
| forum-discovery | 287 | forum search engines, URL fingerprints, directories, Reddit/Discord/Telegram/IRC, Usenet, mailing lists, dead-forum/wiki recovery, era table, routing | 35 | 55 | 3 | 0 | 7 |
| forum-post-writing | 156 | BBCode/markdown, new findings only, privacy of contacts, citing, tone and "AI tells", good/bad examples | 85 | 0 | 3 | 2 | 10 |
| hoaxes-and-community | 175 | red flags, recreations, never-existed cases, pitch template, where to post, LMW vs LMA history | 90 | 0 | 0 | 0 | 10 |
| intake-questions | 30 | questions by context | 100 | 0 | 0 | 0 | 0 |
| investigation-setup | 163 | workspace scaffold, git init, file set, resume order | 10 | 0 | 0 | 90 | 0 |
| making-contact | 280 | finding people, approach, phone, follow-up, other contacts, institutions, inquiry template, archives table | 75 | 20 | 0 | 0 | 5 |
| open-apis | 410 | responsible use, 13 open APIs, keyed APIs, chaining | 10 | 60 | 25 | 0 | 5 |
| platform-directory | 413 | engines, video platforms, deleted-YouTube tools, file/FTP/torrent, auctions, libraries, music, games, dubbing, wikis, reverse image, routing tree | 12 | 75 | 8 | 0 | 5 |
| preservation | 228 | digitizing by medium, upload hosts, restoration, watermark ethics, renegade preservation | 70 | 20 | 0 | 0 | 10 |
| print-media | 270 | newspapers, books, magazines, ILL, microfilm, routing, archived broadcaster schedules | 40 | 55 | 0 | 0 | 5 |
| searxng-cheatsheet | 628 | engine stacks, VPN regions, suggestion mining, Google/Bing/DDG operators, recipes, fan-out | 20 | 0 | 75 | 0 | 5 |
| tool-guide | 398 | MCP tool tables, yt-dlp/Gemini/video-reader, comment mining, block-escalation ladder | 10 | 0 | 85 | 5 | 0 |
| video-image-techniques | 293 | codec/fps/artifact forensics, EXIF, reverse image, dating, restoration, embedded Vimeo via Wayback | 60 | 25 | 5 | 0 | 10 |
| video-scanning-strategy | 116 | thumbnail grids, frame-interval table, subagent scan | 35 | 0 | 45 | 20 | 0 |
| TODO / README / CLAUDE.md / docker README | 696 | MCP plans, install, SearXNG Docker, superpowers, knowledge-graph volume | ~3 | ~10 | ~70 | ~17 | 0 |

Totals for the skill text (5,462 lines): **a ≈ 42%, b ≈ 23%, c ≈ 24%, d ≈ 5%, e ≈ 6%**.
The four non-skill files are almost all c and d.

### 2. High-value knowledge that a rewrite could easily lose

- SKILL "The Plan Should Cover" item 6: early-stage vs well-trodden searches.
  The agent's advantage is "breadth and patience": bulk video and audio scanning, many niche platforms, searching in other languages, metadata forensics.
- SKILL Step 1: the classification tree.
  Unidentified media goes to r/tipofmytongue and never to lost-media sections.
  The 50% rule counts distinct segments, not runtime.
- SKILL Step 2, Commercials: Saturday-morning promos came in three formats (split-screen end credits promoted *other* shows; break promos; lineup bumpers).
  Witnesses mix them up.
- SKILL Layer 3: privated vs deleted YouTube videos.
  Video-image-techniques "Finding Embedded Videos": production-company sites in Wayback, then `player.vimeo.com/video/<id>` (the Higglytown Heroes case).
- Layer 4: Uloz.to held *O Parádivé Sally* since 2014.
  Wait one week before you call a torrent dead.
- Layer 5: URL guessing (Radiohead "Let Down").
  Layer 7: USPTO TSDR "specimen" scans; patents use formal names ("Panic Pete").
- Layer 2: IA "search text contents"; Wikipedia revision history and talk pages of deleted articles.
- Layer 8: search auction sites in the country of origin.
  Expired listings stay in search indexes, so follow them to Wayback.
- Hoaxes: the red flags (dark web, "release at X subscribers") and the counter-case *Made in Point Richmond*.
  LMW vs Lost Media Archive history.
  The 8-point pitch with "why it matters".
- forum-post-writing: lead with new findings only; no private contact details; inline archived links; verify each link; no bold opening header; avoid "I analyzed / extracted"; the good/bad examples.
- making-contact:
  - Begin with accessible departments (art, VFX, music).
  - Approach as an individual fan and do not ask for a copy outright.
  - Follow up after 1 week, then 2 weeks, then leave the person alone.
  - Reach someone through a reporter who interviewed them.
  - Local affiliate stations (the WEWS example), foreign broadcasters, licensing labels.
  - Niche eBay sellers' unlisted stock (only one person should ask).
  - The archive-inquiry template; on-site listening services (KAVI, INA, BFI) that confirm a work still exists.
  - Defunct studios: trace the parent company with SEC, USPTO and trade press, then search LinkedIn by "past company".
- foreign-language "Variant Hunting": compare foreign broadcast dates with the dates of missing episodes.
  Also diacritics, romanization variants, and the fact that dubs can be easier to find than originals.
- platform-directory, dubbing: forums that identify uncredited dub voices; the dubbing-city to studio map (Rome/Milan, Madrid/Barcelona; Filmax means Barcelona).
  Also coverdisc archives, Heritage Auctions photo archives, Tumblr reblog chains, fan reupload playlists, YouTube metadata datasets.
- print-media: archived broadcaster schedule pages (e.g. the `disney.go.com/DisneyChannel/ProgramGuide/` URL pattern); newspaper TV listings; OCR misreadings (rn→m); widen the date range (1978–1992 for "the 80s"); snippet view → identify → ILL.
- forum-discovery: forum-software URL fingerprints; the era→platform table; `Special:AllPages` in Wayback for dead wikis; Yahoo Groups via Archive Team; repair of broken Google Groups links; SEO scraper mirrors.
- Forensics: 25 vs 29.97 vs 24 fps; 3:2 pulldown; VHS checklist; station-bug dating; 50/60 Hz hum gives the region; a 16 kHz cutoff on a "320 kbps" file means a transcode; speed-shift detection; keep the unmodified original; reverse image search with mockups and crops.
- tool-guide: YouTube comment mining (several independent commenters naming the same city = high confidence); read transcripts before paid analysis; when a site blocks you, go to an archived copy, not a stronger scraper.
  TODO: find exact URLs with Wayback CDX, then check them in Common Crawl.
- searxng-cheatsheet, the durable parts: `before:`/`after:` filter by index date, not content date; Google rewrites queries silently; deprecated operators; the suggestion-mining loop; region geo-filtering.
- investigation-setup: write dead ends very specifically (the `ルパン三世 CM ペプシ` example); on resume, read dead ends first.
  SKILL "Dispatching Subagents": every finding carries its method chain and a confidence.
- Copyright: strict vs lax enforcement changes where you search; broadcasters send wrong takedowns; composition vs sound-recording rights; the MMA table.
  Preservation: watermark ethics, trading-circle blacklisting, corporate leaks, "never tell your source".
- PRs 44–46: these technique ideas appear in no merged file.
  - YouTube: Filmot channel pages `filmot.com/channel/UC…`; Wayback snapshots of *other* channels' favorites; archived YouTube search-result pages.
  - Cast/crew show reels (the Splatalot case); check streaming re-releases before you call something "lost" (Jerome Suson).
  - Intake: ask about the old device's browser history.
  - Sources: SoulSeek; osu!/StepMania beatmaps carry the audio; delistedgames, APK archives and purchase history; Discogs collection owners; StackExchange identification; Tieba preservation groups; Hidden Palace; JPEXS.
  - Proactive archiving when a deletion is announced; a warning that chatbots invent identifications.
  - The "Cameo / mystery box" contact idea needs an ethics review.

### 3. Stale or wrong

- **NDL** moved from iss.ndl.go.jp to ndlsearch.ndl.go.jp (303), and it now returns RSS 2.0, not Atom.
- **VIAF**: `/viaf/{id}/viaf.json` gives 404.
  Search JSON now wraps values (`numberOfRecords: {"content":140}`).
  A record needs `Accept: application/json` and returns `ns1:`-prefixed JSON, 468 KB for one person.
- **Chronicling America** JSON search redirects into loc.gov and gives 404. **loc.gov** and **gallica.bnf.fr** (SRU and IIIF) show a Cloudflare challenge (403) to scripted clients.
- **Google Books** with no key: 429, daily quota exceeded.
  "~100/day" is wrong in practice.
- **WDQS**: "429 … 1 req / min … during active wdqs outage", plus 500 errors and dropped connections.
- **MusicBrainz**: intermittent 503s.
- trace_authority header: the example LCCN `n79063992` is "International Congress on Noise…", not Stephen King (`n79063767`).
- SKILL lines 133/917 name "browser automation" that does not exist (PR 44 finding).
  AnonFiles is dead.
  Filmot is described only as subtitle search.
- Model and tool limits that no longer fit: Gemini split into 5–10 min segments; "WebFetch cannot fetch web.archive.org"; the Vision 7 MB limit; "images fill context"; the "32-word" Google limit; user counts (Bilibili 340M, and similar).
- Dependencies the maintainer wants gone: superpowers (SKILL, README, docker); the knowledge-graph volume (docker); Tavily, SearXNG, VPN, `cc_*`, `ytdlp_*` and Gemini instructions.
- Contradictions:
  - "Do NOT use for physical products (packaging)" vs preservation.md, which praises scanning menus and packaging.
  - "Not lost, just hard to find → do not use" vs "Obscure → help locate".
- The partially lost / partially found mapping (<50% surfaced = partially lost) may be the reverse of what the words say.
  Check it against LMW's own definitions.
- Not verified: Elephind's status, BoardReader, XTEA, the torrent aggregator domains.

### 4. Script verdicts

| Script | Runs today? | Edge cases the code handles | Can a strong agent do it from prose? | Verdict |
|---|---|---|---|---|
| query_musicbrainz.py | `search` OK on the 2nd try (real data, 31 hits). `chain` failed: 503 twice on the lookup, then a traceback that drops the search result | 1 req/s limiter, 429 Retry-After, one 503 retry, offset paging, `inc` check | Yes. JSON API is well documented. Traps (UA, 1 req/s, 503 = throttle) fit in two lines | Replace with prose |
| query_gallica.py | No: 403 Cloudflare | CQL builder, SRU XML namespaces, paging, IIIF | Moot while the site challenges bots | Drop; prose says "site: search or ask the user" |
| query_ndl.py | No: 303 not followed. After a one-line host fix: real data | Atom plus RSS fallback, dc fields | Yes, one GET and read the XML | Replace with prose (current host and params) |
| query_viaf.py | No: TypeError on search; 404 on lookup/links | Old JSON shape only | It would trip on Accept and the shape, but VIAF adds little here | Drop |
| query_wikidata_sparql.py | Not confirmed (WDQS outage). **Code bug**: templates written for `str.format` are filled with `str.replace`, so `{{ }}` goes to the server; `VALUES {{…}}` → 400 | 429 Retry-After, 500 retry, 60 s timeout | Yes: wbsearchentities → QID, then a short SPARQL with QIDs. Exact-label match in the templates is slow and brittle | Drop; give 2–3 example queries in prose |
| trace_authority.py | `--name` crashes (VIAF KeyError). `--lccn` returns only the LOC name | Rate limit, `safe_get` | Better path, tested: one `wbgetentities` on the QID gave VIAF, LCNAF, MBID, GND, NDL, BnF, IMDb and Discogs IDs | Drop; replace with that prose |

Open-API sample, one request each:

- OK: Open Library, Wikipedia, Wikidata API, HathiTrust brief, IA advancedsearch.
- Blocked (403 Cloudflare): loc.gov, Gallica IIIF.
- Dead path: Chronicling America (404 after redirect).
- Quota: Google Books (429).
- Unreachable from this sandbox: lobid (TLS EOF).
  It is not proven dead.

### 5. Ways to cut the durable content

**A.
By investigation phase:** intake and classify → orient (existing research, source material) → search → analyse evidence → people and community → report and preserve.

- For: it follows the maintainer's intake → plan → autonomous flow.
- Against: the search unit is huge and still needs a sub-cut.
  Media-type facts end up spread over several phases.

**B.
By technique or source kind:** web-search craft, web archives (Wayback, Common Crawl, URL guessing, deleted YouTube), video platforms, file hosts and P2P, libraries and print, legal records (trademark, patent, copyright), marketplaces, people and institutions, communities, forensics.

- For: each unit keeps its method, pitfalls and a small directory together, so stale data stays in one place, and units work across media types.
- Against: the agent needs a short router (traits → units) to pick what to load.

**C.
Core playbook plus thin "lenses":** a media-type lens (broadcast and commercials, film, music, games and software including mobile and Flash, web and YouTube, print) and a region lens (JP, KR, CN, RU/CIS, EU, LatAm plus dubbing).
Each lens says where that kind of media survives, why it gets lost, techniques that worked, and its communities, then points to B units.

- For: it matches how users describe a case, and loading "one type + one region" is cheap.
- Against: lenses duplicate content unless they only point to other units.
  Mixed cases (a Japanese anime commercial) need two lenses.
  This is the rigidity the maintainer fears; additive lenses reduce it.

**Core (almost every case):**

- the status and category words, and classification
- the three traits and search maturity
- check existing research; read all of the source material
- web-search craft (operators, index date, native language, varied terms)
- Wayback/IA basics and deleted-YouTube basics
- specific dead-end logging and provenance
- hoax red flags; honest reporting
- the rule that messages to people are drafts for the user to review

**On demand:** audio and video forensics, frame scanning, print and newspapers, trademark and patent records, file hosts/FTP/torrents, per-region detail, dubbing, legal, preservation and restoration, post writing, institutional inquiries, Usenet and pre-2000 forums, mobile and Flash.

### 6. Glossary candidates

| Term | Old definition (source) | Problem |
|---|---|---|
| lost media | picture, video, audio or software no longer accessible to the public in any form (SKILL Step 1) | Scope conflicts with ephemera in preservation.md |
| partially lost / partially found | less / more than half of the distinct segments has surfaced | Mapping may be inverted; check with LMW |
| obscure | available to the public, but not well known | "Hard to find" is excluded in "When to Use": two meanings |
| unidentified | remembered in concept, not by name | — |
| existence unconfirmed | may never have existed | Overlaps with "never existed" and "hoax" |
| hoax | a fake discovery claim, and also invented media (Kekcroc) | One word, two meanings |
| recreation | a fan remake (well-meant or malicious) | "fake" is used as a synonym |
| lead | a clue (names, links, footage) and also a person ("anyone… is a lead") | Two meanings; "contact lead" is a third form |
| dead end | a search or contact tried that failed | Same as "ruled out" |
| investigation / search / hunt / case / grail | the work, or the thing searched for | Five words for about two meanings |
| status vs category | Step 5 statuses vs Step 1 categories (NSFW is in the category list) | Two lists that are mixed together |
| source material vs source | the existing thread or article vs where a finding came from | Overloaded |
| search layer, search maturity, three critical traits, method chain, community pitch, renegade preservation, trading circle, workprint, logo kid, bumper / promo / lineup bumper, privated vs deleted, variant, LMW vs LMA | as defined in the text | "Archive" means an institution, Wayback, IA, and "archive your research" |

### Not checked

- `query_wayback.py`, the forum and Reddit scripts, and the MCP servers (out of scope).
- The cited LMW and Reddit threads.
- Whether the platform-directory sites are still live (I tested only APIs).
- The copyright chart in detail.
- SPARQL templates after the outage ends; lobid from another network.
- Gallica and LOC with any other client: the auto-mode classifier blocked my attempt to vary the User-Agent, and I did not try any other way around the block.
- My generic User-Agent has no contact detail.
  MusicBrainz and Wikimedia can throttle such clients more, so some 503/429 results may partly reflect that.
- `.mcp.json` and `plugin.json`.
