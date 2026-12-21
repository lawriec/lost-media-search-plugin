# 2026-12-21: the closed pull requests of the old plugin

The lines that 7 closed pull requests added to the old skill, word for word.
Nobody merged these pull requests, so their text is in no version of the plugin.
Most came from a scheduled task that read the forum of the Lost Media Wiki and proposed changes.
A line can also be in version 1.2.1 in other words, because a later pull request changed the same files.
PRD 0002 holds the decisions that are in force.

## Pull request 31: Forum analysis: 2026-04-06

Opened 2026-04-06, closed 2026-04-10, not merged.

### skills/lost-media-search/SKILL.md

```text
7. **Niche fan subreddits** — For media tied to a specific franchise or genre, the dedicated
   fan subreddit (r/pokemon, r/mario, r/lupin3rd, r/anime, etc.) will often have far more
   specific knowledge than r/lostmedia. Fans who've followed a franchise for years remember
   details and have contacts that general lost media hunters don't. Search within these
   subreddits using `site:reddit.com/r/[subreddit]` queries, and consider posting there
   rather than (or in addition to) r/lostmedia.
**When you find physical media, examine it for leads**: End credits, title cards, disc menus,
packaging inserts, and liner notes often list other titles in a series, production catalog
numbers, or companion releases that aren't documented anywhere online. These are primary source
roadmaps to other lost titles. Even a VHS of a known episode can yield episode lists, production
company info, or related titles printed on the sleeve that confirm additional missing content.
```

### skills/lost-media-search/references/making-contact.md

```text
  channels that upload content in the same genre or era as your target. To contact a YouTube
  creator when no email is visible, check their channel's **About/Contact** tab and look for
  a contact button or linked website. Their **Community posts** feed is also worth monitoring
  — creators sometimes post about their archives or respond to preservation requests there.
- **Internet Archive individual archivists** — When searching the Internet Archive, look not
  just at the content but at *who uploaded it*. If someone has uploaded WARC files, VHS
  captures, or web archives of related content (similar sites, sibling pages, the same
  domain), contact them via their IA profile. They may have captured the specific material
  you need, or may know who else was archiving in that domain during the relevant period.
  Search IA for uploads by the same username across collections to understand their archive's
  scope before reaching out.
If you find and preserve materials through your outreach, see `references/preservation.md` for where to upload them for long-term survival.
```

### skills/lost-media-search/references/open-apis.md

```text
For detailed implementation status, auth flow design notes, and priority rationale for each planned MCP, see `TODO.md` in the repository root.
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Bilibili** | China | bilibili.com | 340M+ monthly users; strong for animation, gaming, user content. Also functions as a preservation archive — content deleted from YouTube and NicoNico (especially Japanese anime, commercials, and music videos) frequently survives here as reuploads. Check Bilibili when other platforms return nothing for Japanese or internationally produced content. |
**International official channels**: Major studios and broadcasters maintain separate YouTube channels by region (e.g., Warner Bros. Portugal, Disney Poland, Cartoon Network Australia). Promotional content — trailers, ads, behind-the-scenes clips — is distributed differently by region and is often not subject to the same takedowns as the main channel. When searching for lost promotional material, search each major regional variant of the official channel. A video absent from the US/UK channel may still be live on a smaller regional channel that receives less rights-enforcement attention.
## Regulatory Broadcast Records
National broadcast regulators require broadcasters to file program schedules and sometimes retain copies. These records can **confirm exact air dates and schedules** for content that predates comprehensive online databases:
| Country | Regulator | Resource |
|---------|-----------|---------|
| **Canada** | CRTC | crtc.gc.ca — Program logs and broadcast filings; search by broadcaster and date |
| **USA** | FCC | fcc.gov/media — Public inspection files; some historical program logs |
| **UK** | Ofcom | ofcom.org.uk — Program codes and scheduling data |
| **Australia** | ACMA | acma.gov.au — Broadcast logs and compliance records |
Use these to establish when something aired (which narrows the search window in tape archives) or to confirm a broadcast happened at all. CRTC logs in particular are frequently cited in Canadian TV research — the logs were filed by Canadian broadcasters and often record program titles, air times, and episode numbers.
```

### skills/lost-media-search/references/preservation.md

```text
For guidance on contacting these institutions to request access to materials before uploading, see `references/making-contact.md`.
```

### skills/lost-media-search/references/tool-guide.md

```text
**Key advantage over Wayback Machine**: Many corporate websites (Nintendo, major broadcasters, studios) included a `robots.txt` that blocked the Wayback Machine's crawler — or later requested removal of existing captures. Common Crawl's crawler ignored or was not covered by many of these exclusions. If a corporate or official site returns nothing from Wayback Machine, try Common Crawl first before assuming the site was never archived.
```

## Pull request 33: Forum analysis: add community techniques, trim SearXNG duplication

Opened 2026-04-07, closed 2026-04-10, not merged.

### skills/lost-media-search/SKILL.md

```text
#### Categories
Use `categories` to focus searches: `["files"]` (torrents/downloads), `["videos"]` (video
platforms), `["science"]` (academic papers), `["social_media"]` (Reddit, Mastodon),
`["music"]` (Bandcamp, Soundcloud), `["news"]`, `["images"]`. Omit for general web.
#### Language, Regional, and VPN Search
For non-English media, search in the original language with `language` and regional `engines`
(e.g., `engines: ["yahoo"], language: "ja"` for Japanese). **VPN exit region affects results**
— Google geo-filters aggressively. Use a VPN exit in the media's country of origin when
available.
**Check suggestions in every SearXNG response** — they surface related terms and variant
spellings from upstream engines, including in the target language.
For the full categories table, language examples, search recipes, Google-specific limitations,
Bing-only operators, and Selenium-only features, read `references/searxng-cheatsheet.md`.
- **Soulseek** (slsknet.org) — Peer-to-peer file sharing popular with music collectors. Users
  can browse each other's shared folders directly. Requires installing the desktop client —
  cannot be searched via web. Particularly strong for MP3s, FLACs, and music video MP4s.
  Recommend to the user as a next step for lost music and music video searches.
```

### skills/lost-media-search/references/making-contact.md

```text
### Tracking Creators Through Username Changes
Digital-first creators (webcomic artists, YouTubers, DeviantArt users, indie musicians) often
change handles multiple times over a decade. When a creator seems to have vanished:
1. **Check profile bios and journals** — DeviantArt journals, Tumblr "about" pages, and
   Twitter/X bios often announce name changes or link to new accounts.
2. **Wayback Machine on old profile URLs** — Archived profiles may show bio text linking to
   newer accounts or announcing the transition.
3. **Search the old username in quotes** — Other users referencing the change ("formerly known
   as X", "@oldname is now @newname") surface in search results and forum posts.
4. **Check platforms where handles persist** — Some platforms (Tumblr, Instagram) retain old
   URLs as redirects. Others (DeviantArt) allow username changes that break old links.
5. **Cross-platform search** — A creator who changed their DeviantArt name may still use the
   old handle on a less-visited platform (Threads, Bluesky, a personal blog).
Even when a creator has deleted their old work, they often still have it offline. Old journal
entries or bios may confirm this ("I keep all my old art but prefer not to host it publicly").
A polite, specific message explaining the search can lead them to share files directly.
- **Fanart and derivative work creators** — People who created fanart, fan videos, covers, or
  cosplay may have saved the original source material for reference. Search DeviantArt, Tumblr,
  and AO3 for derivative works, then contact the creators. Even if they no longer have files,
  they may remember details about the original or know other fans who saved copies.
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Wayback Machine YouTube archive** | web.archive.org | Direct URL pattern for retrieving archived YouTube video files (not just page metadata): `web.archive.org/web/1oe_/http://wayback-fakeurl.archive.org/yt/{VIDEO_ID}`. Returns the actual video file when available. Works on any archived YouTube video — try this for any deleted video where you have the video ID. |
| **Soulseek** | slsknet.org | Yes (via app) | Peer-to-peer file sharing popular with music collectors. Unlike torrents, users can browse each other's shared folders directly. Requires installing the Soulseek client — cannot be searched via web. Particularly strong for MP3s, FLACs, and music video MP4s. Recommend to the user as a next step for music searches. |
### Regional Media Databases
| Platform | URL | Coverage |
|----------|-----|----------|
| **Douban** | douban.com | China's dominant media database covering film, TV, books, and music — comparable to IMDb + Goodreads + Letterboxd combined. User reviews, ratings, cast/crew, and episode lists. Essential for any lost media research involving Chinese media. Has entries for shows unavailable on any English-language database. |
| **Sohu TV** | tv.sohu.com | Chinese streaming and media info platform. Program listings and episode metadata can confirm existence of Chinese TV content. |
**Tip: Archived streaming platform pages.** When music or video has been removed from Spotify, Apple Music, or other streaming services, the Wayback Machine may have captured the platform page including 30-second preview audio clips, tracklists, album art, and metadata. Always check `web.archive.org/web/*/open.spotify.com/album/{id}` or similar for removed content.
```

### skills/lost-media-search/references/tool-guide.md

```text
| Check archived web pages | `query_wayback.py cdx "URL"` + `query_wayback.py fetch "URL" --timestamp YYYYMMDD` |
```

## Pull request 34: Forum Analysis — 2026-04-08

Opened 2026-04-08, closed 2026-04-10, not merged.

### skills/lost-media-search/references/making-contact.md

```text
- **Instagram Reels / TikTok** — Animators, VFX artists, and other crew members increasingly
  post portfolio clips on Instagram Reels and TikTok. These clips sometimes contain fragments
  of otherwise-lost content (deleted scenes, unreleased animation, alternate cuts). Search for
  crew names on these platforms — their portfolio posts are both a discovery tool and a contact
  avenue.
- **VHS trading communities** — Sites like Sitcomsonline.com (sitcomsonline.com) have active
  trading posts where VHS collectors exchange recordings of specific TV broadcasts, often
  including original commercials. Members may accept payment or gift cards for recordings.
  These communities are especially productive for finding lost broadcast recordings with
  original commercial breaks — a very common search type.
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Bootleg Games Wiki** | bootleggames.fandom.com | Documents bootleg/pirate games on Chinese-manufactured handhelds (NES clones, "X-in-1" devices from Wish/AliExpress). Covers game identification, console models, and ROM dumps. Useful when searching for games remembered from cheap imported handhelds. |
| **NesBBS (NES Pirate Game Database)** | nesbbs.com | Chinese community that dumps and catalogs ROMs from Famiclone cartridges and handheld consoles. Many obscure games that don't appear in any English-language database are already dumped here. |
## Regulatory Broadcast Records
Government regulators require broadcasters to log what they air. These records confirm broadcast dates, episode titles, and scheduling — useful for narrowing when lost content last aired.
| Source | Country | URL / Access | Notes |
|--------|---------|-------------|-------|
| **CRTC logs** | Canada | crtc.gc.ca (request via broadcaster) | Canadian broadcasters file detailed program logs with the CRTC. Contact the broadcaster (e.g., YTV, CBC) to request log extracts for specific programs and date ranges. |
| **FCC Public Inspection Files** | USA | publicfiles.fcc.gov | US stations' public files include programming information. Coverage varies by station type and era. |
| **Ofcom** | UK | ofcom.org.uk | UK broadcast regulator; publishes complaints data and some scheduling records. Less detailed than CRTC for historical schedules. |
| **INA (Institut national de l'audiovisuel)** | France | ina.fr | French broadcast archive and regulator; searchable catalog of French TV/radio broadcasts since 1949. |
**Tip:** Even when full episode logs aren't publicly available, contacting the broadcaster's compliance department and citing regulatory record-keeping obligations can yield scheduling data that confirms when content last aired.
```

### skills/lost-media-search/references/tool-guide.md

```text
**Fallback**: If `wayback-machine` MCP tools (`get_archived_url`, `search_archives`) are
available in the environment, they can be used for quick single-URL lookups. For CDX searches
with filtering (date range, status code, MIME type, collapse/dedup), prefer `query_wayback.py`
which provides more control.
| Check archived web pages | `query_wayback.py cdx` → `query_wayback.py fetch --timestamp` |
```

## Pull request 35: Forum analysis 2026-04-09: incidental recordings, new platforms, reduce duplication

Opened 2026-04-09, closed 2026-04-10, not merged.

### skills/lost-media-search/SKILL.md

```text
~~~
User describes media
└─ Can they name it?
   ├─ No  → UNIDENTIFIED (identify first)
   └─ Yes → Is it accessible somewhere?
      ├─ Yes → OBSCURE (help locate)
      └─ No  → Evidence it existed?
         ├─ Yes       → LOST (full search methodology)
         └─ No / weak → EXISTENCE UNCONFIRMED (verify first)
For ready-to-use search recipes (contemporary coverage, fan sites, cloud storage, auction
listings, person lookups) and advanced operator reference, read `references/searxng-cheatsheet.md`.
> **Tool rule**: Always use **`query_wayback.py`** for Wayback Machine access (not WebFetch or
> fetch MCP). See `references/tool-guide.md` for commands and examples.
- **Incidental recordings by bystanders**: For media tied to physical locations (theme park
  rides, restaurant animatronics, store displays, mall installations, exhibitions), search for
  **personal videos by people who don't know what they captured** — family vacation vlogs, trip
  compilations, home movies. These people don't use specialist terminology in their titles
  ("Smith Family Disney Trip 2008" rather than "rare ride queue footage"), making them invisible
  to targeted searches. Try generic queries like `"[venue name]" [year] (vlog OR trip OR visit
  OR family)` on YouTube. This technique generalizes to any location-specific lost media.
```

### skills/lost-media-search/references/making-contact.md

```text
- **Licensed tie-in creators** — People who created book adaptations, merchandise art, tie-in
  games, or other licensed products sometimes received production assets (screener copies,
  reference stills, art bibles) that become the only surviving copies. A book illustrator may
  have a disc of promotional materials from the production company that the animators themselves
  no longer have. Contact these adjacent creators, not just the core production team.
- **Amateur YouTube uploaders** — Many lost media leads point to YouTube channels run by
  hobbyist collectors with no public contact info. Strategies for reaching them: check the
  channel's **About** tab for a business email (click "...more" to reveal it); search for the
  same username on other platforms (Twitter, Instagram, Reddit, Archive.org); check the Wayback
  Machine for older versions of the channel page that may show contact info since removed.
  If they ignore comments, try their Community tab. If all else fails, leave a polite comment
  on their most recent upload and wait — some respond months later. Do not spam.
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Flash Museum** | flashmuseum.org | Separate Flash preservation project hosting playable Flash games in-browser. Searchable. Complements Flashpoint — some content exists here that isn't in Flashpoint and vice versa. |
| **BoardGameGeek** | boardgamegeek.com | Authoritative database for board games, card games, and tabletop games. The MobyGames equivalent for physical games — comprehensive metadata, images, reviews. Useful when lost media includes board game tie-ins or when a franchise's obscure physical products are part of the search. |
```

## Pull request 44: Forum analysis — 2026-05-01

Opened 2026-05-01, closed 2026-12-20, not merged.

### skills/lost-media-search/SKILL.md

```text
- **For other URLs**: Use WebFetch or tavily_extract to read the full post
7. **StackExchange sites** — SciFi.SE, Movies.SE, Gaming.SE, and Anime.SE have structured Q&A
   threads where people identify media from vague descriptions. Their accepted-answer format
   makes them more reliable than forums for identification. Search with
   `site:scifi.stackexchange.com` or `site:movies.stackexchange.com` plus descriptive keywords.
**Mobile Apps / Games:** Check delistedgames.com for removal documentation, APK archive sites
(apkpure.com, uptodown.com) for Android APKs, and Apple/Google purchase history for re-download
of previously purchased apps. For iOS, search for IPA archives. Try running old APKs in Android
emulators (Bluestacks). See `references/platform-directory.md` for the full mobile preservation
section.
- **SoulSeek (SLSK)** — Peer-to-peer network specifically for music sharing. Users curate
  personal music collections and share them live. Particularly strong for obscure, deleted, and
  rare tracks that have been removed from streaming platforms. Unlike torrents, SoulSeek has
  active users who may have exactly one copy of a removed track in their collection.
| Trusting AI chatbot identification (ChatGPT, etc.) | LLMs confidently hallucinate titles, dates, and details. Never trust an AI-generated identification without independent verification. This skill uses AI tools for structured search and analysis — that's different from asking a chatbot "what show was this?" |
video analysis & download, getting around blocks, and a tool selection
```

### skills/lost-media-search/references/audio-techniques.md

```text
### Rhythm Game Beatmaps as Audio Sources
When a song has been deleted from all streaming platforms, a copy may persist inside a rhythm
game beatmap. Users of games like **Osu!**, **StepMania**, and **Beat Saber** create custom
maps by importing the original audio file, which is distributed with the beatmap package.
Search `osu.ppy.sh/beatmapsets` by song title or artist. Beatmap packages (.osz files) are
ZIP archives containing the audio as an MP3 or OGG file alongside the map data.
```

### skills/lost-media-search/references/foreign-language-search.md

```text
- **Tieba Baidu** (tieba.baidu.com) — Chinese forum platform organized by topic. Chinese
  preservation communities on Tieba are often the most active archivists for defunct Japanese
  online games and services (e.g., TinierMe/DreamSelfy SWF files were preserved primarily by
  a Tieba community). Search Tieba directly for a game or service name to find compiled asset
  packages, preservation tools, and community-built offline archives. Use Google Translate on
  the translated URL format: `tieba-baidu-com.translate.goog/p/<post_id>`.
```

### skills/lost-media-search/references/making-contact.md

```text
- **Discogs users who own rare pressings** — Discogs lets users catalog their physical music
  collections. Search for a release on Discogs, then check who has it in their collection. Use
  Discogs' messaging system to contact owners directly and ask if they'd share audio. This has
  a high success rate because these collectors are enthusiasts who understand preservation value.
- **Paid interaction services** — Cameo, personalized merchandise boxes, paid autograph
  sessions, and meet-and-greet events create guaranteed touchpoints with creators. Purchasing
  a Cameo video and asking about a specific project, or buying a creator's "mystery box" merch
  with a note asking about lost content, has a higher response rate than cold-contact because
  the person is already in a transactional relationship.
```

### skills/lost-media-search/references/open-apis.md

```text
Until MCPs are built, use the **website directly** via WebFetch for these services.
See `platform-directory.md` for website details.
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Filmot** | filmot.com | Searches YouTube by subtitle content, finds unlisted videos, and indexes metadata of deleted/privated videos. **Channel page feature**: Use `filmot.com/channel/<channel_id>` to view all videos ever uploaded by a channel — including titles, upload dates, and links for privated and deleted videos. This is often more useful than subtitle search for lost media. Use a YouTube ID finder tool to get the channel ID from a channel URL if only the handle is known. |
- **Suruga-Ya** (suruga-ya.jp) — Japan's largest secondhand hobby goods shop. Far larger inventory than Yahoo Japan Auctions for anime/manga/game goods, doujin, and niche publications. Essential for Japanese media searches.
- **Goods Republic** (goodsrepublic.com) — English-language proxy for Japanese secondhand goods, especially doujin and limited-edition publications
| **Newgrounds** | newgrounds.com | One of the oldest and most important Flash content hosting sites. Has actively preserved its Flash library using Ruffle for HTML5 playback. Many Flash animations and games that were removed from other sites survive on Newgrounds. Search here for Flash content before checking archives. |
| **JPEXS Free Flash Decompiler** | github.com/jindrapetrik/jpexs-decompiler | Open-source SWF decompiler that extracts images, audio, ActionScript code, and other assets from Flash files. Distinct from emulation (Ruffle runs the file; JPEXS extracts what's inside it). Essential for analyzing recovered SWF files — can reveal dynamically loaded assets, embedded resources, and API endpoints. |
| **SoulSeek (SLSK)** | slsknet.org | Peer-to-peer music sharing network with active users who curate personal music collections. Particularly strong for obscure, deleted, and rare tracks removed from streaming platforms. Unlike torrents, users are live and may have exactly one copy of a removed track. Search by artist/title. The user must have the SoulSeek client installed. |
| **Osu! beatmap archives** | osu.ppy.sh | Rhythm game where users create custom beatmaps by importing audio files. The audio is distributed with the beatmap package (.osz). When a song is deleted from all streaming platforms, a copy may persist inside an Osu! beatmap. Search `osu.ppy.sh/beatmapsets` by song title/artist. Also check StepMania and Beat Saber custom song communities for the same pattern. |
| **Hidden Palace** | hiddenpalace.org | Major game preservation project cataloguing unreleased prototypes, development materials, and pre-release builds. Their Project Deluge releases include large batches of recovered prototypes. Essential for cancelled/unreleased game research. |
| **delistedgames.com** | delistedgames.com | Tracks games removed from storefronts (App Store, Google Play, Steam, PlayStation Store, Xbox Store, Nintendo eShop). Documents when games were removed and from which platforms. Essential starting point for any delisted game search. |
## Mobile App & Game Preservation
Delisted mobile apps are a growing category of lost media. These resources help track and recover them:
| Platform | URL | What It Does |
|----------|-----|-------------|
| **delistedgames.com** | delistedgames.com | Documents games removed from all storefronts with dates and details |
| **APKPure** | apkpure.com | Archives Android APK files, including older versions of apps removed from Google Play |
| **Uptodown** | uptodown.com | Android APK archive with version history for many removed apps |
| **Apple purchase history** | Settings → Apple ID → Purchase History | Previously purchased iOS apps can sometimes be re-downloaded even after delisting. Check before assuming an app is unrecoverable. Also applies to Google Play (previously purchased apps remain in your library) and Steam. |
SoundCloud/Bandcamp → SoulSeek (P2P) → AcoustID if you have an audio sample → torrent
trackers → Osu!/rhythm game beatmap archives (audio bundled with game maps) → regional platforms.
MobyGames/IGDB for metadata → Hidden Palace (prototypes/unreleased) → gaming preservation
communities → torrent trackers → Nyaa (Japanese games). For **delisted mobile games**:
delistedgames.com → APK archives (APKPure, Uptodown) → purchase history re-download.
```

### skills/lost-media-search/references/preservation.md

```text
## Proactive Archiving
When a YouTube channel, website, or platform announces it will shut down or delete content,
the window between announcement and deletion is the best time to preserve material. Act
immediately:
1. **Download videos** using yt-dlp before the channel is deleted
2. **Save metadata** via Filmot's channel page (`filmot.com/channel/<id>`) — this preserves
   titles, upload dates, and descriptions even after deletion
3. **Archive pages** via the Wayback Machine's Save Page Now API (`save_url` tool) to capture
   the current state of the content
4. **Upload preserved content** to Internet Archive for long-term storage
This is distinct from recovery (finding content after it's gone) — proactive archiving
prevents loss in the first place.
---
```

## Pull request 45: docs: add forum-sourced search techniques from LMW analysis

Opened 2026-05-03, closed 2026-12-20, not merged.

### skills/lost-media-search/SKILL.md

```text
- **Cross-channel Wayback investigation**: When searching for a deleted YouTube channel's
  content, don't only check Wayback snapshots of the target channel itself — also check
  snapshots of **related channels** (collaborators, prominent commenters, people who
  featured or responded to the creator). Archived channel pages may show the target's
  videos in favorites lists, subscription feeds, or featured channel sidebars, revealing
  video IDs, titles, and upload dates that no direct archive of the deleted channel captured.
- **Archived YouTube search result pages**: The Wayback Machine sometimes captured YouTube
  search result pages from specific time periods. Search for
  `web.archive.org/web/*/youtube.com/results?search_query=KEYWORDS` to find snapshots of
  what YouTube's search returned for relevant keywords at different points in time. Videos
  that appeared in those results may have since been deleted but the snapshot preserves
  their titles, channel names, and video IDs.
- **Cast and crew show reels**: Search YouTube and Vimeo for demo reels, show reels, and
  portfolio videos from the cast, hosts, or crew of a lost production. Performers and
  presenters often compile highlight clips from their work into public show reels — these
  may contain footage from projects that are otherwise completely lost. Search for
  `"[person name]" showreel OR "show reel" OR "demo reel"`. This is distinct from
  production company website archives — show reels are posted directly to public video
  platforms by the individuals themselves.
```

### skills/lost-media-search/references/intake-questions.md

```text
- Whether they still have the device (phone, tablet, laptop) they originally watched or
  accessed the media on — browser history, YouTube watch history, or app history on old
  devices can reveal URLs, channel names, and video IDs that are impossible to find otherwise
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Filmot** | filmot.com | Searches YouTube by subtitle content, can find unlisted videos, and indexes metadata of deleted videos. **Channel pages** (`filmot.com/channel/UCXXXXXXXXX`) list every video ever uploaded to a channel — including deleted ones — with titles, upload dates, durations, and video IDs. To use: get the channel's `UC...` ID from its YouTube URL or a Wayback snapshot, then visit `filmot.com/channel/[ID]`. This is the fastest way to reconstruct a deleted channel's complete catalog and find which videos were archived. |
```

## Pull request 46: Forum analysis — 2026-05-06

Opened 2026-05-06, closed 2026-12-20, not merged.

### skills/lost-media-search/SKILL.md

```text
  it's obscure, not lost. **Check modern streaming platforms before classifying music or
  video as lost** — content deleted from YouTube or other free platforms is sometimes
  officially re-released on Spotify, Apple Music, YouTube Music, or other streaming
  services by publishers or rights aggregators. A quick search on these platforms can
  reclassify a case from "lost" to "obscure" instantly.
- **Cast and crew show reels**: When a TV show, film, or production is lost, search for
  show reels, demo reels, and portfolio videos uploaded by cast and crew members. Actors,
  presenters, directors, and editors often compile clips from their work into self-promotional
  reels on YouTube, Vimeo, or personal websites. These can contain footage of productions
  that are otherwise completely unavailable. Search `"[person name]" showreel` or
  `"[person name]" demo reel` on video platforms.
```

### skills/lost-media-search/references/intake-questions.md

```text
- Whether they still have the device (phone, laptop, tablet) they originally watched or
  listened to the media on — browser history, YouTube watch history, or app usage logs may
  still contain the URL or title, which can be checked against Filmot or the Wayback Machine
```

### skills/lost-media-search/references/platform-directory.md

```text
| **Filmot** | filmot.com | Searches YouTube by subtitle content, can find unlisted videos, and indexes metadata of deleted videos. Also indexes **channel-level metadata** — search for a deleted channel by name to find the titles, descriptions, and metadata of all its videos. This is distinct from subtitle search and is especially useful when you know the channel name but not individual video IDs |
```
