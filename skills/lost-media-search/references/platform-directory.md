# Platform Directory & Routing Guide

This is your routing system for lost media research. Instead of guessing where to search, use
this directory to find the right platform for the type of media, the region, and the kind of
search you need to do.

Read this reference when planning a search strategy, when you need to find the right platform
for a specific region or media type, or when standard searches have failed and you need to
cast a wider net.

---

## Meta Search Engines & Aggregators

These search multiple engines at once, giving you broader coverage than any single engine:

| Platform | URL | What It Does |
|----------|-----|-------------|
| **Dogpile** | dogpile.com | Aggregates results from Google, Yandex, Bing, and others |
| **MetaGer** | metager.org | Open-source German meta search engine; strong privacy; searches multiple engines |
| **Startpage** | startpage.com | Searches Google results but with full privacy (no tracking) |
| **SearXNG** (primary) | Self-hosted, localhost:8080 | **This plugin's primary search tool.** Self-hosted meta-search engine querying Google, Bing, Brave, Yahoo, DuckDuckGo, and 250+ others via `searxng_search`. Supports engine selection, category filtering (files, videos, science, music, social_media), and full operator pass-through. Also includes file/torrent engines (Anna's Archive, 1337x, Nyaa, Piratebay), video platforms (Niconico, Bilibili, PeerTube), regional engines (Naver, Baidu, Yahoo Japan), academic sources (arXiv, Google Scholar), and social media (Reddit, Mastodon). See `references/searxng-cheatsheet.md` for operators and recipes. |
| **eTools** | etools.ch | Swiss meta search that includes Marginalia, Mojeek, and Wiby alongside mainstream engines |

## Indie & Small Web Search Engines

These index parts of the web that Google ignores — old personal sites, hobbyist pages, and
non-commercial content. Extremely valuable for lost media research:

| Platform | URL | What It Does |
|----------|-----|-------------|
| **Marginalia** | search.marginalia.nu | Specifically indexes non-commercial, text-heavy websites. Surfaces obscure content that Google buries. Built for finding the "small web." |
| **Wiby** | wiby.me | Indexes small hobbyist websites reminiscent of the 1990s/early 2000s internet. Only crawls submitted URLs — focuses on independent, static HTML pages. |
| **Mojeek** | mojeek.com | UK-based indie search engine with its own crawler/index. Doesn't rely on Google or Bing. Often surfaces different results. |
| **Indieseek** | indieseek.xyz | Directory of indie web resources and search tools. |

## Search Engines by Region

Use the search engine that dominates in the region your media comes from:

| Region | Primary Engine | Notes |
|--------|---------------|-------|
| **Global** | Google (google.com) | Broadest index |
| **Russia / CIS** | Yandex (yandex.ru) | Dominant in Russia; also strong for Eastern Europe, ex-Soviet content |
| **China** | Baidu (baidu.com) | Only major engine that deeply indexes Chinese web content |
| **South Korea** | Naver (naver.com) | Dominant Korean search engine; has its own ecosystem of content |
| **Japan** | Yahoo Japan (yahoo.co.jp) | Widely used in Japan alongside Google; important secondary engine |
| **Czech Republic** | Seznam (seznam.cz) | Czech search engine; relevant since Czech file hosts like Uloz.to are important for lost media |

## Video Platforms by Region

> **SearXNG first**: Most of the platforms in this section are reached in a single call via
> `searxng_search(query, categories: ["videos"])` — this covers YouTube, Bilibili, NicoNico,
> PeerTube, Dailymotion, and Rumble simultaneously. Use that as the opening move before
> walking individual platforms. For region-specific coverage, pair with `region: "jp"` /
> `"cn"` / `"ru"` and the matching language.


Don't just search YouTube — content often migrates to or only exists on regional platforms:

| Platform | Region | URL | Notes |
|----------|--------|-----|-------|
| **YouTube** | Global | youtube.com | Largest, but content gets taken down |
| **Bilibili** | China | bilibili.com | 340M+ monthly users; strong for animation, gaming, user content. Features "bullet comments" |
| **NicoNico (Nico Nico Douga)** | Japan | nicovideo.jp | Japan's primary video platform; scrolling comment overlay system |
| **Rutube** | Russia | rutube.ru | Russian YouTube alternative; strong catalog of Russian TV, films, licensed content |
| **VK Video** | Russia/CIS | vk.com | Huge library of content taken down elsewhere; part of VK social network |
| **Dailymotion** | France/Global | dailymotion.com | French platform; sometimes hosts content removed from YouTube |
| **Vimeo** | Global | vimeo.com | Higher quality focus; indie films, art, music videos |
| **TikTok** | Global | tiktok.com | Short-form video; major driver of lost media rediscovery as nostalgia content trends. Users post old VHS recordings, TV clips, and forgotten media fragments. Not well-indexed by Google — search within the app or use `site:tiktok.com` |
| **Douyin** | China | douyin.com | Chinese TikTok; short-form video; 766M+ monthly users |
| **Kuaishou** | China | kuaishou.com | Chinese short-form video; 408M+ daily users |
| **Youku** | China | youku.com | Major Chinese video platform (Alibaba-owned); 500M+ users. Hosts content not available on Bilibili, especially older TV shows, films, and music videos. Lost Vocaloid songs and other deleted Japanese content have been found as reuploads here. |
| **Odysee** | Global | odysee.com | Decentralized; some deleted YouTube content re-uploaded here |

## Deleted YouTube Video Recovery

When a YouTube video has been taken down, these tools search across archives:

| Tool | URL | What It Does |
|------|-----|-------------|
| **YouTube Video Finder** | findyoutubevideo.thetechrobo.ca | Searches Wayback Machine, Archive.org, GhostArchive, Filmot, Odysee, PreserveTube and more for deleted videos. Needs the video ID. |
| **Filmot** | filmot.com | Searches YouTube by subtitle content, finds unlisted videos, and indexes metadata of deleted/privated videos. **Channel page feature**: Use `filmot.com/channel/<channel_id>` to view all videos ever uploaded by a channel — including titles, upload dates, and links for privated and deleted videos. This is often more useful than subtitle search for lost media. Use a YouTube ID finder tool to get the channel ID from a channel URL if only the handle is known. |
| **GhostArchive** | ghostarchive.org | Archives YouTube videos; check here for deleted content |
| **RemovedEDM** | Community resource | Community-run archive of deleted YouTube videos |
| **Internet Archive** | archive.org | Often captures page metadata (title, description, thumbnail) even if the video itself isn't saved |
| **YouTube metadata datasets** | Various | Large-scale datasets of YouTube video metadata (titles, IDs, descriptions) compiled by researchers and archivists. Searching these datasets can surface deleted videos by title when the video ID is unknown — then check the Wayback Machine for snapshots. Community members have used these to find videos that no other recovery tool could locate. Search for "YouTube metadata dataset" or "YouTube research dataset" to find current sources. |

**Fan-curated reupload playlists and channels**: When a popular YouTube channel is deleted, fans often systematically re-upload its content into organized playlists or dedicated archive channels. Search for `"[deleted channel name]" reupload` or `"[deleted channel name]" archive` on YouTube. These are distinct from random re-uploads — they're curated preservation efforts that may include content not captured by automated tools. Check playlist descriptions for lists of which videos were and weren't recovered.

## File Hosts & File Search

> **SearXNG first**: `searxng_search(query, categories: ["files"])` covers Anna's Archive,
> 1337x, Nyaa, Piratebay, and KickassTorrents in one call. Run it before walking individual
> hosts. The hosts below (Uloz.to, 4shared, MediaFire, MEGA, FTP servers, dedicated trackers)
> are for follow-up when the category pass doesn't surface what you need.


| Platform | URL | Searchable? | Notes |
|----------|-----|-------------|-------|
| **Uloz.to** | uloz.to | Yes (filename) | Czech; rarely deletes; images, video, sound, software. Hidden gem. |
| **4shared** | 4shared.com | Yes (filename) | World's largest file locker. Quantity over quality. |
| **MediaFire** | mediafire.com | Via MediaFireTrend | MediaFireTrend scrapes publicly shared links |
| **MEGA** | mega.nz | No (encrypted) | But shared links persist. Incognito + VPN bypasses rate limits. |
| **Google Drive** | drive.google.com | Via `site:drive.google.com` | Open/shared folders sometimes contain rare files |

## FTP Search Engines

| Platform | URL | Notes |
|----------|-----|-------|
| **Mamont** | mmnt.ru | World's largest FTP search engine; search by filename; filter by country |
| **NAPALM FTP Indexer** | searchftps.net | Large FTP index with advanced search |
| **Filesearching** | filesearching.com | Russian FTP search; 31M+ files indexed; images, video, music |
| **FreewareWeb FTP** | freewareweb.com | Thousands of FTP sites indexed |

## Torrent Search Aggregators

These search across multiple torrent trackers at once. **Note**: Torrent domain URLs are volatile and change frequently due to takedowns. If a URL below returns an error, search the web for the current domain.

| Platform | URL | Notes |
|----------|-----|-------|
| **Torrentz2** | torrentz2.nz | Meta-search across dozens of trackers |
| **SolidTorrents** | solidtorrents.to | DHT search engine; 23M+ indexed torrents; minimalist |
| **Snowfl** | snowfl.com | Real-time torrent aggregator |
| **XTORX** | xtorx.com | Multi-tracker search |
| **Torrends** | torrends.to | Combines public trackers and some private tracker results |
| **Academic Torrents** | academictorrents.com | Specifically for academic/research data |

Key trackers to search individually for rare content:

- **Rutracker** (rutracker.org) — Russian; enormous library of international content
- **1337x** (1337x.to) — General; large community
- **Nyaa** (nyaa.si) — Japanese anime, manga, games, music
- **MySpleen** — Private; film scans, VHS transfers (invitation only)

## Auction Sites by Region

**Global eBay search tools** (search all eBay sites at once):

- **eWorldSearch** (eworldsearch.com) — Searches all 13 eBay marketplaces from one box
- **GlobalESearch** (globalesearch.com) — Cross-marketplace eBay search with price comparison
- **Ekkiy** (ekkiy.com) — Global eBay search tool

**Japan:**

- **Yahoo Japan Auctions** (auctions.yahoo.co.jp) — Japan's largest auction site
- **Jauce** (jauce.com) — Proxy service for Yahoo Japan Auctions (English interface)
- **Buyee** (buyee.jp) — Another Yahoo Japan Auctions proxy
- **FROM JAPAN** (fromjapan.co.jp) — Proxy bidding for Japanese auctions and shops
- **Japamart** (japamart.com) — Japanese auction proxy + forwarding
- **Suruga-Ya** (suruga-ya.jp) — Japan's largest secondhand hobby goods shop. Far larger inventory than Yahoo Japan Auctions for anime/manga/game goods, doujin, and niche publications. Essential for Japanese media searches.
- **Goods Republic** (goodsrepublic.com) — English-language proxy for Japanese secondhand goods, especially doujin and limited-edition publications

**South Korea:**

- **Gmarket** (gmarket.co.kr) — Korea's largest marketplace
- **Auction.co.kr** — Korea's first online auction platform (founded 1998)
- **Naver Shopping** — Naver's marketplace; 72M+ monthly users

**Institutional & specialty auctioneers** (production art, archival materials, rare memorabilia):

- **Heritage Auctions** (ha.com / comics.ha.com) — The world's largest collectibles auctioneer. Specializes in original production art, concept drawings, promotional materials, and archival items that never appear on eBay. Archived auction pages often include high-resolution photos — valuable for documentation even when the lot has already sold. Search their auction archives for a production company name to find original artwork and blueprints.
- **Sotheby's / Christie's** — Occasional media and entertainment lots, especially for high-profile productions
- **Barnebys** (barnebys.com) — Aggregates lots across hundreds of auction houses; useful for finding niche items spread across smaller regional auctioneers

**Europe:**

- **Catawiki** (catawiki.com) — Netherlands-based; curated auctions for collectibles, vintage items, art, comics
- **The-Saleroom** — Aggregator of hundreds of UK/European auction houses
- **Barnebys** — Search engine/indexer for auctions and private sales across many houses
- **Allegro** (allegro.pl) — Poland's dominant marketplace
- **Shpock** — Austria-based; popular in Germany and UK for secondhand goods
- **Leboncoin** (leboncoin.fr) — France's largest classifieds/marketplace

**Other country-specific eBay domains:** ebay.co.uk, ebay.de, ebay.fr, ebay.it, ebay.es,
ebay.com.au, ebay.ca — always check the domain for the media's country of origin.

## Library Catalogs & Digital Collections

| Platform | URL | Coverage |
|----------|-----|---------|
| **WorldCat** | worldcat.org | Global library catalogs — find which library holds a physical item |
| **Europeana** | europeana.eu | Aggregates digital collections from European museums, archives, libraries |
| **DPLA** | dp.la | Digital Public Library of America — aggregates US library/museum/archive collections |
| **HathiTrust** | hathitrust.org | Massive digital library of books/periodicals from research libraries |
| **Google Books** | books.google.com | Most comprehensive commercial book scanning project |
| **EFG Portal** | efgproject.eu | European Film Gateway — film historical documents from European archives |
| **Karlsruhe Virtual Catalog** | kvk.bibliothek.kit.edu | Searches library holdings across Germany, Austria, Switzerland, France, Spain, UK simultaneously |

## National Digital Archives by Country

These are country-level treasure troves — each holds millions of digitized documents:

| Country | Archive | URL | Notes |
|---------|---------|-----|-------|
| **France** | Gallica (BnF) | gallica.bnf.fr | 10M+ documents — books, newspapers, manuscripts, maps, photos, music, video. One of the world's major digital libraries. Free. |
| **Australia** | Trove (NLA) | trove.nla.gov.au | Australian newspapers (150+ years), books, images, maps, music, archives. Exceptional newspaper archive. |
| **Japan** | National Diet Library Digital | dl.ndl.go.jp | Japanese and foreign materials — books, newspapers, magazines, government documents |
| **USA** | Library of Congress | loc.gov | Massive digital collections including Chronicling America (newspapers) |
| **USA** | Chronicling America | chroniclingamerica.loc.gov | 13M+ pages of historic American newspapers, 1756–1963 |
| **Germany** | Deutsche Digitale Bibliothek | deutsche-digitale-bibliothek.de | Germany's central portal for digital cultural heritage |
| **UK** | British Library | bl.uk | Digitized books, newspapers, maps, manuscripts |
| **Netherlands** | Delpher | delpher.nl | Dutch newspapers, books, magazines from the last 400 years |
| **Russia** | Russian State Library | rsl.ru | Digital collections of Russian-language materials |

## Newspaper Archives

| Platform | URL | Cost | Coverage |
|----------|-----|------|---------|
| **Newspapers.com** | newspapers.com | Paid (free via Ancestry or Wikipedia Library) | Three centuries, massive depth |
| **Chronicling America** | chroniclingamerica.loc.gov | Free | US newspapers 1756–1963, 13M+ pages |
| **Google Newspaper Archive** | news.google.com/newspapers | Free | Limited; mostly old and local |
| **Trove** | trove.nla.gov.au | Free | 150+ years of Australian newspapers |
| **Gallica** | gallica.bnf.fr | Free | French newspapers and periodicals |
| **Fulton History** | fultonhistory.com | Free | New York state newspapers; enormous collection |
| **British Newspaper Archive** | britishnewspaperarchive.co.uk | Paid | UK newspapers going back centuries |

## Flash & Web Content Emulation

| Tool | URL | What It Does |
|------|-----|-------------|
| **Ruffle** | ruffle.rs | Open-source Flash Player emulator written in Rust. Runs .swf files in modern browsers after Flash's end-of-life. Essential for viewing Flash content recovered from the Wayback Machine or other archives. The Wayback Machine itself uses Ruffle for some archived Flash pages, but standalone Ruffle is needed for .swf files downloaded from archives, file hosts, or other sources. |
| **BlueMaxima's Flashpoint** | flashpointarchive.org | Preservation project with 200K+ Flash games and animations. Includes its own launcher and Flash emulation. Check here first before trying to recover a Flash game from archives. |
| **Newgrounds** | newgrounds.com | One of the oldest and most important Flash content hosting sites. Has actively preserved its Flash library using Ruffle for HTML5 playback. Many Flash animations and games that were removed from other sites survive on Newgrounds. Search here for Flash content before checking archives. |
| **JPEXS Free Flash Decompiler** | github.com/jindrapetrik/jpexs-decompiler | Open-source SWF decompiler that extracts images, audio, ActionScript code, and other assets from Flash files. Distinct from emulation (Ruffle runs the file; JPEXS extracts what's inside it). Essential for analyzing recovered SWF files — can reveal dynamically loaded assets, embedded resources, and API endpoints. |

## Music Identification & Databases

> **SearXNG first** for music platform discovery: `searxng_search(query, categories: ["music"])`
> covers Bandcamp, Soundcloud, and Genius in one call. Use the identification tools below
> (AcoustID, Shazam, MusicBrainz) for unknown-audio workflows rather than platform search.


| Platform | URL | What It Does |
|----------|-----|-------------|
| **Discogs** | discogs.com | Community-built database of music releases; every pressing, edition, format. Essential for identifying obscure records. Also a marketplace. Check release page images for biographical notes, liner notes, and other embedded text that may contain leads. |
| **cdandlp.com** | cdandlp.com | French-focused vinyl/CD marketplace with listening excerpts for many listings. Particularly valuable for obscure chanson française, European pressings, and records not listed on Discogs. Audio excerpts can confirm whether a lost recording matches a known release. |
| **MusicBrainz** | musicbrainz.org | Open music encyclopedia; comprehensive metadata on recordings, artists, releases |
| **RateYourMusic** | rateyourmusic.com | Community music database with cover art, metadata, and user reviews. Often has cover art and release info for obscure or self-released singles that Discogs and MusicBrainz lack. CDN domain is e.snmc.io |
| **AcoustID** | acoustid.org | Audio fingerprint database (30M+ fingerprints); identifies recordings from audio samples; linked to MusicBrainz |
| **WhoSampled** | whosampled.com | Tracks samples, covers, and remixes — useful for tracing musical lineage |
| **SoundCloud** | soundcloud.com | Indie/amateur uploads; sometimes hosts obscure or unreleased content |
| **Bandcamp** | bandcamp.com | Independent music platform; obscure releases often only available here |
| **VocaDB** | vocadb.net | Community database for Vocaloid, UTAU, and voice synthesizer music. Tags, thumbnails, producer info. Covers a category of music not well-represented in MusicBrainz or Discogs. Useful for identifying lost Vocaloid/synthesizer songs by tag search (mood, theme, visual style). |
| **Vocaloid Lyrics Wiki** | vocaloidlyrics.fandom.com | Documents Vocaloid song lyrics with metadata and thumbnails organized by voice bank (e.g., GUMI, Miku). Useful for systematic browsing when searching for a lost Vocaloid song by visual or thematic description. |
| **SoulSeek (SLSK)** | slsknet.org | Peer-to-peer music sharing network with active users who curate personal music collections. Particularly strong for obscure, deleted, and rare tracks removed from streaming platforms. Unlike torrents, users are live and may have exactly one copy of a removed track. Search by artist/title. The user must have the SoulSeek client installed. |
| **Osu! beatmap archives** | osu.ppy.sh | Rhythm game where users create custom beatmaps by importing audio files. The audio is distributed with the beatmap package (.osz). When a song is deleted from all streaming platforms, a copy may persist inside an Osu! beatmap. Search `osu.ppy.sh/beatmapsets` by song title/artist. Also check StepMania and Beat Saber custom song communities for the same pattern. |

## Video Game Databases & Preservation

| Platform | URL | What It Does |
|----------|-----|-------------|
| **MobyGames** | mobygames.com | Oldest, largest video game database (321K+ games, 1M+ industry professionals) |
| **IGDB** | igdb.com | Internet Game Database; comprehensive metadata, covers, screenshots |
| **BlueMaxima's Flashpoint** | flashpointarchive.org | Preservation project for web games (Flash, Shockwave, etc.); thousands preserved |
| **ArcadeDB** | adb.arcadeitalia.net | Arcade game database using MAME filenames; images, videos, manuals, history |
| **ScreenScraper** | screenscraper.fr | Free game metadata provider; covers, screenshots, descriptions |
| **VGDB / various ROM sites** | Various | ROM archives; legal gray area but important for preservation |
| **Internet Archive Software Library** | archive.org/details/software | IA's software collection; playable in-browser for many old games |
| **European Coverdisc Archives** | Various (archive.org) | European computer magazines (PC Gamer, Computer Bild, etc.) bundled CD/DVD coverdiscs with software. Preserved disc images on the Internet Archive are a rich source of specific software versions from the late 1990s–2000s that may not survive elsewhere. Search IA for `"coverdisc"` or `"covermount"` + magazine name. Particularly useful for early versions of freeware/shareware games distributed regionally before the software had a web presence. |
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

## Dubbing & Localization Databases

When searching for partially lost TV shows, the missing episodes may survive as foreign dubs
in international broadcast archives. These databases document which shows were dubbed and
where they aired:

| Platform | URL | What It Does |
|----------|-----|-------------|
| **Fandub Database** | fandubdb.fandom.com | Community wiki documenting international dubs — which countries dubbed a show, voice cast, broadcast network |
| **Dubbing Database** | dubdb.fandom.com | Similar coverage to Fandub Database; cross-reference both for completeness |
| **Dubbningshemsidan** | dubbningshemsidan.se/credits/ | Swedish dubbing credits database — detailed voice cast and production info for Swedish dubs |

**Strategy**: Look up the show on both databases. Identify countries where it aired, then
search for the missing episodes by their translated titles on regional platforms and auction
sites. Foreign broadcasters who aired the show during the same period as the missing domestic
episodes are the most promising leads — they may have archived their dubbed copies.

### Identifying Uncredited Dub Voice Actors

When dub credits are missing (common on VHS releases and early broadcast), these community
databases and forums can identify voices from audio clips. Upload 10–20 second clips and
post them to the appropriate community for crowdsourced identification:

| Language | Database | Forum / Community |
|----------|----------|-------------------|
| **Italian** | antoniogenna.net | Forum del Doppiaggio (antoniogenna.net forum); Facebook group "Doppiaggio Italiano" |
| **Spanish (Castilian)** | eldoblaje.com | eldoblaje.com forum → "Identificación de voces" section |
| **Spanish (Latin America)** | Doblaje Wiki | Doblaje Wiki community forums or Discord |
| **German** | synchronkartei.de | synchron-forum.com → dedicated voice identification board |

**Narrowing the dubbing studio from known cast**: If you can identify even one voice actor
in a dub, their home city often reveals the studio. Italian dubbing is split between Rome
(studios: CDC, CVD, SEDIF) and Milan; Spanish between Madrid and Barcelona; German between
Berlin, Hamburg, and Munich. Once you know the city, search `synchronkartei.de/synchronfirma/`
or the equivalent for a list of studios that worked there. Contact a known voice actor from
the production and ask who else was in the session — small casts recorded together often
remember each other.

**Finding the studio from VHS packaging**: The VHS distributor listed on the back cover
often points to the dubbing city. Spanish releases from Filmax or Manga Films were typically
dubbed in Barcelona; releases from Columbia TriStar Spain often point to Madrid. This
narrows the studio search considerably before you make contact.

## Social Media as Archive

Social media platforms can preserve content deleted from primary sources through re-sharing:

| Platform | URL | Notes |
|----------|-----|-------|
| **Tumblr** | tumblr.com | Re-blog chains mean content propagates across accounts and persists even after the original post is deleted. Surprisingly good archive for fan content, music, and art from the 2010s. Search: `site:tumblr.com "title or artist"`. Also valuable as a **discovery tool** for niche collector documentation: nostalgia and preservation blogs often link to Flickr albums, personal sites, and business archives held by private collectors that would never surface in a general web search. Search Tumblr for production company names, mascot names, or specific equipment models. |

## Fandom Wikis & Specialist Encyclopedias

Community-maintained wikis are often the most comprehensive sources for documenting media
catalogs, episode lists, release histories, and obscure variants — especially for media that
mainstream databases don't cover in detail. Use these as primary research sources during the
planning phase to understand what exists and what's missing:

| Platform | URL | Coverage |
|----------|-----|----------|
| **Bulbapedia** | bulbapedia.bulbagarden.net | Pokémon (games, anime, manga, merchandise, books) |
| **Memory Alpha** | memory-alpha.fandom.com | Star Trek (episodes, production, behind-the-scenes) |
| **TCRF** | tcrf.net | The Cutting Room Floor — unused/cut content in video games |
| **Wookieepedia** | starwars.fandom.com | Star Wars (all media, including obscure releases) |
| **MarioWiki** | mariowiki.com | Mario franchise (games, shows, merchandise) |
| **Fandom/Wikia** | fandom.com | Hosts thousands of franchise-specific wikis; search `site:fandom.com` |

**How to find the right wiki:** Search `"<franchise name> wiki"` or
`site:fandom.com "<franchise name>"`. Major franchises almost always have a dedicated wiki
with more detail than any general-purpose database.

## TV & Film Archives

| Platform | URL | Notes |
|----------|-----|-------|
| **Internet Archive TV** | archive.org/details/tv | TV recordings, news broadcasts, commercials |
| **Vanderbilt TV News Archive** | tvnews.vanderbilt.edu | Most extensive TV news archive in the world; US network news since 1968 |
| **UCLA Film & Television Archive** | cinema.ucla.edu | Second-largest US film/TV repository after Library of Congress |
| **Paley Center** | paleycenter.org | Archive of TV and radio; viewable on-site in NY and LA |
| **EFG (European Film Gateway)** | efgproject.eu | Hundreds of thousands of film documents from European archives |
| **BFI National Archive** | bfi.org.uk | British Film Institute; one of the largest film archives in the world |
| **SONIC (Library of Congress)** | loc.gov/collections/national-jukebox | Sound recordings including music and spoken word |

## Reverse Image Search

Google's leg of reverse image search is available programmatically as the
`reverse_image_search` MCP tool (backed by Google Cloud Vision Web Detection) — call it
first with a local file path or public URL. The entries below are manual-only fallbacks
for cases Google Vision misses.

| Platform | URL | Best For |
|----------|-----|---------|
| **Google Images** | images.google.com | Broadest coverage — [MCP: `reverse_image_search` covers this programmatically] |
| **TinEye** | tineye.com | Finding where an image has appeared; good for tracking down original sources (manual — no MCP) |
| **Yandex Images** | yandex.com/images | Often finds matches Google misses; strong for Eastern European content and faces (manual — no MCP) |
| **SauceNAO** | saucenao.com | Specifically for finding source of anime/manga/illustration images |
| **IQDB** | iqdb.org | Multi-service anime/manga image search |

---

## Programmatic API Access

Many platforms listed above have open REST APIs that return structured data (JSON/XML).
**Always prefer using an API over scraping a website** — it's faster, more reliable, and
more respectful of the service.

See **`references/open-apis.md`** for the complete API quick reference with base URLs,
endpoints, example queries, and responsible use guidelines. APIs are available for:
MusicBrainz, Wikidata, Wikipedia, Open Library, Library of Congress, Chronicling America,
HathiTrust, Gallica, Google Books, VIAF, GND/lobid, National Diet Library (Japan), and
Internet Archive.

For services that require API keys (Discogs, TMDB, IGDB, Europeana, DPLA, DDB, Trove,
AcoustID, and others), dedicated MCP servers are planned. Until then, use the website
directly via WebFetch.

---

## Routing Decision Tree

**What type of media are you looking for?**

→ **Video (film, TV, commercial):** Start with YouTube, then Internet Archive TV, then
regional video platforms (Bilibili/NicoNico/VK/Rutube based on region), then torrent
aggregators (especially Rutracker for international content), then file hosts (Uloz.to, 4shared),
then auction sites for physical copies.

→ **Deleted YouTube video:** YouTube Video Finder (need video ID) → Filmot → GhostArchive →
Archive.org → Odysee. If you don't have the video ID, search YouTube metadata datasets by
title keywords to find candidate IDs, then check Wayback Machine for snapshots.

→ **Music / Audio:** Discogs + MusicBrainz for identification → Internet Archive audio →
SoundCloud/Bandcamp → SoulSeek (P2P) → AcoustID if you have an audio sample → torrent
trackers → Osu!/rhythm game beatmap archives (audio bundled with game maps) → regional platforms.

→ **Video game:** Internet Archive Software Library → BlueMaxima's Flashpoint (web games) →
MobyGames/IGDB for metadata → Hidden Palace (prototypes/unreleased) → gaming preservation
communities → torrent trackers → Nyaa (Japanese games). For **delisted mobile games**:
delistedgames.com → APK archives (APKPure, Uptodown) → purchase history re-download.

→ **Book / Print:** WorldCat for physical locations → Google Books / HathiTrust for digital
→ Open Library → national archives (Gallica, Trove, LOC) → Internet Archive texts.

→ **Web content (old sites, Flash, forums):** Wayback Machine → Common Crawl (cc_search for
URLs the Wayback Machine missed) → oocities.org (GeoCities) → Marginalia/Wiby (old web) →
Flashpoint (Flash games) → URL guessing.

→ **Newspaper mention / review / ad:** Newspapers.com (or Chronicling America if US) →
Trove (Australia) → Gallica (France) → Google Newspaper Archive → state/local archives →
Internet Archive full-text search.

→ **Logo / trademark / branding:** AVID Wiki (avid.wiki) for TV logos, bumpers, and idents →
AVID community (subreddit, Discord) for identification help → USPTO (uspto.report →
tsdr.uspto.gov) → Google Patents → Internet Archive for archived brand websites.

→ **Physical item (VHS, film reel, merchandise):** eBay (use eWorldSearch for global) →
country-specific auction sites → WorldCat for library holdings → Catawiki (European collectibles)
→ contact collectors/fans.
