# Forum & Community Discovery

How to find niche online communities where lost media may have been discussed or shared.
This is the meta-skill of finding the RIGHT forum — not searching within one you already know.
Load this reference when standard searches have failed and you need to find where people
talked about the media, especially for older or niche subjects.

---

## Forum Search Engines

These search across thousands of forums at once — start here before trying to find
individual communities.

| Tool | URL | What It Does |
|------|-----|-------------|
| **BoardReader** | boardreader.com | Searches 2B+ posts across hundreds of thousands of forums. Time-range filtering. The dominant cross-forum search engine |
| **Google Groups** | groups.google.com | Usenet archive dating back to 1981. The only searchable archive of pre-web discussions. Essential for pre-2000s content |

---

## Finding Forums via Google

When forum search engines don't surface what you need, use Google to discover forums
you didn't know existed.

### URL Structure Operators

Different forum software uses predictable URL patterns. Search for these combined with
your topic keywords:

```
"lost media topic" inurl:forum
"lost media topic" inurl:viewtopic.php          (phpBB forums)
"lost media topic" inurl:showthread.php          (vBulletin forums)
"lost media topic" inurl:showtopic               (Invision Power Board)
"lost media topic" inurl:"index.php?topic"       (SMF and others)
```

### Platform Fingerprinting

Find forums by their software signature:

```
"lost media topic" "powered by vBulletin"
"lost media topic" "powered by phpBB"
"lost media topic" "powered by XenForo"
"lost media topic" "powered by Invision Power Board"
"lost media topic" "powered by SMF"
```

### Hosted Platform Searches

Many niche communities use hosted forum platforms:

```
"lost media topic" site:proboards.com
"lost media topic" site:tapatalk.com
"lost media topic" site:groups.io
"lost media topic" site:fandom.com
```

### Combined Maximum-Coverage Query

Cast the widest net:

```
"topic" (inurl:forum OR inurl:viewtopic OR inurl:showthread OR inurl:showtopic OR "powered by vBulletin" OR "powered by phpBB")
```

---

## Forum Directories

Browse these to discover communities organized by topic:

| Directory | URL | Notes |
|-----------|-----|-------|
| **The Big Forum List** (XenForo) | xenforo.com/community/threads/the-big-forum-list.26352/ | Curated list of major forums with 20M+ posts. Good for finding large, active communities |
| **FindAForum** | findaforum.net | Forum directory organized by category |
| **Tapatalk Directory** | tapatalk.com | Mobile forum app that aggregates many small forums. Built-in discovery by topic |

---

## Social Media Community Discovery

### Reddit

| Method | How |
|--------|-----|
| **Community tab** | Search keywords on Reddit, click "Communities" tab |
| **r/findareddit** | Subreddit specifically for recommending niche subreddits. Post there asking "is there a subreddit for [topic]?" |
| **Sidebar links** | Once you find one relevant subreddit, check its sidebar — related communities are usually listed |
| **Google site search** | `site:reddit.com "[topic]"` — find threads, then note which subreddits host them |
| **Similar subreddits** | anvaka.github.io/map-of-reddit — visual map showing related subreddits |
| **Browse active threads** | Use `fetch_reddit_hot_threads` with a subreddit name to see what's currently active — useful for discovering ongoing searches and community activity |
| **Read full threads** | Use `fetch_reddit_post_content` with a post ID to read the full post and comment tree — comments often contain the best leads |

**Key lost media subreddits**: r/lostmedia, r/tipofmytongue, r/ObscureMedia, r/DataHoarder,
r/DHExchange, r/Archiveteam, plus genre-specific subs (r/lostwave for music, r/retrogaming
for games, r/obscurefilm, etc.)

### Discord

| Directory | URL | Notes |
|-----------|-----|-------|
| **Disboard** | disboard.org | Largest Discord server directory. Search by tags and keywords |
| **Top.gg** | top.gg | Bot and server directory with verification badges |
| **Discord.me** | discord.me | Web-based server directory with premium listings |
| **Discadia** | discadia.com | Server directory with category browsing |

**Search strategy**: Search for the media type, era, genre, and region. Also try:
"lost media", "preservation", "archive", "collectors", and specific franchise/show names.

### Facebook Groups

- Use Facebook's search bar with keywords, filter by "Groups" tab
- Search for the specific show/game/media name + "fans" or "archive" or "collectors"
- Many older communities (especially for 80s/90s nostalgia) are active on Facebook rather
  than Reddit or Discord
- Closed/private groups may require joining — describe your research interest in the join request

### Telegram

| Tool | URL | Notes |
|------|-----|-------|
| **XTEA** | xtea.io | Telegram search engine. 50,000+ channels across 143 countries |
| **Tgstat** | tgstat.com | Extensive searchable database of channels and groups |
| **Built-in search** | Within Telegram app | Search keywords, filter by "Group" or "Public Group" |

### IRC

Still active for some technical and preservation communities:

| Directory | URL | Notes |
|-----------|-----|-------|
| **Netsplit.de** | netsplit.de/channels/ | Largest IRC network aggregator. Historical topic tracking |
| **IRCHelp** | irchelp.org | Channel lists searchable by network |
| **Libera.Chat** | libera.chat/guides/findingchannels | Major IRC network with `/list *keyword*` command |

---

## Usenet Archives (Pre-Web Discussions)

Usenet newsgroups were the primary online discussion system before web forums existed
(1980s–early 2000s). For lost media from this era, Usenet is where the conversations happened.

### Why Usenet Matters

- Discussions from 1981 onward are archived
- Pre-web communities of collectors, enthusiasts, and hobbyists
- Less moderated than modern platforms — more raw information
- Technical communities discussing early digital media, file sharing, recordings
- Often the only surviving online discussion of older media

### Searching Usenet

**Google Groups** (groups.google.com) is the primary archive — Google acquired the Deja News
Usenet archive in 2001.

- Use Advanced Groups Search for complex queries
- Filter by newsgroup name, keywords, author, date range
- **Note**: Google stopped new Usenet posting in Feb 2024, but the historical archive remains

**Relevant newsgroup prefixes**:

- `rec.arts.tv.*` — Television discussions
- `rec.arts.movies.*` — Film discussions
- `rec.music.*` — Music discussions
- `rec.games.*` — Game discussions
- `alt.tv.*` — Alternative TV discussions (often more obscure content)
- `alt.binaries.*` — File sharing groups (files themselves long gone, but discussions about
  them may reference lost media)
- `comp.sys.*` — Computer systems (old software, games)

### Broken Google Groups Links

Old Usenet links frequently break. If you find a dead link:

- Replace `/forum/#21msg/` with `/g/`
- Add `/c/` after the group name
- Add `/m/` between ID strings
- Or: search for an exact quote from the post to find its current URL

---

## Mailing List Archives

Before forums, many niche communities ran on email mailing lists. These are often the
only surviving record of discussions from the 1990s and early 2000s.

### Where to Find Them

| Archive | URL | Notes |
|---------|-----|-------|
| **MARC** | marc.info | Primary searchable mailing list archive index |
| **Mail-Archive** | mail-archive.com | Third-party indexing service for mailing lists |
| **Mailman/Pipermail** | Various | Standard archive format. Usually at `http://[domain]/pipermail/[listname]` |
| **Groups.io** | groups.io | Modern mailing list host. Many old lists migrated here |
| **SourceForge** | sourceforge.net | Open source project lists — relevant for software/game preservation |

### Finding Relevant Lists

- Search Google for `"mailing list" "[topic]" archive`
- Check the `List-Archive` header in any mailing list message — it points to the archive URL
- Many old mailing lists are now archived on Internet Archive (Wayback Machine)

---

## Recovering Dead Forums

Forums disappear constantly. A forum that was active in 2005 discussing exactly the media
you're hunting may no longer exist — but its content might be recoverable.

### Wayback Machine

1. If you know the forum URL: search it directly on web.archive.org
2. If you don't know the URL: search Google for the forum name + `site:web.archive.org`
3. Start with the forum's **index page** (more likely to be captured than individual threads)
4. Navigate through category trees from the archived index
5. **Expect gaps** — different pages were crawled at different times, and not everything was captured

### Recovering Dead Wikis

Fandom/MediaWiki wikis die frequently. The same Wayback Machine techniques apply, plus:

- **Special:AllPages**: MediaWiki's `Special:AllPages` index page lists every page on a wiki. When a wiki is deleted, this page in the Wayback Machine gives you a complete inventory of what existed, even if individual pages weren't all captured. Search for `site:web.archive.org "Special:AllPages" "wikiname"` or navigate to `web.archive.org/web/*/https://wikiname.fandom.com/wiki/Special:AllPages`.
- **Yahoo Groups/Clubs**: Historically important for fan communities (especially 1998–2010). Yahoo Groups was permanently deleted in 2020. Archive Team rescued some content — search `archive.org/details/yahoo-groups-*` — but much was lost. If forum discussions reference a Yahoo Group, check whether Archive Team captured it before deletion.

### Alternative Archives

| Service | URL | Notes |
|---------|-----|-------|
| **archive.is / archive.today** | archive.is | Some forums blocked archive.org but allowed archive.is |
| **GhostArchive** | ghostarchive.org | Newer archive service |
| **WebCite** | webcitation.org | Academic-focused web archiving |
| **Google Cache** | `cache:url` | **Removed in 2024** — no longer functional. Use Wayback Machine instead |

### Forum Archiving Tools

- **forum-dl** (GitHub) — scrapes and archives Discourse, phpBB, SMF forums into JSONL,
  Mbox, or WARC formats. Can extract individual threads or entire boards
- Useful for preserving forums that are still alive but at risk of disappearing
- Combine with Wayback Machine snapshots for defunct forums

### Third-Party Mirrors

Dead forums sometimes survive as:

- **SEO scraper sites** that copied forum content for ad revenue — ugly but useful
- **Reddit reposts** where someone quoted or linked forum discussions
- **YouTube videos** where someone screencapped or discussed forum threads
- **Blog posts** that quoted forum discussions at length

Search for distinctive phrases from the forum (if you know any) in quotes on Google —
scraped copies often surface this way.

---

## Best Platform by Era

Different eras used different platforms. Match your search to the era:

| Era | Primary Platforms | Where to Search |
|-----|------------------|----------------|
| **Pre-1995** | Usenet, BBS, early mailing lists | Google Groups, Wayback Machine for BBS archives |
| **1995–2002** | Usenet, mailing lists, early web forums (ezboard, Delphi, UBB) | Google Groups, Wayback Machine, mail-archive.com |
| **2002–2008** | Web forums (vBulletin, phpBB, Invision), early social media | BoardReader, Google operator searches, Wayback Machine |
| **2008–2015** | Forums + Reddit + early Facebook Groups + Tumblr | BoardReader, Reddit search, Google site: searches |
| **2015–2020** | Reddit, Discord, Facebook Groups, forums declining | Reddit, Disboard, Facebook Groups search |
| **2020+** | Discord, Reddit, Telegram, TikTok, niche Slack | Disboard, Reddit, XTEA, direct platform search |

---

## Routing: Which Community for Which Media Type?

| Media Type | Where to Look |
|-----------|--------------|
| **TV shows** | r/lostmedia, TV-specific forums, nostalgia Facebook groups, era-specific communities ("80s TV fans") |
| **Films** | r/lostmedia, r/obscurefilm, film preservation forums, Letterboxd discussions, cinematheque communities |
| **Video games** | r/retrogaming, r/tipofmyjoystick, Flashpoint Discord, MobyGames forums, console-specific communities, ROM preservation groups |
| **Music** | r/lostwave, r/tipofmytongue, Discogs forums, genre-specific forums, WhoSampled community, vinyl collector groups |
| **Commercials/bumpers** | "Logo kid" communities, r/lostmedia, TV archive YouTube channels, broadcast nostalgia groups |
| **Web content** | r/Archiveteam, Flashpoint Discord, r/DataHoarder, web preservation communities |
| **Books/print** | r/whatsthatbook, r/tipofmytongue, genre-specific book forums, LibraryThing groups, Goodreads groups |
| **Radio** | Old Time Radio forums, radio aircheck communities, broadcasting history groups |
| **Local/regional media** | Local history Facebook groups, city/region subreddits, local newspaper comment sections, historical society forums |
