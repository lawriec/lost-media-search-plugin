# TODO — Lost Media Search Plugin

## New MCPs to Build

### High Priority

- [ ] **TMDB MCP** — The Movie Database. Film/TV identification, cast/crew, release dates.
  - Auth: Free API key (requires account + manual approval, ~1 week wait).
  - API docs: <https://developer.themoviedb.org/docs/getting-started>
  - Env var: `TMDB_API_KEY`

- [ ] **IGDB MCP** — Internet Game Database. Game identification, metadata, covers, screenshots.
  - Auth: Twitch OAuth2 Client Credentials (requires Twitch dev account).
  - Token refresh flow needed — agent can't handle this ad-hoc.
  - API docs: <https://api-docs.igdb.com/>
  - Env vars: `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET`

- [ ] **Discogs MCP** — Music database. Release identification, pressings, label history, marketplace.
  - Auth: Free personal access token (instant, in account settings).
  - Rate limit: 60 req/min authenticated, 25 unauthenticated.
  - API docs: <https://www.discogs.com/developers>
  - Env var: `DISCOGS_TOKEN`

- [x] **Reddit MCP** — Done. Using `adhikasp/mcp-reddit` (redditwarp-based, anonymous access
  with optional OAuth2 credentials). Provides `fetch_reddit_hot_threads` and
  `fetch_reddit_post_content`. Also added `discover_reddit_threads.py` script for CI use.

- [ ] **Discord MCP** — Read Discord messages, search channels, browse server history.
  - Useful for reading LMW Discord, genre-specific lost media servers, and community
    discussion channels where leads and tips are shared but not cross-posted to forums.
  - Auth: Bot token (requires creating a Discord application + bot, then inviting to
    servers) or user token via cookie/browser auth (against Discord TOS but commonly used
    for read-only scraping).
  - Bot token approach is cleaner but requires server admin to approve the bot. Cookie-based
    approach matches the plugin's existing pattern (like yt-dl) and works on any server
    the user is already a member of.
  - Env var: `DISCORD_BOT_TOKEN` or `DISCORD_COOKIES_FROM_BROWSER`

- [ ] **Twitter/X MCP** — Read tweets, search posts, browse threads/replies for lost media leads.
  - **No free read access exists.** The official X API free tier is write-only; read access
    requires the Basic tier at **$100/month**.
  - **Tavily workaround (current):** `tavily_search` with `include_domains: ["x.com", "twitter.com"]`
    can find tweets without any Twitter auth. Works well for discovering standalone posts
    (e.g. "lost media found", announcements, community accounts like `@LostFNaFMedia`,
    `@LostMemeArchive`). However, **cannot access replies or thread conversations** — Twitter
    renders these dynamically via JS, so web crawlers don't see them.
  - **Unofficial option:** `gkydev/twitter-mcp-server` uses browser cookies (`ct0` + `auth_token`)
    via the `twikit` library. Supports `get_tweet_replies`, `search_tweets`, `get_trends`.
    No API keys needed, but unofficial/unsupported — same ToS risk as Discord self-botting.
    Account could be flagged or banned.
  - **Paid options:** `alexandrebouchez/twitterapi-io-mcp` uses twitterapi.io as a proxy
    (usage-based pricing, cheaper than official API for light use). Official X API Basic
    tier ($100/mo) gives full read access including replies.
  - **Recommendation:** Use Tavily for tweet discovery (already works, no extra cost). Only
    invest in a dedicated Twitter MCP if reply/thread access becomes a frequent need. If so,
    the unofficial cookie-based approach is cheapest but riskiest; twitterapi.io is the
    middle ground.
  - Env var (if unofficial): `TWITTER_CT0`, `TWITTER_AUTH_TOKEN`
  - Env var (if official): `TWITTER_BEARER_TOKEN`

### Medium Priority

- [ ] **Europeana MCP** — European cultural heritage aggregator. 50M+ objects from European
  museums, archives, libraries.
  - Auth: Free API key (requires Europeana account, ~2 min registration).
  - API docs: <https://pro.europeana.eu/page/apis>
  - Env var: `EUROPEANA_API_KEY`

- [ ] **DPLA MCP** — Digital Public Library of America. US library/museum/archive metadata.
  - Auth: Free API key (POST email to receive key).
  - API docs: <https://pro.dp.la/developers/api-basics>
  - Env var: `DPLA_API_KEY`

- [ ] **Deutsche Digitale Bibliothek MCP** — German digital library. CC0 metadata.
  - Auth: Free API key (portal registration).
  - API docs: <https://api.deutsche-digitale-bibliothek.de/OpenAPI>
  - Env var: `DDB_API_KEY`

- [ ] **Trove MCP** — Australian National Library. Newspapers, books, images.
  - Auth: Free API key (NLA account).
  - **Caution:** NLA tightened API access in 2025 — review current terms carefully before
    building. Full-text download may be restricted to metadata-only access.
  - API docs: <https://trove.nla.gov.au/about/create-something/using-api>
  - Env var: `TROVE_API_KEY`

- [ ] **AcoustID MCP** — Audio fingerprinting. Identify recordings from audio samples.
  - Auth: Free client key (log in with MusicBrainz account).
  - **Complex:** Requires Chromaprint native library (`fpcalc`) for fingerprint generation
    before API lookup. MCP would need to bundle or depend on Chromaprint.
  - API docs: <https://acoustid.org/webservice>
  - Env var: `ACOUSTID_API_KEY`

### Low Priority

- [ ] **USPTO TSDR MCP** — Trademark status and documents.
  - Auth: Free API key (registration on developer portal).
  - Rate limit: 60 req/min.
  - API docs: <https://developer.uspto.gov/api-catalog/tsdr-data-api>
  - Env var: `USPTO_API_KEY`

- [ ] **Genius MCP** — Lyrics database. Music identification via lyrics search.
  - Auth: Free API key (requires Genius account).
  - Referenced in `audio-techniques.md`.
  - Env var: `GENIUS_API_KEY`

- [ ] **SauceNAO MCP** — Anime/manga reverse image search.
  - Auth: Free API key (200 searches/day free tier).
  - Referenced in `platform-directory.md`.
  - Env var: `SAUCENAO_API_KEY`
  - Simple REST API — straightforward MCP wrapper. Good quick win for reverse image search.

- [ ] **MobyGames MCP** — Video game database, credits, screenshots.
  - Auth: API key required since 2023.
  - Referenced in `platform-directory.md`.
  - Env var: `MOBYGAMES_API_KEY`

- [ ] **OMDb MCP** — Open Movie Database. Complements TMDB with a simpler API.
  - Auth: Free API key.
  - Not currently referenced in docs but could be useful alongside TMDB.
  - Env var: `OMDB_API_KEY`

- [ ] **Torrent Search MCP** — Search torrent indexes for rare/lost media files. Useful for
  locating obscure content that has been shared peer-to-peer but removed from mainstream
  platforms.
  - Options: Wrap a public torrent search API (e.g. Torznab-compatible indexers, or
    aggregators like Jackett/Prowlarr that normalize across multiple trackers).
  - Auth: Varies by indexer. Many public trackers need no auth; private trackers require
    invite + API key or cookie-based auth.
  - **Caution:** Results are links/metadata only — the agent should never download
    copyrighted content, only use torrent indexes as evidence that media exists/existed
    and to gather metadata (filenames, dates, descriptions, file sizes).
  - Consider: Jackett (`http://localhost:9117`) as a local backend that provides a
    unified Torznab API across 500+ trackers.

---

## Additional API Research Needed

These services are referenced in the docs and may have APIs worth investigating:

- [ ] **Delpher (Netherlands)** — Dutch digital newspaper/book archive. May have open API
  via KB.nl (Royal Library of the Netherlands). Check: <https://www.kb.nl/>
- [ ] **TinEye** — Reverse image search. Has commercial API (~$200/mo starter). No free tier.
  Returns all matches with dates — "sort by oldest" is crucial for finding original sources.
  Structured JSON responses would make a clean MCP wrapper.
- [ ] **Filmot** — YouTube subtitle search engine. May have an API. Currently referenced as
  website only.
- [ ] **BoardReader** — Cross-forum search engine. May have an API. Currently referenced in
  `forum-discovery.md` as website only.

---

## Architecture Improvements

- [x] **Review Puppeteer vs Selenium overlap** — Resolved: removed Puppeteer. Selenium
  covers all the same use cases with more capabilities (cookie management, diagnostics,
  multiple browser engines, richer locators). Puppeteer was redundant.

- [x] **Rethink video analysis subagent workflow** — Resolved: subagents inherit parent
  MCP tool permissions. Updated `video-scanning-strategy.md` so the subagent handles
  frame extraction, viewing, and analysis end-to-end (the main agent just dispatches).

- [ ] **Selenium anti-detection improvements** — Non-headless mode (already configured) helps
  avoid Cloudflare bot detection by passing basic headless fingerprint checks, but doesn't
  solve all issues. Remaining problems: ChromeDriver has a distinct TLS fingerprint that
  Cloudflare can flag regardless of headless mode; `navigator.webdriver` is still set to
  `true` when controlled by ChromeDriver (overridable but detectable); rapid mechanical
  navigation patterns trigger behavioral analysis. Options to investigate:
  - **undetected-chromedriver** or **Playwright with stealth plugins** — patches ChromeDriver
    binary to avoid TLS/fingerprint detection
  - Pre-loading cookies from a real browser session via `add_cookie`
  - Adding realistic delays and human-like interaction patterns in Selenium workflows
  - Preferring `fetch`/`tavily` for initial page loads, falling back to Selenium only for
    JS-heavy content that requires browser rendering

- [ ] **Fix SearXNG reverse image search** — The `searxng_upload_image` tool is currently
  broken/unreliable. Investigate and fix in the mcp-searxng repo so it works for reverse
  image search via SearXNG's image proxy engines (Google, Yandex, TinEye, etc.). Once fixed,
  this becomes the primary reverse image search method — no Selenium automation or API keys
  needed, and it aggregates results from multiple engines in one call.

- [ ] **Selenium-based reverse image search (fallback)** — Use existing Selenium MCP to automate
  Google Lens and Yandex Images uploads. No API key needed, leverages tools we already have.
  Brittle (subject to UI changes) but free and covers general-purpose + facial recognition
  (Yandex). Could be a dedicated skill script or a lightweight MCP wrapping Selenium calls.
  Recommended approach: pair with SauceNAO API for a free anime + general-purpose combo.
  **Deprioritized** — fix SearXNG reverse image search first; only pursue this as fallback.

- [ ] **Lean more heavily on SearXNG in SKILL.md** — SearXNG is our most versatile search
  tool (multi-engine aggregation, category filtering, language/region targeting) but SKILL.md
  still treats it as one option among many. Update the skill to position SearXNG as the
  primary search tool across all layers — general web search, image search, news, academic,
  and file search. Tavily and WebSearch should be secondary/fallback. This reduces API key
  dependencies and leverages the self-hosted instance we already run.

- [ ] **Investigate IIIF MCP** — Many archives (Gallica, BnF, Europeana, HathiTrust, DDB)
  use the IIIF standard for image access. A generic IIIF MCP could provide image/manifest
  access across all of them with a single tool, avoiding per-archive implementations.

- [ ] **Update SKILL.md Open Library tool docs** — After the open-library MCP is stable,
  document its tools (get_book_by_title, get_book_by_id, get_authors_by_name, get_author_info,
  get_book_cover, get_author_photo) in the Available Tools section alongside existing IA tools.

- [ ] **Audit remaining platform-directory entries for APIs** — Systematically check each of
  the 150+ services listed across all reference files for whether they have open or keyed APIs
  we should document or build MCPs for. Priority: any service the agent currently scrapes via
  WebFetch or browser automation that has a proper API.

- [ ] **Unified cookies file for all authenticated MCPs** — When adding authentication for
  Reddit, social media, and other cookie-based services, standardize on a single shared
  Netscape-format cookies file (like yt-dl's `YTDLP_COOKIES_FILE`) rather than per-MCP cookie
  configs. One env var (e.g. `PLUGIN_COOKIES_FILE`) pointing to a combined cookies.txt that
  all MCPs read from. Avoids managing separate cookie files/browser exports per service.

---

## Autonomous Case Discovery

- [ ] **Forum scanner for promising unsolved cases** — Scheduled agent that periodically
  scans LMW forums and Reddit (r/lostmedia, r/tipofmytongue — now supported via `discover_reddit_threads.py`) and potentially LMW Discord for
  unsolved cases that are good candidates for automated research. "Good candidate" means:
  cases with enough detail to search on (names, dates, descriptions) but where the community
  hasn't exhausted obvious leads yet. The agent would:
  1. Scrape recent forum threads (using `scrape_lmw_thread.py` or Selenium)
  2. Score each case on searchability (specificity of details, number of leads already tried,
     media type match to our tool strengths — e.g. we're strong on web archives, video, print)
  3. Filter out cases that are already found, too vague, or where the community has already
     done thorough work
  4. Output a ranked shortlist with case summaries, forum links, and suggested search strategies
  - Could run as a Claude Code scheduled trigger (see `docker/`) on a daily/weekly cadence.
  - Output could go to a `cases/candidates/` directory or post to a Discord/Slack channel.
  - Needs careful scoping — avoid cases that require human-only actions (contacting people,
    visiting physical archives) and prioritize cases where automated search tools can add value.

---

## Operational Notes: Common Crawl MCP

- [ ] **Document CC tool reliability patterns** — Field testing (2026-04-06) revealed that
  `cc_batch_check` uses different infrastructure than `cc_search`/`cc_domain_summary` and is
  far more reliable (~100% success vs ~20% success during periods of API instability — the
  others return 504 Gateway Timeout or fetch failures frequently).
  - **Recommended workflow:** Don't guess URLs for `cc_batch_check` — exact matches are
    required and blind guessing produces 0 hits. Instead, first discover real URLs via
    Wayback CDX API (`web.archive.org/cdx/search/cdx?url=domain/*&output=json`), then
    feed those exact URLs into `cc_batch_check` across multiple crawls. This combines
    Wayback's broad URL discovery with CC's reliable batch verification and content retrieval.
  - **Domain-level tools are fragile:** `cc_domain_summary` and `cc_search` are useful when
    they work but can't be relied on for systematic sweeps. Build retry logic or have
    fallback strategies when using them in agent workflows.

---

## Decision Framework: API vs MCP vs Website

When encountering a new external service, apply this decision tree:

1. **No API exists** → Keep as website reference in `platform-directory.md`
2. **Open API (no key needed)** → Add to `references/open-apis.md` with endpoints and examples
3. **Free key, simple REST** → Build lightweight MCP (handles key via env var, provides clean
   tool interface)
4. **Free key, complex auth (OAuth, token refresh)** → Build MCP (auth complexity justifies it)
5. **Paid/institutional API** → Note in docs but don't build MCP; use website + WebFetch

**General principle:** Always prefer an API over scraping a website. It's more responsible,
more reliable, and returns structured data.
