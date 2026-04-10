# Tool Guide

Complete reference for all available MCP tools. Read this when beginning search execution
(Step 3) or when deciding which tool to use for a specific task.

**General principle:** Use tools aggressively and in combination. Run multiple searches in
parallel. Try multiple phrasings before concluding something can't be found.

**Download location:** Always download files into the investigation's `downloads/` folder (or a
subdirectory of it), never into the system Downloads folder or temp directories. Pass the
investigation's downloads path as the output directory for any tool that accepts one.

---

## Web Search (4 tools — different strengths)

| Tool | Best For | Limitations |
|------|----------|-------------|
| **searxng_search** | **Primary multi-engine search.** Queries Google, Bing, Brave, Yahoo, DuckDuckGo, and 250+ engines simultaneously through a self-hosted SearXNG instance. Full operator pass-through — Google operators (`site:`, `filetype:`, `intitle:`, `before:/after:`) work when Google is in the engine list. Use `engines` to target specific engines, `categories` for videos/files/science/images/social_media/news/music. Returns results with engine attribution and query suggestions (alternative search terms from upstream engines — check these for leads you didn't think of). | Requires local Docker (SearXNG instance). Slightly slower than single-engine search (aggregates multiple). Google may still rate-limit on heavy use. |
| **WebSearch** | Quick single-engine fallback when SearXNG is unavailable. | Black box — can't choose engine, operators may not work. US-focused. Less control. |
| **tavily_search** | Precise domain/date filtering (`include_domains`, `exclude_domains`, `start_date`/`end_date`). Advanced extraction mode (`search_depth: "advanced"`). | Tavily's own index — not Google/Bing. Requires API key. |
| **tavily_research** | Deep multi-source synthesis on a topic. Synthesizes findings from many sources automatically. Use for broad research questions ("what is known about [lost media]?") | Slower than single searches. Rate limited (20/min) |

**Strategy**: `searxng_search` is the first move for every search, not just general web.
Its categories (`videos`, `files`, `science`, `social_media`, `music`, `news`) make it the
correct entry point for Layers 3 (video), 4 (file hosts), 6 (libraries/academic), and for
community/news discovery. Reach for platform-specific tools (`query_wayback.py`, `ytdlp_*`,
WorldCat) *after* a SearXNG pass tells you where to look.

- **Default engine stack for discovery**: `engines: ["brave", "bing", "mojeek"]`. Google
  rate-limits aggressively during intensive sessions — reserve `engines: ["google"]` for
  queries that genuinely need Google-only operators (`before:`, `after:`, `intitle:`).
- **Mine the `suggestions` array** in every response — it's a leads source, not decoration.
- **Fan out in parallel** when stuck: dispatch 3–5 subagents across engine/category/region
  axes in a single message. This is the signature SearXNG technique for intensive work.
- **`WebSearch`** is a fallback only — use when SearXNG is unavailable. **`tavily_search`**
  for precise `start_date`/`end_date` or `include_domains`/`exclude_domains` filtering.
  **`tavily_research`** for broad multi-source synthesis.

Read `references/searxng-cheatsheet.md` for engine strategy, region & VPN strategy, query
suggestion mining, parallel fan-out recipes, and the operator reference.

**Regional VPN search**: If `searxng_vpn_regions` is available, the user has multi-region
VPN configured. Call it **once at session start** if the investigation has any regional
angle. Pass the `region` parameter on `searxng_search` to route queries through a VPN exit
in that country — Google and Bing geo-filter hard, so a Japanese exit surfaces Japanese
forums, broadcaster pages, and community threads that are invisible from US IPs. Combine
with the matching engine stack and language:
`searxng_search(query: "幻のアニメ", region: "jp", engines: ["yahoo"], language: "ja")`

## Web Content Retrieval

These tools serve two different purposes — **fetching** (you have a URL and want its content)
and **discovery** (you want to explore a site and find pages). Don't conflate them. See
"Getting Around Blocks" below for the full escalation order when a fetch fails.

### Single-Page Fetching (you have a URL)

| Tool | Best For | Limitations |
|------|----------|-------------|
| **WebFetch** | Quick fetch of a specific URL. Try this first — fastest option | Raw HTML, can be large. Some sites block it |
| **fetch** (MCP) | Clean markdown output by default. Supports chunked reading of long pages via `start_index` + `max_length` (paginate through content without blowing up context). Use `raw: true` for actual HTML when needed | Slightly slower than WebFetch |
| **tavily_extract** | Extracting clean content from one or more URLs. Supports `advanced` mode for protected sites, LinkedIn profiles, tables, embedded content. Fall back here when WebFetch/fetch are blocked | Requires API key. Slightly slower |

**Escalation for single-page fetching**: WebFetch → fetch MCP (if you need clean markdown
or chunked reading) → tavily_extract (if blocked or need `advanced` mode). See "Getting
Around Blocks" for the full ladder including archive fallbacks and browser automation.

### Multi-Page Discovery (you want to explore a site)

| Tool | Best For | Limitations |
|------|----------|-------------|
| **tavily_map** | Mapping a website's URL structure without extracting content. Use first to understand site layout and find target pages before crawling or fetching | Returns URLs only, not content |
| **tavily_crawl** | Crawling a website from a starting URL. Follows links to configurable depth/breadth. **The general-purpose tool for multi-page discovery**: forum threads, wiki categories, archive site exploration, any situation where you need to read across many linked pages | Slowest. Use targeted instructions to focus the crawl |

**Crawling is the default for multi-page content.** When you need to read a forum thread
with pagination, explore a wiki category, or survey an archive section, use tavily_crawl —
don't manually fetch pages one by one. Use tavily_map first to understand the site's
structure and identify the right entry point. Fall back to browser automation (Selenium)
only when crawling fails — e.g., the site requires JavaScript rendering, login,
cookie consent, or interactive navigation to reveal content.

## Internet Archive (4 tools)

| Tool | What It Does |
|------|-------------|
| **ia_search** | Search archive.org for items. Supports Lucene syntax: `collection:prelinger subject:"san francisco"`, `creator:"Mark Twain"`. Filter by collection, date, media type |
| **ia_metadata** | Get full metadata for a specific IA item (by identifier). Returns file list, reviews, all metadata fields |
| **ia_list** | List all files in an IA item with sizes, formats, checksums. Use before downloading to see what's available |
| **ia_download** | Download files from an IA item. Filter by glob pattern (`*.mp4`) or format (`MPEG4`, `PDF`). Use `dry_run=true` to preview first |

**Strategy**: Search → inspect metadata → list files → download. Use ia_search with
collection filters for targeted searching (e.g., `collection:tvarchive`, `collection:prelinger`,
`collection:magazine_rack`, `mediatype:audio`).

## Wayback Machine (`query_wayback.py` script)

Dedicated script with automatic retries, exponential backoff, and CDX API integration.
Run via `uv run scripts/query_wayback.py`. Neither `WebFetch` nor the `fetch` MCP tool
reliably access `web.archive.org` — always use this script instead.

| Operation | Command |
|-----------|---------|
| **Find snapshots** | `uv run scripts/query_wayback.py cdx "URL" --limit 20 --status 200` |
| **Retrieve content** | `uv run scripts/query_wayback.py fetch "URL" --timestamp YYYYMMDD` |
| **Latest snapshot** | `uv run scripts/query_wayback.py fetch "URL"` |
| **Check availability** | `uv run scripts/query_wayback.py available "URL"` |
| **Save a URL** | Use Selenium to navigate to `https://web.archive.org/save/URL` |

**CDX options**: `--from`/`--to` (date range), `--mime` (MIME filter), `--status` (HTTP status),
`--collapse` (`timestamp:8` for daily, `digest` for unique content), `--sort` (`reverse` for
newest first, `closest` for nearest to `--from`). **Fetch options**: `--raw` (return HTML instead
of extracted text), `--max-length` (truncate output, default 50000 chars). **Global**: `--format
markdown` (before subcommand) for human-readable output.

**Strategy**: Query CDX to find all snapshots, then fetch the specific one you need. Older
snapshots may have different (often less restrictive) versions of the same site. Use
`cc_batch_check` (Common Crawl) as a complement — it checks captures the Wayback Machine
may have missed.

## Common Crawl (5 tools)

| Tool | What It Does |
|------|-------------|
| **cc_search** | Search Common Crawl's CDX index for archived captures of a URL or domain. Filter by date range, MIME type, status code. Returns capture metadata including WARC file location |
| **cc_fetch** | Extract the actual page content from a Common Crawl WARC archive. Given a URL and timestamp from cc_search, retrieves and decompresses the archived page |
| **cc_list_crawls** | List available Common Crawl datasets and their date ranges. New crawls are released ~monthly |
| **cc_batch_check** | Check which URLs from a list have been captured. Useful for checking a batch of dead links from a forum thread |
| **cc_domain_summary** | Get capture statistics for a domain: total pages archived, date range, content types. Helps decide whether to dig deeper. **Note:** This queries up to 1000 records with a wildcard domain search — it will time out on large domains (e.g. bbc.co.uk, reddit.com). Use it for small/medium domains and dead sites, not major web properties |

**Strategy**: Common Crawl is a complement to the Wayback Machine, not a replacement.
It captures pages the Wayback Machine may have missed — especially smaller sites, forums,
and pages that were never submitted to archive.org. Use cc_search when Wayback Machine
comes up empty, or cc_domain_summary to check if a dead domain was crawled at all. Use
cc_batch_check when you have a list of dead links from a forum thread and want to quickly
see which ones have archived copies. Use cc_fetch to retrieve the actual content.

## Video Analysis & Download (yt-dlp + video-reader + Gemini — 3 complementary toolsets)

**yt-dlp** — Supports **1000+ sites**, not just YouTube. Try these tools on any video/audio
URL you encounter. Major categories relevant to lost media research:

- **Video platforms:** YouTube, Vimeo, Dailymotion, TikTok, Twitch, BitChute, Rumble, Odysee
- **Social media:** Facebook, Instagram, Twitter/X, Reddit, Bluesky, Imgur, Flickr
- **Public broadcasters:** BBC iPlayer, ARD/ZDF Mediathek, NRK, SVT, RTVE, France.tv, RAI, NHK
- **News archives:** CNN, Reuters, Al Jazeera, C-SPAN, Sky News, France24, DW
- **Music:** SoundCloud, Bandcamp, Audius
- **Educational:** Coursera, Khan Academy, edX
- **Archives/cultural:** Internet Archive (archive.org), various national film archives

**Rule of thumb:** If a webpage has embedded video or audio, try `ytdlp_get_video_metadata`
on the URL before resorting to browser automation. It often works on sites you wouldn't expect.

**Cookies note:** Most sites work without authentication. Cookies are mainly needed for:

- **YouTube** (strongly recommended — YouTube aggressively blocks unauthenticated requests)
- Age-gated or login-required content on any platform
Configure via `YTDLP_COOKIES_FROM_BROWSER` or `YTDLP_COOKIES_FILE`.

| Tool | What It Does |
|------|-------------|
| **ytdlp_search_videos** | Search YouTube by keywords. Supports pagination and date filtering (`uploadDateFilter`: hour/today/week/month/year) |
| **ytdlp_get_video_metadata** | Extract full structured metadata from a video URL (title, description, upload date, view count, tags, formats, thumbnails). No download needed |
| **ytdlp_get_video_metadata_summary** | Quick human-readable video info summary |
| **ytdlp_get_video_comments** | Extract structured comment data from YouTube videos (author, likes, timestamps, replies). Up to 100 comments. Sort by top or newest |
| **ytdlp_get_video_comments_summary** | Quick readable overview of top comments |
| **ytdlp_download_video** | Download video file. Select resolution (480p/720p/1080p/best). Can trim with start/end time |
| **ytdlp_download_audio** | Extract audio track only. Best quality. Good for music/audio preservation |
| **ytdlp_download_transcript** | Clean plain text transcript from subtitles (auto-generated or manual). Multi-language support |
| **ytdlp_download_video_subtitles** | Download subtitles in VTT format with timestamps |
| **ytdlp_list_subtitle_languages** | Check which subtitle languages are available before downloading |

**video-reader** — Works with local video files (after download or user-provided):

| Tool | What It Does | Lost Media Use |
|------|-------------|---------------|
| **get_video_info** | Technical metadata: duration, resolution, fps, codecs, bitrate, file size | **Essential for forensics** — codec, frame rate, and resolution reveal source format and era (see video-image-techniques reference) |
| **extract_frames** | Extract evenly-spaced frames as images (1–20 frames across a time range). Pass `output_dir` to save as files on disk (returns paths only, no images in response) — essential for frame-based scanning | Visual inspection, finding identifying details, extracting stills for reverse image search, bulk video scanning via subagent |
| **extract_frame_at_timestamp** | Extract a single frame at a specific time | Capture a specific moment (station bug, title card, copyright notice) |
| **generate_thumbnail_grid** | Contact sheet of thumbnails in a grid | **Extremely useful** — gives a quick visual overview of an entire video in a single image. Great first step before frame extraction; can identify content, spot title cards, or rule out irrelevant videos. If anything looks even loosely relevant, proceed to full frame extraction |
| **extract_audio** | Extract audio track to mp3/aac/flac/wav/ogg | Separate audio for fingerprinting (AcoustID), spectral analysis, or Gemini analysis |
| **extract_subtitles** | Extract embedded subtitle track to srt/vtt/ass | Recover text from video files |
| **trim_video** | Cut a clip by start/end time (lossless, fast) | Isolate relevant segments |
| **split_video** | Split video into multiple segments | Break long recordings into manageable pieces for analysis |
| **convert_video** | Change container/codec (mp4/mkv/webm/avi/mov, h264/h265/vp9/av1) | Convert for compatibility or preservation |
| **resize_video** | Change resolution | Prepare for analysis or sharing |
| **concat_videos** | Join multiple videos | Reassemble fragments |
| **crop_video** | Crop frame area | Isolate specific regions for analysis |
| **rotate_video** | Rotate video | Fix orientation |
| **adjust_video** | Adjust brightness/contrast/saturation | Enhance degraded footage for inspection |
| **change_speed** | Speed up or slow down | Slow-motion inspection of fast content |
| **add_text_overlay** | Add text to video | Annotation for documentation |
| **burn_subtitles** / **embed_subtitles** | Hard-code or soft-embed subtitles | Preservation with captions |
| **adjust_volume** / **strip_audio** | Volume control / remove audio | Audio isolation or cleanup |

**Gemini Media Analysis** — AI analysis of audio and video content:

| Tool | What It Does | Lost Media Use |
|------|-------------|---------------|
| **ask_question_about_video** | Send a video file to Gemini AI and ask any question about it. Supports mp4, mov, avi, mpeg, flv, webm, wmv, 3gpp | **Powerful for identification**: "What TV show is this from?", "What era is this footage from?", "What language are they speaking?", "Is there a station logo visible?", "What products appear in this commercial?" |
| **ask_question_about_audio** | Send an audio file to Gemini AI and ask any question about it. Supports wav, mp3, aiff, aac, ogg, flac | **Powerful for identification**: "What song is this?", "What language is being spoken?", "What era does this recording sound like?", "Is this a radio broadcast or a record?", "What instruments are playing?" |

**Summarizing research videos**: When you find a YouTube video or podcast *about* the lost
media (a documentary, retrospective, community discussion, or "lost media iceberg" video),
download it and ask Gemini to summarize it with a focus on leads: "Summarize this video.
List every specific name, date, location, website, or piece of evidence mentioned that
could help track down [the media]. Note any claims about where copies might exist." This
is often faster and more thorough than watching the whole thing, and community videos
frequently contain leads that never made it into written forum posts.

**YouTube comment mining for eyewitness data**: Comments on known videos are an underused
source of geographic and contextual information. Use `ytdlp_get_video_comments` on every
video you find related to the subject — especially older or high-view-count videos — and
scan for eyewitness accounts: city names, dates, personal memories of seeing/owning the
media. This is particularly valuable for physical installations (animatronics, exhibitions,
arcade cabinets), regional broadcasts, and merchandise distribution. When multiple videos
exist on the same subject, mine comments on all of them and aggregate location claims —
multiple independent commenters naming the same city is high-confidence confirmation.
Extract comments with `sort: "top"` first (most-liked surface strongest signal), then
`sort: "newest"` to catch recent developments.

**Splitting video for Gemini**: Gemini has upload size and duration limits. For longer
videos, **you will often need to split the video into shorter segments** before sending
them for analysis. Use `split_video` or `trim_video` to break a long file into manageable
chunks (e.g., 5–10 minute segments), then send each segment to `ask_question_about_video`
separately. This is a normal part of the workflow, not an edge case — expect to do it for
most videos longer than a few minutes. The same applies to long audio files: use
`extract_audio` first, then trim or split as needed before sending to
`ask_question_about_audio`.

**Combined workflow for unknown video/audio**:

1. `get_video_info` → technical forensics (codec, fps, resolution = era/source clues)
2. **Frame-based scanning** → primary visual analysis method. Extract frames here (MCP tool), then dispatch a subagent to read the images (built-in Read tool) — keeps frames out of main context. Start coarse, refine on hits. See `references/video-scanning-strategy.md` for the full technique.
3. `extract_frames` → also useful for reverse image search material
4. `extract_audio` → separate audio track (split long audio as needed)
5. `ask_question_about_audio` (Gemini) → AI audio identification — cheaper than Gemini video
6. `ask_question_about_video` (Gemini) → **only when audio-visual correlation is needed** or single frames genuinely can't answer the question. This is the most expensive option.
7. Use fingerprinting/spectral analysis guidance from `references/audio-techniques.md`

## Reddit (2 tools)

Direct access to Reddit posts and comments via Reddit's API. Reddit blocks standard web
scrapers (robots.txt disallows all), so these tools are the reliable way to read Reddit
content. No API key required (anonymous access), though optional credentials unlock higher
rate limits.

| Tool | Best For | Limitations |
|------|----------|-------------|
| **fetch_reddit_hot_threads** | Browsing active posts in a subreddit. Discovery of ongoing searches in r/lostmedia, r/tipofmytongue, etc. Pass `subreddit` (no `r/` prefix) and optional `limit` (default 10) | No keyword search — use `tavily_search` with `include_domains: ["reddit.com"]` for that |
| **fetch_reddit_post_content** | Reading a specific thread with full comment tree. Use when you find a relevant Reddit URL | Needs post ID (alphanumeric string from URL after `/comments/`). Default: 20 top-level comments, depth 3. Increase `comment_limit`/`comment_depth` for large threads |

**Strategy**: For keyword searching Reddit, use `tavily_search` with
`include_domains: ["reddit.com"]`. When you find a relevant thread, use
`fetch_reddit_post_content` to read the full post and comments — this is where the real
leads are. Use `fetch_reddit_hot_threads` to browse what's currently active in a subreddit.

**Key subreddits for lost media**: `lostmedia`, `tipofmytongue`, `ObscureMedia`,
`DataHoarder`, `DHExchange`, `Archiveteam`, `lostwave` (music), `retrogaming` (games),
`obscurefilm`.

## Browser Automation (Selenium)

Selenium is **slow** compared to fetch-based tools — it launches a real browser. **Always
try faster tools first** (WebFetch, tavily_extract). Fall back to browser automation only
when those tools return empty/blocked results, or when you need to interact with the page
(click, fill forms, dismiss cookie walls, navigate pagination).

### Selenium (17 tools)

**Always start Selenium in headless mode** (`headless: true`) unless you specifically need
to see the page visually (e.g., debugging why a page looks wrong, or inspecting a layout
you can't understand from the accessibility tree alone). A headless browser is faster and
doesn't steal focus from the user.

| Tool | What It Does |
|------|-------------|
| **start_browser** | Launch a browser. **Use `headless: true` by default.** Only set `headless: false` when you need visual inspection. Supports chrome, firefox, edge, safari and custom `arguments` |
| **navigate** | Navigate to a URL |
| **interact** | Click, double-click, right-click, or hover on elements. Locators: id, css, xpath, name, tag, class |
| **send_keys** | Type text into form fields (clears field first) |
| **press_key** | Press keyboard keys (Enter, Tab, etc.) |
| **get_element_text** | Read text content from an element |
| **get_element_attribute** | Read any attribute (href, value, class, src, etc.) from an element |
| **execute_script** | Run arbitrary JavaScript in the browser — use for scrolling, DOM manipulation, batch-reading values, or clicking elements that resist normal interaction |
| **take_screenshot** | Capture the current page as an image. Can save to a file path |
| **window** | Manage tabs/windows — list, switch, switch to latest, close |
| **frame** | Switch into iframes or back to main page |
| **alert** | Handle browser dialogs (accept, dismiss, read text, send text) |
| **add_cookie** / **get_cookies** / **delete_cookie** | Manage cookies — useful for bypassing cookie consent walls or maintaining sessions |
| **upload_file** | Upload a file via a file input element |
| **diagnostics** | Read console logs, JS errors, and network activity captured via BiDi |
| **close_session** | Close the browser when done |

### Screenshot-Based Navigation

Selenium can take screenshots, which is valuable when you need to
**visually understand** what a page looks like — especially when element selectors are
unreliable or the page structure is unknown. The workflow:

1. Navigate to the page
2. Take a screenshot to see the current state
3. Identify elements visually, then use selectors or execute_script to interact
4. Take another screenshot to confirm the result

This is particularly useful for: archive search interfaces with unfamiliar layouts, foreign-
language sites where you can't read the element text programmatically, sites with heavy
JavaScript rendering where the DOM doesn't match what's displayed, and cookie/consent walls
where the button selector isn't obvious.

**But use screenshots sparingly** — they're slow and consume context. Prefer
get_element_text, get_element_attribute, or execute_script to read page state when you
know what you're looking for.

---

## Getting Around Blocks

Sites block automated access in different ways. Here's the escalation ladder — start at the
top (fastest) and work down only as needed:

### Level 0: Direct Fetch (fastest)

**Tools**: WebFetch, fetch MCP, tavily_extract
Try these first. WebFetch is fastest; use fetch MCP for clean markdown or chunked reading
of long pages; use tavily_extract if those fail or you need clean parsed content. They
handle most pages in under a second.

### Level 0.5: Alternative Engines via SearXNG

**Tool**: searxng_search
If WebSearch returns sparse or no results, try `searxng_search` with different engine
combinations before escalating to archives. Each engine indexes differently — what Google
misses, Brave or Bing may have. Use `searxng_search(engines: ["brave", "bing", "mojeek"])`
to search engines that are less likely to be blocking you. This is especially useful when
you suspect results are being filtered rather than absent.

### Level 1: Archived Copies (fast, avoids blocks entirely)

**Tools**: `query_wayback.py` (for Wayback Machine), cc_search, cc_fetch
If a site blocks you, check whether an archived copy exists. This **sidesteps all bot
detection** since you're fetching from archive.org or Common Crawl, not the original site.

**Wayback Machine** — best for sites that were popular or submitted for archiving. Works
especially well for:

- Sites behind paywalls that were once freely accessible
- Forums and wikis that have added aggressive bot detection since the content was posted
- Pages that have been taken down but were previously archived
- Search results pages that block automated access but were crawled before the block

**Tip**: Use `uv run scripts/query_wayback.py cdx "URL" --status 200` to find snapshots,
then `uv run scripts/query_wayback.py fetch "URL" --timestamp YYYYMMDD` to retrieve content.
The script handles retries automatically. Never use `WebFetch` for `web.archive.org` — it is
permanently blocked.

**Common Crawl** — complements Wayback Machine. Captures pages that were never submitted
to archive.org, especially smaller sites, niche forums, and pages that existed briefly.
Use `cc_search` to check if a URL was captured, then `cc_fetch` to retrieve the content.
Use `cc_batch_check` when you have a list of dead links and want to quickly check which
have archived copies.

### Level 2: Advanced Extraction (fast)

**Tools**: tavily_extract (with `extract_depth: "advanced"`)
tavily_extract's advanced mode can handle some protected pages, LinkedIn profiles, and
content behind light bot detection.

### Level 3: Selenium (slowest, most capable)

**Tools**: start_browser (`headless: true`), navigate, interact, send_keys, execute_script,
take_screenshot, add_cookie, diagnostics
Launches a full browser (headless by default). The **nuclear option** for blocked sites.

- **Visible browser when needed** — set `headless: false` to see exactly what's happening (only for debugging)
- **Cookie management** — inject cookies to skip consent walls or maintain login sessions
- **Network diagnostics** — see what requests are failing and why
- **Richer interaction** — xpath/css/id/name/class/tag locators, keyboard simulation,
  iframe switching, alert handling, file uploads
- **Multiple browser engines** — try Chrome, Firefox, or Edge if one is blocked
- **Execute arbitrary JS** — last resort for clicking elements that resist normal selectors

Use Selenium when: fetch-based tools fail, you need to see what's happening visually, the
site requires multi-step form interaction, or you need to manage cookies/sessions manually.

### Multi-Page Escalation

When crawling fails (tavily_crawl returns empty or incomplete results), escalate to browser
automation for multi-page discovery:

1. Try `tavily_map` → understand site structure
2. Try `tavily_crawl` → follow links and extract content
3. If crawl fails (JS-rendered, login required, pagination needs interaction):
   Use **Selenium** to navigate page by page — screenshot to understand
   layout, interact to paginate, extract content via `get_element_text` or `execute_script`

### Combined Strategy Example

A typical escalation for a blocked archive site:

1. Try `WebFetch` → blocked (403 or empty response)
2. Try Wayback Machine `search` → no snapshot. Try `cc_search` + `cc_fetch` → no capture either
3. Try `tavily_extract` with `extract_depth: "advanced"` → still blocked
4. Use `start_browser` (Selenium, headless) → `navigate` → `take_screenshot` to see
   the wall → `execute_script` to click accept → `take_screenshot` to confirm → proceed

**Always close browser sessions** when done (`close_session` for Selenium) to free resources.

---

## Tool Selection Quick Reference

| Task | Best Tool(s) |
|------|-------------|
| Quick web search | searxng_search (multi-engine) or WebSearch (fallback) |
| Multi-engine search with operator pass-through | searxng_search with `engines` param (e.g. `["google", "bing", "brave"]`) |
| Site-specific search (Google `site:` operator) | searxng_search with `site:` in query + `engines: ["google"]`, or tavily_search with `include_domains` |
| File/torrent search | searxng_search with `categories: ["files"]` (Anna's Archive, 1337x, Nyaa, Piratebay) |
| Video platform search | searxng_search with `categories: ["videos"]` (YouTube, PeerTube, Niconico, Bilibili) |
| Academic/science search | searxng_search with `categories: ["science"]` (arXiv, Google Scholar, Crossref) |
| Social media search | searxng_search with `categories: ["social_media"]` (Reddit, Mastodon, Lemmy) |
| News search | searxng_search with `categories: ["news"]` |
| Music search | searxng_search with `categories: ["music"]` (Bandcamp, Soundcloud, Genius) |
| Deep background research | tavily_research |
| Fetch a specific URL (quick) | WebFetch → fetch MCP (clean/chunked) → tavily_extract (protected) |
| Read a long page without blowing up context | fetch MCP with `max_length` + `start_index` pagination |
| Explore a website / multi-page discovery | tavily_map → tavily_crawl → browser automation if crawl fails |
| Search Internet Archive | ia_search |
| Check archived web pages | Wayback Machine `search` → `get` with timestamp |
| Search YouTube | ytdlp_search_videos |
| Get video info from URL | ytdlp_get_video_metadata |
| Read YouTube comments | ytdlp_get_video_comments |
| Download video/audio | ytdlp_download_video / ytdlp_download_audio |
| Analyze local video file technically | get_video_info (codecs, fps, resolution) |
| Visually inspect video content | extract_frames / generate_thumbnail_grid |
| AI-identify unknown video | ask_question_about_video |
| AI-identify unknown audio | ask_question_about_audio |
| Extract audio from video for analysis | extract_audio |
| Find a book / confirm it exists | Open Library API via WebFetch (`openlibrary.org/search.json?q=` or `/isbn/{isbn}.json`) |
| Find a book's author or related works | Open Library API via WebFetch (`openlibrary.org/authors/{id}.json`) |
| Search for digitized book scans | ia_search |
| Map a website's structure | tavily_map |
| Crawl a website systematically | tavily_crawl |
| Navigate interactive sites (JS rendering, cookie walls, multi-step) | Selenium |
| Bypass blocks via cached copies | `query_wayback.py fetch "URL" --timestamp YYYYMMDD` |
| Check if dead pages were captured | cc_search (specific URL) or cc_batch_check (multiple URLs) |
| Retrieve archived page content (Common Crawl) | cc_fetch (after cc_search gives you the record location) |
| Check if a dead domain was crawled | cc_domain_summary |
| Preserve a page before it disappears | Selenium: navigate to `web.archive.org/save/URL` |
| Look up a music release, artist, or recording | `query_musicbrainz.py` script (handles Lucene syntax, rate limiting, chaining) |
| Chain a MusicBrainz search to full detail lookup | `query_musicbrainz.py chain "artist:X AND recording:Y" --type recording --includes artists,releases` |
| Find structured facts about any entity (person, film, company) | Wikidata API via WebFetch (simple lookups) or `query_wikidata_sparql.py` (complex queries) |
| Run a SPARQL query against Wikidata | `query_wikidata_sparql.py` script (pre-built templates for films, TV, games, music) |
| Search Library of Congress collections | LOC API via WebFetch (append `?fo=json`) |
| Search historic US newspapers (1756–1963) | Chronicling America API via WebFetch |
| Look up a book by ISBN or identifier | Open Library API or HathiTrust API via WebFetch |
| Cross-reference a creator across national libraries | `trace_authority.py` script (chains VIAF, LOC, MusicBrainz, Wikidata, HathiTrust) |
| Look up VIAF authority record / extract linked IDs | `query_viaf.py` script (handles nested JSON, extracts all linked identifiers) |
| Search French national library (books, newspapers, music) | `query_gallica.py` script (handles CQL queries and XML parsing) |
| Search Japanese national library | `query_ndl.py` script (handles XML parsing and Japanese encoding) |

**API-first:** When a platform has an open API, prefer it over scraping the website. See
`references/open-apis.md` for endpoints and examples. For complex APIs (MusicBrainz, Gallica,
NDL, VIAF, Wikidata SPARQL), use the helper scripts in `scripts/` — they handle query
construction, rate limiting, pagination, and response parsing automatically.

**Script invocation pattern:**

```
uv run "$(find ~ -path '*/lost-media-search/scripts/<script_name>.py' -type f 2>/dev/null | head -1)" <args>
```

Cast a wide net first, then narrow. If the obvious paths dead-end, pivot creatively —
the whole point of lost media hunting is that the obvious approaches have already been tried.
