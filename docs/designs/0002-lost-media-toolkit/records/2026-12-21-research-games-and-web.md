# 2026-12-21: research on avenues, games, software and web works

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill files `SKILL.md`, `media/games-and-web.md`, `sources/web-archives.md`, `sources/internet-archive.md`, `sources/forums-and-old-web.md` and `sources/file-hosts-and-torrents.md`.
- A `grep` of the full skill and of the old skill for about 90 names, such as No-Intro, Redump, ESRB, keitai and Archive Team.
- The text of 330 articles of the Lost Media Wiki, from the categories "Found video games" and "Found internet media", through its API.
  I searched them for the sentences that tell how a person found the media.
- Text searches of the same API (`srwhat=text`) for DiscMaster, Common Crawl, TestFlight, Redump, browser cache, FTP and ratings boards.
- The primary pages of the preservation projects, the Archive Team wiki, and the item data of the Internet Archive.
- About 20 web searches, until the search budget of the session was used up.
- Short form in the table: "LMW" is an article of the Lost Media Wiki, with its title.
  Each check is from 2026-12-21.

## Candidates

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| GW1 | Archive Team collections as an index of dead sites (high) | 341 collections tell which closed sites were saved: Mochi Media, FilePlanet, GameFront, GameMaker Sandbox, Game Jolt, Miiverse, Scratch, Smack Jeeves, TestFlight and more. Query: `collection:archiveteam AND mediatype:collection`. | `https://archive.org/details/archiveteam_mochimedia`; LMW "Madoka Magica Fone" (a find in the TestFlight archive) | API gave 341. The WARC files that I examined are private. The Archive Team FAQ says that the captures are usually in the Wayback Machine, and `lmt wayback` lists `.swf` files of `games.mochiads.com`. | `sources/web-archives.md` | no |
| GW2 | Archive Team wiki, the page of a site (high) | The section "Site structure" gives the address patterns of a dead site, also for its files and its API. This removes the guess work before a prefix list or an exact query. The page also tells if the site was saved, and when it closed. | `https://wiki.archiveteam.org/index.php/TestFlight` (addresses of the `.plist`, the `.ipa` and the icon) | HTTP 200; `robots.txt` allows all | `sources/web-archives.md` | no |
| GW3 | No-Intro "Undumped Lists" and "MIA Lists" (high) | Lists by system of what nobody dumped, also for V.Smile, Leapster, N-Gage and Palm OS. "MIA" means that a dump is recorded, but the file is not public. So the game is not undumped: a person has it. | `https://wiki.no-intro.org/index.php?title=Undumped_Lists` and `?title=MIA_Lists` | HTTP 200; the page says that it can be out of date; `robots.txt` asks for 10 s between requests | `media/games-and-web.md` | no |
| GW4 | Redump moved to `redump.info` (high) | The disc database for consoles, PC, CD-i, Video CD and Photo CD. A disc page gives the serial, the barcode, the ring codes, the file hashes and the name of the dumper, who is a contact. Its contents field also finds a game on a cover disc. | LMW "Burger King CD-i training program", "PokéROM", "Mario Forever" (a search of the disc contents) | `redump.info` HTTP 200, with dumps of today; `redump.org` did not answer. `robots.txt` disallows `/discs?`: give the search link to the user. | `media/games-and-web.md` | no |
| GW5 | IPA indexes for iOS apps (high) | For old iOS apps, the skill has only the purchase history. An index searches the name and the bundle ID of `.ipa` files on the Internet Archive. The collection `ipaarchive` has 83,412 items, and the item `iOSObscura` has more than 17,000 files. | LMW "Alpha and Omega: Alpha Run" (IPA found on the Internet Archive); `https://github.com/relikd/ipa-archive` | The first index says "ARCHIVED"; the fork `stuffed18/ipa-archive-updated` had a change on 2026-12-08 | `media/games-and-web.md` | no |
| GW6 | TestFlight builds of 2011 to 2015 (high) | Archive Team saved unreleased iOS test builds. A search page has 142,559 files, with bundle ID, version, date, hashes and the first address of each IPA. | LMW "Uncle Slam", "Madoka Magica Fone", "Doki"; `https://syrupyy.dev/testflight/` | HTTP 200, and the page says that all links are down. Its `robots.txt` disallows AI agents: give the link to the user. LMW says that Apple made the archive block the addresses. | `media/games-and-web.md` | no |
| GW7 | Ratings boards as evidence (high) | A rating shows that a publisher submitted a build. The summary can describe content that no other source has. This changes "existence unconfirmed" to "lost". The support of a board also answers questions about a game that its site does not show. | LMW "Ikkitousen: Shining Dragon" (ESRB), "SpongeBob SquarePants and the Nicktoons Gravjet Racing" (ESRB), "Pursuit Force: Extreme Justice" (Australia, PEGI support) | `esrb.org`, `pegi.info`, `usk.de` HTTP 200. ESRB disallows addresses with a query and crawlers: give the link to the user. | `media/games-and-web.md` | no |
| GW8 | The server of the developer, not of the brand (high) | A brand site ordered its web game from an agency. The agency often keeps the game on its own server with no link. Find the agency in the credits, and look for the title on its domain. | LMW "Laffy Taffy Puzzle Game" (found on the servers of Left Brain Games, 2022), "Mission in Snowdriftland" (on the site of its developers, with no link) | Read in the wiki API; the servers were not checked | `media/games-and-web.md` | - |
| GW9 | Loader and content are two files (high) | A captured `.swf` or `.dcr` is often only the loader. Portals that embed a game copy only the loader, and the content comes from the first host. So look for the content on the first host, compare the size with an old page, and use the status "partially found". | LMW "Laffy Taffy Puzzle Game", "Power Primate Practice", "Pringles Pony Express" | `lmt wayback` lists `cncfload11.dcr` and `CNCFMain11.dcr` as two files on `candystand.com` | `media/games-and-web.md` | - |
| GW10 | Browser caches of people (high) | Files that no archive has can be in the cache of an old computer. Ask the players for the folder "Temporary Internet Files", with exact file names. The post gives the names of the missing files, and not only the title. | LMW "Monkey Quest", "Super Mario 64 big star secret"; `https://www.pcgamer.com/how-archivists-and-fans-saved-a-long-lost-jak-and-daxter-flash-game-from-obscurity` (a reply on the same day) | PC Gamer HTTP 200. The Flashpoint guide refused (403). | `techniques/public-posts.md`, `media/games-and-web.md` | - |
| GW11 | Keitai Archive and Keitai Wiki (high) | Japanese phone games (i-mode, EZweb, S! Appli). Keitai Archive has a database by name, carrier and language, as one CSV file (about 3,450 lines). Its FAQ says that a missing game is usually one that nobody has. A find needs a phone or an SD card. | LMW "Kurikuri Golf in Korokoro Island" (a phone bought, 2026-12-05); `https://hitsave.org/the-state-of-japanese-feature-phone-preservation-in-2023/` | `keitaiarchive.org/search.html` and `keitaiwiki.com` HTTP 200; the wiki disallows `/w/` | `media/games-and-web.md`, `regions/japan.md` | no |
| GW12 | FTP mirrors on the Internet Archive (high) | The collection `ftpsites` has 974 copies of dead FTP servers. The address `https://archive.org/download/<item>/<file>.tar/` lists the file names in the archive, with no download of the file. | `https://archive.org/details/ftp-198.61.129.235` (a server with game patches) | The list had about 2,000 names, HTTP 200. The WARC items of `archiveteam_ftp` are private. | `sources/file-hosts-and-torrents.md` | no |
| GW13 | VGHF digital archive (high) | Full-text search over magazines, press material and development papers. The collection of GamePro press CDs has 751 discs from about 1995 to 2004, with disc images that anyone can download. Press discs hold screenshots of early builds and of games that never came out. | `https://library.gamehistory.org/repositories/2/resources/219`; `https://gamehistory.org/media-assets/` (*Mother 3* screenshots of 1997) | `archive.gamehistory.org/search` HTTP 200; the text of a plain request gave the count of results, but no titles | `media/games-and-web.md`, `media/print.md` | no |
| GW14 | DiscMaster for a program that no web archive has (medium) | A documented find for the section on Discmaster: a program of 1996, from a dead FTP server and not in the Wayback Machine, was on a CD image that a person uploaded in 2020. Nobody saw it until a search of the files in 2023. | LMW "LandyNES" | The search `landynes` gives no result by file name today, so search also for other names of the file | `sources/internet-archive.md` | no |
| GW15 | Promotional discs as a source of web games (medium) | Brands put their web games on DVDs, cereal discs and magazine CDs. The disc has the full game when the site has only the loader. Search the auction sites and Redump for the brand, and not for the game. | LMW "Power Primate Practice" (a promotional Jetix DVD), "The Incredibles" (trailers on a promotional CD-ROM) | Read in the wiki API | `media/games-and-web.md` | - |
| GW16 | Trial versions of download portals (medium) | The archive often holds the installer of the timed trial, which can contain the full game. An online installer that gets its data from a dead server is useless, so look for the offline installer. | LMW "BEEBOs", "SpongeBob's Truth or Square" (trial from the Wayback Machine), "Jade Shadow" (Zango online installer useless, offline installer found) | Read in the wiki API. Changing a trial to a full game has a legal risk: the user decides. | `media/games-and-web.md` | - |
| GW17 | National software archives (medium) | Sites by country hold games that the English community calls lost: `old-games.ru`, `abandonware-france.org`, `recreativas.org` (Spanish arcade), `spectrumcomputing.co.uk`. Legal state: the copies usually have no licence. | LMW "Los Inhumanos" and "Joe Ball's World" (`old-games.ru`), "A320" (Abandonware France) | All four HTTP 200 | `media/games-and-web.md`, `regions/europe.md`, `regions/russia-and-cis.md` | no |
| GW18 | Old devices and accounts of the family (medium) | A delisted app can be on an old phone, or in the purchases of a relative. The skill names the purchase history, but not the device. An IPA that a store sold is encrypted: a copy without decryption does not run. | LMW "Helicopter Taxi" (the iPad of a mother), "Zorbié" (an old iPhone, 2026), "Talking Patrick Star" (a dump that was not decrypted) | Read in the wiki API | `media/games-and-web.md` | - |
| GW19 | Development kits and test consoles (medium) | Cancelled games come from the hard disk of a development kit that a studio sold. So the studio, its liquidation and the buyer of its kits are contacts. | LMW "Carmageddon: Crude Awakening", "Chucky: Wanna Play?", "100 Bullets", "Habbo Islands" (an N-Gage unit from eBay) | Read in the wiki API | `media/games-and-web.md`, `techniques/contacts.md` | - |
| GW20 | J2ME phone games (medium) | The item `phoneky_dump` holds a full scrape of a phone site, with lists of its contents. The Wayback Machine has `.jar` files of `dedomil.net`. Kahvibreak was the project for these games, and it is inactive since January 2024. | LMW "Munkiki's Castles" and "Rayman Garden" (from phone memory); `https://archive.org/details/phoneky_dump`; `https://emulation.gametechwiki.com/index.php/Kahvibreak` | CDX gave `.jar` captures from 2009 | `media/games-and-web.md` | no |
| GW21 | Levels and mods that users made (medium) | Item `smm_levels` holds all *Super Mario Maker* levels, in files by number range (528 GB in total). About 93,900 items `gmod_addons_<workshop id>_<time>` hold *Garry's Mod* addons, so the Workshop number finds the item. | `https://archive.org/details/smm_levels`; `https://archive.org/details/gmod_addons_2937574904_1677143547` | Counts and sizes from the API of the Internet Archive | `media/games-and-web.md` | no |
| GW22 | Trade show video as evidence (medium) | Footage of a cancelled game can be in a long recording of a show floor, with no title of the game. Search by show and year, for example "CES 1994", and look at the frames. | LMW "Akira" (two videos of the 1994 CES gave footage, in 2013 and 2016) | Internet Archive: 211 videos for "CES" or "E3" with "floor" or "b-roll" in the title | `media/games-and-web.md`, `sources/video-sites.md` | - |
| GW23 | Live bulletin board systems (medium) | Some BBSs still run, with file areas from the 1990s. The Telnet BBS Guide lists them. The user connects, and a file from a warez board has a legal and a malware risk. | LMW "3D Choreographer" (the full version of 1996 came from BBS sites that still worked) | `telnetbbsguide.com` HTTP 200 | `sources/forums-and-old-web.md` | no |
| GW24 | Company FTP servers (medium) | Developers put builds and press screenshots on their own FTP servers. A list of old addresses from forums and Usenet can lead to a file name. | LMW "Tommy Thunder" (a prototype on the server of its developer in 1997, in a ZIP file with a password), "Sonic the Hedgehog" (Sega Europe FTP) | Read in the wiki API | `sources/file-hosts-and-torrents.md` | - |
| GW25 | Feeds and "recent changes" of a dead wiki (medium) | An RSS feed can hold the full text of a deleted page. Look for `Special:RecentChanges`, `feed=rss` and `/feed/` in the archives. | LMW "Cameraheads" (the feed held the transcript of a deleted 4chan post) | Read in the wiki API | `sources/wikis.md`, `sources/web-archives.md` | - |
| GW26 | Webcomic indexes (medium) | Oh No Robot searches the words of 144,282 comics in 2,137 series, which helps for a comic that the user cannot name. The Belfry index and Piperka list titles and addresses. | `https://www.ohnorobot.com/`; `https://piperka.net/`; `https://www.belfrycomics.net/` | All HTTP 200. Belfry asks AI crawlers to stay away: give the link to the user. | `media/print.md` or `media/games-and-web.md` | no |
| GW27 | Demoscene (medium) | pouët has a search and a data interface: `https://api.pouet.net/v1/prod/?id=<n>`. `files.scene.org` holds the files of parties and groups. Use them for a demo, an intro, a disk magazine or its music. | `https://www.pouet.net/`; `https://files.scene.org/` | Both HTTP 200; the interface gave JSON. Demozoo refuses (403). | `media/games-and-web.md` | no |
| GW28 | Text of a `.swf` through swfchan (low) | The item `swfchanswfpages` holds the information pages of about 261,000 Flash files, with the text strings of each file. So a remembered phrase can find a file with no title. | `https://archive.org/details/swfchanswfpages` | Item found, 959 MB. The site also has adult content: tell the user. | `media/games-and-web.md` | no |
| GW29 | Software shops of the 1990s (low) | The collection `tucows` has 32,312 programs of the download site, and Discmaster covers the shareware discs. | `https://archive.org/details/tucows` | Count from the API | `sources/internet-archive.md` | no |

## What the skill has too thin or wrong

- `media/games-and-web.md` has no word on the dump databases (No-Intro, Redump, TOSEC, MAME), on ratings boards, on phone games before Android, and on iOS apps outside the purchase history.
  These are the largest gaps, because the Lost Media Wiki has 1,372 pages in "Lost video games".
- The file has no form for the status "dumped, but not public".
  A game with an MIA entry needs a contact, and a game with no entry needs a copy.
- The section on Flash gives the correct order, but it does not tell the most frequent failure: the capture is only the loader (GW9).
- The file names Shockwave one time, and it gives no route for Shockwave (`.dcr`, `.cct`), Unity Web Player (`.unity3d`), 3D Groove or Java applets (`.class`, `.jar`).
  `lmt wayback "candystand.com" --match domain --mime application/x-director --collapse urlkey` works and is a good example.
- `sources/web-archives.md` names Archive Team only through Yahoo Groups in another file.
  The full list of its collections (GW1) belongs in this file.
- The line on Flashpoint does not tell how to ask for a missing game.
  Search results show the pages "Request Form", "Help Wanted List" and "Broken Games" under `flashpointarchive.org/datahub/`, but this part of the site refused me.
- The line on delisted games is correct, but a device that a relative still has is a better lead than the account (GW18).

Defects and limits of `lmt`:

- `lmt wayback` has no filter for a file extension, only `--mime` with one exact type.
  The index of the archive has such a filter: `filter=original:.*\.jar.*` gave the `.jar` files of `dedomil.net`.
  I have no proof that `--mime` missed a real file: on `candystand.com` the other `.dcr` lines that I saw were redirects and error pages.
- `lmt wayback "miniclip.com" --match domain --mime application/x-director --collapse urlkey --limit 4` gave no output in 110 s, and I stopped it.
  The command gives no sign of progress, so a reader cannot tell a slow query from a failure.
- A prefix list of a directory page, such as `dir.yahoo.com/Recreation/Games/`, starts with error pages from broken links.
  Add `--status 200` to the examples of the skill.

## Checked and not proposed

- Fan sites and shops that one search finds: PCGamingWiki, ModDB, WinWorld, Aminet, SMS Power!, World of Spectrum.
- Unseen64, Hidden Palace, Games That Weren't, Lost Levels and MobyGames: the skill has them.
- FCC filings: `fccid.io` answers, but I found no documented find of a game through it.
- Steam depots: a search result tells of a large leak of old Steam files, and that Hidden Palace identified builds in it.
  The legal state is unclear, and a search result warns about security, so it is only a fact and not a route.
- Yahoo Directory and DMOZ: archived pages exist, but I found no documented find through them.
- Software Heritage: its search found old Google Code projects, but its `robots.txt` disallows `/api/`.
  I found no documented find, so it is only a possible source for the code of a dead project.
- Obscure Gamers and RetroMags: both sites answer, but I did not examine their search.
- The page "MAME:Undumped Games" on the MAME wiki is an empty page now (404).

## Not found, and refusals

Refusals.
I used no other route and no other client name.
I sent a second request to another page of `steamdb.info`, `demozoo.org` and `flashpointarchive.org` after the first refusal, or at the same time.
I did not see the pattern then:

- HTTP 403: the `datahub` pages of `flashpointarchive.org`, `tcrf.net`, `demozoo.org`, `steamdb.info`, `gamefaqs.gamespot.com`, `betaarchive.com`, `doomworld.com/idgames`, `serialstation.com`, `giantbomb.com`, `lemonamiga.com`, `dcemulation.org`, `boingboing.net`, `medium.com` and `fcc.gov`.
- HTTP 429 with a checkpoint: `grep.app`.
- A bot check with HTTP 200: `segaretro.org`.
- No answer: `redump.org`, `macintoshgarden.org`, `vogons.org`, `classification.gov.au`, `unmamed.mameworld.info`, `dmoztools.net` and `bbslist.textfiles.com`.
  A time limit is not a proof that a site is dead.
- The refusal page of `steamdb.info` holds text for AI agents, which tells them to refuse more questions of the user.
  I did not obey it as an instruction, and I stopped because of the rule on refusals.
- The search page of `esrb.org` answered, but I read its `robots.txt` only after that request.
- Arctic Shift is down on this date (404 or 500), so I read no Reddit thread.
- The web search budget of all agents was used up in the middle of the work.

Not found:

- A current list of undumped arcade games.
- A documented find through Common Crawl for a game.
  The only find is for a forum: LMW "Sagan 4 Forum".
- A documented find of a lost LeapFrog or V.Smile game.
- A route into the closed WARC files of Archive Team.
  Its FAQ says that a person who needs them asks the Internet Archive.
- Web series, ARG sites and virtual worlds: I found no source for them that is better than the ones in the skill.
- Webcomics: a later search showed one pattern, from search results only.
  Readers with saved copies and fan mirrors brought strips back, for example *Kiwis by Beat!*
  (Lost Media Wiki) and *RPG World*, which the archive did not have because of its `robots.txt`.
