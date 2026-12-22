# 2026-12-21: research on avenues, source kinds

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, `sources/web-archives.md`, `sources/internet-archive.md`, `sources/video-sites.md`, `sources/file-hosts-and-torrents.md`, `sources/marketplaces.md`, `sources/libraries-and-records.md`, `sources/forums-and-old-web.md`, `techniques/contacts.md`, and parts of `techniques/preservation-and-copyright.md`.
- The Lost Media Wiki API with `srwhat=text`: about 60 searches for the names of sites, hosts and places of sale, and the text of 16 articles.
- The Internet Archive: about 60 metadata searches, and the file lists of about 15 items.
- The wiki of Archive Team: the pages of Google Video, Veoh, Vidme, Blip.tv, Zippyshare, MediaFire, and the FAQ.
- The Wayback Machine through `lmt wayback`: Veoh, Google Video, Blip.tv, Vidme, Vine, Yahoo Video and DMOZ.
- Google Groups: two Usenet groups for tape traders.
- Status, title and `robots.txt` of about 130 sites.
- Four built-in web searches.
  Then the shared limit of 200 searches was reached, so I made no more searches, and I did not use `lmt search` as a replacement.

## Candidates

"LMW" is the Lost Media Wiki.
All live checks have the date 2026-12-21.

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| SK1 | The Usenet group `alt.video.tape-trading` (high) | The "wanted", "for trade" and trade list posts of TV tape traders. A post proves that a home recording existed, with its generation and format. The traders are contacts. The skill names no group for traders. | `https://groups.google.com/g/alt.video.tape-trading` | 200, "1-30 of 142962". A search with `before:` and `after:` works. It gave lists with "original telecast, 1st generation" and posts on unaired pilots. | `sources/forums-and-old-web.md` | no |
| SK2 | Blip.tv: file captures and an index by show (high) | Blip.tv closed in 2015. The index `thazman.github.io/bliptv-index` lists file names by show name in lower case, and makes a Wayback address `blip.tv/file/get/<show>-<file>`. An index hit is not proof: of 4 names, 2 captures were 302 and 2 were 410. The video can be on `<host>.blip.tv`. | LMW, Smosh Flash shorts: a searcher found "Anthony's Long Lost Animation" on blip.tv in 2023. | Index 200, 24,815 shows under "s". `lmt wayback "j42.video2.blip.tv/5550003542249/" --match prefix` lists the file as `video/mp4`, status 200. | `sources/video-sites.md` | no |
| SK3 | The Archive Team saves of dead video sites (high) | A table of sites with a save: Google Video, Blip.tv, Vidme, Vine, Veoh, Justin.tv, Periscope, Viddler, Qwiki, Ptch, Yahoo Video, Sina Video. The raw files are closed, and the Wayback Machine is the route. So list the old address before a dead end. | `https://wiki.archiveteam.org/index.php/Frequently_Asked_Questions`; the collections `googlevideo2011`, `archiveteam_blip`, `archiveteam_vidme`, `archiveteam_vine`, `archiveteam_veoh` | The API lists each collection, with `access-restricted-item: true`. Archived `video.google.com/videoplay?docid=` pages are listed. | `sources/video-sites.md` | no |
| SK4 | Veoh: the archived JSON of a video (high) | Veoh closed in 2024. The archived page has no content. The address `veoh.com/watch/getVideo/<id>` holds the title, description, uploader, length, size and file address. Also list `veoh.com/users/<name>`. | LMW, Most Annoying People: a full 2009 episode found on Veoh in 2020. `https://wiki.archiveteam.org/index.php/Veoh` | For `v142025789msdEXkrh`, 2 JSON captures. The captures of its `.mp4` address are 302 redirects, so I did not prove that the file survives. | `sources/video-sites.md` | no |
| SK5 | Stage6 and Yahoo Video as items with titles (high) | `collection:stage6` (789) and `collection:yahoovideo_rewind` (24,076) are searchable by title with `ia search`. Stage6 items also give the user name and the upload date. The files are private, so this is evidence and an uploader name, not a copy. | `https://archive.org/details/stage6`, `https://archive.org/details/yahoovideo_rewind` | `title:(commercial)` in Yahoo Video gives 29 items, such as a 1978 toy commercial. The file entries have `private: true`. | `sources/internet-archive.md` | no |
| SK6 | TV captions from 2009 to 2024, with the GDELT TV API (high) | A free, documented API that searches the captions of 159 stations in the TV News Archive. It gives the show, the time, a snippet and the Internet Archive ID. It finds a clip or commercial that a news show played, and stations in San Francisco and Washington DC. | `https://blog.gdeltproject.org/gdelt-2-0-television-api-debuts/` | A query for "lost film" in 2010 gave a C-SPAN clip, in JSON. `mode=stationdetails`: the last date of all stations is 2024-10-10. | `sources/internet-archive.md` | GDELT and TV News: yes |
| SK7 | The VHS Vault and its 31 sub-collections (high) | 134,166 captures (a live count) of home tapes, sorted: `vhscommercials`, `vhsnews_1980s`, `vhskids`, `vhsopenings`. The skill names only the community collections. A tape has the title of its main programme, so search the station, the date and the words "with commercials". | `https://archive.org/details/vhsvault` | `collection:vhsvault AND title:(1987 AND commercials)` gives 262 items. | `sources/internet-archive.md`, `media/commercials-and-bumpers.md` | no |
| SK8 | Public access stations: `community_media` (high) | 3,408,260 items in 2,329 sub-collections of local cable access stations and other community media, many in the United States. A local show, a parade or a high school event is often only there. Find the station of the town first, with `mediatype:collection AND title:("cable access" OR "public access")`. | `https://archive.org/details/community_media`; the example `https://archive.org/details/wcatv` | The API gives the counts. 108 collections have "cable" or "public access" in the title. | `sources/internet-archive.md`, `techniques/contacts.md` | no |
| SK9 | Estates of dead collectors, and Film is Fabulous! (high) | A UK trust that works with film collectors and their families, and returns lost programmes. The lesson for each country: a collection goes to a family, an executor or a sale. So ask for the executor or the trust, and do it early. | LMW, Doctor Who: two episodes of "The Daleks' Master Plan" recovered in March 2026. Wikipedia, "The Daleks' Master Plan": from a deceased collector. | `https://filmisfabulous.org.uk/` 200: "working closely with film collectors and their families". | `techniques/contacts.md` | no |
| SK10 | Perma.cc captures on the Internet Archive (medium) | 829,145 items `perma_cc_<code>`, each with the page title and the original address in its description. `perma.cc` refuses automated readers, but these items are open and searchable by title. A title search is the only search that I tested. | `https://archive.org/details/perma_cc_LHX6-BLW9` | The API gives the count. The item has a public `.warc.gz`. | `sources/web-archives.md` | no |
| SK11 | Archive-It collections, found through `ia search` (medium) | Libraries and stations made 11,142 collections of web captures. The search page of Archive-It is closed to robots, but the titles are Internet Archive items: `identifier:ArchiveIt-Collection-* AND title:(radio)`. The number in the ID is the Archive-It collection. Give the user its link for the full-text search. | `https://archive.org/details/ArchiveIt-Collection-31597` (WLYX-Memphis Radio) | 41 titles have "television", "radio" or "film". | `sources/web-archives.md` | no |
| SK12 | The FTP Site Boneyard: `collection:ftpsites` (medium) | 974 dumps of dead FTP servers of companies and universities. `ia list` shows each file name. The skill searches only live servers. | LMW, Tommy Thunder: a developer hid a prototype on its FTP server in 1997. `https://archive.org/details/ftpsites` | `atari-ftp` has 2,150 files. Also `ftp.sunet.se-tv-movies` and `ftp.sunet.se-games`. | `sources/file-hosts-and-torrents.md`, `media/games-and-web.md` | no |
| SK13 | Zippyshare: the list of saved links (medium) | Zippyshare is dead, and the Wayback Machine excludes it. Archive Team saved part of it. A public item holds a text list of the saved links, IDs and names (422 MB), and a search page uses it. A name match is evidence, and the raw data is closed. | `https://archive.org/details/ZippyShare-Compiled-Archived-Links-from-ArchiveTeam.org`, `https://wiki.archiveteam.org/index.php/Zippyshare` | The list and the search page `predatoriwd.github.io/ArchiveTeam-Data-Finder/` are open. I did not download the list. | `sources/file-hosts-and-torrents.md` | no |
| SK14 | A "wanted" advertisement, and the test for a scam (medium) | A post on the classified site of the country can reach an owner, but it also draws scammers. The test: ask for a photo that is not online, and look at the age and the sales of the account. One scammer sent a photo from the wiki article. | LMW, Friday Night Games (Gumtree, Australia): one proved scam in 2025, and two probable scams in 2024 and 2026. | `gumtree.com` (UK) 200. The Australian site gave 200 for its `robots.txt` only (2026-12-22). | `sources/marketplaces.md`, `techniques/hoaxes.md` | no |
| SK15 | Charity shops, house clearances and local lots (medium) | Real finds with no title in the listing. The search word is the origin, not the media: "worked in the game industry", "home recorded", "DVD-R". A lot from former staff is better than one tape. | LMW: Hoodwinked! (a story reel on a 75-cent DVD-R, 2026), Good Trick (a thrift store VHS, 2025), SimCopter 64 (a Craigslist lot), Steely Dan (a reel from an estate sale). | The wiki articles were read. | `sources/marketplaces.md` | "estate sale": yes |
| SK16 | Estate sale and thrift auction sites (medium) | `estatesales.net` shows many photos of each sale (one had 649). `shopgoodwill.com` sells the goods of US charity shops by auction. A tape lot can have no title, so the user looks at the photos. | LMW, The Esoteric Retina: the disc came from an estate sale in New York and sold on eBay. | Both 200. `shopgoodwill.com` asks 120 s between requests. I did not verify a keyword search or an alert. | `sources/marketplaces.md` | no |
| SK17 | Popsike for records (medium) | Sold eBay auctions of vinyl from 2004 on, with titles and dates. It goes back much further than the 3 years of eBay research. Only sales of about 20 USD or more, no lots and no tapes. A guest has a daily limit. | `https://www.popsike.com/faq.php` | 200. Its `robots.txt` disallows some readers and asks 10 to 60 s, so give the user the link. | `sources/marketplaces.md`, `media/music-and-audio.md` | no |
| SK18 | Barnebys realised prices (medium) | About 73.5 million past auction results, most from Scandinavian houses, some from the US, France and Spain. It fills the gap of LiveAuctioneers for northern Europe. | `https://www.barnebys.com/realized-prices` | 200, with filters for date, country and house. The page does not say what is free. | `sources/marketplaces.md` | yes |
| SK19 | Sepia Search for PeerTube (medium) | One search for many independent video servers, with a JSON API: `https://sepiasearch.org/api/v1/search/videos?search=<words>`. It holds some off-air tapes. | The result of the live check | "vhs commercials" gave 477 results, such as a 6-hour tape of Christmas specials from 1987. | `sources/video-sites.md` | no |
| SK20 | The UK Web Archive is online again (medium) | A search from any place, for sites captured before December 2022. Most copies open only in a reading room of a legal deposit library. So a hit proves that the page exists, and tells the user where to go. | `https://www.bl.uk/services/legal-deposit/web-archiving` | `webarchive.org.uk` 200, a page that needs scripts. I did not see a search result. | `sources/web-archives.md`, `regions/europe.md` | no |
| SK21 | National web archives, with their access (medium) | A short table: open copies in Japan (WARP), Catalonia (PADICAT), Slovenia, Estonia, Iceland, and the UK government. Austria and Switzerland give a search only, and the copies are in reading rooms. Use the archive of the country of the site. | `https://en.wikipedia.org/wiki/List_of_Web_archiving_initiatives` | WARP, PADICAT, Slovenia, Estonia, Iceland, Austria, Switzerland, Norway: 200. Iceland and the UK government disallow all robots, so give the link. | `sources/web-archives.md` | no |
| SK22 | Megalodon, ウェブ魚拓 (medium) | Captures of single pages that Japanese users made, often of blogs, news and board threads. The address `https://megalodon.jp/?url=<address>` lists the copies of one page. | `https://megalodon.jp/` | 200, a list page "魚拓リスト" for `www.yahoo.co.jp`. Its `robots.txt` disallows only two folders. | `sources/web-archives.md`, `regions/japan.md` | no |
| SK23 | The old web directory DMOZ in the Wayback Machine (medium) | People sorted links to fan sites by subject before search engines were good. The categories give addresses of dead sites that no search shows, such as `Arts/Television/Commercials/Vintage_Commercials/` and `Arts/Music/Trading/`. | `lmt wayback "dmoz.org/Arts/Television/" --match prefix --collapse urlkey` | 1,000 addresses in the first part. Google Directory pages for "Trading > Lists" are also in Arquivo.pt. | `sources/web-archives.md`, `sources/forums-and-old-web.md` | no |
| SK24 | Czech hosts after the end of the Uloz.to search (medium) | `datoid.cz` and `prehraj.to` have a public search page by file name. `webshare.cz` disallows its search for robots. The skill has no live Czech host. The files are often infringing copies, so tell the user the risk. | Live check only. I found no documented find of lost media on these hosts. | `datoid.cz/s/slniecko` 200 and `prehraj.to/hledej/slniecko` 200, with no useful hit seen. `fastshare.cz` 403. | `sources/file-hosts-and-torrents.md`, `regions/europe.md` | no |
| SK25 | Facebook groups of tape traders by genre (medium) | At least one group of traders is for one genre, game shows. So the user can search Facebook for "<genre> tape trading", and post a list of the missing episodes there. One collector answered such a list. | LMW, The Game of Life (2011): the "Game Show Tape Trading" group, and episodes 28 and 30 came from a private collector. The article does not say that the group gave them. | The article was read. Facebook was not checked, because it needs a login. | `techniques/contacts.md` | no |
| SK26 | ODCrawler, a search for open directories (low) | It searches file names in open web folders. The form is `https://odcrawler.xyz/search/<words>`. It needs scripts, so give the user the link. | `https://odcrawler.xyz/opensearch.xml` | 200, and `robots.txt` allows all. I did not see results or the age of the index. | `sources/file-hosts-and-torrents.md` | no |
| SK27 | YouTube annotations (low) | Annotation text of about 1.4 billion videos, from before January 2019. It can hold links and text of an interactive or deleted video. The files are large, sorted by the first characters of the ID. | `https://archive.org/details/youtubeannotations` | 66 items, open. I did not open one. | `sources/video-sites.md` | no |
| SK28 | The radio collection `airchecks` (low) | 84,587 recordings of radio, with sub-collections for pirate and shortwave radio. The skill names REELRADIO and RadioTapes.com. The record on music and audio has other radio collections. | `https://archive.org/details/airchecks` | The API gives the count and 33 collections with "aircheck" or "bootleg" in the title. | `media/music-and-audio.md` | no |

## What the skill has too thin or wrong

- **Wrong: `Yahoo_Groups_Metadata`** (`sources/forums-and-old-web.md`).
  The skill says to use this item to find the name of a group.
  The files are private: each of the first entries has `private: true`, and a download gives HTTP 401 (2026-12-21).
  Say that the item is closed, or remove the line.
- **Thin: the Usenet table** (`sources/forums-and-old-web.md`).
  It has no group for traders or for commercials.
  `alt.tv.commercials` is in the item `usenet-alt` (26 MB).
  `alt.video.tape-trading` is not in that item, so Google Groups is the route.
  `rec.video.marketplace` has 60,158 threads on Google Groups, but its hits were mostly on equipment.
- **Thin: "Other video sites"** (`sources/video-sites.md`).
  It lists only live sites.
  A reader finds nothing about a dead site, although the skill gives the era from 2002 to 2008 to such sites.
- **Thin: Usenet binaries** (`sources/file-hosts-and-torrents.md`).
  NZBKing still gives 503, "temporarily offline".
  Binsearch answers with 200, but my one search gave an empty list.
- **Thin: SoulSeek** (`sources/file-hosts-and-torrents.md`).
  It has no example.
  LMW, The Burning: in August 2025 a user found all the songs of the film in one shared folder.
- **Thin: Discmaster** (`sources/internet-archive.md`).
  It has no example of a find.
  LMW, LandyNES: a searcher announced the find of this 1996 emulator with Discmaster on 2023-01-05, and the program was not in the Wayback Machine.
- **Thin: WorthPoint** (`sources/marketplaces.md`).
  Eleven LMW pages have WorthPoint in their text, and most of the hits that I saw cite an item page as evidence.
  So add the route `site:worthpoint.com/worthopedia "<title>"` in the built-in web search, which I could not test.
- **Thin: tape traders** (`techniques/contacts.md`).
  The skill tells why traded media stays hidden, but not where traders meet or how to read a trade list.
- **A trap for `sources/internet-archive.md`.**
  Many collections of Archive Team are `access-restricted-item: true`.
  The titles are visible and a download gives 401, but the captures play in the Wayback Machine.
- **`lmt wayback`: a limit, not a certain defect.**
  A prefix or domain list with `--mime` on a very large host (`blip.tv/file/get/`, `vid.me`, `v.cdn.vine.co`) gave no output in 100 s, and I stopped it.
  The command printed no sign of progress in that time.
  A narrow address on the same hosts answered in seconds.
  The skill can say: do not list a large video host by type, and use the exact address.

## Checked and not proposed

- **Memento Time Travel**: no connection to `timetravel.mementoweb.org`.
  A search summary said that the service closed in 2025, from secondary pages only.
  Do not add it.
- **Dead sites**: `vidme.com`, `www.veoh.com` and `www.metacafe.com` gave no connection.
  `break.com` and `zippcast.com` now show gambling content, `blip.tv` goes to Disney, and `liveleak.com` gives an empty page.
  `ipfs-search.com` is for sale, so I found no general search for IPFS.
- **`the-eye.eu` and `filepursuit.com`**: no connection.
- **FreezePage**: 200, but I found no public search.
- **Marion Stokes**: about 71,000 tapes, and the work to digitise them is not complete (Wikipedia).
  The open collection holds 289 items, mostly her papers and the series *Input*.
  It is a contact for the future and not a source now.
- **Private torrent sites**: the skill has the facts.
  LMW names MySpleen as a source for *Mother To Be-Sa* and *Saturday Supercade*.
- **XDCC, DC++ and dead peer-to-peer networks**: LMW has no article text with "XDCC", and I found no hash database that is public.
- **BBS and Gopher**: `telnetbbsguide.com` lists 1,101 live systems, and `gopher.floodgap.com` is a public gateway.
  I found no documented find of lost media there.
- **The Invaluable, HiBid and Whatnot home pages**: 200, but I did not verify an archive of past lots.
- **PeerTube, Metacafe, Stage6 and Yahoo Video in LMW**: no article text has these names.
  So SK5 and SK19 have a live check, but no documented find.

## Not found, and refusals

- I did not find a current general forum for off-air tape traders.
  One web search gave only Facebook groups and Reddit, with no list.
- The shared limit of the built-in web search stopped the search for open directory tools, trader forums and dead video sites.
- Arctic Shift gave "Technical difficulties" for each query, so there is no Reddit evidence in this report.
- 403: `webarchive.loc.gov`, `perma.cc`, `swap.stanford.edu`, `support.archive-it.org`, `anthology.rhizome.org`, `rumble.com`, `newgrounds.com`, `worthpoint.com`, `picclick.com`, `etsy.com`, `bonanza.com`, `maxsold.com`, `leboncoin.fr`, `fastshare.cz`, `usenetarchives.com`, `tapeheads.net`, `sitcomsonline.com`, `nitrateville.com`.
- 403: the CDX interface of Archive-It (`wayback.archive-it.org/all/timemap/cdx`).
  I did not try another form of it.
- 405 with a human check: the price guide of `the-saleroom.com`.
- 522 two times: `ghostarchive.org`.
  503: `aucfan.com` (maintenance) and `nzbking.com`.
- A bot check: `webarchive.nla.gov.au` and `lddb.com`.
- No connection: `haw.nsk.hr`, `webarchivum.oszk.hu`, `webarchive.nli.ie`, `webdepozit.sk`, `beeldengeluidwebarchief.nl`.
  404: `webarchiv.cz`.
- `robots.txt` disallows all robots at `webarchive.nationalarchives.gov.uk` and `vefsafn.is`, and it disallows `/explore` at `archive-it.org`.
  I read these files at the same time as, or after, my first request, so I opened each home page and one `/explore` page before I knew.
  I sent no more requests to those pages after that, except one more read of the `vefsafn.is` home page in the same step.
