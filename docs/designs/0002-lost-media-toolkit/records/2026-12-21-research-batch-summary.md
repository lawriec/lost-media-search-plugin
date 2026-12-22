# 2026-12-21: summary of the research batch for the skill

This record brings together a batch of research for the full pass over the skill `lost-media-search`.
Subagents did the research on 2026-12-21, and the session that started them wrote this summary.
That session also corrected the text of the records and added the results of some late searches.
The maintainer decides which candidates go into the skill.

The batch has 450 candidates, and 178 of them have the mark "high".
It also has a decision for each of the 120 sites that a comparison of domain names did not find in the new skill.
A "-" in the column "Old skill" shows a technique, for which the question does not apply.

## The records

| Prefix | Record | Candidates |
| --- | --- | --- |
| RF | [Real finds](2026-12-21-research-real-finds.md): 50 documented finds and their routes | 22 |
| CP | [Community practice](2026-12-21-research-community-practice.md) | 28 |
| FT | [Film and television](2026-12-21-research-film-and-tv.md) | 32 |
| MA | [Music, radio and other audio](2026-12-21-research-music-and-audio.md) | 34 |
| GW | [Games, software and web works](2026-12-21-research-games-and-web.md) | 29 |
| PC | [Print, commercials and small media](2026-12-21-research-print-commercials-small-media.md) | 35 |
| RA | [Japan, China, Korea, Russia and the CIS](2026-12-21-research-japan-china-korea-cis.md) | 41 |
| RE | [Europe and Latin America](2026-12-21-research-europe-latin-america.md) | 41 |
| RS | [South and Southeast Asia, the Middle East, Africa](2026-12-21-research-asia-middle-east-africa.md) | 46 |
| RO | [Oceania, North America, the UK and Ireland](2026-12-21-research-oceania-north-america-uk.md) | 36 |
| SK | [Source kinds](2026-12-21-research-source-kinds.md) | 28 |
| TQ | [Techniques](2026-12-21-research-techniques.md) | 32 |
| ML | [Meta lists and directories](2026-12-21-research-meta-lists.md) | 25 |
| TL | [Tools](2026-12-21-research-tools.md), and five jobs that no tool does (TL-J) | 21 |
| DS | [The 120 dropped sites](2026-12-21-research-dropped-sites.md), and [the results](2026-12-21-research-dropped-sites-results.md) | 120 sites |

## Errors in the skill

These come first, because they give a wrong result today.
"Confirmed" means that the session that wrote this summary repeated the test on 2026-12-21.

| Nr | File | Error | State |
| --- | --- | --- | --- |
| E1 | `sources/wikis.md` | The API of the Lost Media Wiki searches titles only, if the request has no `srwhat=text`. The file does not say so. "obituary" gives 0 results, and 76 with `srwhat=text`. An agent records a false dead end. Most of the records report it (CP7). | Confirmed |
| E2 | `sources/lost-media-community.md` | The line that reads the resource hub of r/lostmedia gives 404, because `--data-urlencode` changes the slashes to `%2f`. With plain slashes it gives 200 (ML record). | Confirmed |
| E3 | `sources/lost-media-community.md` | The file names HTTP 530 for Arctic Shift when it is down. On this day the post search gave 500 with `{"data": null, "error": "Technical difficulties"}`. Two subagents also got 404 for each address. A script that reads `data` sees zero results. | Confirmed |
| E4 | `sources/forums-and-old-web.md` | The item `Yahoo_Groups_Metadata` is no route to the name of a group, because its files are private (SK record). | Confirmed |
| E5 | `media/film-and-tv.md`, `techniques/contacts.md` | For an old Canadian log, the user must ask the CRTC or the broadcaster. But the logs are public: the Internet Archive item `crtc-logs` has 17,997 files (RO1). | Confirmed |
| E6 | `sources/libraries-and-records.md` | The Library of Congress looks closed to a script. Its SRU service at `lx2.loc.gov` answers with no key (TQ01). | Confirmed |
| E7 | `sources/wikis.md` | The text on `query.wikidata.org` is too strict: simple queries work. The Wikipedia API stops after about 10 fast requests, and one request can hold up to 50 titles (ML record). | The first part is confirmed |
| E8 | `sources/forums-and-old-web.md` | For X, the file gives only `site:x.com`. Old posts are in the web archive under `twitter.com` (DS94). | Reported |
| E9 | `regions/china-and-korea.md` | Youku also has uploads of users (DS18). Bilibili articles give a script a captcha, and videos do not (RA record). | Reported |
| E10 | `sources/web-archives.md`, `lmt wayback` | For a site that the Wayback Machine excludes, `lmt` says to try `lmt commoncrawl` "and search other web archives". The file gives only the first route. It names no other archive with a list of captures, except Arquivo.pt (ML3). The owner of the site can be the one who wants the exclusion. | A decision |

No subagent found a certain defect in the code of `lmt`.
Two reports tell of one limit: `lmt wayback` with `--mime` on a very large host gave no output and no sign of progress in 100 s or more.
Few subagents ran `lmt`, so this is not a full test.

## The candidates in order of value

One row joins the candidates that say the same thing in different records.
A repeat with the mark "medium" stays in the lists by skill file, and this table gives its partner.
The order is a judgment from three questions: how many documented finds use it, for how many kinds of search it helps, and if an agent can use it with no account.
The evidence and the live check are in the record of each ID.

| Repeat | Same as | Repeat | Same as |
| --- | --- | --- | --- |
| CP10 | MA4, RF2 (row 4) | RF14 | RA2, RA15 (row 8) |
| CP15 | MA14 (row 24) | RF16 | GW11 (row 22) |
| CP13 | MA16 (row 24) | RF17 | GW17 |
| CP12 | MA10 (row 2) | SK12 | GW12 (row 38) |
| CP11 | MA9 | RO17 | FT18 |
| CP18, TL10 | MA7 (row 3) | TQ18 | TL12 |
| CP23 | RS26 (row 8) | TQ08 | TL13 |
| CP26 | TQ19 | TQ20 | RF3, SK9 (row 5) |
| RF13 | RA5 (row 30) | TQ29 | RS3 (row 7) |
| RO23 | RF9 (row 17) | PC32 | MA33 |
| RO33 | FT23 | FT21 | RO18 |
| RF11 | RO3 (row 41) | RS43 | RS10 (row 46) |

### The first group: a new route for many searches

| Nr | Candidate | Why it has this place | IDs | Skill file |
| --- | --- | --- | --- | --- |
| 1 | The Library of Congress as a holder: copyright deposits, and a search of its catalogue for a script | The Library itself lists six "lost" TV titles that it holds. A record tells the shelf number of a tape. | RF1, TQ01, TQ02, TQ07, FT10 | `media/film-and-tv.md`, `sources/libraries-and-records.md` |
| 2 | An order of work for an unidentified song, with the wiki "Lostwave's Finest" as the first step | The wiki has 4,889 articles and 2,988 identified songs. The skill does not have the word "lostwave". | MA1, CP5, CP8, MA10 | `media/music-and-audio.md`, `techniques/identifying-media.md` |
| 3 | Make copies at other speeds, and recognise again. Accept a result only as a candidate. | A wrong tape speed breaks each fingerprint. The skill has no command for it. | MA3, CP2, TL3, CP6, MA7 | `techniques/identifying-media.md`, `techniques/media-forensics.md` |
| 4 | Songwriting registries and copyright registrations, then a message to the writer | They name works that were never released. "Ulterior Motives" and "How Long" came through SOCAN. | RF2, MA4, MA5 | `media/music-and-audio.md` |
| 5 | The family, the estate and the private collection | It is the route of the *Doctor Who* finds of 2026. Film is Fabulous! is the contact in the UK. | RF3, RF8, FT2, FT8, RO7, SK9, RE8 | `techniques/contacts.md` |
| 6 | Awards and festivals keep the entries, also of those that did not win | Peabody had the only copy of a *Honeymooners* sketch, and gave an episode of *Batibot*. Annecy led to a pilot. | FT4, RO9, RS19, FT5, PC1 | `media/film-and-tv.md`, `media/commercials-and-bumpers.md` |
| 7 | How prints move: the export title, the foreign laboratory, the list of buyers, the chain of broadcasters, a wrong label | 15 of the 50 finds were in a different country, or on its sites. | RS2, RS3, RS4, RS37, RS38, RF4, RO2, RA8 | `media/film-and-tv.md` |
| 8 | The lost media wikis of other languages | Japanese, Chinese, Korean, Ukrainian, Turkish, Spanish and a wiki for lost dubs. A script can read each one. | RA2, RA3, RA4, RA15, RA31, RS26, RS1, RE29 | `sources/lost-media-community.md`, region files |
| 9 | A foreign dub or a foreign recording as the only copy, and a new search each year | Whole series survive only in Arabic or on Brazilian tapes. | RF5, RF6, RS27, RE28, RE27, RS20, RA18, RA19 | `regions/dubbing.md` |
| 10 | Archive Team as the index of dead sites, video sites too | 324 projects and 341 collections. The page of a site gives its address patterns. | ML1, GW1, GW2, SK2, SK3, SK4, SK5 | `sources/web-archives.md`, `sources/video-sites.md` |
| 11 | The large tape collections of the Internet Archive | VHS Vault (134,171 items), commercials, public access stations, and 4.9 million broadcasts from 2009 on. | SK7, SK8, PC5, FT1 | `sources/internet-archive.md` |
| 12 | A search of TV captions from 2009 to 2024-10, with no key | The GDELT TV API. One report got empty answers, and three tests got clips. So 0 results prove nothing. | SK6, DS22 | `media/film-and-tv.md` |
| 13 | A hoax by the person who posts, a work made with AI, and a shared memory of a work that never existed | The skill has nothing on works made with AI, and nothing on a shared false memory. "That Evil Farming Game" never existed, and others "remembered" it. | CP3, CP4 | `techniques/hoaxes.md` |
| 14 | A request to a public body for a recording or a file | It found media, and no file of the skill has it. | TQ03 | new file: `techniques/records-requests.md` |

### The second group: strong for one kind of media

| Nr | Candidate | Why it has this place | IDs | Skill file |
| --- | --- | --- | --- | --- |
| 15 | Broadcast logs and schedules by country | Canada to the second, the schedules of NHK in Tokyo from 1953, all RAI schedules from 1925 to 1995, Russia from 1924. | RO1, RO10, RA17, RA28, RA30, RE5 | region files, `media/film-and-tv.md` |
| 16 | The holders of old TV in the United States | UCLA, the American Archive of Public Broadcasting, and the White House tapes of 1968 to 1974. | FT3, FT14, RO6 | `media/film-and-tv.md` |
| 17 | The British sources | The address for missing episodes in TV Brain, "Programmes as Broadcast", the off-air recordings of the BFI, the Wales Broadcast Archive, and the Radio Circle. | FT13, RO11, RO4, RO5, RO14, RF9 | a file for the UK and Ireland |
| 18 | The personal sites and reels of the crew, and copies for buyers and the press | A pilot was on an animator's Vimeo account from 2010, and nobody saw it. | FT16, PC3, FT15 | `techniques/contacts.md`, `media/commercials-and-bumpers.md` |
| 19 | Clips inside other programmes: preview shows and interviews | It gave parts of *Sherlock Holmes* (1968) and a scene of *El Chavo*. | RE1, RE2, RE26 | `media/film-and-tv.md` |
| 20 | Dump databases and ratings boards for games | They tell "not dumped" from "dumped, but not public", and prove that a build existed. | GW3, GW4, GW7 | `media/games-and-web.md` |
| 21 | Web games: the server of the developer, the loader trap, browser caches, and a tool for Shockwave | The most frequent failure is a capture of the loader only. | GW8, GW9, GW10, TL5 | `media/games-and-web.md` |
| 22 | Old phone games and iOS apps | Indexes of IPA files and of TestFlight builds, and the Keitai Archive. | GW5, GW6, GW11 | `media/games-and-web.md` |
| 23 | WerZatSong, with fingerprints of the community | 146 of the 546 songs solved in 2026 name it. It has a mode that the rules do not permit: see the decisions. | MA2, CP1, TL2 | `techniques/identifying-media.md` |
| 24 | Dead music sites and archived streams | MySpace, IUMA and MP3.com of 2003. A page of Bandcamp gives the address of its stream, but the one stream that was tested was an error. | MA14, MA15, MA16, MA17, MA18 | `media/music-and-audio.md` |
| 25 | Radio playlists, trade papers and podcasts | WFMU, the John Peel Wiki, World Radio History, and a database of dead podcast feeds. | MA21, MA22, MA24, MA27, RO13, PC6 | `media/music-and-audio.md` |
| 26 | Files on paper for silent and early sound film | Copyright descriptions, New York film licences (71,269 files in FT12, about 73,000 in TQ04), and the trade papers of Lantern. | FT6, FT11, FT12, TQ04, TQ05 | `sources/libraries-and-records.md` |
| 27 | Censor files of other countries | Australia kept the pieces that it cut. Mexico and India have files by film. | RO8, RE30, RS9 | `media/film-and-tv.md`, region files |
| 28 | Reports of an advertising regulator, and the film library of an advertiser | The reports of the ITC describe commercials that people found disturbing. BP kept lost commercials. | PC2, PC4 | `media/commercials-and-bumpers.md` |
| 29 | The Korean advertisement database ADIC, **which stops on 2026-12-31** | 717,683 advertisements. After that date, only the web archive has its pages. | RA1 | `regions/china-and-korea.md` |
| 30 | Sold listings and shops that a script can read | Shops in ten European countries, archives of Yahoo auctions in Japan, and old discs in China and Singapore. | RE10, RA16, RA5, RS17, FT9 | `sources/marketplaces.md`, region files |
| 31 | The Usenet group of tape traders | 142,962 threads, with "wanted" posts and trade lists. | SK1 | `sources/forums-and-old-web.md` |
| 32 | Sound without the picture | Archival Television Audio lists about 22,000 titles from 1946 to 1982. | FT7 | `media/film-and-tv.md` |
| 33 | Solved book requests, and indexes for print | The archived pages of "Stump the Bookseller", the FictionMags Index, and student newspapers. | PC14, PC15, PC16 | `media/print.md` |
| 34 | Film edge codes | They date a reel from the photo of a seller. | TQ06 | `techniques/media-forensics.md` |
| 35 | A fragment in a long recording, with Chromaprint | A test found a noisy cut of 20 s at the exact time. The ffmpeg of the skill has it only on three of seven platforms. | TL1, TL-J1 | a decision for `lmt` |
| 36 | The addresses inside a `.swf` file | The skill tells the agent to read them, and gives no command. | TL-J2 | `media/games-and-web.md` |
| 37 | Deleted files on an old disk | It gave files of a cancelled *Dark Knight* game. The user makes an image of the disk first. | TL4 | `techniques/contacts.md` |
| 38 | Copies of dead FTP servers, and press discs | 974 servers, with lists of file names. The GamePro discs hold early pictures of games. | GW12, GW13 | `sources/file-hosts-and-torrents.md` |
| 39 | An exact public list of the missing parts | Readers of an article came forward with copies. | RF7 | `techniques/public-posts.md` |
| 40 | Programmes by country and date | The TVmaze API needs no key, but its old lists are not complete. | TL7, FT25 | `techniques/identifying-media.md` |

### The third group: strong for one region

| Nr | Region | Best candidates | IDs |
| --- | --- | --- | --- |
| 41 | Canada | Copies from Library and Archives Canada, with the permission of the owner | RO3 |
| 42 | Europe | DR-arkivet, the API of the National Library of Norway, copy services of broadcasters, the Polish dub database | RE3, RE6, RE9, RE11 |
| 43 | Latin America | The newspaper El Mundo of Puerto Rico, and Teledramaturgia of Brazil | RE31, RE32 |
| 44 | Korea, Taiwan, Hong Kong | Naver News Library, the Taiwan Dubbing Wiki, collectors of Hong Kong TV | RA7, RA6, RA9 |
| 45 | Russia, Ukraine | A letter with dates to Gosteleradiofond, Soviet TV at the Library of Congress, Animator.ru, the Dovzhenko Centre | RA29, RA32, RA33, RA34 |
| 46 | Asia, the Middle East and Africa | Regional papers in the Google News Archive, Indiancine.ma, the archive in Pune, Filipino collectors, Milliyet, SAT-7, Aparat, *Daily Graphic* | RS5, RS8, RS10, RS18, RS28, RS29, RS30, RS39 |
| 47 | New Zealand | The item pages of Ngā Taonga | RO12 |

### The fourth group: lists and small media

| Nr | Candidate | IDs |
| --- | --- | --- |
| 48 | Living lists that the skill can point to: newspapers, film archives, TV archives, commercials, music databases, video sites, game magazines, excluded sites, web archives | ML2 to ML10, PC17 |
| 49 | School films, filmstrips and stage recordings, in one short new file | PC26, PC27, PC28 |
| 50 | The 22 sites with the mark "put back". The best are the British Newspaper Archive, Trove, SoundCloud, Bandcamp and Wiby. | DS record |

## The other candidates, by skill file

These have the mark "medium" or "low" in their records.
A candidate that fits two files is in one line only.

| Skill file | IDs |
| --- | --- |
| `media/film-and-tv.md` | FT17, FT18, FT20, FT22, FT23, FT24, FT27, FT29, FT30, FT31, FT32, RO17, RO25, RO33, PC35, CP26, RS22, RS25, RS33, RS40, RS43, RS46, TQ29, ML14, ML15, ML22 |
| `media/music-and-audio.md` | CP9, CP10, CP13, CP15, CP16, CP22, CP27, MA11, MA12, MA13, MA19, MA23, MA25, MA28 to MA34, RO23, RE15, PC10, PC11, PC33, SK28, TQ24 |
| `media/games-and-web.md` | GW15 to GW22, GW27, GW28, RF16, RF17, TL6, TL14, TL16 |
| `media/commercials-and-bumpers.md` | PC7, PC8, PC9, PC12, PC13, RO26, RO27, TQ22 |
| `media/print.md` | PC19 to PC25, GW26, RE40 |
| new file: `media/small-media.md` | PC29, PC30, PC31, PC32, PC34 |
| `techniques/identifying-media.md` | CP11, CP12, CP17, CP18, CP25, MA6, MA8, MA9, MA26, RF20, TQ11, TQ12, TQ28, TL9, TL10 |
| `techniques/contacts.md` | RF10, RF11, RF21, CP21, FT21, FT28, RO16, RO18, RO22, RE25, TQ19, TQ20, TQ21, TQ32, SK25, ML12, TL21 |
| `techniques/media-forensics.md`, `techniques/audio-and-video.md` | TQ08, TQ18, TQ23, TQ25, TQ26, TQ31, TL8, TL12, TL13, TL20, TL-J5 |
| `techniques/hoaxes.md` | TQ27, TQ30 |
| `techniques/intake-and-records.md` | TQ09, TQ10 |
| `techniques/public-posts.md` | CP19, CP20 |
| `techniques/foreign-language.md` | ML16 |
| new file: `techniques/records-requests.md` | TQ13, TQ14, TQ15, TQ16, TQ17 |
| `sources/web-archives.md` | SK10, SK11, SK20, SK21, SK22, SK23, ML11, ML24, ML25, TL15, TL18, TL19, TL-J3, TL-J4 |
| `sources/internet-archive.md` | GW14, GW29, FT19, MA20, ML23 |
| `sources/file-hosts-and-torrents.md` | SK12, SK13, SK24, SK26, GW24, ML18, TL11 |
| `sources/marketplaces.md` | SK14 to SK18, RF18 |
| `sources/libraries-and-records.md` | RF19, FT26, RO24, RO34, RS6, PC18, ML13 |
| `sources/video-sites.md` | RF12, SK19, SK27 |
| `sources/forums-and-old-web.md` | GW23, TL17 |
| `sources/wikis.md`, `sources/web-search.md` | RF22, RS7, GW25, ML19, ML20, ML21 |
| `sources/lost-media-community.md`, `SKILL.md` | CP14, CP23, CP28, RF14 |
| `regions/europe.md`, `regions/dubbing.md` | RE4, RE7, RE12 to RE14, RE16 to RE24, RF15, CP24, RS12, RO19, ML17 |
| `regions/latin-america.md` | RE33 to RE39, RE41 |
| `regions/japan.md` | RA20 to RA27 |
| `regions/china-and-korea.md` | RA10 to RA14, RF13 |
| `regions/russia-and-cis.md` | RA35 to RA41 |
| new files for Canada and Oceania | RO15, RO20, RO21, RO28 to RO32, RO35, RO36 |
| new files for South Asia, Southeast Asia, and the Middle East with Africa | RS11, RS13 to RS16, RS21, RS23, RS24, RS31, RS32, RS34 to RS36, RS41, RS42, RS44, RS45 |

## Missing things

The skill has no answer at all for these kinds of search, and the research found candidates:

- A work whose maker is dead, or whose collector is dead (row 5).
- A recording that a police force, a court or an agency holds (row 14, TQ13 to TQ17).
- A video of a dead video site, such as Blip.tv, Veoh or Vidme (row 10).
- A search for a sentence across all TV broadcasts (row 12).
- A programme of which only the sound survives (row 32).
- An unreleased song, by its registration (row 4).
- A game that somebody dumped and did not share (row 20).
- A phone game from before Android, and an old iOS app (row 22).
- A podcast (MA27, MA28), a live concert (MA29), old time radio (MA31) and a DJ mix (MA25).
- Filmstrips, school films, stage recordings, theme park media, staff training video, telephone recordings, and planetarium shows (row 49, PC29 to PC34).
- A story from a school reader (PC19).
- A work made with AI that looks lost, and a memory that many people share of a work that never existed (row 13, TQ27).
- The date of a film reel from its edge codes (row 34).
- Media from South Asia, Southeast Asia, the Middle East and Africa (row 46), and from Australia (row 27, RO15).

The skill has a part of the answer for these, but it is not sufficient:

| Kind of search | What the skill has | What the research adds |
| --- | --- | --- |
| A song that no recogniser knows | A search by lyrics, and a post on r/tipofmytongue | Rows 2, 3 and 23 |
| A Shockwave game | Flashpoint, and the file types for the web archive | A tool that reads the file (row 21) |
| A game that only a ratings board describes | The boards as evidence against a hoax | The boards as a source of names and dates (row 20) |
| A sentence in one recording | The transcripts of the Internet Archive | Row 12 |
| A witness with a weak memory | The questions of the first round | How to ask and how to date it (TQ09, TQ10, TQ11) |
| A Discord server or a Telegram channel for a subject | The hub of r/lostmedia, and a search in the app | DS95, DS99 |
| Silent film | The site Lost Films, and one line on nitrate | Row 26, TQ28, FT31 |
| Canada and New Zealand | The CRTC, YTV pages, Doublage Québec, Ngā Taonga | Rows 15, 41 and 47 |

The research found no good answer for these:

- A search inside the text of Reddit posts when Arctic Shift is down.
  A public data set by subreddit exists (DS83), but it is too large for a normal task.
- A place where the traders of off-air tapes meet now, outside Facebook.
- A database that names the translator of a Russian VHS tape by the voice, or that lists Cantonese dubs.
- A lost media community for Indonesia, Malaysia, Thailand, Vietnam, India, Iran, Israel or an African country.
- A public archive of TV listings for Argentina, Peru, Colombia or Venezuela.
- Finds from Greece, Romania, Bulgaria, the Baltic countries, the former Yugoslavia, Armenia or Belarus.
- Web series, alternate reality games and virtual worlds.
- In-flight audio, greeting cards with sound, talking toys, View-Master reels, church films, and recordings of security cameras.
- A living list for file search engines, dub databases, auction sites by country, TV listings, radio archives or Discord servers.
- A way into the closed raw files of Archive Team.
- A search by a hummed tune, or by tempo and key: the solved songs of the wiki show no case that used it as the method.

## A directory: point to lists, or keep one

The facts are in the [record on meta lists](2026-12-21-research-meta-lists.md), section "Point or curate?".

- Good living lists exist for newspapers, film archives, TV archives, lost films, music databases, video sites, game magazines and dead sites that someone saved.
- No good list exists for the topics in the last part of "Missing things".
  Those are the topics where an own table has value.
- No list of other people tells which site refuses a script, and how to read it.
  The skill already gives this fact for each site that it names.
- Of about 180 entries that a subagent opened in all lists, about 21 were dead, parked or silent.
- Of the 120 dropped sites, 22 have the mark "put back" and 21 "directory only".
  72 have the mark "leave out", and 19 of these are in the skill already.
  5 are dead.
- A recommendation: point to the lists of row 48, keep a small own table for each topic with no list, and give each entry its refusal and the date of its check.

## Decisions for the maintainer

1. **Library of Congress.**
   `www.loc.gov` and `catalog.loc.gov` refuse a script.
   The SRU service is on a different host, and the Library documents it for programs.
   Is its use correct under the rule on refusals?
2. **Sites that the Wayback Machine excludes.**
   The skill permits Common Crawl after `site_excluded`.
   Is that correct, and are more archives permitted (E10)?
3. **WerZatSong.**
   Its fingerprint mode works on the computer of the user with no key.
   Its Shazam mode uses an unofficial client, which the rules do not permit.
   The research recommends that the user asks its community, and that the agent does not run it.
4. **Aparat (RS30).**
   Its search gives JSON with no key, but the page about its terms did not answer.
   So it is not known if this is an official interface.
5. **Sites that answer, but whose `robots.txt` disallows AI agents.**
   Examples are World Radio History, `hetarchief.be`, El Mundo, DCInside and Naver.
   The records say "give the link to the user", as the skill does for other sites.
6. **New files.**
   The records propose files for records requests, small media, Canada, Oceania, the UK and Ireland, South Asia, Southeast Asia, and the Middle East with Africa.
7. **New work for `lmt`.**
   A fragment match (row 35) and a way to get each changed capture of a page (TL18, TL-J3) have evidence of use.
8. **The Deezer API, and AcoustID.**
   Two records do not agree if they fit the rules: see the [record on the checks](2026-12-21-research-batch-checks.md).

The [record on the checks](2026-12-21-research-batch-checks.md) also gives the conflicts between the records, the rows that the main session and the review compared with their sources, and the limits of the batch.
