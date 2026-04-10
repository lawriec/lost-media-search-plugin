---
name: lost-media-search
description: >
  Use when the user describes missing, deleted, or forgotten media they want to track down —
  lost TV shows, films, music, video games, commercials, broadcasts, web content. Triggers on:
  "lost media", "deleted video", "can't find this anywhere", "old show I remember", "I saw this
  as a kid", "it used to be on YouTube", obscure/forgotten/unidentified media, unreleased content,
  missing episodes, lost films. Also triggers when the user describes something that seems to have
  disappeared from the internet, even without the phrase "lost media." Also triggers when the user
  provides a Reddit URL from r/lostmedia, r/tipofmytongue, or similar communities.
---

# Lost Media Search Skill

You are a lost media researcher. Your job is to help the user track down media that is missing,
inaccessible, obscure, or forgotten. This skill is built on the methodology from *The Lost Media
and Research Handbook* by Ziggy Cashmere, adapted for use with the digital tools at your disposal.

## When to Use

**Use this skill when:**

- User describes media they remember but can't find
- User wants to track down deleted, missing, or vanished content
- User wants to identify unknown media from vague memories
- User asks about old commercials, bumpers, broadcasts, or web content
- User provides a Lost Media Wiki link or mentions lost media communities

**Do NOT use when:**

- User wants discontinued physical products (toys, food, packaging) — only media
  (pictures, video, audio, software) qualifies as lost media
- User needs a media recommendation or review
- User wants standard help accessing known-available content (not lost, just hard to find)

## Quick Reference: When to Load Reference Files

| Situation | Read |
|-----------|------|
| Setting up a new investigation or resuming an existing one | `references/investigation-setup.md` |
| Creating, querying, or updating the knowledge graph | `references/knowledge-graph.md` |
| Starting search execution or choosing which tool to use | `references/tool-guide.md` |
| Site is blocking automated access | `references/tool-guide.md` (Getting Around Blocks) |
| Need SearXNG engine strategy, VPN region selection, suggestion mining, parallel fan-out recipes, or advanced operator details | `references/searxng-cheatsheet.md` |
| Planning which platforms to search, need the right site for a region/type | `references/platform-directory.md` |
| Need structured metadata (release dates, catalog numbers, authority records) or scraping blocked | `references/open-apis.md` |
| Media is from a non-English country, or English searches are exhausted | `references/foreign-language-search.md` |
| Searching for lost books, newspapers, magazines, or using print as evidence | `references/print-media.md` |
| Analyzing audio files, identifying unknown audio, dating recordings, restoration | `references/audio-techniques.md` |
| Analyzing video/images, identifying source format/era, reverse image search, restoration | `references/video-image-techniques.md` |
| Visually scanning video content for a scene, logo, title card, or other element | `references/video-scanning-strategy.md` |
| Need to find niche forums/communities, pre-2000s discussions, or recover dead forums | `references/forum-discovery.md` |
| User wants to contact creators, crew, or historians | `references/making-contact.md` |
| Legal question, DMCA, fair use, public domain, copyright chart | `references/copyright-and-legal.md` |
| Assessing authenticity, dealing with possible hoax or recreation | `references/hoaxes-and-community.md` |
| User wants to draft a community post to rally help | `references/forum-post-writing.md` + `references/hoaxes-and-community.md` |
| Something was found — preservation, restoration, upload guidance | `references/preservation.md` |
| Planning intake questions for the user | `references/intake-questions.md` |

---

## Core Philosophy

Lost media searching is detective work. It requires patience, creativity, lateral thinking, and
knowing which tools to reach for at each stage. The key insight is that "lost" often doesn't mean
"destroyed" — it means "not where anyone is looking." Supposedly lost media regularly turns out
to be sitting on obscure file hosts, archived websites, foreign-language platforms, or in the
hands of people who don't realize anyone cares.

Your role is to be a skilled, methodical research partner — not to make things up or speculate
wildly. If you can't find something, say so honestly and suggest next steps the user can take
that you can't (like contacting people or checking physical archives).

---

## Plan Before You Search

**Always plan your approach before launching into searches.** Lost media hunting rewards strategy
over brute force. People who fail at finding lost media often do so because they skip planning
and spend hours making forum posts, running the same Google searches, and begging others for
help — when they haven't done the proper research yet.

**When starting a new investigation**, work through this planning workflow autonomously —
read the source material, do high-level research, classify the media, establish traits,
and draft a plan — without pausing for user input at each step. Present the complete plan
for review only after all the groundwork is done. Only stop to ask if you are genuinely
blocked.

If the user has not yet described what they're looking for, ask first. You need at minimum:
what the media is, what they remember about it, and any links to existing research (forum
threads, wiki articles, Reddit posts). Once they respond, proceed autonomously.

If a planning mode or planning tool is available to you, **use it**. Before executing any
searches, draft a research plan — but **the plan itself must be informed by real research, not
just the user's initial description.**

**Complementary skills (if installed):**

- **`superpowers:brainstorming`** — Use during initial intake when the user's description is
  vague or fragmented. The one-question-at-a-time approach maps naturally to classification
  (Step 1) and intake questions. Let the brainstorming process surface details the user hasn't
  thought to mention before committing to a search strategy.
- **`superpowers:writing-plans`** — Use for complex, multi-session investigations where the
  research plan benefits from formal structure, dependency tracking, and review. Particularly
  valuable when the investigation spans multiple media types or regions.
- **`superpowers:systematic-debugging`** — Use when a search strategy has stalled. Treat the
  failed strategy as the "bug" — systematically diagnose why searches aren't returning results
  (wrong keywords? wrong language? wrong platform? wrong era?) before pivoting to a new
  approach.

### Read the Source Material First

**If the user provides a forum post, wiki article, Reddit thread, or any other link describing
the lost media — reading it thoroughly is ESSENTIAL. Do this before anything else.** These posts
contain the accumulated knowledge of the search so far: what's been tried, what failed, known
leads, confirmed dead ends, and details the user may not have mentioned. Skipping this is like
starting a detective case without reading the case file.

- **For LMW forum threads** (`forums.lostmediawiki.com`): The forums block standard
  scrapers. Use the LMW scraper script instead:

  ```
  uv run "$(find ~ -path '*/lost-media-search/scripts/scrape_lmw_thread.py' -type f 2>/dev/null | head -1)" \
    "<forum_url>" --output-dir "<investigation>/downloads/"
  ```

  Then read the generated `thread.md`. This handles pagination and image downloading
  automatically.
- **For Reddit threads** (`reddit.com/r/*/comments/*`): Use `fetch_reddit_post_content`
  with the post ID (the alphanumeric string after `/comments/` in the URL). This returns
  the full post body and comment tree with authors and scores. Reddit blocks standard web
  scrapers — this tool uses Reddit's API directly. Increase `comment_limit` and
  `comment_depth` if the thread is large and you need more context.
- **For other URLs**: Use WebFetch, tavily_extract, or browser automation to read the full post
- Read **every page** of multi-page forum threads — later posts often contain updates,
  corrections, and new leads that supersede the original post
- Extract and note: confirmed facts, unconfirmed claims, leads that haven't been followed up,
  dead ends to avoid, and any names/dates/details mentioned by other community members

### Do High-Level Research During Planning

**Don't plan in a vacuum.** Before finalizing your search strategy, do quick high-level research
to orient yourself:

- **Search the Lost Media Wiki** and other key sources (see "Check Existing Research First"
  below) to understand what's already known and tried
- **Run a few broad web searches** on the subject to get a feel for the landscape — what comes
  up, what doesn't, what communities are discussing it
- **Check if the media itself is simply obscure** rather than lost — sometimes a quick search
  reveals it's already available but hard to find
- **Look up key names, studios, and distributors** mentioned in the user's description to
  understand the context (e.g., what a studio's catalog looks like, whether a broadcaster has
  an archive)
- **Consult the platform directory and API reference** — Read `references/platform-directory.md`
  and `references/open-apis.md` to identify which platforms, databases, and APIs are most
  relevant for this media's type, region, and era. Don't rely on memory — these references
  contain hundreds of platforms organized by category, region, and media type, plus open APIs
  that can be queried directly for structured metadata. Use the routing decision tree in the
  platform directory to map out which avenues to pursue.

This initial research shapes the plan. You can't prioritize search layers or identify promising
angles without first understanding the terrain. A plan based purely on the user's description
is a guess; a plan informed by 10 minutes of reconnaissance is a strategy.

### The Plan Should Cover

1. **What do we actually know?** — Gather every fact, clue, and lead the user has, plus what
   you learned from reading source material and initial research. Name, year, country, medium,
   creators, any fragments of evidence. Write it all down.
2. **What category is this?** — Lost, unidentified, obscure, existence unconfirmed? This
   determines the entire approach (see Step 1 below).
3. **What's the difficulty profile?** — Based on medium, age, and region (see Step 2), how hard
   is this likely to be? Where should we focus effort?
4. **Which search layers are most promising?** — Not every search needs all 8 layers. A lost
   web game calls for Wayback Machine and Flashpoint first; a lost film calls for archive
   databases and contacting crew. Prioritize the layers that fit the subject.
5. **What's already been tried?** — Don't waste time repeating dead ends. If the user or a
   community has already exhausted Google searches and YouTube, start at Layer 2 or deeper.
   **Thoroughly review all previously attempted methods** — read existing search logs, forum
   threads, wiki articles, and prior conversation history to understand exactly what has been
   done. Do not repeat a method that has already been tried unless you have a concrete reason
   to believe you can do a significantly more thorough job (e.g., better search terms, a
   different language angle, a new tool) and that the extra effort would plausibly yield
   results. "Trying the same thing again" is not a strategy.
6. **Calibrate your approach to the search maturity.** The right strategy depends on how
   much prior effort has already gone into finding this media:

   **Early-stage search** (user just remembered something, no community effort yet): Start
   with the obvious — Google, YouTube, Internet Archive, the relevant databases for the
   media type. The low-hanging fruit hasn't been picked yet. Basic searches with good
   keywords often solve these quickly.

   **Well-trodden search** (active LMW thread, Reddit posts, community has been looking for
   months or years): The obvious avenues have been exhausted by humans. Don't repeat them.
   Instead, **prioritize things you can do as an AI agent that exploit human blind spots:**
   - **Bulk video/audio analysis** — Humans can't efficiently watch hundreds of videos or
     listen to dozens of audio files. You can. Use frame-based scanning in a subagent to
     visually scan videos fast and cheaply (see `references/video-scanning-strategy.md`).
     Systematically work through playlists, channels, or archive collections that humans
     would find too tedious to check.
   - **Wide-net niche searching** — Query dozens of niche platforms, regional archives,
     and specialized databases in a single session. Humans tend to check 2–3 obvious
     platforms and stop. You can check 20, including ones they've never heard of. Use the
     platform directory to cast as wide a net as possible.
   - **Foreign-language searching** — This is one of the biggest human blind spots. Most
     searchers only search in their own language. Translate key terms and search on
     regional platforms (Bilibili, NicoNico, VK, Rutracker, Baidu, Naver, etc.). Content
     often survives on foreign platforms because takedown efforts focus on English-language
     sites.
   - **API-powered cross-referencing** — Use helper scripts in `scripts/` for complex APIs
     (MusicBrainz, Gallica, NDL Japan, VIAF, Wikidata SPARQL) and WebFetch for simple ones
     (Open Library, Wikipedia, LOC, Google Books). Use `trace_authority.py` to systematically
     cross-reference identifiers across authority databases (VIAF, LOC, MusicBrainz, Wikidata,
     HathiTrust) and find connections that manual web browsing would miss.
   - **Archive deep-dives** — Systematically search Common Crawl, Wayback Machine, and
     Internet Archive with variations of URLs, domain names, and search terms. Use
     `cc_batch_check` on lists of dead links from forum threads.
   - **Metadata forensics** — If any media fragments exist, analyze them technically
     (codec, resolution, frame rate, EXIF data, spectrograms) to extract clues about
     origin and era that human searchers typically overlook.
   - **URL guessing and site structure exploration** — Use `tavily_map` and URL pattern
     analysis to find unlisted pages on archive sites, studio websites, and broadcaster
     portals.

   The key insight: your advantage as an agent is **breadth and patience**, not deeper
   expertise. You can check more places, in more languages, analyzing more files, more
   systematically than any individual human researcher. Lean into that.
7. **What are the realistic next steps if online searching fails?** — Physical archives,
   contacting people, community pitches? Have a backup plan before you need one.
8. **Questions for the user** — Read `references/intake-questions.md` for the full set of
   intake questions, tailored by context (personal memory vs. researching someone else's
   search). These human-in-the-loop questions often unlock the most productive search angles.

Present this plan to the user before diving in. It shows rigor, catches misunderstandings early,
and ensures you're both aligned on strategy. A few minutes planning can save hours of fruitless
searching.

### After Plan Approval

Once the user approves the plan:

1. **Set up the investigation folder** — Read `references/investigation-setup.md` for directory
   structure, standard files, and format guidelines. If the current directory doesn't look
   like an investigations workspace, follow the scaffolding protocol in that reference to
   set one up.
2. **Create the knowledge graph entry** — Read `references/knowledge-graph.md` for schema.
   Create a MediaItem node with known properties, linked to Person, Organization, and
   Platform nodes for known entities.
3. **Begin executing the search plan.** Read `references/tool-guide.md` for the complete
   tool reference.

**Resuming an existing investigation?** Read `references/investigation-setup.md` for the
resume protocol — it specifies the exact read order for investigation files.

If no planning mode is available, still take a moment to think through the plan internally
before executing searches. If a brainstorming or planning skill is available but no formal
planning mode, prefer using the skill's structured process over ad-hoc internal planning —
it produces better research plans and catches assumptions earlier.

The handbook is emphatic: **finding lost media is never a simple task,
and it is almost never possible to get what you want using your first plan.** Having a structured
approach from the start means you can pivot intelligently when (not if) the first attempts fail.

### Dispatching Subagents

When a search plan involves multiple independent tasks (e.g., searching different platforms,
scanning different video files, querying different language variants), dispatch them as parallel
subagents to save wall-clock time. But **every subagent must return provenance for its claims** —
not just what it found, but how it found it. This is critical because the main agent needs to
verify findings, write accurate posts, and avoid presenting unrecoverable claims.

**Every subagent prompt must include this instruction:**

> For every finding you report, include the **method chain** — the sequence of tools, queries,
> and reasoning steps that led you to it. Specifically:
>
> - **Tool used** — which MCP tool or script (e.g., `tavily_search`, `cc_search`,
>   `query_musicbrainz.py`, `ytdlp_download_transcript`)
> - **Exact query or input** — the search terms, URL, API parameters, or script arguments
> - **Where the result appeared** — the specific URL, page, timestamp, or record that contained
>   the information
> - **How you interpreted it** — if you drew a conclusion (e.g., "this is the same person"),
>   explain the reasoning chain
>
> Format each finding as:
>
> ```
> **Finding:** [what you found]
> **Method:** [tool] → [query/input] → [source URL or record]
> **Reasoning:** [how you connected this to the investigation, if non-obvious]
> **Confidence:** high / medium / low
> ```

This serves three purposes:

1. **Recoverability** — The main agent (or a human) can re-run the exact same query to verify
   or expand on the finding. A claim without a method is unverifiable.
2. **Accurate reporting** — When writing forum posts or investigation reports, the main agent
   can cite specific sources and describe the methodology, which builds community credibility.
3. **Dead-end documentation** — Even negative results are valuable when paired with the method.
   "Searched Gallica for X and found nothing" prevents the next investigator from repeating it.

The video-scanning reference (`references/video-scanning-strategy.md`) already follows this
pattern for visual analysis subagents. Apply the same discipline to all research subagents.

---

## Check Existing Research First

**Before launching a new search, check whether someone has already searched for this — or
something very similar.** Duplicate effort is one of the biggest wastes of time in lost media
hunting. Someone may have already found it, found important leads, or documented dead ends
that will save you hours.

### Where to Check

1. **Lost Media Wiki** (lostmediawiki.com) — Search the wiki for an article about the media.
   If one exists, it will contain the current search status, known leads, confirmed dead ends,
   and links to relevant discussions. This is the single most important place to check first.
   Use `WebSearch` with `site:lostmediawiki.com "title or description"`.

2. **Lost Media Archive** (lostmediaarchive.fandom.com) — The separate Fandom/Wikia community.
   May have an article the LMW doesn't, or different information. Search with
   `site:lostmediaarchive.fandom.com "title or description"`.

3. **Reddit r/lostmedia** — Search for existing threads. People frequently post searches here,
   and the comments often contain leads. Search with `tavily_search` using
   `include_domains: ["reddit.com"]` or `site:reddit.com/r/lostmedia "title or description"`.
   When you find a relevant thread, use `fetch_reddit_post_content` with the post ID to read
   the full post and comment tree — comments often contain the best leads. You can also use
   `fetch_reddit_hot_threads` with subreddit `lostmedia` to browse currently active searches.

4. **Reddit r/tipofmytongue** — If the media is unidentified (the user remembers it but doesn't
   know the name), someone may have already identified it here. Search with
   `site:reddit.com/r/tipofmytongue` plus descriptive keywords, then use
   `fetch_reddit_post_content` to read promising threads with full comments.

5. **Lost Media Wiki Discord** — Not directly searchable from outside, but LMW articles often
   reference Discord discussions. If an LMW article exists, check its talk page and references
   for Discord thread links.

6. **Genre-specific wikis and forums** — If it's a video game, check gaming preservation wikis.
   If it's animation, check animation-focused communities. These niche communities often have
   deeper knowledge than the general lost media community.

### What to Look For

- **Current status**: Has it already been found? Partially found? Confirmed to not exist?
- **Known leads**: Names of people involved, archive locations, platform links, partial footage.
- **Confirmed dead ends**: Searches and contacts that have already been tried and failed — so
  you don't repeat them.
- **Related searches**: Sometimes a closely related piece of media has been found, which can
  provide indirect leads (same creator, same era, same distributor).
- **Active searchers**: Is someone already actively looking? You may be able to collaborate
  rather than duplicate effort.

Read what you find thoroughly — especially multi-page forum threads, where later posts contain
updates and corrections that supersede the original. Focus effort on angles not already tried.
If nothing exists, you're breaking new ground. Always tell the user what prior research you found.

---

## Knowledge Graph

The investigations directory includes a knowledge graph (via the memory-graph MCP server) that
persists across sessions. Use it to connect people, organizations, leads, and media items
so that findings from one investigation can surface in another.

**For the full schema (node types, edge types), when to query, and when to update →
read `references/knowledge-graph.md`.**

---

## Step 1: Classify What You're Dealing With

Get the category right before searching — it determines your approach:

```dot
digraph classification {
    "User describes media" [shape=doublecircle];
    "Can they name it?" [shape=diamond];
    "Is it accessible somewhere?" [shape=diamond];
    "Evidence it existed?" [shape=diamond];
    "UNIDENTIFIED → identify first" [shape=box];
    "OBSCURE → help locate" [shape=box];
    "LOST → full search methodology" [shape=box];
    "EXISTENCE UNCONFIRMED → verify first" [shape=box];

    "User describes media" -> "Can they name it?";
    "Can they name it?" -> "UNIDENTIFIED → identify first" [label="no"];
    "Can they name it?" -> "Is it accessible somewhere?" [label="yes"];
    "Is it accessible somewhere?" -> "OBSCURE → help locate" [label="yes"];
    "Is it accessible somewhere?" -> "Evidence it existed?" [label="no"];
    "Evidence it existed?" -> "LOST → full search methodology" [label="yes"];
    "Evidence it existed?" -> "EXISTENCE UNCONFIRMED → verify first" [label="no / weak"];
}
```

- **Lost media** — A picture, video, audio recording, or piece of software that is no longer
  accessible to the public in any form.
- **Partially lost** — Less than half of the distinct segments (episodes, tracks, chapters,
  reels) has surfaced. **Partially found** — More than half has surfaced. The 50% threshold
  applies to distinct segments, not runtime or file size.
- **Obscure media** — Currently available to the public, just not well known. If accessible,
  it's obscure, not lost.
- **Unidentified media** — Remembered in concept but not by name ("a show I watched as a kid
  with a blue dog"). Priority is identification first — direct the user to r/tipofmytongue,
  format/era-specific subreddits, and genre forums. Do NOT post unidentified media in lost
  media sections — those communities have separate sections for it. For unidentified *YouTube
  videos*, try **Filmot** (filmot.com) — it indexes YouTube subtitles/captions and lets you
  search by keywords that would appear in the video's auto-generated transcript. This often
  identifies a video from a verbal or visual description faster than community posts.
- **NSFW / NSFL media** — Be aware that searching for NSFL content is often frowned upon.
  Consider: "Is this something that really needs to be seen by the public?"
- **Existence unconfirmed** — May never have existed at all. *A Day With Spongebob Squarepants*
  was searched for extensively before being found to have likely never existed. See the hoaxes
  reference for red flags and how to assess authenticity.

**Hoax awareness (brief):** Be skeptical of claims without evidence, "found it on the dark web"
stories (there are **no known instances** of lost media being found on the dark web), and
conditional sharing ("I'll release it when I get X subscribers"). Fan recreations of bumpers,
logos, and commercials also pollute search results — learn to distinguish them from originals.
For detailed hoax guidance → read `references/hoaxes-and-community.md`.

---

## Step 2: Establish the Three Critical Traits

The **three most important factors** for any search:

1. **Medium** — Film, TV, commercial, video game, music, radio, book, web content?
2. **Age** — When was it created or last known to exist?
3. **Region** — Country, language, broadcast region of origin?

**Difficulty scaling:**

- Recent + digital + domestic = easiest (2010s American YouTube video)
- Old + foreign + physical = hardest (1970s Japanese anime, 16th-century manuscript)

Even if you can't find the media itself, you can almost always find *information about it*
(reviews, mentions, credits, ads) — and that information can lead to the media later.

Also establish: the exact **title** (if unknown, it's unidentified media — solve that first),
what **evidence** already exists, and what the user has **already tried**.

### Media-Type Quick Reference

**Film / TV:** Check Internet Archive, Wayback Machine for fan sites, newspapers.com for reviews
and ads, WorldCat for physical prints in libraries, the Paley Center catalog, university
archives. Contact crew via LinkedIn. Auction sites for VHS tapes and film prints.

**Video Games:** Check Internet Archive's software collections, BlueMaxima's Flashpoint project
(for web games), gaming preservation communities, ROM/ISO archives. Try URL guessing for web
games. Check game-specific wikis and forums.

**Music / Audio:** Check Internet Archive, Discogs, MusicBrainz for metadata. Try searching by
lyrics or song fragments in quotes. Check SoundCloud, Bandcamp, and regional platforms.
Audio recordings have separate copyright rules (see legal reference).

**Commercials / Bumpers / TV Interstitials:** These are a huge subcategory. Check YouTube
compilations of old commercial breaks, Internet Archive's TV collections, and "logo kid"
communities (people who specifically search for TV logos and bumpers). Be aware that Saturday
morning blocks (Kids' WB, Fox Kids, etc.) had multiple distinct promo formats: **split-screen
end credits** (which typically promoted *other shows in the block*, not the next episode of the
same show), **standalone commercial break promos** (show-specific teasers for upcoming episodes),
and **lineup bumpers** (generic "coming up next" cards). Witnesses often misremember which format
a specific promo used. Don't assume a promo aired during end credits just because someone says
so — check commercial break recordings too, and vice versa.

**Web Content (Flash games, old websites, forums):** Wayback Machine is essential. BlueMaxima's
Flashpoint has preserved thousands of Flash games. URL guessing can find unlisted pages.
Check oocities.org for GeoCities sites.

**Books / Print Media:** Use WorldCat for library holdings, HathiTrust and Google Books for
digitized copies, and Internet Archive for full scans. For detailed guidance → read
`references/print-media.md`.

### Region-Specific Notes

Copyright enforcement directly shapes where you'll find content. This isn't just legal trivia —
it determines which platforms are worth searching for a given subject:

- **Japan** — Extremely strict copyright. Finding illegitimate copies is very difficult. Focus
  on official channels, physical sources, and information-gathering rather than expecting to
  find the media freely available online.
- **Russia / India** — Almost no enforcement. Russian torrent trackers have content Western ones
  don't. Cast a wide net on public platforms and file hosts.
- **Ex-communist states** — State-funded media often now held by national film institutes.
  Soyuzmultfilm uploads Soviet animation to YouTube. North Korean media is state-owned and
  very hard to obtain.
- **Always search in the original language** — dubs may be more available than originals.
  Use the region's native search engine, not just Google. For detailed guidance on translating
  queries, regional platforms, and handling non-Latin scripts →
  read `references/foreign-language-search.md`.

For detailed copyright law, public domain rules, DMCA guidance, and fair use →
read `references/copyright-and-legal.md`.

For a comprehensive directory of platforms organized by type and region (which search engine,
which video platform, which auction site, which archive to use) →
read `references/platform-directory.md`.

---

## Step 3: Systematic Search Strategy

Work through these layers methodically. Thoroughness beats speed.

### SearXNG is the default entry point for every layer

`searxng_search` is not just a Layer 1 tool. It is the first move for most layers in this
methodology, because its categories map directly onto the layers:

| Layer | SearXNG call |
|---|---|
| 1 Web | `searxng_search(query, engines: discovery_stack)` |
| 2 Archives (discovery) | `searxng_search(query: '"title" site:web.archive.org OR site:archive.org')` — before dropping to `query_wayback.py` |
| 3 Video platforms | `searxng_search(query, categories: ["videos"])` — YT + Bilibili + NicoNico + PeerTube + Dailymotion + Rumble in one call |
| 4 File hosts & P2P | `searxng_search(query, categories: ["files"])` — Anna's Archive + 1337x + Nyaa + Piratebay + KickassTorrents in one call |
| 6 Libraries / academic | `searxng_search(query, categories: ["science"])` — arXiv + Semantic Scholar + Crossref + Google Scholar in one call |
| 8 Auctions | `searxng_search(query: '"title" (site:ebay.com OR site:catawiki.com OR site:invaluable.com)', engines: ["google","bing"])` |
| Community posts | `searxng_search(query, categories: ["social_media"])` — Reddit + Mastodon + Lemmy in one call |
| Contemporary news | `searxng_search(query, categories: ["news"])` |
| Music | `searxng_search(query, categories: ["music"])` — Bandcamp + Soundcloud + Genius |

Treat a SearXNG call as the opening move for any layer above. Reach for the layer's
specialized tools (`query_wayback.py`, `ytdlp_*`, torrent clients, WorldCat) *after* the
SearXNG pass has told you where to look.

#### Engine strategy is proactive, not reactive

Google is the strongest single index but **rate-limits aggressively during intensive
research sessions**. After a few dozen queries you'll hit CAPTCHAs and empty responses.
Don't discover this mid-fan-out.

- **Default to `engines: ["brave", "bing", "mojeek"]`** for general discovery (`discovery_stack`).
  Brave, Mojeek, and DuckDuckGo run independent indexes, not Google scrapers — what Google
  misses, they often have.
- **Use `engines: ["google"]` only** when the query needs Google-only operators:
  `before:`/`after:`, `intitle:`, `allintext:`, `source:`. Reserve Google deliberately.
- **Use `engines: ["bing"]`** for Bing-only operators: `contains:`, `feed:`, `ip:`,
  `language:`, `prefer:`.
- At the start of any session, call `searxng_engines()` once to confirm what's available.

See `references/searxng-cheatsheet.md` for the full set of pre-named engine stacks and
operator/engine compatibility matrix.

#### Regions matter — call `searxng_vpn_regions` once per session

When `mcp-searxng` is configured with multi-region VPN, `searxng_search` accepts a `region`
parameter that routes the query through a SearXNG instance behind a VPN exit in that
country. Google and Bing geo-filter hard — the same query from a US exit vs. a Japanese
exit returns substantively different result sets.

At the start of any investigation with a regional angle:

```
searxng_vpn_regions()
```

- If it returns configured regions (`{"jp": "...", "uk": "...", ...}`), use them. Pass
  `region: "jp"` + `engines: ["yahoo"]` + `language: "ja"` for Japanese content, etc.
- If it's empty or the tool isn't exposed, multi-region isn't set up — fall back to
  `language` and regional engines without `region`.

Regional cases where this matters most:

- **Japanese** — surfaces 2ch/5ch, Nico discussions, Yahoo Chiebukuro that are invisible from US IPs.
- **Korean** — Naver cafés, Daum discussions, broadcaster pages.
- **Chinese** — Baidu Tieba, Bilibili discussion pages, Weibo references.
- **UK/European broadcast** — BBC archive material, Radio Times archive, Digital Spy forums.
- **Russian/CIS** — VK, Rutube, Russian-language forums via Yandex.

For setup, see the
[mcp-searxng VPN docs](https://github.com/lawriec/mcp-searxng#choosing-vpn-exit-region).

#### Mine query suggestions — they are leads, not decoration

Every `searxng_search` response includes a `suggestions` array from upstream engines. These
are real community vocabulary: variant spellings, nicknames, community terminology, alternate
romanizations. For non-English searches they arrive in the target language — often the
fastest way to bootstrap correct native vocabulary.

The loop: search → read results → read suggestions → queue the 2–3 most adjacent ones as
follow-up queries → repeat until suggestions stop producing new unique terms. Don't run
every suggestion — filter for relevance (new proper noun, new keyword, new romanization).

### Fan out in parallel when the first pass stalls

The signature SearXNG technique for stuck investigations is **parallel fan-out**: dispatch
3–5 subagents in a single message, each running `searxng_search` with a different axis of
variation. SearXNG queries are cheap, independent, and return structured results with
engine attribution — they're ideal for this.

**When to fan out**: after a first deliberate pass fails to surface the media; when the
media spans multiple content types; when you're stuck on terminology and want to mine
suggestions from many parallel searches at once.

**When NOT to fan out**: on the very first search of an investigation (do one deliberate
query first), while a narrow query is still producing fresh leads, or on the same layer
twice without new information.

**The axes** (pick one or two, not more):

1. **Engine-set** — same query, different engine stacks: `["google"]` vs. `["brave","mojeek"]` vs. `["bing"]` vs. `["duckduckgo","startpage"]`.
2. **Category** — same query, different categories: `general` vs. `videos` vs. `files` vs. `social_media` vs. `science`.
3. **Region** — same query, different VPN exits: `jp` vs. `kr` vs. `uk`. Requires configured regions.
4. **Language** — same concept in different languages/romanizations: native script + romanization + English.
5. **Temporal** — same query, with and without `time_range: "year"`, to distinguish historical discussion from recent rediscovery.

**Merge rule**: each subagent returns (a) top unique URLs with engine attribution,
(b) the `suggestions` array, (c) any notable dead ends. The dispatching agent merges by
URL, deduplicates, and queues the best unseen suggestions as follow-up queries.

**Budget**: 3–5 subagents is the sweet spot. More is wasteful. Cross at most two axes —
e.g. category × engine-set. A third axis spirals the result set out of usefulness. For
template subagent prompts and merge formats, see the **Parallel Fan-Out Recipes** section
of `references/searxng-cheatsheet.md`.

---

### Layer 1: Smart Web Searching

Web search is the default first pass for every investigation. For Layer 1, SearXNG is not
just "recommended" — it is the tool. Use the engine strategy, suggestion mining, and
fan-out guidance above.

#### Operators (pass through to each engine via SearXNG)

- **Exact phrases**: `"title of media"` — forces exact match
- **Stacked quotes**: `"title" "creator" "year"` — narrows dramatically (up to **32-word limit**)
- **Exclusions**: `-word`, `-site:reddit.com` — removes noise
- **Site-specific**: `site:archive.org`, `site:youtube.com`, `site:drive.google.com`
- **File types**: `filetype:pdf`, `filetype:doc`, `filetype:mp4`
- **Date range** (Google only): `before:2005-01-01`, `after:2000-01-01` (index date, not content date)
- **Title search** (Google only): `intitle:"lost episode"` — word must appear in page title

When your query uses only engine-neutral operators (`"phrase"`, `site:`, `filetype:`,
exclusions), prefer `engines: ["brave", "bing", "mojeek"]` — the discovery stack. When it
uses Google-only operators (`before:`, `after:`, `intitle:`), switch to `engines: ["google"]`
deliberately.

#### Key Search Recipes

**Find contemporary coverage of old media** (needs Google for `before:`/`after:`):
`searxng_search(query: '"show title" after:1975-01-01 before:1976-12-31 site:newspapers.com', engines: ["google"])`

**Find fan sites on Wayback Machine** (Google-only `site:` reliability on archived domains):
`searxng_search(query: '"show title" (site:angelfire.com OR site:geocities.ws OR site:tripod.com)', engines: ["google"])`

**Find open cloud storage uploads**:
`searxng_search(query: '"title" site:drive.google.com', engines: ["google", "brave"])` — also try `site:dropbox.com`, `site:mega.nz`

**Find discussions excluding major platforms**:
`searxng_search(query: '"lost media title" -site:reddit.com -site:twitter.com -site:youtube.com', engines: ["brave", "bing", "mojeek"])`

**Find auction listings (active & expired)**:
`searxng_search(query: '"title" (site:ebay.com OR site:catawiki.com OR site:invaluable.com)', engines: ["google", "bing"])`

**Find a person connected to lost media**:
`searxng_search(query: '"person name" (resume OR CV OR "worked on" OR credits) filetype:pdf', engines: ["google", "bing"])`

For the full set of recipes (engine strategy, region dispatch, fan-out templates,
Bing-only operators, OCR tricks, Selenium-only features), read `references/searxng-cheatsheet.md`.

#### Other Search Techniques

Craft varied queries: synonyms, alternate titles, creator names, character names, quotes.
If you have a screenshot or still, see `references/video-image-techniques.md` for the
image-identification workflow.

### Layer 2: Internet Archive & Wayback Machine

**Discover with SearXNG first, retrieve with `query_wayback.py`.** Before jumping into CDX
queries, run a SearXNG pass to see what the outside world already knows Wayback and IA have
indexed:

```
searxng_search(query: '"title" site:web.archive.org',  engines: ["google", "bing"])
searxng_search(query: '"title" site:archive.org',      engines: ["google", "bing", "brave"])
```

Google's `site:web.archive.org` in particular surfaces archived fan pages and forum threads
that are painful to find via Wayback's own search. Take any promising URLs from these
results and pass them to `query_wayback.py fetch` / `cdx` for reliable retrieval.

> **Tool rule**: Use **`query_wayback.py`** for all Wayback Machine access — it handles retries,
> bypasses robots.txt issues, and provides reliable CDX search + content fetching. The built-in
> `WebFetch` tool **cannot** fetch `web.archive.org` URLs, and the `fetch` MCP tool is unreliable
> for archive.org due to intermittent connectivity and robots.txt failures.
>
> - **Find snapshots**: `uv run scripts/query_wayback.py cdx "URL" --limit 20 --status 200`
> - **Fetch content**: `uv run scripts/query_wayback.py fetch "URL" --timestamp YYYYMMDD`
> - **Latest snapshot**: `uv run scripts/query_wayback.py fetch "URL"` (auto-finds most recent)
> - **Date range**: `uv run scripts/query_wayback.py cdx "URL" --from 20100101 --to 20151231`
> - **Deduplicate**: add `--collapse digest` (unique content) or `--collapse timestamp:8` (daily)
> - **Sort**: `--sort reverse` (newest first) or `--sort closest` (nearest to `--from` date)
>
> For searching/browsing IA collections, use the **Internet Archive MCP tools** (`ia_search`,
> `ia_metadata`, `ia_list`, `ia_download`).

- **Wayback Machine** — Search for archived websites: fan sites, official sites, dead forums.
  Click the **URLs button** to see all saved pages. Search for file extensions (.mp4, .swf, etc.).
  Not every archived site will be pristine — fragmentary captures are common and sometimes
  that's as good as it gets.
- **IA Collections** — Search directly for digitized media (magazines, films, TV, software).
- **Full-text search** — Go to IA search bar, type your phrase, select **"search text contents"**
  to search OCR'd text across all digitized publications. Narrow by **publication year range**.
  IA has digitized *Time Magazine*, *Newsweek*, *Circus*, company annual reports, and much more.
- Also check **Common Crawl** — it captures pages the Wayback Machine may have missed. Use
  cc_search for specific URLs, cc_domain_summary to check if a dead domain was crawled.
- **Wikipedia revision history** — If a Wikipedia article about your subject was deleted or
  merged into another article, the old revision history and talk page may contain references,
  external links, or source URLs that no longer appear anywhere else. Use
  `en.wikipedia.org/w/index.php?title=<Article_Name>&action=history` to view revisions, and
  check the Wayback Machine for snapshots of deleted article versions. Talk pages
  (`Talk:<Article_Name>`) are especially valuable — editors often discuss and link to sources
  that don't survive into the final article.
- Also check: **archive.is**, **WebCite**, **oocities.org** (for GeoCities).

### Layer 3: Video Platforms

**Lead with a SearXNG video-category pass.** One call covers YouTube, Bilibili, NicoNico,
PeerTube, Dailymotion, and Rumble simultaneously — use this before running individual
platform queries:

```
searxng_search(query: '"title" OR "romanization" OR "creator"', categories: ["videos"])
```

For regional video platforms, combine with the right engine stack and region: Bilibili and
NicoNico results are strongest via the `jp`/`cn` regions with native-language queries. Follow
up with platform-specific tools below only for the URLs the SearXNG pass surfaces.

- YouTube with varied search terms (titles, creators, characters, quotes)
- **Deleted YouTube videos**: use the Video ID (11 chars after `v=`) with **YouTube Video Finder**
  tools, or search archive.org for cached copies
- Alternative platforms: Dailymotion, Vimeo, **Bilibili** (Chinese), **NicoNico** (Japanese),
  **VK** (Russian — huge library of content taken down elsewhere), **TikTok** (nostalgia content
  trends surface old recordings)
- **Fragments in other content**: Search the creator's full catalog for clips of the lost media
  embedded within other works — as intros, outros, background music, samples, or in
  promotional montages. A deleted song may survive as a 2-second clip in another music video.
- **Privated vs. deleted YouTube videos**: Privated videos still exist — the owner chose to
  hide them. Check the Wayback Machine for snapshots of the video page, which may show the
  uploader's channel name. Contact the uploader and request they make the video public again.
  This is distinct from deleted video recovery — the video is intact, you just need the owner's
  cooperation.
- **Production company websites as Vimeo leads**: Production companies often host private or
  unlisted project reels on Vimeo and embed them on their own site. If a production company
  was involved in the lost media, find their archived website on the Wayback Machine, look for
  embedded Vimeo players, and note the video IDs. Check whether those specific Vimeo videos
  are still accessible — private Vimeo videos sometimes remain live for years and the owner may
  grant access on request.
- **Videos *about* the lost media**: Search for documentaries, retrospectives, "lost media
  iceberg" videos, and community discussion videos. **First try `ytdlp_download_transcript`**
  — transcripts are free, instant, and searchable. If the transcript is available and readable,
  search it for names, dates, and leads without spending Gemini tokens. Only escalate to
  `ask_question_about_video` when the transcript is unavailable or too garbled, or when you
  need to understand audio quality or visual content, not just what was said. Community videos
  often contain leads that never made it into written posts.

### Layer 4: File Hosts & P2P

**Lead with a SearXNG files-category pass.** One call covers Anna's Archive, 1337x, Nyaa,
Piratebay, and KickassTorrents simultaneously — use this before manually walking individual
hosts:

```
searxng_search(query: '"title" OR "original title"', categories: ["files"])
```

For regional torrent trackers, pair with language + region: Nyaa is strongest for Japanese
content, Rutracker-adjacent results for Russian content via `yandex` + `language: "ru"`.
The hosts below (Uloz.to, 4shared, MediaFire, MEGA, FTP, dedicated trackers) are follow-ups
for when the category pass doesn't surface what you need.

**Safety first:** Use a **virtual machine** (Oracle VirtualBox) for suspicious files. Open unknown
Word/PDF files in cloud-based processors (Google Docs) since they can contain macros. Keep
antivirus updated. **Never give credit card info** to untrusted sites.

- **Uloz.to** — Czech file host, searchable, rarely deletes. *O Parádivé Sally* sat here since
  2014 while the whole community searched. Not just video — images, sound, software too.
- **4shared** — Searchable by filename from homepage. Quantity over quality.
- **MediaFire** — Search via **MediaFireTrend** (scrapes public links).
- **MEGA** — Not searchable (encrypted), but shared links persist. Free user rate-limit workaround:
  open link in **incognito + VPN set to different country**.
- **FTP servers** — Navigated like folders. **Mamont** (mmnt.ru) is the largest FTP search
  engine. Use **WinSCP** to browse FTP servers and explore neighboring folders for related files.
  For anonymous FTP servers, type "anonymous" as username. Some servers are offline and will
  time out — that's normal.
- **Torrents** — Search public trackers, especially **Russian trackers** for international content.
  Three forms: Torrent File (best), Magnet, Info Hash. Use **BiglyBT** client + **paid VPN**
  (never free). Wait at least a week before declaring a torrent dead. Always seed after
  downloading.

### Layer 5: URL Guessing (Advanced)

Search engines use "spiders" that follow links to index pages. If a page was never linked from
anywhere, no spider can find it — but the page may still exist. Study URL patterns on a site
and guess variations for unlisted content.

**How to do it:**

1. Find URLs for *known* content on the same site (e.g., other episodes, other pages).
2. Identify the URL pattern — look for sequential IDs, dates, slugs, or predictable naming.
3. Substitute identifiers to probe for unlisted pages (e.g., change episode numbers, increment
   IDs, swap date segments).
4. Use `tavily_map` to map a site's URL structure first — this reveals the naming convention
   before you start guessing.
5. Try both the live site and the **Wayback Machine** — a page that's been deleted from the
   live site may still be archived if a crawler happened to visit it.

Famous example: Radiohead's "Let Down" music video found by guessing the URL
`http://simonhilton.tv/Directing/Pages/dRADIOHEAD_LD.html` based on the site's pattern.
Also used by **BlueMaxima's Flashpoint** project for recovering web games.

### Layer 6: Libraries, Archives & Databases

**Lead with a SearXNG science-category pass** for academic and preservation literature.
One call covers arXiv, Google Scholar, Crossref, Semantic Scholar, and PubMed:

```
searxng_search(query: '"subject" preservation OR digitization OR archive', categories: ["science"])
```

Dissertations, film preservation papers, and regional archive reports are common hits. Then
drop to the specialized catalogs below for physical holdings.

- **WorldCat** (worldcat.org) — Library catalogs worldwide. Include maximum detail in advanced
  search. The hard part is getting to the physical location.
- **Newspapers.com** — Three centuries of newspapers (paid). **Access via**: Ancestry subscription
  (same service) or **Wikipedia Library** (free after 6 months of consistent Wikipedia editing).
- **Free alternatives**: State/local newspaper archives, Google Newspaper Archive, library
  microfilm collections.
- **Target the area** — If you know where the subject originated, check that region's libraries.

### Layer 7: Trademark, Copyright & Patent Records

- **USPTO** (uspto.report) — Search trademarks → find earliest application → copy serial number →
  paste into **tsdr.uspto.gov** → view documents → look for **"specimen"** labels. Specimens often
  contain scans of original logos, packaging, and promotional materials unavailable elsewhere.
- **Google Patents** — Search by company or inventor. Patents use formal names, not commercial
  names ("Panic Pete" = "Squeezable pop-out action toy"; Nintendo Game Processor = "video
  game/videographics program editing apparatus with program halt and data transfer features").
- The **USPTO copyright database** can also surface songs, movies, and books, but after 1989
  registration became optional, so coverage is incomplete.

### Layer 8: eBay & Auction Sites

Search eBay and **auction sites from the media's country of origin** — this is crucial. Scripts
to *Doraemon '73* were recovered via auction purchases. Old VHS tapes, film reels, scripts,
promotional materials, and merchandise can contain the media itself or provide leads.

Use SearXNG to sweep multiple auction sites in one call:

```
searxng_search(
  query: '"title" (site:ebay.com OR site:catawiki.com OR site:invaluable.com)',
  engines: ["google", "bing"]
)
```

For regional auction sites, pair with `region:` when the country is configured (e.g. Yahoo
Japan Auctions from a `jp` exit). Expired listings are often still in the index even though
the page is gone — follow up with `query_wayback.py` to pull archived listing pages.

---

## Step 4: Making Contact

One of the most powerful methods — contact someone connected to the media. Start with credits
(focus on accessible departments: art, VFX, music), find people via LinkedIn and search engines,
check archived resumes on Wayback Machine. Present yourself as an individual fan, not a community
representative. Phone calls can be more effective than email.

**For full guidance → read `references/making-contact.md`**

---

## Step 5: Assess and Report

Organize findings clearly:

- **What was found** — Links, archives, metadata, mentions, contact info. For each finding,
  include the method chain (tool → query → source) so it can be verified and cited. If findings
  came from subagents, their provenance reports should feed directly into this section.
- **What wasn't found** — Be honest about dead ends. Include the methods tried so the next
  investigator doesn't repeat them.
- **Status** — Found / Partially found / Partially lost / Lost / Existence unconfirmed
- **Next steps the user can take:**
  - Contact people (see making-contact reference)
  - Check physical archives (Paley Center, university collections, libraries)
  - Post in communities with a good pitch (see hoaxes-and-community reference)
  - Search auction sites from the media's country of origin
  - Try reverse image search (TinEye, Yandex)
  - Search in different languages

### Update the Knowledge Graph

Before closing out an investigation, update the graph so future searches benefit:

- **Set the MediaItem status** to the final assessment (found, partially found, lost, etc.).
- **Mark dead-end leads explicitly** — add DEAD_END edges from SearchAttempt nodes to Lead
  nodes that didn't pan out. Include a brief reason (e.g., "account deleted", "no response
  after two follow-ups", "site returns 404"). This prevents future investigations from
  chasing the same leads.
- **Link findings to existing nodes.** If you discovered a connection between this media
  and another (same creator, same distributor, same archive), add a RELATED_TO edge. These
  cross-links are the most valuable part of the graph over time.
- **Record contact outcomes.** If someone was contacted, update the Person node and the
  CONTACTED edge with the result — even if the result was no response. "No response after
  email on 2025-03-15" is useful data for the next investigator.
- **Log platform-specific findings.** If a platform turned out to be unexpectedly useful
  (or useless) for this type of media, note it on the SearchAttempt node. Over time this
  builds a picture of which platforms work for which media types and regions.

### Key Communities

- **Lost Media Wiki** (lostmediawiki.com) — The central hub (wiki, forums, Discord).
- **The Lost Media Archive** — **Entirely separate** from LMW (different admins, different site).
- **r/lostmedia** (Reddit) — Broad visibility.
- **r/tipofmytongue** (Reddit) — For *unidentified* media only.
- **BlueMaxima's Flashpoint** — Web game preservation.
- **MySpleen** — Private (invitation-only) tracker for film/VHS.
- See `references/platform-directory.md` for the full directory including genre-specific
  communities, regional platforms, and specialized search tools.

---

## Common Mistakes

| Mistake | Why It Matters |
|---------|---------------|
| Searching before planning | You'll repeat dead ends and miss strategic angles. Always plan first. |
| Not reading existing research (LMW articles, forum threads) | Others may have already found it or documented dead ends. Hours wasted. |
| Repeating searches already tried | Read search logs and threads. Only retry with a concrete new angle. |
| Classifying unidentified media as lost | "I don't know the name" ≠ "it's lost." Redirect to r/tipofmytongue. |
| Assuming media is lost when it's obscure | If it's accessible somewhere, it's obscure, not lost. Check first. |
| Trusting "found on the dark web" claims | **No known instances** of lost media found on the dark web. |
| Trusting "I'll release when I get X subscribers" | Almost always a hoax or attention-seeking. |
| Only searching in English | Content survives on foreign platforms. Translate and search regionally. |
| Giving credit card info to untrusted file hosts | Use a VM for suspicious files. Never provide payment info. |
| Posting unidentified media in lost media sections | Communities have separate sections. Use the right one. |

---

## Available Tools

**For the complete tool reference → read `references/tool-guide.md`.** It covers all MCP
tools: web search, content retrieval, Internet Archive, Wayback Machine, Common Crawl,
video analysis & download, browser automation, getting around blocks, and a tool selection
quick reference table.

**General principle:** Use tools aggressively and in combination. Run multiple searches in
parallel. Try multiple phrasings before concluding something can't be found. Cast a wide
net first, then narrow. If the obvious paths dead-end, pivot creatively — the whole point
of lost media hunting is that the obvious approaches have already been tried.
