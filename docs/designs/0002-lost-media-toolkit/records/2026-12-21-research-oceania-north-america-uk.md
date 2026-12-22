# 2026-12-21: research on avenues, regions with no file, part 2 (Oceania, North America, the United Kingdom and Ireland)

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, `regions/europe.md`, `media/film-and-tv.md`, `media/commercials-and-bumpers.md`, `sources/libraries-and-records.md`, `sources/marketplaces.md`, `sources/wikis.md` (parts), `techniques/contacts.md`.
- A search of all skill files for about 80 names of archives.
  The skill has only these for the four areas: the BFI catalogue, TV Brain, BBC Genome, the Missing Episodes forum, HAT, TellyAds, Radiocentre, INF 32, Paley, Vanderbilt, the FCC public file, the CRTC (with a wrong step), Ngā Taonga (one line), and the print sources of the United States.
- Web searches on finds in Australia, New Zealand, Canada, Quebec, Ireland, the United Kingdom, the Pacific, and local TV of the United States.
- The Lost Media Wiki API: which archives its articles name, and how 16 articles of these areas tell the find.
- The Internet Archive metadata of the CRTC logs, the open data API of Canada, and about 150 direct page checks.
- The web search budget of the session ended before the end of the work.
  So the provincial archives of Canada, and the ITV holdings of some regional archives, have no full check.

## Candidates

The area is in brackets: CA Canada, US United States, UK, IE Ireland, AU Australia, NZ New Zealand, PAC the Pacific.
All live checks have the date 2026-12-21.

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RO1 | [CA] CRTC programme logs on the Internet Archive: items `crtc-logs`, `CRTC.7z`, and items for one channel, such as `ytv-CRTC-Logs` (high) | Each programme, commercial and promo of a channel, to the second, 1999 to 2015. The open data (`open.canada.ca`, dataset `800106c1-0b08-401e-8be2-ac45d62e662e`) continues from 2014-09 to 2026-10. Lines `PGR` are programmes and `COM` are commercials. | `https://archive.org/details/crtc-logs`; the logs gave the count of 15 bumpers of a partially lost YTV event: `https://lostmediawiki.com/Big_BBQ_Blowout_(partially_lost_interstitials_of_YTV_event;_2006)` | 200. I read one log of 2015-12 and the first lines of the CSV of 2014-09. The dataset lists 167 files. | `media/film-and-tv.md` | no |
| RO2 | [US, UK] Foreign programmes in the stock of an educational or public network: the NET collection of the Library of Congress (high) | A method: compare the inventory of a foreign buyer with the list of missing programmes. Two people found 68 British plays, lost in the United Kingdom, in the inventory of 20,000 reels that WNET gave. | `https://blogs.loc.gov/loc/2010/09/by-jove-its-a-video-treasure-trove/` | 200, read. The special page of the AAPB for the NET catalogue sends a script to a challenge. | `media/film-and-tv.md` | no |
| RO3 | [CA] A copy from Library and Archives Canada (LAC), with the permission of the rights holder (high) | LAC can hold the only copy of a Canadian film or programme. The public gets a copy after the rights holder agrees. The known case took 15 months. | `https://lostmediawiki.com/Dream_On_The_Run_(found_Canadian_crime_TV_film;_1977)` | Read through the wiki API. The LAC search gives HTTP 403 to a script. | `techniques/contacts.md`, new file: `regions/canada.md` | yes (name only) |
| RO4 | [UK] The BBC "Programmes as Broadcast" records, on microfilm, and scripts of the presenters (high) | The record of what the BBC really sent, not what it planned. A script gave the range of dates, and the microfilm gave the exact date of a lost *Play School* on an unlabelled film. | `https://www.dmu.ac.uk/about-dmu/news/2024/december/lost-episode-of-bbc-play-school-is-discovered.aspx` | Page read. The old address of the Written Archives, `bbc.co.uk/writtenarchives`, gives 404. | `media/film-and-tv.md` | no |
| RO5 | [UK] The BFI recordings from the air: ITV and Channel 4 from 1985-01-01, BBC1 and BBC2 from 1990 (high) | The recordings hold the commercials, trailers, announcements and station idents. So a British commercial or promo after 1985 can survive there. The public sees them at the Mediatheque, and some in libraries through BFI Replay. | `https://www.bfi.org.uk/features/all-about-how-we-archive-television` and `https://www.bfi.org.uk/bfi-national-archive/inside-archive/introduction-bfi-collections/television` | 200, both read. | `media/commercials-and-bumpers.md` | no |
| RO6 | [US] Off-air tapes of the government: the White House Communications Agency video collection, Nixon Library (high) | 4,087 two-inch tapes with 3,900 hours of network TV from 1968 to 1974, the years when the networks erased tape. A PDF list gives the title and the date of each programme. | `https://www.nixonlibrary.gov/finding-aids/white-house-communications-agency-video-collection` | 200, read. I found no documented find of lost media from it. | `media/film-and-tv.md` | no |
| RO7 | [UK] Film is Fabulous!, a trust that secures the collections of film collectors who died (high) | Its recent finds: two *Doctor Who* episodes of 1965 (2026-03), a *Morecambe & Wise* (2026-04, from a search result only), a *Play School* (2024). It gives each find to the rights holder. It is a contact, not a lender. | `https://filmisfabulous.org.uk/` (also at `.co.uk`) and `https://www.pbs.org/newshour/arts/two-episodes-of-doctor-who-were-just-rediscovered-a-holy-grail-of-long-lost-classic-tv` | 200, both read. | `techniques/contacts.md` | no |
| RO8 | [AU] The files of the censor: cut pieces and records in the National Archives of Australia (high) | A censor kept the film pieces that it cut from foreign programmes. In 1996 a fan found the cuts of missing *Doctor Who* episodes there. So for a programme sold abroad, look also for the censor of each country. | `https://www.thenewdaily.com.au/entertainment/tv/2020/08/23/doctor-who-missing-episodes` | 200, read. `recordsearch.naa.gov.au` gives HTTP 403 to a script. | `media/film-and-tv.md` | no |
| RO9 | [US] Entries for an award: the Peabody Awards Collection, University of Georgia (high) | Stations sent a copy of a programme to the award, also local stations that kept nothing. The archive found a *Honeymooners* sketch of 1954 that no other archive has. The same reason applies to each award with entries on tape. | `https://news.uga.edu/lost-honeymooners/` and `https://www.libs.uga.edu/bmac` | 200, both read. | `media/film-and-tv.md` | no |
| RO10 | [CA] The CRTC list of certified Canadian programmes, as one CSV from 1960 on (high) | A record of titles, with dates and run times. It includes dubs that were made in Canada, so searchers use it to date an English dub. | `https://lostmediawiki.com/The_Bush_Baby_(found_English_dub_of_anime_series;_1993)`; the CSV: `https://applications.crtc.gc.ca/opendata/canrec/canrec.CSV` | 206 for the first part. The file is UTF-16, with a vertical bar between the fields. | `media/film-and-tv.md`, `regions/dubbing.md` | no |
| RO11 | [UK] The lost-programme search of TV Brain, by address, and the trap of `lostshows.com` (high) | `tvbrain.info/tv-archive?showname=<title>&type=lostshow` lists each missing episode with its date, and it tells when a home audio recording survives. The old site for this, `lostshows.com`, is now a general site with articles on old TV. | `https://www.tvbrain.info/tv-archive?showname=public+eye&type=lostshow` | 200, read. `lostshows.com` 200, with no database on its home page. | `media/film-and-tv.md` | no |
| RO12 | [NZ] The item pages of Ngā Taonga (high) | A plain client reads each item: the episode title, the broadcast date, the duration and the credits, also when the video is not online. It holds the TVNZ archive, Māori broadcasts, and the TV3 news of 1989 to 2024. A visit in Wellington is free when a digital copy exists. | `https://lostmediawiki.com/School_Rules_(lost_New_Zealand_reality_TV_series;_2002)`; item `https://www.ngataonga.org.nz/search-use-collection/search/F52438/` | 200, read. | new file: `regions/oceania.md` | no |
| RO13 | [US] World Radio History: *Broadcasting Yearbook* 1935 to 2010, the *Television Index* from 1948, station albums (high) | The yearbook gives the owner and the staff of a station in each year, so it leads to the holder. The Television Index gives network schedules, sponsors and film packages. The site searches the text of its scans. | `https://www.worldradiohistory.com/Broadcasting-Yearbook.htm` and `https://www.worldradiohistory.com/TV_Index.htm` | 200, both read. Its `robots.txt` refuses `ClaudeBot`, so give the link to the user. | `sources/libraries-and-records.md` | no |
| RO14 | [UK] The Wales Broadcast Archive, National Library of Wales (high) | About 550,000 broadcasts of BBC Wales, ITV Wales (also TWW, Harlech and HTV) and S4C in one search. More than 13,000 are online, and the "Clip Corners" in Wales show the rest. | `https://www.library.wales/wales-broadcast-archive` | 200, read. | `regions/europe.md` or a new file | no |
| RO15 | [AU] Two national archives with different holdings: the NFSA and the National Archives of Australia (medium) | The NFSA has only the pilot of the SBS serial *The Girl from Steel City*, and the National Archives has a tape of another episode. So one empty catalogue does not end the search. | `https://lostmediawiki.com/The_Girl_from_Steel_City_(lost_SBS_soap_opera;_1986-1987)` | Read through the wiki API. `nfsa.gov.au` gives HTTP 403 to a script. | new file: `regions/oceania.md` | no |
| RO16 | [IE, UK] The archive of the neighbour broadcaster (medium) | RTÉ believed that no episode of *The School Around the Corner* survived. A person found one of 1962 in 2012, and a university says that it was in the UTV archive in Belfast. So for Irish media, ask in Belfast too. | `https://www.rte.ie/archives/2012/1218/359453-1962-school-around-the-corner-to-be-broadcast/` | 200, read. The UTV detail is from a search result only (`ulster.ac.uk` gives 403). | `techniques/contacts.md` | no |
| RO17 | [US] The American Forces Network, which sent the network programmes to troops (medium) | A film reel with *Tonight Show* clips of 1963, believed lost, was in a box at the military archive in Riverside. The prints went back, were discarded, or stayed at the site. | `https://www.dvidshub.net/news/509725/tonight-episodes-believed-lost-turn-up-dod-facility` | 200, read. The page gives no route for a request. | `media/film-and-tv.md` | no |
| RO18 | [US] The news film of a local station in a university or state archive (medium) | The film goes to the state, not to the network, and there is no full list. Examples: WTMJ Milwaukee (with a series of commercials), WFAA Dallas, KING and KIRO Seattle, WCVB and WHDH Boston, WIS Columbia. Search "<call sign> collection" and "newsfilm". | `https://uwm.edu/wtmjsearch/about/`, `https://bostonlocaltv.org/`, `https://www.smu.edu/libraries/locations/hamon/jones/collections/news` | 200, three read. | `techniques/contacts.md` | no |
| RO19 | [UK] The regional film archives hold regional ITV programmes (medium) | A regional programme is not at the network. MACE holds the ITV regional collection of the Midlands. The archive for Yorkshire and the North East is one site, `yfanefa.com`. East Anglia holds about 7,500 hours of Anglia Television from 1959 to 2000. Scotland holds almost 2,000 tapes of Grampian Television, some on BFI Replay. Others: London, the South East, Northern Ireland, Plymouth. | `https://www.macearchive.org/about/collection` | MACE 200, read. `eafa.org.uk` and `movingimage.nls.uk` give 405 with a human check. East Anglia and Scotland from search results only. | `regions/europe.md` or a new file | no |
| RO20 | [NZ] KiwiTV, a private site on the history of New Zealand TV (medium) | Pages for each programme and person, listings by year, and a page on lost programmes. It says that most episodes of *Pukemanu*, *Alpha Plan* and *Happen Inn* seem to be missing, and that home Betamax tapes are the best hope. | `https://www.kiwitv.org.nz/faqs-mainmenu-44/423-new-zealands-qlostq-tv-shows` | 200, read. | new file: `regions/oceania.md` | no |
| RO21 | [AU] The classic TV guides of Television.AU (medium) | Typed listings of selected days from 1956 on, by state, with the first weeks of new stations. The site says that they are plans and not a record of the broadcast. | `https://televisionau.com/classic-tv-guides` | 200, read. | new file: `regions/oceania.md` | no |
| RO22 | [US] Public TV and cable access tapes that archives digitise now (medium) | The result can be new since the last search. KUAC Alaska put more than 1,300 videos in the AAPB. A library in Indiana digitises 30,000 tapes of cable access from the 1970s on, with the local series *Kids Alive*, until 2030. | `https://www.uaf.edu/aurora/archives/summer-2026/like-turning-your-television-on-in-the-past.php` and `https://www.ipm.org/news/2026-06-02/community-access-television-services-digitizing-records-dating-back-to-1970s` | 200, both read. The home page of `americanarchive.org` is 200, but inner pages give a challenge. | `techniques/contacts.md` | no |
| RO23 | [UK] RadioCircle, collectors who look for missing BBC radio (medium) | The radio partner to TV Brain. It gives finds to the BBC, and Radio 4 Extra sends many. It gives no copies to other people. British radio was sold abroad too. | `https://radiocircle.org.uk/` | 200, read. | `media/music-and-audio.md` | no |
| RO24 | [CA] CBC Times and *La Semaine à Radio-Canada* at World Radio History (medium) | The weekly programme guides of the CBC, in English (Prairie edition from 1948) and in French (257 issues from 1950). There is a text search for Canada. | `https://www.worldradiohistory.com/CBC-Times.htm` and `https://www.worldradiohistory.com/CBC-La-Semaine-A-Radio-Canada.htm` | 200, both read. The page says that many issues are missing. Its `robots.txt` refuses `ClaudeBot`, so give the link to the user. | `sources/libraries-and-records.md` | no |
| RO25 | [UK] ITV listings: TVTiP, and scans of regional *TV Times* and *Radio Times* (medium) | BBC Genome has no ITV. TVTiP indexes the London *TV Times* from 1955-09 to 1985-03, for members and universities. Regional ITV programmes are not in it, so look for a scan of the regional edition on the Internet Archive. | `https://archive.org/details/june-4th-1977-ytv` (Yorkshire edition, from its title) | `learningonscreen.ac.uk/tvtip/search/` gives 403, and its facts are from a search result only. | `media/film-and-tv.md` | no |
| RO26 | [IE] The Irish Adverts Project and the Guinness adverts, IFI Archive Player (medium) | Free Irish TV commercials from 35 mm film of the 1960s to the 1980s, and 85 Guinness adverts from the 1950s to the 1990s. | `https://ifiarchiveplayer.ie/collections/` | 200, read. | `media/commercials-and-bumpers.md` | no |
| RO27 | [UK, IE] Archives of continuity and idents: TVARK, Rewind (The TV Room), TV Whirl (medium) | TVARK has about 40,000 clips from home tapes. Rewind has continuity, promos and adverts of UK and Irish TV, with exact dates. The old address `tv-ark.org.uk` now goes to a site for loans, so an old link is a trap. | `https://tvark.org/` and `https://rewind.thetvroom.com/` | 200, both read. `tv-ark.org.uk` gives a 301 to `boutell.co.uk`. | `media/commercials-and-bumpers.md` | no |
| RO28 | [CA] Retrontario, and its "Most Wanted" list (medium) | An Ontario collector with a vault of station recordings. The list tells which items a specialist also did not find, such as *The Uncle Bobby Show*, so it shows the search maturity. | `https://retrontario.com/most-wanted/` | 200, read. | new file: `regions/canada.md` | no |
| RO29 | [PAC] Pacific broadcasts outside the Pacific: Digital Pasifik and the KVZK collection of the AAPB (medium) | Digital Pasifik searches collections in many countries by island. The AAPB has more than 6,000 items of KVZK, American Samoa. The University of Auckland lists tapes of the Tuvalu broadcaster. | `https://digitalpasifik.org/` and `https://americanarchive.org/special_collections/kvzk-collection` | Digital Pasifik 200. KVZK and Tuvalu from a search result only. | new file: `regions/oceania.md` | no |
| RO30 | [NZ] The Chapman Archive, University of Auckland (medium) | A professor recorded New Zealand radio and TV from the air for research, and the library has held the recordings since 2011. A politics or media department of a university can hold tapes from the air in other countries too. | `https://www.news.library.auckland.ac.nz/2019/05/22/capturing-new-zealands-transmissions/` | 200, read. I did not check the access for the public. | new file: `regions/oceania.md` | no |
| RO31 | [CA] The History of Canadian Broadcasting, now at York University (medium) | The history and the owners of small radio and TV stations in Canada. The foundation that made it closes, and the old domain has a TLS fault. | `https://www.yorku.ca/yfile/2024/04/24/york-hosts-website-preserving-canadian-broadcasting-history/` | The article is 200. The site `broadcasting-history.apps01.yorku.ca` has an incomplete certificate, so a script fails and a browser is necessary. | new file: `regions/canada.md` | no |
| RO32 | [CA] La Cinémathèque québécoise (medium) | It holds 40,000 films and videos, 30,000 TV programmes, and 23,000 scripts and production papers. It has an online catalogue and a media library that answers questions. | `https://www.cinematheque.qc.ca/fr/collections/` | 200, read. | new file: `regions/canada.md` | no |
| RO33 | [US] The status guides of Television Obscurities (medium) | For some network series, it counts the episodes that survive in each season, for example at least 225 of 586 for *Kraft Television Theatre*. It also has "Tales of Recovery". | `https://www.tvobscurities.com/category/tvs-lost-found/status-guide/` | 200, read. | `media/film-and-tv.md` | no |
| RO34 | [AU] Trove, with its limits for a script (medium) | The Australian newspapers have TV listings, also of British series that Australia repeated. The site gives a bot check, and its `robots.txt` disallows Claude. The API v3 needs a free key, and v2 is gone (410). So it is a step of the user. | `https://lostmediawiki.com/Noddy_(partially_lost_British_stopmotion_series;_1975-1976)` (from a search result only) | API v3 gives 401 with no key. `robots.txt` read. | `sources/libraries-and-records.md` | yes |
| RO35 | [CA] The TV supplements of Quebec papers at BAnQ (low) | The weekly guides *Télé-Presse* and *Télé-Plus*, with the French channels of Montreal. Some pages are missing. | `https://numerique.banq.qc.ca/patrimoine/details/52327/2187684` | From a search result only. The item page gives a script a browser check (Radware). | new file: `regions/canada.md` | no |
| RO36 | [AU] The ACMI collection API, with no key (low) | `https://api.acmi.net.au/search/?query=<words>` searches the works of the Melbourne museum of the screen, and gives JSON with the year and the maker. | `https://api.acmi.net.au/search/?query=television+commercial` | 200, with 5,639 results. | new file: `regions/oceania.md` | no |

The best rows for each area:

- Oceania (10 rows): RO8, RO12, RO15, RO20, RO21, RO29, RO30, RO34, RO36, and RO2 as a method.
- United States (8 rows): RO2, RO6, RO9, RO13, RO17, RO18, RO22, RO33.
- Canada (9 rows): RO1, RO3, RO10, RO24, RO28, RO31, RO32, RO35, and RO13 for Canadian stations.
- The United Kingdom and Ireland (12 rows): RO4, RO5, RO7, RO11, RO14, RO16, RO19, RO23, RO25, RO26, RO27, and RO2 as a find.

## A file for each region?

- **Canada: yes.**
  Its records have no equal in the other areas: the logs of RO1, the certified list of RO10, the LAC route of RO3, and a second language with its own sources.
  These facts change slowly.
- **The United Kingdom and Ireland: yes, one file.**
  `regions/europe.md` has one line for the United Kingdom, and its knowledge is now in three other files.
  The file can hold RO4, RO5, RO7, RO11, RO14, RO16, RO19, RO25 and the regional ITV system.
  Move the United Kingdom out of `regions/europe.md`, so that one fact has one home.
- **Oceania: yes, but short.**
  Two countries give most of the facts, and the Pacific gives one paragraph.
  The value is in the refusals (Trove, NFSA, National Archives of Australia) and in the places that do answer (Ngā Taonga, KiwiTV, Television.AU, ACMI).
- **The United States: no.** Its knowledge is about media and not about a region, and most of the skill already uses the United States as the default.
  Put RO2, RO6, RO9 and RO17 in `media/film-and-tv.md` as "a second holder", and RO18 and RO22 in `techniques/contacts.md`.
- The common lesson of RO2, RO5, RO6, RO8, RO9, RO16, RO17 and RO30 is one table: who recorded or received a copy for a reason of their own.
  The table "Where copies survive" in `media/film-and-tv.md` is the correct place.

## What the skill has too thin or wrong

- `media/film-and-tv.md`, "Records of regulators", is wrong in its result for Canada.
  It says that the CRTC site refuses automated readers and that the user can ask for an old log.
  But the logs are public: the Internet Archive has them for 1999 to 2015, and the open data has them from 2014-09.
  `applications.crtc.gc.ca` answered a plain client with the CSV (HTTP 206).
- `techniques/contacts.md`, "The compliance department of a broadcaster", has the same gap: it tells the user to ask for a log that is already public.
- The item `crtc-logs` has a trap: its open folders show at most 100 files for each month, and the folders for 2003 and 2011 stop early.
  The item also has one ZIP for each year, and `CRTC.7z` is the source of the item.
  I did not open them, so I do not know if they are complete.
- `sources/wikis.md` gives no line for a search in the text of the Lost Media Wiki.
  With `list=search` and no `srwhat=text`, the wiki searches the titles only.
  For example, "Retrontario" gives 0 results, and with `srwhat=text` it gives 2.
  An agent that uses the first line of the file on this wiki records a false dead end.
- `media/commercials-and-bumpers.md` says that breaks survive "mainly in home recordings".
  For the United Kingdom after 1985 this is too narrow, because the BFI recordings hold the breaks (RO5).
- `techniques/contacts.md`, the table of on-site services, has only Finland, France and one British row.
  Wales, New Zealand and BFI Replay are absent.
- `sources/marketplaces.md` has no market of Australia, New Zealand or Ireland.
- `SKILL.md` has no row that sends an agent with Australian, Canadian or British media to a file with the correct name.
  "A European country" is a weak hint for British media.
- Defects of `lmt`: none to report, because I did not run it.
  When the web search budget ended, the tool forbade a search through the shell, so I did not use `lmt search`.

## Checked and not proposed

- Trade Me (`trademe.co.nz`, 200) and Gumtree Australia (`gumtree.com.au`, 403 with a browser challenge): an agent finds them with one search.
  One line in `sources/marketplaces.md` is sufficient.
- The FCC history cards: they give the owners of a station before 1981.
  `fcc.gov` and `fccdata.org` both give 403 to a script, and RO13 gives most of the same facts.
- The Center for Home Movies, Chicago Film Archives, Texas Archive, Northeast Historic Film and the Bay Area Television Archive (all 200): real and good, but easy to find by name.
  RO18 gives the method.
- Indiana University, 150 quad tapes of the CBS station in New York (200): a good example, but the skill needs the method and not this collection.
- NZ On Screen (200, more than 4,500 free titles), RTÉ Archives (200) and the CBC archives page (200): one obvious search finds them.
- "Bicycled" tapes between stations: I found no page that documents a find by this route, so there is no row.
- Car boot sales and collector fairs: an old FAQ and a press article name them, but they are not a step that an agent can do.
  A line for the user is sufficient.
- FOIA requests for media: I found no documented find.
- `austamradiohistory.com` and `austlit.edu.au` (200): narrow, with no documented find.
- The Papers Past list of newspapers (200) needs JavaScript, so I did not confirm which papers reach the TV era.

## Not found, and refusals

- Not found: a documented find from BAnQ, the Cinémathèque québécoise, First Nations broadcasters, a provincial archive or a Pacific archive.
- Not found: a full list of the news film collections of local stations in the United States.
- HTTP 403 to a script: `nfsa.gov.au`, `recordsearch.naa.gov.au`, `gumtree.com.au`, `recherche-collection-search.bac-lac.gc.ca`, `searcharchives.vancouver.ca`, `learningonscreen.ac.uk`, `britishnewspaperarchive.co.uk`, `loc.gov` (not `blogs.loc.gov`), `fcc.gov`, `fccdata.org`, `nationalarchives.gov.uk` (a guide page), `ulster.ac.uk`, `current.org`, `theboxplymouth.com`, `hants.gov.uk`, `digital.library.sc.edu`, and the Northern Ireland film archive.
- HTTP 405 with a human check: `eafa.org.uk`, `movingimage.nls.uk`.
- A bot check with status 200: `trove.nla.gov.au`, `numerique.banq.qc.ca` (item pages), inner pages of `americanarchive.org`.
- `api.digitalnz.org` answered two calls with no key, and then gave 403 ("Request blocked").
  So it is not a dependable source for a script.
- No answer or a server fault: `classification.gov.au` (HTTP/2 error), `nfb.ca` and `isuma.tv` (504, two times), `canada.ca` (no answer), `uluulu.hawaii.edu` (certificate for another name).
- `en.wikipedia.org` gave 429 one time, and I stopped.
- After each refusal I did not try the same address by another route.
- Arctic Shift was down on 2026-12-21 (404 or 500), so this report has no evidence from Reddit.

## Searches after the first report

The session that started this research ran four more searches.

- East Anglia and Scotland: the results are in RO19.
- Granada and Southern Television: no result names a regional archive that holds their programmes.
  The BFI holds programme files of Southern Television (National Archives, Discovery catalogue, from a search result only).
- Provincial archives of Canada: the Provincial Archives of Saskatchewan hold several thousand news items of the stations CFQC, CKCK and CBKT, 1956 to 1979 (`saskarchives.com/node/120`, from a search result only).
- First Nations broadcasters, and the public access to the Chapman Archive (RO30): not searched, because the search budget ended.
