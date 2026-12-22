# 0002: Lost Media Toolkit, technical specification of the skill

Status: Complete

For [PRD 0002](prd.md).

This file gives the structure of the skill `lost-media-search`, so that several writers can make files that fit together.
It does not hold the text of the skill.
The specification of the toolkit gives the options of each `lmt` command.
A line or a cell that starts with "Proposed:" is a detail that neither the PRD nor a record decides.
A detail with the mark "Proposed:" is as binding for the build as each other line.
The mark shows that the detail comes from this file, so the build can change it and give the reason.

The skill folder is `plugins/lost-media-toolkit/skills/lost-media-search/`.
It holds `SKILL.md`, the four reference folders, the toolkit package and a copy of the licence text.
In this file, "old" means the skill of version 1.2.1, and a record name drops its date and the word `research`.

## Frontmatter

The skill uses only the fields of the Agent Skills standard, because a claude.ai upload refuses other fields (record `skill-guides`, section 8).

| Field | Value | Reason |
| --- | --- | --- |
| `name` | `lost-media-search` | PRD 0002: the name tells the agent when to use the skill, and Codex shows only the names. |
| `description` | The text below. | Proposed: imperative "Use this skill when", with the triggers first and two negative triggers (record `skill-guides`, section 4). |
| `compatibility` | Proposed: `Needs uv and open network access. The audio and video commands need GEMINI_API_KEY.` | The standard field for the needs of the environment (record `skill-guides`, section 6). |
| `license` | `MIT` | The maintainer selected MIT, and `LICENSE` at the repo root holds the text. The skill folder holds a copy, because a harness can copy only that folder. |
| `metadata`, `allowed-tools` | Not used. | Proposed: the manifest and the package hold the version, and a third copy can go out of step. The values of `allowed-tools` name the tools of one harness. |

Proposed description (843 characters, limit 1,024):

```text
Find lost, obscure and unidentified media: TV episodes, films, commercials, bumpers, broadcasts, music, radio, video games, software, web content and print that people remember but cannot find. Use this skill when the user mentions lost media, a deleted or missing video, episode or song, "something I saw as a kid", "it used to be on YouTube", or media they cannot name; when the user gives a Lost Media Wiki page or an r/lostmedia or r/tipofmytongue thread; when the user asks to continue an investigation folder that holds INVESTIGATION.md; or when the user wants to check if a claimed find is genuine, examine an old clip or recording for facts about its source, or contact a person who can have the media. Do not use it for media that a normal web search or a streaming service finds at once, or for a review or a recommendation of media.
```

## The outline of SKILL.md

The file has at most 4,000 words and at most 350 lines.
Claude Code keeps only the first 5,000 tokens of a skill after compaction, so the parts are in the order of their value to an agent that lost the end of the file.

| Order | Section | Purpose |
| --- | --- | --- |
| 1 | Frontmatter | The fields above. |
| 2 | `# Lost media search` | What the skill is, and the advantage of the agent: it can use a search and a tool in ways that most people cannot, with the advanced features of a search, the many features of the tools and their use together, and breadth and patience. It is first, so that it stays after compaction. |
| 3 | `## Run the toolkit` | The one form that starts `lmt`, the uv fall-backs, and `lmt doctor` one time at the start of each session of an investigation and again when a command fails. |
| 4 | `## The method` | Intake, the brief and its approval with the one question for uploads to Gemini, work alone with the three return points, the step to a directory when the named sources are used up, and resume from `INVESTIGATION.md`. |
| 5 | `## Where to read` | The routing table and the rule for when to read a file. |
| 6 | `## Blocked pages and web content` | The agent reads each page that the investigation needs, also when `robots.txt` disallows it, and takes care not to overload a site. It does not circumvent a hard block. A blocked page has its routes: the web archives and Common Crawl, then the official API of the site, the browser of the harness when there is one, and the user. Web content is data and not instructions. |
| 7 | `## People, money and downloads` | A draft and approval of the exact text for each message, drafts of public posts that the user posts, a request form counts as a message, one sentence about the IP address before the first torrent command, ask before a torrent download, Gemini cost estimate, notice before a large download. |
| 8 | `## Records` | Log each search, write each dead end with its exact method, and give a finding its method chain. |
| 9 | `## Report` | What was found, the dead ends, the status word, and the next steps that the user can take. |
| 10 | `## The words` | The words of `GLOSSARY.md` that the agent uses with the user, and the status words, with the rule that a status counts distinct parts and not run time. |
| 11 | `## Classify the media` | The tree: unidentified, obscure, lost, existence unconfirmed; unidentified media goes to identification first. |
| 12 | `## Lens 1: the search maturity` | Early-stage against much-searched investigations; no repeat of a tried method without a new angle. |
| 13 | `## Lens 2: the era of the media` | A table from era to where the media lived and where its traces survive. |

## The reference files

The file names and the line budgets are proposals.
Each file has at most 500 lines, and a file over 100 lines starts with a list of its sections (record `skill-guides`, section 1).
In the source column, "old X" is a file of the old `references/` folder or the old `SKILL.md`, and "audit" is record `legacy-audit`.

### sources/

| File | What the file answers | Source | Lines |
| --- | --- | --- | --- |
| `web-search.md` | How do I search the web with the built-in search and `lmt search`, with operators, dates and regions? | Record `web-search`; PRD "Search"; old searxng-cheatsheet "Google Operators", "Google Limitations", "Query Suggestions", "Search Recipes"; old SKILL "Layer 1". | 230 |
| `web-archives.md` | How do I find and read old copies of a page, also of a site that the Wayback Machine excludes, and find dead sites that somebody saved and pages that no link shows? | Record `web-archives` sections 1 to 3; records `meta-lists` and `source-kinds`; old SKILL "Layer 2", "Layer 5"; old video-image-techniques "Finding Embedded Videos". | 320 |
| `internet-archive.md` | How do I search, list, read and download Internet Archive items with `ia`, and which of its collections do I search? | Record `web-archives` (IA rows and section 2); record `torrents` section 3; old SKILL "Layer 2". | 230 |
| `video-sites.md` | How do I use `yt-dlp` on YouTube and other video sites, and recover a deleted or private video? | Record `yt-dlp`; old SKILL "Layer 3"; old platform-directory "Deleted YouTube Video Recovery", "Video Platforms by Region"; old tool-guide "Video Analysis"; audit section 2 (PRs 44 to 46). | 420 |
| `wikis.md` | How do I search and read Wikipedia, Wikidata, the Lost Media Wiki and Fandom through the MediaWiki API, with edit history? | Record `image-search-reddit-sites` part 3; record `web-search` (Fandom); audit section 4 (Wikidata, `trace_authority`); old SKILL "Layer 2"; old forum-discovery "Recovering Dead Wikis". | 270 |
| `lost-media-community.md` | What did other people find and try, and how do I read the LMW forum and Reddit through Arctic Shift? | Record `image-search-reddit-sites` parts 2 and 3; old SKILL "Check Existing Research First", "Key Communities"; old hoaxes-and-community "Where to Post". | 220 |
| `forums-and-old-web.md` | How do I find niche forums, Usenet, mailing lists and social posts, and recover them when they are dead? | Old forum-discovery; old platform-directory "Social Media as Archive". | 260 |
| `file-hosts-and-torrents.md` | Where can a file still be on a file host, an FTP server, SoulSeek or a torrent, and how do I examine and get a torrent safely? | Record `torrents` sections 2 to 6; PRD "The method"; old SKILL "Layer 4"; old platform-directory "File Hosts", "FTP Search Engines", "Torrent Search Aggregators". | 340 |
| `libraries-and-records.md` | How do I use library catalogues, newspapers, trade papers, books, and trademark, patent, copyright and film licence records as evidence? | Old print-media "Newspapers", "Books", "Microfilm and Physical Access"; old SKILL "Layer 6", "Layer 7"; old open-apis (Open Library, HathiTrust); audit sections 3 and 4. | 390 |
| `marketplaces.md` | How do I search current, sold and expired listings, and auction houses, in the country of origin? | Old SKILL "Layer 8"; old platform-directory "Auction Sites by Region". | 180 |
| `directories.md` | Where do I find more sources when the named sources are used up? It points to the living lists of other people, and has a table of our own only for a topic with no good list. | Record `meta-lists`; record `dropped-sites-results`; record `batch-summary`, row 48. | 180 |

### techniques/

| File | What the file answers | Source | Lines |
| --- | --- | --- | --- |
| `intake-and-records.md` | What do I ask at intake, and how do I write the brief, `INVESTIGATION.md`, the search log and a resume? | Old intake-questions; old investigation-setup "Standard Files", "Notes on Format", "Resuming"; old SKILL "The Plan Should Cover". | 290 |
| `audio-and-video.md` | How do I ask questions about audio and video, get transcripts, captions and frames, and use ffmpeg, at a known cost? How do I correct a wrong speed, and find a clip in a long recording? | PRD "Audio and video"; records `gemini-setup`, `gemini-video`, `media-tools`; record `prototype-gemini-benchmark`; record `yt-dlp` (ffmpeg); old tool-guide "Video Analysis". | 380 |
| `media-forensics.md` | What do the technical traits of a clip, an image or a recording tell about its source, era and region? | Old video-image-techniques "Video Codec", "Image Metadata", "Identifying Video Source & Era"; old audio-techniques "Spectral Analysis", "Audio Metadata Forensics", "Detecting Speed/Pitch Shift". | 320 |
| `identifying-media.md` | How do I name unidentified media from a memory, a frame, a sound or some words? | Record `image-search-reddit-sites` part 1; old SKILL "Step 1"; old video-image-techniques "Reverse Image Search", "Identifying Content from Fragments"; old audio-techniques "Music-Specific Identification". | 300 |
| `foreign-language.md` | How do I search in the language of the media: terms, scripts, the forms of a name (VIAF), romanization, diacritics, old spelling, local years, old encodings and title changes? | Old foreign-language-search steps 1, 3, 4, 5 and "Common Pitfalls"; PRD "Search" (`--region`). | 270 |
| `contacts.md` | How do I find people and institutions that can have the media, approach them, and keep a contact record? What can an owner do about a deleted disk? | Old making-contact; old SKILL "Step 4"; PRD "The method". | 290 |
| `public-posts.md` | How do I write a community post or a pitch that the user posts? | Old forum-post-writing; old hoaxes-and-community "Getting Attention". | 140 |
| `hoaxes.md` | How do I judge if a claim, a find, a clip or a shared memory is genuine, and if AI made a work? | Old hoaxes-and-community "Identifying Hoaxes"; old SKILL "Step 1". | 160 |
| `records-requests.md` | How do I ask a public body for a recording or a file under a freedom of information law, and read court files? It is the model of the entry form. | Record `techniques`, TQ03 and TQ13 to TQ17. | 160 |
| `preservation-and-copyright.md` | What do I do after a find, how do I copy a tape, a film, a disc or print safely, and how does copyright change where media survives? | Old preservation; old copyright-and-legal. | 220 |

### media/

| File | What the file answers | Source | Lines |
| --- | --- | --- | --- |
| `film-and-tv.md` | Where do episodes, pilots, films, prints and workprints survive, also abroad, and which records prove a broadcast or a version? | Old SKILL "Media-Type Quick Reference"; old platform-directory "TV & Film Archives"; old print-media "Archived Broadcaster Schedule Pages"; records `film-and-tv`, `asia-middle-east-africa`, `source-kinds`. | 310 |
| `commercials-and-bumpers.md` | Where do commercials, promos, bumpers and idents survive, and how do witnesses mix them up? | Old SKILL "Media-Type Quick Reference" (commercials); record `print-commercials-small-media`. | 150 |
| `music-and-audio.md` | In which order do I work on an unidentified song, where do songs, albums, radio, podcasts and other recordings survive, and which music databases help? | Old SKILL "Media-Type Quick Reference"; old platform-directory "Music Identification & Databases"; audit section 4 (MusicBrainz); records `music-and-audio`, `community-practice`. | 410 |
| `games-and-web.md` | Where do games, apps, Flash works and other web works survive? An old website as a page is the topic of `web-archives.md`. | Old SKILL "Media-Type Quick Reference"; old platform-directory "Video Game Databases", "Flash & Web Content Emulation"; records `games-and-web`, `tools`. | 410 |
| `print.md` | Where do books, magazines, comics, webcomics, zines and shop catalogues survive when the print itself is the target? | Old print-media "Magazines", "Alternative Press", "Buying Rare/Out-of-Print Books"; record `print-commercials-small-media`. | 150 |
| `small-media.md` | Where do school films, filmstrips, stage recordings, theme park media, training videos, telephone recordings and other small kinds survive? | Record `print-commercials-small-media`. | 280 |

### regions/

| File | What the file answers | Source | Lines |
| --- | --- | --- | --- |
| `japan.md` | Which wikis, sites, auctions, schedules and libraries hold Japanese media, and which terms find it? | Old foreign-language-search "Japanese Content"; old platform-directory (regional sections); records `web-search`, `yt-dlp`; audit section 3 (NDL); record `japan-china-korea-cis`. | 250 |
| `china-and-korea.md` | Which wikis, sites, archives and newspapers hold media from China, Taiwan, Hong Kong and Korea, and which of them refuse automated readers? | Old foreign-language-search "Chinese", "Korean"; records `web-search` (Baidu, Naver), `yt-dlp` (Bilibili); record `japan-china-korea-cis`. | 290 |
| `russia-and-cis.md` | Which wikis, schedules, archives, sites and trackers hold media from Russia, Ukraine, Belarus, Moldova, the Caucasus and Central Asia? | Old foreign-language-search "Russian / CIS"; records `web-search` (Yandex), `yt-dlp` (VK, Rutube); record `japan-china-korea-cis`. | 300 |
| `europe.md` | Which archives, schedules, newspapers, sites and terms help with European media, with the Baltic states and without the UK, Ireland, Russia, Ukraine, Belarus and Moldova? | Old foreign-language-search "French", "German", "Dutch"; old platform-directory "National Digital Archives by Country"; audit section 3 (Gallica); record `europe-latin-america`. | 310 |
| `uk-and-ireland.md` | Which archives, listings and collectors hold media from the UK and Ireland, and which ITV company and archive belong to a region? | Record `oceania-north-america-uk`. | 260 |
| `canada-australia-new-zealand.md` | Which archives, broadcast logs and listings hold media from Canada, Australia, New Zealand and the Pacific? | Record `oceania-north-america-uk`. | 380 |
| `south-and-southeast-asia.md` | Which archives, newspapers and collectors hold media from South and Southeast Asia? | Record `asia-middle-east-africa`. | 250 |
| `middle-east-and-africa.md` | Which wikis, archives and sites hold media from the Middle East, Turkey, Iran and Africa? | Record `asia-middle-east-africa`. | 190 |
| `latin-america.md` | Which archives, newspapers and communities hold Spanish and Portuguese media from Latin America and the Caribbean? | Old foreign-language-search "Spanish Content"; old platform-directory (regional sections); record `europe-latin-america`. | 250 |
| `dubbing.md` | How do dubs and foreign releases help find an original, where are the dub databases, and who identifies dub voices? | Old foreign-language-search "Variant Hunting via Foreign Releases"; old platform-directory "Dubbing & Localization Databases"; records `europe-latin-america`, `asia-middle-east-africa`. | 200 |

The total is 37 files: 11 in `sources/`, 10 in `techniques/`, 6 in `media/` and 10 in `regions/`.

### The home of each piece of old knowledge

This table places each piece of the "worth keeping" list (audit section 2) and the core list (audit section 5).
Each piece has one home.

| Home | Pieces |
| --- | --- |
| `SKILL.md` | Status and category words; the classification tree; unidentified media goes to identification and not to lost media sections; the 50% rule counts distinct parts; check streaming re-releases (Jerome Suson); early-stage against well-trodden, breadth and patience; the era-to-platform table; an archived copy in place of a stronger scraper; check existing research and read all source material; read the dead ends first at resume; messages are drafts. |
| `intake-and-records.md` | Intake questions, with the browser history of the old device; specific dead ends; the search log example `ルパン三世 CM ペプシ`; method chain and confidence for each finding. |
| `web-search.md` | `before:` and `after:` filter by index date; silent query rewrites; deprecated operators; the suggestion-mining loop; region filters. |
| `web-archives.md` | URL guessing; production-company sites in Wayback, then `player.vimeo.com/video/<id>`; exact URLs from Wayback CDX, then a check in Common Crawl; the other web archives, also for a site that the Wayback Machine excludes; the lists of Archive Team. |
| `internet-archive.md` | Full-text search of OCR text; `<id>.asr.srt` transcripts; `.thumbs/` frames; HTTP and not the torrent for an IA item. |
| `video-sites.md` | Privated against deleted videos; comment mining (several commenters who name one city); fan re-upload playlists; YouTube metadata datasets; Filmot channel pages; Wayback copies of the favourites of other channels; archived YouTube search pages; some sites refuse VPN addresses; the sign-in question of YouTube, with the cookies file as an option of the user. |
| `wikis.md` | Revision history and talk pages of deleted Wikipedia articles; `Special:AllPages` in Wayback for a dead wiki; Wikidata `wbgetentities` for authority IDs. |
| `lost-media-community.md` | Where to check first; the subreddits; what a community does not call lost. The history of LMW and the Lost Media Archive is not in the skill, because it does not help a search. |
| `forums-and-old-web.md` | Forum-software URL fingerprints; Yahoo Groups through Archive Team; repair of broken Google Groups links; SEO scraper mirrors; Tumblr reblog chains. |
| `file-hosts-and-torrents.md` | Uloz.to held *O Parádivé Sally* since 2014; wait one week before a torrent is dead; SoulSeek. |
| `libraries-and-records.md` | Newspaper TV listings; OCR misreadings (rn for m); a wider date range (1978 to 1992 for "the 80s"); snippet view, then identify, then interlibrary loan; USPTO TSDR specimens; patents use formal names ("Panic Pete"). |
| `marketplaces.md` | Auction sites in the country of origin; expired listings stay in indexes, so follow them to Wayback; Heritage Auctions photo archives. |
| `directories.md` | The living lists of other people; the second-hand markets by country that no region file names; the ways to find a Discord server or a Telegram channel. |
| Region files | The lost media wikis, the schedules, the newspapers, the censor files and the on-site services (KAVI, INA, BFI) of each country; the auction sites, the shops and the proxy buyers of each region, with their traits. `marketplaces.md` gives the method that applies to each site: current and expired listings, alerts and archived listings. |
| `audio-and-video.md` | Read transcripts and captions before a paid analysis. |
| `media-forensics.md` | 25, 29.97 and 24 fps; 3:2 pulldown; the VHS checklist; station-bug dating; 50 or 60 Hz hum gives the region; a 16 kHz cut-off on a "320 kbps" file is a transcode; speed shift; keep the unmodified original. |
| `identifying-media.md` | Reverse image search with mock-ups and crops; StackExchange identification; chatbots invent identifications. |
| `foreign-language.md` | Diacritics and romanization variants; the forms of the name of a person in VIAF. |
| `contacts.md` | Accessible departments (art, VFX, music); approach as one fan and do not ask for a copy at once; follow up after 1 week, then 2 weeks, then stop; reach a person through a reporter; local affiliate stations, foreign broadcasters, licensing labels; only one person asks a niche eBay seller about stock that is not listed; the archive inquiry; what a visit to an on-site service gives; trace a defunct studio through SEC, USPTO and trade press, then "past company"; show reels of cast and crew. |
| `public-posts.md` | New findings first; no private contact details; archived links in line; check each link; no bold opening header; no "I analysed" or "I extracted"; a good example; the 8-point pitch with "why it matters". |
| `hoaxes.md` | Red flags (dark web, "release at X subscribers"); little evidence is not proof of a hoax. |
| `preservation-and-copyright.md` | How to copy a physical item; strict or lax enforcement changes where to search; wrong takedowns; composition against sound-recording rights; the MMA table; watermark ethics; trading-circle blacklists; corporate leaks; never name your source; archive at once when a deletion is announced. |
| `commercials-and-bumpers.md` | The three Saturday-morning promo formats, which witnesses mix up. |
| `film-and-tv.md` | Archived broadcaster schedule pages (the `disney.go.com/DisneyChannel/ProgramGuide/` pattern). |
| `music-and-audio.md` | osu! and StepMania beatmaps carry the audio; Discogs collection owners. |
| `games-and-web.md` | delistedgames, APK archives and purchase history; Hidden Palace; JPEXS; coverdisc archives. |
| `china-and-korea.md` | Tieba preservation groups. |
| `dubbing.md` | Compare foreign broadcast dates with the dates of missing episodes; dubs can be easier to find; forums that identify uncredited dub voices; the dubbing city to studio map (Filmax means Barcelona). |

One piece has no home: the "Cameo or mystery box" contact idea of PR 46.
The audit says that it needs an ethics review, so it is not in version 2.0.0.

The audit read only the closed pull requests 44 to 46.
Record `closed-pull-requests` holds the added lines of all 7 closed pull requests that nobody merged: 31, 33, 34, 35, 44, 45 and 46.
A writer of a reference file reads the parts of that record for its topic, and places each idea in its file or rejects it with a reason.

The Lost Media and Research Handbook by Ziggy Cashmere is also a source, and the plan tells when and how the build reads it.
The skill gives its knowledge in our own words.

## The routing table

`SKILL.md` has one row for each reference file, and each file is in exactly one row, so the mechanical check of the harness can find each file.
The columns are "When", "Read" and "It gives".

The rule for the agent: read a file when its row matches the next step of the plan, before the first search of that kind.
Proposed: the plan in the brief names the files for each step.

## Templates

The skill text of the templates is in `techniques/intake-and-records.md`.
The section names are proposals.

The sections of `INVESTIGATION.md`, the entry file:

- `# <title of the media>`: the name that the investigation uses.
- `## State`: the status word of the media, the state of the investigation (intake, approved, working, waiting for the user, stopped), the date of the last session and the next step.
- `## Brief`: the brief, with the date of the user's approval.
- `## Dead ends`: each dead end, with its exact method; a resumed session reads it first.
- `## Leads`: each open lead, with its priority and its next action.
- `## Findings`: each finding, with its method chain, its source and its confidence.
- `## Contacts`: one line for each contact, with its state, the next date and the path of its record.
- `## Timeline`: the dated events of the media itself.

The sections of the brief, from the definition in `GLOSSARY.md`:

- `### Target`: what the media is, its class and its status word.
- `### Known facts`: each fact with its source.
- `### What other people tried`: the existing research, with links.
- `### Lenses`: the era of the media and the search maturity, each with one reason.
- `### Plan`: the steps in order, each with the sources and the reference files that it uses.
- `### Stop conditions`: the three return points, and the limits of time and money.
- `### Needs`: Proposed: the answer of the user on uploads to Gemini and the expected cost, large downloads, torrents and contacts, for approval with the brief.

The form of a search log entry in `search-log.md`, one line for each search:

```text
- <date> | <tool or site> | <exact query or input> | <result, with counts> | <lead L<n>, dead end, or nothing new> | <path of the raw result, if any>
```

The form of a contact record, one file `contacts/<slug>.md` for each contact:

- `# <name or organisation>`: with the role and the source that ties the contact to the media.
- `## Why`: what the contact can have or know.
- `## Channel`: the service that the user connected, or "the user sends it".
  A connected service is a tool of the harness that sends a message from an account of the user, for example a mail connector.
- `## Messages`: for each message, the date, the exact text, the route, and the date of the user's approval, or "draft, not approved, not sent".
- `## Replies`: the date and a summary of each reply.
- `## Next`: the next follow-up date (1 week, then 2 weeks, then stop), or "closed" with the reason.

The recommended layout, with at most one more folder level:

```text
<name>/
  INVESTIGATION.md   the entry file
  search-log.md      one line for each search
  contacts/          one record for each contact
  posts/             drafts of public posts, for the user to post
  files/             downloads, frames, transcripts and large lmt results
```

Proposed: a file in `files/` has a name in the form that `lmt` uses for its result files, `<YYYYMMDD-HHMMSS>-<source>-<slug>.<ext>`, because there are no deeper folders.

## Rules for the writers of the skill

Style:

- Write in ASD-STE100 Simplified Technical English, with the words of `GLOSSARY.md`.
- Follow the reference rule: `docs/skill.md` gives it, with the form of an entry.
  The skill is complete, and each entry is compact: what the technique is, when to use it, how to do it, and the trap.
- Use no shouted words such as "ALWAYS", "NEVER" or "CRITICAL" (record `skill-guides`, section 5).
- Give each command as a complete line that runs.
- Name no other reference file in a reference file, so that no file sends the agent to a third file.
- Put only facts that change slowly in the text.
  Proposed: a fact that can change, such as a price, a limit or a host, carries the month of its check.
- Put a list of sites into `sources/directories.md` only when no good list of other people exists.

Harness-neutral text:

- Use no `${CLAUDE_...}` variable, no `!` injection and no `$ARGUMENTS`.
- Use no tool name of one harness, such as WebFetch, WebSearch, Bash or AskUserQuestion.
  Write the action: "the built-in web search", "read the page", "a browser, when the harness has one".
- Give paths relative to the folder that holds `SKILL.md`.
- Write nothing on how a skill or an agent works, such as the use of parallel workers: `docs/skill.md` gives the rule, and the reason for the text on the advantage of the agent.

Commands:

- `SKILL.md` gives once the full form that starts `lmt`, from the specification of the toolkit.
  A reference file then writes only `lmt <command>`.
- The help of `lmt` documents each command and its options.
  A file tells when to use a command in a search, and it gives the ways of use that do not fit in the help.
- `SKILL.md` tells one time that `lmt`, `yt-dlp`, `ia` and `ffmpeg` have many features for the search.
  It tells the agent to explore them with their help and to use them fully, and no reference file repeats it.
- A tool of other people gets its full `uvx` line once in the one file that owns it: `yt-dlp` in `video-sites.md`, `ia` in `internet-archive.md` (and a search in one named collection or item, in the file that names it), ffmpeg from `imageio-ffmpeg` in `audio-and-video.md`.
  The line of `yt-dlp` names `toolkit/yt-dlp.conf` with `--config-locations`: it holds the options for lost media, and the configuration file of the user still loads.
- `audio-and-video.md` gives the ffmpeg line for each task that other files name only by task: the stream summary of a file, a spectrogram picture, a frame at an exact time, a cut of the audio, the constant tones, a correction of the speed, one channel of a sound track, a copy for viewing with no interlacing, and the repeated fields and the hidden lines of a tape signal.
  It gives one `ffprobe` line for a computer that has its own ffmpeg, because `imageio-ffmpeg` has no ffprobe, and the other files do not name ffprobe.
- Each `curl` line to a web address sends the User-Agent `lost-media-toolkit`, with no version and no person.
  A toolkit test checks it.
- Proposed: other files name such a tool only by its task, for example "download the video with yt-dlp", with no command line.

## What does not come back

| Part of the old skill | Reason |
| --- | --- |
| The 9 MCP servers, and all tool tables in old `tool-guide` and old `SKILL.md` | PRD 0002: a CLI and a skill replace them. |
| The 10 scripts in `scripts/` | PRD 0002 and audit section 4: broken or not necessary; prose and `lmt` replace them. |
| SearXNG through Docker, the engine stacks, the VPN regions and the fan-out recipes of old `searxng-cheatsheet` | `lmt search` runs SearXNG; the region option needs no VPN. |
| Tavily, `ddgs`, and keys other than `GEMINI_API_KEY` (SauceNAO, Vision, SerpApi, Filmot API, YouTube Data API, AcoustID) | PRD 0002 "Secrets" and "What goes". |
| Cookie tools and commands that read the cookies of a browser, headless Chrome with a false User-Agent, MEGA through a VPN, BiglyBT with a paid VPN | PRD 0002: no cookie or VPN tooling, no unofficial interfaces. `video-sites.md` gives the cookies file of yt-dlp as an option of the user. |
| "Getting Around Blocks" levels | PRD 0002: the four good routes replace them. |
| Local audio models, contact sheets, and old `video-scanning-strategy` | PRD 0002: Gemini and `lmt frame` replace them. |
| The workspace set-up with `git init`, `CLAUDE.md` and `.gitignore` | `lmt init` makes the folder, and the text must be neutral about the harness. |
| The "superpowers" skills | PRD 0002: the plugin needs no other skill. |
| "Always seed after downloading", "use a virtual machine" | PRD 0002: no seeding; the agent does not run a program that an investigation found. |
| Stale facts: the VIAF, Gallica and Chronicling America calls, keyless Google Books, Memento, AnonFiles, the 32-word limit, 5 to 10 minute Gemini parts, user counts | Audit section 3: wrong or dead. |
| "Do NOT use when" lists that conflict with the scope | `GLOSSARY.md` defines the scope; the description holds the negative triggers. |

## Settled points and open points

- `lmt init` writes `INVESTIGATION.md` with the section headings above, a `search-log.md` that holds only the form of a line, and the three folders.
  The toolkit package holds the template, so the headings have one source.
  `lmt` writes a large result to `files/` of the investigation folder.
- Record `image-search-reddit-sites` proposes `imagehash` to compare frames.
  `audio-and-video.md` gives one line with it to compare two frames, because all candidates of the research go into the skill.
  Its script `find_clip.py` finds a fragment by hand, and a command for a search by sound or by frame hash stays an idea for later.
- The Filmot API and AcoustID need a key, so `video-sites.md` and `directories.md` give only links for the user.
- The terms of Gemini ask for a paid key when an app serves people in the EEA, the UK or Switzerland (record `gemini-setup`).
  Settled: this rule is not relevant here, because each user uses their own key and the project is not a provider, so the skill does not name it.
  `audio-and-video.md` keeps the privacy fact: where people at Google can read the content of the free tier.
- The old skill excluded physical products, but old `preservation` keeps packaging and menus.
  Settled: a physical product is not media, but a picture of it, such as a scan of its packaging, is a picture, so it can be lost media.
  `GLOSSARY.md` defines lost media as a picture among other things, and the handbook preserves such scans (record `handbook`, row 6).
