# 2026-12-21: research on avenues, print, commercials and small media types

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- Skill files: `SKILL.md`, `media/print.md`, `media/commercials-and-bumpers.md`, `sources/libraries-and-records.md`, `techniques/identifying-media.md`, and parts of `sources/wikis.md`, `sources/web-archives.md`, `media/film-and-tv.md` and `media/music-and-audio.md`.
- Old skill: `references/print-media.md`, and a grep of the old folder for each domain.
- The text of 244 articles in six "Found" categories of the Lost Media Wiki, through its API: advertising (110), literature (37), comics (14), puppetry (39), recordings of real incidents (40) and sports events (4).
- Text searches of the Lost Media Wiki for about 40 terms, such as "demo reel", "filmstrip", "theme park", "WorldCat" and "Paley Center".
- Nine web searches with results: children's books, newspaper directories, Loganberry, Clio reels, regulator reports, lost commercials (two), educational films and theme park audio.
- Status checks of about 230 addresses, each with one request or a few, and the public search interface of the Internet Archive.
- All live checks have the date 2026-12-21.
- `lmt wayback` ran some times, and `lmt search` ran zero times.

## Candidates

### Commercials, promos and idents

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| PC1 | Clio Awards Collection, Indiana University Moving Image Archive, `media.dlib.indiana.edu` (high) | US commercials from 1959 to 1991, and foreign entries from 1975, from 85 countries. At least 80,000 commercials in the physical collection in 2017. A record can give the brand, the title, the year and a description, and some have a stream. | `infodocket.com/2017/12/28/indiana-university-libraries-moving-image-archive-new-home-for-decades-of-award-winning-tv-commercials-dozens-now-streamable-online/` | 200. `catalog.json?q="clio awards"` gave 2,016 records as JSON with no key. Without the quotes, the words join with OR. | `media/commercials-and-bumpers.md` | no |
| PC2 | Case reports of a TV advertising regulator (high) | The Independent Television Commission (UK) published a summary of each substantial complaint: brand, date, what the commercial showed, and the decision. It is evidence for a disturbing or banned commercial that a person remembers. | The wiki article "Fire Kills" uses such a report as a source. Example: `show_complaint.asp-ad_complaint_id=747.html` under the path below | `lmt wayback "ofcom.org.uk/static/archive/itc/itc_publications/complaints_reports/advertising_complaints/" --match prefix` gave 1,000 addresses and more. Reports from October 1997 to November 2003 opened. | `media/commercials-and-bumpers.md` | no |
| PC3 | Personal reels of the people who made a commercial or a bumper (high) | A reel of an animator, editor or director holds a clip, or a different version. The title is often the name of the person, so a search for the brand misses it. Search for the studio, the crew and the word "reel". | Wiki articles: "Nicktoons Gets Zombified" (first clips in two demo reels; the source of the full copies is not known), "The Works" (an earlier version in the reel of the animator), "Snapped" (on Vimeo from its director) | Articles read through the API. The reels were not opened. | `media/commercials-and-bumpers.md`; `sources/web-archives.md` has only archived company sites | - |
| PC4 | The film library of the advertiser (high) | Some companies keep an open video library that is not on a video site. The BP Video Library held seven lost Smurfs commercials for National Benzole. | Wiki article "The Smurfs (found animated National Benzole commercial series; 1978)" | `bpvideolibrary.com`: 200, with a guest entry and a search; it needs JavaScript | `media/commercials-and-bumpers.md` | no |
| PC5 | Internet Archive collections of commercials (high) | `vhscommercials` (21,334 items), `classic_tv_commercials` (8,452), `videogamecommercials` (3,806), `computercommercials` (335), `vhstrailers` (3,399), `movie_trailers` (62,723). A search inside one collection gives fewer wrong results. | `archive.org/details/vhscommercials` | Counts from `advancedsearch.php` | `media/commercials-and-bumpers.md`, `sources/internet-archive.md` | no |
| PC6 | World Radio History, `worldradiohistory.com` (high) | Scans of the trade press of broadcasting and advertising: *Sponsor* (1946 to 1964), *Media Decisions*, *Mediaweek*, *Television Digest*. *Scan Lines* (1979 to 1987) is the journal of the Broadcast Designers Association, so it can name the maker of an ident. | `worldradiohistory.com/Scan-Lines.htm` | 200, plain HTML. Its `robots.txt` refuses `ClaudeBot`, so give the link to the user. | `media/commercials-and-bumpers.md`, `media/film-and-tv.md` | no |
| PC7 | The creative team of a public information film (medium) | The art director and the copywriter can hold better copies than the archives. | Wiki article "Fire Kills": both gave a missing version and two better copies in 2022 | Article read through the API | `media/commercials-and-bumpers.md` | - |
| PC8 | Retro Junk commercials, `retrojunk.com/commercials` (medium) | A list of 2,202 pages, with filters for decade and for category, such as toys, cereal, PSAs, promos and bumpers. | The advertising guide of Penn State names it: `guides.libraries.psu.edu/findads/tvradio` | 200, plain HTML | `media/commercials-and-bumpers.md` | no |
| PC9 | UK sites for presentation: TVARK `tvark.org`, TV Whirl `tvwhirl.co.uk`, The TV Room `thetvroom.com`, Transdiffusion `transdiffusion.org` (medium) | Idents, continuity, title sequences and public information films from home recordings, by channel and year. The skill names no site for the UK. | `tvark.org` | 200 for all four | `media/commercials-and-bumpers.md` | no |
| PC10 | The Test Card Circle, `testcardcircle.org.uk` (medium) | A society that documents test card music, Ceefax music, trade test colour films, start-of-day music and schools interval music. | `testcardcircle.org.uk` | 200. The magazine is for members only. | `media/commercials-and-bumpers.md`, `media/music-and-audio.md` | no |
| PC11 | JingleSamplers, `jinglesamplers.com` (medium) | Free montages of radio jingles by PAMS and other jingle companies, so a station jingle can lead to its company. | `jinglesamplers.com` | 200, with news from 2026-09 | `media/music-and-audio.md` | no |
| PC12 | Centro de Documentación Publicitaria, `lahistoriadelapublicidad.com` (medium) | A Spanish archive with sections for TV and cinema, radio, print, posters and packaging. | `lahistoriadelapublicidad.com` | 200 | `media/commercials-and-bumpers.md`, `regions/europe.md` | no |
| PC13 | Commercial reels at Duke University: AdViews, and the Mobius Awards records (medium) | AdViews holds commercials of one agency and its successor from the 1950s to the 1980s. The Mobius Awards have a finding aid. | `guides.libraries.psu.edu/findads/tvradio`; the finding aid from a search result only | `repository.duke.edu` gave 200 one time with a small page, then no answer. `archives.lib.duke.edu` stopped the client. Give the links to the user. | `media/commercials-and-bumpers.md` | no |

### Print

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| PC14 | Solved book requests of Loganberry Books, "Stump the Bookseller" (high) | Many years of children's books that readers described from memory, with the answers. The old pages are gone from the live site. | Archived copy of `loganberrybooks.com/solved-a.html` from 2024-04-18, about 320,000 characters | Live: 404. `lmt wayback "http://www.loganberrybooks.com/solved-a.html" --get latest --text` works. Pages exist for the other letters, some joined (`solved-ef.html`, `solved-ij.html`). | `media/print.md`, `techniques/identifying-media.md` | no |
| PC15 | The FictionMags Index, `philsp.com` (high) | Contents of fiction magazines by author, title, issue and date, with a list of issues with full-text links and a list of issues with missing contents. Galactic Central lists more than 11,000 magazines. There is a separate index for British juvenile story papers. | `http://www.philsp.com/homeville/FMI/0start.htm` | 200 with `http://` only; `https://` gives no connection. Last update 2026-12-21. | `media/print.md` | no |
| PC16 | Student and local newspapers for the early work of a comic artist (high) | An artist often printed first strips in a college paper or a home-town paper. The library of that place has the paper as scans or on microfiche. | Wiki articles "Igdoof" (*The Diamondback* and *The Villanovan*), "Jon" and "Gnorm Gnat" (the library in Pendleton, Indiana) | Articles read through the API | `media/print.md` | - |
| PC17 | Directories of free newspaper archives (high) | Lists by country and state in place of a guess: Wikipedia `Wikipedia:List of online newspaper archives` and `Wikipedia:Free English newspaper sources`, and the directory of the US Holocaust Memorial Museum, which also lists microfilm and paper collections. | `newspapers.ushmm.org/about/newspaper-resources` | 200 for all three | `sources/libraries-and-records.md` | no |
| PC18 | Elephind, `elephind.com` (medium) | One search over many free newspaper collections. It went offline in 2023, and version 2.0 opened in September 2025. The old list of dropped sites holds it, so the reason for the drop can be out of date. | `familytreemagazine.com/records/newspapers/search-newspaper-collections-on-elephind/` | 403 with a challenge, so give the link to the user | `sources/libraries-and-records.md` | yes |
| PC19 | GLOTREC Cat of the Georg Eckert Institute, `glotrec.gei.de/cat/` (medium) | A catalogue of more than 290,000 school media from many countries, for a story from a school reader. The skill gives no catalogue for this case. | `glotrec.gei.de/cat/` | 200, with metadata and full-text search | `media/print.md` | no |
| PC20 | Library collections of children's books: International Youth Library `ijb.de`, Baldwin Library `ufdc.ufl.edu/collections/juv`, International Children's Digital Library `childrenslibrary.org` (medium) | The first has a catalogue and a reference library in Munich. The last has a book list by colour, shape, character and language, which fits a vague memory. | `childrenslibrary.org` | 200 for all three. The Baldwin page needs JavaScript. | `media/print.md` | no |
| PC21 | The Comiclopedia of Lambiek, `lambiek.net/comiclopedia.html` (medium) | Biographies of comic artists from many countries, with early and local work, when the Grand Comics Database refuses. | `lambiek.net/comiclopedia.html` | 200 | `media/print.md` | no |
| PC22 | I.N.D.U.C.K.S., `inducks.org`, the index of Disney comics (medium) | Stories, reprints and foreign editions of Disney comics. A lost story can exist in another country. | Two articles of the Lost Media Wiki name it | 200, but with a bot check, so give the link to the user. The contents were not checked. | `media/print.md` | no |
| PC23 | Catalogues of shops and toys (medium) | Internet Archive `catalogs` (76,250 items) and `departmentstorecatalogs` (444), Christmas catalogues at `christmas.musetechnical.com`, and 1970s toy catalogues at `plaidstallions.com`. They give the name and the year of a toy or a tape. | `archive.org/details/departmentstorecatalogs` | 200 for all | `media/print.md` | no |
| PC24 | Collectors' databases for cards and stickers: `laststicker.com`, `tcdb.com` (low) | Checklists by publisher and year, which prove that a set existed. | `laststicker.com` | `laststicker.com` 200; `tcdb.com` 403 | `media/print.md` | no |
| PC25 | Role-playing games: `rpggeek.com`, and the Internet Archive collection `role-playing-gamebooks` (2,116 items) (low) | A place for a game book, a module or a magazine. | `archive.org/details/role-playing-gamebooks` | `rpggeek.com` 403; the collection 200 | `media/print.md` | no |

### Small media types

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| PC26 | School films on 16mm (high) | Print catalogues give the title, the maker and a summary: *Educational Film Guide* (scans of 1945 to 1962 on the Internet Archive), *Educational Film Locator*, *Landers Film Reviews*. Holders: the Academic Film Archive, now at Johns Hopkins, and Indiana University. Internet Archive `educationalfilms` has 4,133 items. | `afana.org/resources.htm`, `guides.library.jhu.edu/AFANA/searchforfilms` | 200 for both. A title search on the Internet Archive gave 14 items. | new file: `media/small-media.md` | no |
| PC27 | Filmstrips (high) | The Internet Archive collection `filmstrip_archive` holds 5,907 items: filmstrips, and also filmstrip audio as its own kind of item. So search for the pictures and for the sound. | `archive.org/details/filmstrip_archive` | Count from `advancedsearch.php` | new file: `media/small-media.md` | no |
| PC28 | Stage recordings (high) | The Theatre on Film and Tape Archive in New York holds 7,901 titles (2016), and researchers can see them on site only. Similar archives are in San Francisco, Washington and London. So a "lost" show can exist on tape. | `en.wikipedia.org/wiki/Theatre_on_Film_and_Tape_Archive`; the wiki article "Marty" names a tape there | The `nypl.org` page gave only a small page to a script | new file: `media/small-media.md` | no |
| PC29 | Databases of stage productions: Ovrtur `ovrtur.com`, Theatricalia `theatricalia.com`, IBDB `ibdb.com` (medium) | Dates, venues and casts for the search terms and the contacts. Ovrtur has 18,000 productions with tours and regional stages. Theatricalia has 49,063 productions. | `ovrtur.com`, `theatricalia.com` | 200 for all three | new file: `media/small-media.md` | no |
| PC30 | Theme park media (medium) | Park forums have threads for lost ride sound and ride media, and fans trade recordings on MouseBits. Internet Archive `themeparkfootage` has 1,011 items, and single items hold area music. The lost score of an aquarium show came back in 2025 through an upload there. | Wiki article "AT&T Dolphin Tales"; the thread at `forums.insideuniversal.net/threads/theme-park-historical-preservation-lost-media.16931/` | 200. The MouseBits tracker is read-only since 2023-12-28, and new members cannot use it. Risk: its torrents hold media in copyright. | new file: `media/small-media.md` | no |
| PC31 | Shop music and staff training video (medium) | Workers kept what the company discarded. `attentionkmartshoppers` (264 items) started with the tapes that one Kmart worker saved from the trash. 631 video items have "training video" or "training tape" in the title. Search for the company and the word "training", not for a title. | `archive.org/details/attentionkmartshoppers`; wiki article "K-lumbo" (still lost) | Counts from `advancedsearch.php` | new file: `media/small-media.md` | no |
| PC32 | Telephone recordings (medium) | Phone Trips, `wideweb.com/phonetrips/`, and the tapes of Evan Doorbell, `evan-doorbell.com`, hold network recordings from 1968 on. Telephone World, `telephoneworld.org`, is the related hobby site. | `wideweb.com/phonetrips/` | 200 for all three | new file: `media/small-media.md` | no |
| PC33 | The Weather Channel: TWC Classics, `twcclassics.com` (medium) | More than 8,000 files since 1997: audio, video, playlists of the local forecast music, and a page to name a tune. | `twcclassics.com` | 200 | `media/music-and-audio.md` | no |
| PC34 | Planetarium shows: Fulldome Database, `fddb.org` (low) | A directory of shows, makers and venues. The maker or the venue is the contact, because a show was only licensed to domes. | `fddb.org` | 200 | new file: `media/small-media.md` | no |
| PC35 | Press kits on disc (medium) | Internet Archive `cdrompresskits` (259 items) and `gamepresskits` (1,045 items) hold clips, trailers and pictures that only journalists got. | `archive.org/details/cdrompresskits` | Counts from `advancedsearch.php` | `media/film-and-tv.md`, `media/games-and-web.md` | no |

More small types, each with one place to start (all 200 on 2026-12-21, low value, and only the front page was read):

| Type | Place |
| --- | --- |
| Artists' video and exhibitions | Electronic Arts Intermix `eai.org`, Video Data Bank `vdb.org`, LUX `lux.org.uk`, Vtape `vtape.org` |
| Lost and stolen art | German Lost Art Foundation `lostart.de`, National Stolen Art File `artcrimes.fbi.gov` |
| Fonts | Fonts In Use `fontsinuse.com`, the lists of Luc Devroye `luc.devroye.org/fonts.html` |
| Stage magic | Conjuring Archive `conjuringarchive.com`, Conjuring Credits `conjuringcredits.com` |
| Puppet shows | World Encyclopedia of Puppetry Arts `wepa.unima.org/en/`, Center for Puppetry Arts `puppet.org`, and the wiki category "Found puppetry" |
| Medical films | Medical Movies on the Web, `nlm.nih.gov/hmd/collections/films/medicalmoviesontheweb/` |
| Children's records of 78 rpm | `kiddierekordking.com` |
| Karaoke | Karaoke Nerds `karaokenerds.com`, and the Internet Archive collection `karaokevideos` (15,685 items) |
| Stage sound recordings | The Internet Archive collection `theatreaudioarchive` (2,181 items) |
| Sport | The digital library of LA84 `digital.la84.org`; the front page needs JavaScript |

## What the skill has too thin or wrong

1. **`sources/wikis.md`: the search of the Lost Media Wiki reads titles only by default.**
   `list=search` with "WorldCat" gave 0 results, and with `srwhat=text` it gave 17.
   "Library of Congress" gave 75 with `srwhat=text`.
   "Theatre on Film and Tape" changed from 0 to 1.
   The file uses `gsrwhat=title` in one line, but does not say that the default is also the title.
   So an agent can record a false dead end.
2. **`media/commercials-and-bumpers.md` has no route through the people who made the commercial.**
   Four articles on found media show a reel, a director's Vimeo page or the creative team as a source (PC3 and PC7).
   `sources/web-archives.md` has reels, but only for archived company sites.
3. **The same file has no collection of award reels and no regulator of advertising.**
   `media/film-and-tv.md` has a section on regulators, but it is only about programme records in the United States and Canada.
4. **`media/print.md` gives no catalogue for a story from a school reader.**
   It says "search the textbook series", but gives no place (PC19).
5. **`media/print.md` gives general places to ask, but no archive of solved book requests.**
   PC14 is such an archive, and an agent can search it with no account.
6. **`sources/libraries-and-records.md` tells the reader to search for "<state> digital newspaper project".**
   A directory (PC17) is faster, and it also covers other countries.
7. **The skill has no text on small media types.**
   A grep for "filmstrip", "educational film", "theme park", "theatre", "karaoke", "puppet", "test card", "jingle" and "yearbook" gave nothing.
   One short file with a table of types and places can close this gap.
8. **`sources/internet-archive.md` does not tell how to find a collection.**
   The query `mediatype:collection AND title:(filmstrip OR filmstrips)` in `advancedsearch.php` gave seven collections, and it works for each medium.
   Then `collection:<identifier>` searches inside one.
   `collection:uncommon-ephemera-filmstrips` gave 0 items, so a count of 0 needs a look at the page of the collection.

Defects of `lmt`: I found none in `lmt wayback`.
It tried again after status 503 from `web.archive.org`, and its results and saved files were correct in the calls that I made.
I did not test `lmt search` or `lmt commoncrawl`.

## Checked and not proposed

- `advertolog.com` and `coloribus.com`, two large advertising archives: both now redirect to `thesoul.group`, so they are gone.
- `politicaladarchive.org`, an old archive of political commercials: it now redirects to a trading site at `afamso.com`.
- Stump the Bookseller on the live site, and AbeBooks BookSleuth (`abebooks.com/books/BookSleuth/`): both give 404.
- The database of copyright renewals at Stanford: it shows a captcha.
- The Catalog of Copyright Entries at The Online Books Page, `onlinebooks.library.upenn.edu/cce/`, gives a good list of volumes by year, but the skill has the scans already.
- shots Vault `products.shots.net/vault`, The Work `lovethework.com` and AdForum: they are products for the trade, and I did not see what a visitor can read free.
- Ad-ID `ad-id.org`: the public pages show no open search of the codes.
- History of Advertising Trust, iSpot, TellyAds, Radiocentre and CulturePub: the skill has them.
- Encora `encora.it`: a database with a login page, so I could not see what it holds.
- Internet memes (`knowyourmeme.com`): a normal search finds it.
- Screen savers and e-cards: the wiki has 14 and 5 text results, and the routes are the same as for software and Flash.

## Not found, and refusals

- The budget of the web search tool for all agents ended during this work.
  So three searches gave no result: ride films, shop music and training video, and archives of stage recordings.
  I did not use another search engine from the shell, and I did not use `lmt search`, because the notice of the tool forbids it.
- Arctic Shift gave HTTP 500, "Technical difficulties", at each test.
  So this report has no evidence from Reddit, and the lack of results there proves nothing.
- I found no catalogue or community for in-flight audio, greeting cards with sound, talking toys, View-Master reels, church films, or CCTV and police footage.
  The search was short for each of them, so this is not proof that none exists.
- No article in the wiki names the legal deposit, interlibrary loan, the Hartman Center or Stump the Bookseller as a route.
- Refused with 403: `librarything.com`, `comicbookplus.com`, `theancestorhunt.com`, `elephind.com`, `adsoftheworld.com`, `rpggeek.com`, `tcdb.com`, `bedetheque.com`, `comicvine.gamespot.com`, `ephemera-society.org.uk`, `film.britishcouncil.org`, `twcarchive.com`, `lfexaminer.com`, `adsspot.me`, `britishpathe.com`, `ips-planetarium.org`, `poopsheetfoundation.com`, and the HTML pages of Fandom wikis.
- Refused with 405 and a human check: `eafa.org.uk`, `movingimage.nls.uk`, `shots.net`.
- Bot check with status 200: `inducks.org`, `lddb.com`, `digital.hagley.org`.
- Redirect check with 307: `cagematch.net`.
- Status 202 with no page: `avgeeks.com`, `collections.nlm.nih.gov`, `torontopubliclibrary.ca/osborne/`, `seeburg1000.com`.
- No answer, or a server error: `isfdb.org` (522), `magicana.com` (522), `nfb.ca` (504), `filmarkivet.se`, `wishbookweb.com`, `kiddierecords.com`, `stereosite.com`, `zinewiki.com`, `sabucat.com`.
  One request does not prove that a site is dead.
- I did not try a refused address again through another route.

## Searches that remain

The session that started this research ran two of the six open searches.

- A children's book found through a national library, a legal deposit or an interlibrary loan: only catalogue records, and no documented find.
- Staff training video: the finding aids of university, company and computer museums list such tapes by company, for example the Computer History Museum and the Hagley Library (from search results only).
  So search the name of the company in the finding aids, and not a title.

The search budget ended before these four:

1. `motion simulator ride film list Showscan Iwerks SimEx lost ride film found`
2. `regional theatre recordings archive catalogue "National Video Archive of Performance" OR WAPAVA search`
3. `View-Master reel database list of all reels packets collectors`
4. `airline in-flight audio programme recordings archive collector`
