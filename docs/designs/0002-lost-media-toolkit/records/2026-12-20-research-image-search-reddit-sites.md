# 2026-12-20: research on reverse image search, Reddit and the lost media sites

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Report: reverse image search, Reddit and lost media sites (tested 2026-12-20)

Scratch files are in /tmp/claude-1000/s/061605493989/scratchpad/image-reddit/ (raw responses, the test images, and hashcmp.py).
The scratch folder was empty when I started, so this is all new work.
I did not change a git repo.
I made about 70 HTTP requests in total.

### Part 1: Reverse image search

| Route | Install level | Key/login | Tested result |
|---|---|---|---|
| trace.moe API (`POST api.trace.moe/search?cutBorders&anilistInfo`, upload or `?url=`) | 0 (curl), or 1 if we add a script | None. Quota 100 per IP (from `/me`), concurrency 1 | **Works.** A Cowboy Bebop ep 6 frame at 600 s, from the archive.org `.thumbs/` folder, gave similarity 1.0, ep 6, 597.9–600.3 s, in 0.35 s. A One Piece fan-art image gave 0.62, a wrong title (correct negative). |
| SauceNAO JSON API (`output_type=2`) | 0 | Free account key | **No key: 403 Cloudflare "Just a moment" challenge.** I stopped there. Current free limits were not verified (old wrapper code says 150 to 300 a day). |
| Google Cloud Vision web detection | 0 (REST) | Key and billing account | Not run. Pricing page: first 1,000 units a month free, then $3.50 per 1,000. It takes base64 content, so no public URL is necessary. |
| Bing Visual Search | n/a | n/a | **Gone.** Microsoft retired all Bing Search APIs on 2025-08-11. The replacement is "Grounding with Bing" in Azure AI Agents. It is not a reverse image API. |
| SerpApi `engine=google_lens` | 0 | Key (free account) | Not run. 250 searches a month free. It takes `url`, or `image_id` from an upload to SerpApi. |
| SearchApi `google_lens` | 0 | Key | Not run. 100 requests once, then paid. |
| Serper.dev | 0 | Key | 2,500 free queries once. I found no Lens endpoint on its page. |
| TinEye API | 0 | Paid bundle | Not run. Starts at about $200 for 5,000 searches (TinEye blog, undated). No free tier. |
| Yandex Cloud Search API v2 `search_by_image` | 0 | Yandex Cloud account, key and billing | Not run. Documented (url, inline data or CBIR id). Account friction is high. |
| Browser links: Lens `lens.google.com/uploadbyurl?url=`, Yandex `yandex.com/images/search?rpt=imageview&url=`, TinEye `tineye.com/search?url=`, Bing `bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:`, SauceNAO `saucenao.com/search.php?url=` | none | None | Not tested. The Playwright tool failed because Chrome is not installed, so a browser tool cannot be assumed. These links need a public image URL. |
| imagehash (compare candidates locally) | 1 (`uv run --with imagehash`) | None | **Works, about 7 s cold.** The same frame at 360p and 480p gave phash 0. A frame 60 s later gave 32. An unrelated image gave 28. |
| CLIP similarity (open_clip / sentence-transformers) | 1, but pulls torch (about 1 GB or more) | None | Not tested, because of the size. |

**Baseline (zero keys):**

1. Use trace.moe for anime.
   It accepts an upload, so no public URL is necessary.
2. For all other images, give the user search links for Lens, Yandex, TinEye and Bing.
   Use a browser tool only when the harness has one.
3. Use imagehash to confirm candidate frames.

**Optional keys:** SerpApi (Lens, 250 a month free) is the best upgrade.
Google Vision has 1,000 a month free but needs billing.
SauceNAO needs an account.

**Privacy:** A local frame needs a public URL for the link route.
If you upload it to catbox, imgur or 0x0, the image becomes public and can stay online.
Tell the user this and ask before an upload.
Where possible, use the archive.org `.thumbs/` frame URLs or the source page's own image URL.
The routes that accept an upload with no public host are trace.moe, Vision (base64), SerpApi (`image_id`) and Yandex (inline data).

**Script or prose:** Write this as prose with curl examples. trace.moe is one request.
The edge cases to put in the prose:

- Treat similarity below 0.9 as no match.
- Use `cutBorders`.
- The quota is per IP.
- archive.org frames are in `<id>.thumbs/` at about 60 s steps.

A script is useful only if we bundle imagehash comparison.

### Part 2: Reddit with no credentials

| Route | Install level | Key/login | Tested result |
|---|---|---|---|
| `www.reddit.com/r/lostmedia/new.json`, `search.json`, thread `/comments/<id>/.json` (curl, honest UA) | 0 | None | **403 "You've been blocked by network security"** on all three. |
| `old.reddit.com/.../new.json` | 0 | None | **302 to `/login/?reason=lor2`.** Old Reddit is now limited to logged-in users. |
| `.rss` (subreddit, thread, search) | 0 | None | **404 Atom "Not Found"**, then **429**. The headers show `x-ratelimit-remaining: 0.0` after one call. |
| `oauth.reddit.com` with no token | 0 | None | 403 |
| WebFetch on reddit.com | tool | None | **The tool refuses:** "unable to fetch from <https://www.reddit.com>". |
| WebSearch `site:reddit.com/r/lostmedia ...` | tool | None | Weak. The test query returned no r/lostmedia hits. |
| **Arctic Shift API** (`arctic-shift.photon-reddit.com/api/...`) | 0 (curl or WebFetch) | None | **Works:** subreddit listing (newest post 2026-12-17, about 3 days lag), `title=` search with a date range, `comments/tree?link_id=` (also through WebFetch), comment `body=` search with a 6-month range, and `format=rss`. **Fails:** the full-text post search (`query=`, `selftext=`) gave 422 "Timeout. Maybe slow down a bit" on 6 tries. `title=` with no date range also gave 422. |
| PullPush (`api.pullpush.io`) | 0 | None | **Down:** the API timed out at 25 s and 60 s on IPv4 and IPv6. `pullpush.io` returns a 403 Cloudflare challenge. |

**Policy:** Self-service API keys ended in November 2025 under the Responsible Builder Policy, and access now needs manual approval.
TechCrunch (2026-09-30) and other reports give these dates:

- RSS ended on 2026-11-13.
- New requests for public API access stopped on 2026-10-31.
- Unregistered apps lose access on 2027-01-12.
- All public API access ends in March 2027.
- The replacements are Devvit (it runs on Reddit, with no Python) or commercial contracts.

So a normal user cannot make a new app now.
I did not read Reddit's own announcement post, because the help centre gave a 403 and reddit.com is blocked.

**`discover_reddit_threads.py`** uses redditwarp with anonymous <https://www.reddit.com> access.
It gets hot, new or top lists and comment trees, takes a random sample and writes markdown.
Those endpoints now return 403 or a login redirect, so the script does not work.
I did not run it.
Delete it.

**Recommendation:** Use prose that tells the agent how to call Arctic Shift with curl or WebFetch, and how to search r/lostmedia through a search engine.
Reddit itself has no keyless route.
The edge cases:

- Always give `after`/`before` (a year or less) on big subreddits.
- Use `title=` for posts and `body=` with `subreddit` for comments.
- `fields` does not accept `permalink`.
- Scores are 0 or 1 for about 36 hours after a post.
- Read `X-RateLimit-Reset` on a 429.
- WebFetch hides the error body on a 422 or 400, so use curl to diagnose.
- Arctic Shift gets its data from Reddit, so it can stop updating after March 2027.

A small script can be worth it only for retry with back-off and for flattening the comment tree.
Confidence: high for the blocks.
Medium for the policy dates (secondary sources agree, but I did not read Reddit's primary post).

### Part 3: Lost media community sites

| Route | Install level | Key/login | Tested result |
|---|---|---|---|
| LMW MediaWiki API `lostmediawiki.com/w/api.php` (curl and WebFetch) | 0 | None | **200 JSON.** It is MediaWiki 1.43. Search, `generator=search&redirects=1`, `action=parse` (wikitext, images, external links) and `prop=extracts&explaintext` (TextExtracts) all work. `/api.php` (the wrong path) gives a 403 challenge. |
| LMW article HTML and `Special:Search` (curl and WebFetch) | 0 | None | **403, `cf-mitigated: challenge`.** I stopped there. |
| WebSearch `site:lostmediawiki.com` | tool | None | Works. It found the article. |
| Wayback copy of an LMW article | 0 | None | 200, real content (snapshot from 2025-05). The CDX API lists forum thread captures. |
| LMW forum (ProBoards) home, boards, thread pages (curl and WebFetch) | 0 | None | **200, no challenge.** There are 10 boards. Lost media has 308 pages and Unidentified has 132. WebFetch read page 8 of an 8-page thread (14 posts, authors, dates, image URLs). Use `?page=N`. Board HTML has a JSON block (`proboards.thread`) with post counts. |
| LMW forum search `/search/results` | 0 | None | **"Captcha failed"** for guests. Not usable. |
| LMW forum RSS `/rss/public` | 0 | None | 200. It gives the 25 most recently active threads, with titles only. |
| WebSearch `site:forums.lostmediawiki.com` | tool | None | Works, but coverage is incomplete. |
| Lost Media Archive (Fandom) `lostmediaarchive.fandom.com/api.php` | 0 | None | **200.** `list=search` and `action=parse` work. There is no TextExtracts and no snippets. The HTML gives a 403 challenge with curl, and WebFetch gets **402 Payment Required**. |
| r/lostmedia wiki | 0 | None | Reddit is blocked. Wayback has `/r/lostmedia/wiki/index` (2025-09). |
| Discord (official Lost Media server, 173 servers tagged `lost-media` on Disboard) | n/a | Login | Not readable by an agent. Refer the user to them. I found no "Lost Media Busters" hub. |

**Reliable routes for an agent:**

- Search the wiki: use the API (`generator=search&redirects=1`), because many search hits are redirects.
  Use `site:` search as a second route.
- Read an article: use `action=parse&prop=wikitext|images|externallinks`, or `extracts` for plain text.
  To get image URLs, use `prop=imageinfo&iiprop=url`.
- Search the forum: use `site:forums.lostmediawiki.com`, the RSS feed and board listings.
  Native forum search is captcha-gated.
- Read a long thread: WebFetch or curl each `?page=N` up to the last page number in the pagination.

**The old LMW scripts:** Both run headless Chrome with a spoofed desktop-Chrome User-Agent.
That is browser impersonation, so I did not run them.
They are no longer necessary, because the forum serves plain requests.
You can delete them.

**What the agent loses without them:**

1. Automatic pagination into one markdown file.
   The agent must loop `?page=N`, and WebFetch summarises each page in a lossy way: it said a "Next" link was present on the last page.
2. Image download with local paths.
   WebFetch shows the image URLs but does not save the files.
   The agent can curl `storage.proboards.com` images.
3. The random board sampling of `discover_lmw_threads.py`, which was a harness tool, not a user feature.

A short prose recipe covers items 1 and 2.
If thread reads become frequent, a small stdlib script for "fetch all pages to markdown and download images" is reasonable, but it must use plain HTTP.

### Not tested, and confidence

Not tested: any keyed API (SauceNAO, Vision, SerpApi, SearchApi, TinEye, Yandex), the browser search links, CLIP, uploads to public hosts (no posting was allowed), and Reddit's primary policy text.

Confidence: high for the tested status codes and routes.
Medium for the vendor free tiers, which come from vendor pages and blogs.
Results can depend on IP, especially Reddit's "network security" block and the trace.moe per-IP quota.
