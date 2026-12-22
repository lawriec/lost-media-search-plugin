# 2026-12-22: the full pass over the folder `regions/` of the skill

This record tells what left the region files, what came in from other files, and where each candidate of the research batch is now.
The maintainer reads it to put a thing back.
The IDs are from the [summary of the research batch](2026-12-21-research-batch-summary.md) and its records.
Each live state is from one request on 2026-12-22, if the row does not say something else.

## The files

The folder has ten files.
Four are new: `uk-and-ireland.md`, `canada-australia-new-zealand.md`, `south-and-southeast-asia.md` and `middle-east-and-africa.md`.
Four sessions wrote the four folders at the same time, and they agreed one home for each fact.

- The facts of one country went to `regions/`: the logs and the schedules, the censor files, the lost media wikis and the on-site services.
- The methods for all countries went to `media/film-and-tv.md` and `techniques/contacts.md`.
- These rows are not in `regions/`, because they belong to the session of the other folder:
  - `media/`: RO2, RO6, RO9, RO17, RO33, RS2, RS3, RS4, RS19, RS22, RS25, RS33, RS37, RS40, RE1, RE26, GW11, GW17, RF16, RF17, PC2 and the method of RO8.
  - `techniques/`: RE8, RE25, the general form of RE34, RO18, RO22, ML16 and the method of RF11.
  - `sources/`: SK20, SK21, SK24, RS6, RS7, RO13 and the markets of RE10.

## What left the files, or came in from another file

"Moved in" marks a fact that came from another folder.
A shorter wording of the same fact is not in the table.

| File | Section or text | Where it is now |
| --- | --- | --- |
| `japan.md` | Search engines: "Search the Japanese title, and not a translation of the English title", and the reason | `techniques/foreign-language.md`, "Find the original title and the names" and "Local titles" |
| `japan.md` | Search engines: the effect of the Japanese language setting | `sources/web-search.md`, "Regions". The line on use of `lmt search --region jp` stays |
| `japan.md` | Search the romaji form of a foreign name | `techniques/foreign-language.md`, "Romanization". The katakana form stays |
| `japan.md` | Video sites: the Niconico search of yt-dlp gives no results; the ID of an upload starts with `sm` | `sources/video-sites.md`, the table "Other video sites", for the first. The second is removed, because the API gives the ID |
| `japan.md` | The NDL: the old host `iss.ndl.go.jp` is gone | Removed: a dead address that helps no search |
| `japan.md` | Shops: a purchase through a proxy buyer is the decision of the user | `SKILL.md`, "People, money and downloads" |
| `japan.md` | Broadcast archives: the offer of a recording to NHK is the decision of the user | `SKILL.md`, "People, money and downloads" |
| `china-and-korea.md` | "Mainland China writes simplified characters, and Taiwan and Hong Kong write traditional characters. Search in both" | `techniques/foreign-language.md`, "The forms of a word in each script". The fact about mainland re-uploads stays |
| `china-and-korea.md` | "Search in Hangul, because Korean pages seldom give a romanized title" | `techniques/foreign-language.md`, "The forms of a word in each script" (search in the original script) |
| `china-and-korea.md` | "A web search with the Chinese language setting misses many forum posts", and "give the user the exact Baidu query" as the first route | Replaced: `lmt search --region cn` is the first route, and the Baidu link is the second one |
| `china-and-korea.md` | Bilibili can refuse yt-dlp with HTTP 412 | `sources/video-sites.md`, "Other video sites" |
| `china-and-korea.md` | The example of *Big and Little Wong Tin Bar* on Youku | Removed: the story of a find. The fact that users upload to Youku stays |
| `china-and-korea.md` | "A purchase is the user's decision" | `SKILL.md`, "People, money and downloads" |
| `russia-and-cis.md` | "give the user the exact Yandex query" as the first route for Yandex | Removed: `lmt search` asks Yandex. The section "Web and video search" gives this route |
| `russia-and-cis.md` | "a purchase is the user's decision" (two times) | `SKILL.md`, "People, money and downloads" |
| `russia-and-cis.md` | The section "Ukraine and the other countries" | Each fact stays, but in the sections "Terms" and "Web and video search" |
| `russia-and-cis.md` | "Many Ukrainian channels broadcast in both languages", the reason to search in Ukrainian and in Russian | Shorter: "Terms" gives the rule for all countries |
| `europe.md` | The method: search in the language of the country, with the diacritics | `techniques/foreign-language.md`, "The forms of a word in each script" and "Find the original title and the names" |
| `europe.md` | The method: a TV listing gives the channel, the date and the episode title | `sources/libraries-and-records.md`, "Newspapers" |
| `europe.md` | The method: media that the public can see only in a building is obscure media, so record this and tell the user | `SKILL.md`, "Classify the media", and `techniques/contacts.md`, "Institutions" |
| `europe.md` | France: the `curl` line for the Dailymotion API, and the fact that the Dailymotion search of yt-dlp gives no results | `sources/video-sites.md`, "Other video sites". `sort=old` stays in this file. The line of `south-and-southeast-asia.md` has the same home |
| `europe.md` | Germany: eBay Germany refuses a script | `sources/marketplaces.md`, which names `ebay.de` and the refusal of eBay |
| `europe.md` | "The United Kingdom": the BFI Collections Search | `regions/uk-and-ireland.md`, "The BFI". The rule "a hit shows that the archive holds a film" is removed, because the site says that less than 50% of the titles are in the collection |
| `media/film-and-tv.md` | Moved in: "Sites for film and TV": the Missing Episodes forum and its parked old address | `regions/uk-and-ireland.md`, "Collectors and communities" |
| `media/film-and-tv.md` | Moved in: "Sites for film and TV": TV Brain | `regions/uk-and-ireland.md`, "Missing programmes" and "Collectors and communities" |
| `media/film-and-tv.md` | Moved in: "Sites for film and TV": BBC Genome and its access | `regions/uk-and-ireland.md`, "Listings and records of broadcasts" |
| `media/film-and-tv.md` | Moved in: "Sites for film and TV": the BBC page "Wiped, missing and lost" | `regions/uk-and-ireland.md`, "Missing programmes" |
| `media/film-and-tv.md` | Moved in: "Before 1981 the BBC had no legal duty to keep an archive" | Removed: a general explanation. The BBC page has it |
| `techniques/contacts.md` | Moved in: "On-site viewing and listening services": the BFI Mediatheque | `regions/uk-and-ireland.md`, "The BFI" |
| `latin-america.md` | How media moved in the region: the story of the 1974 episode of *El Chavo del Ocho* and its find in Colombia | Removed: it is the story of a find. The technique is in "Recordings from another country" |
| `latin-america.md` | Shops: "A purchase is the user's decision" | `SKILL.md`, "People, money and downloads" |
| `latin-america.md` | Archivo RTA: "news and photo collections of the TV Pública" | Replaced in "Argentina": the search also gives episodes and other videos with their dates |
| `media/film-and-tv.md` | Moved in: "Records of regulators", the item on Canada: `crtc-logs`, the ZIP of each year, the open data page, the size of a file, the request for an extract | "Canada: the logs of the CRTC" |
| `media/film-and-tv.md` | Moved in: "Broadcaster schedule pages", the example of the home pages of YTV | "Canada: listings, stations and communities" |
| `techniques/contacts.md` | Moved in: "The compliance department of a broadcaster", the two sentences on the logs of Canada | "Canada: the logs of the CRTC" |
| `media/commercials-and-bumpers.md` | Moved in: "National archives and public information films", the line on Ngā Taonga | "New Zealand: archives" |
| `dubbing.md` | The section "Why dubs and foreign releases help": the explanation (why a dub is easier to find, that a broadcaster received tapes and kept them) | Removed: it is a general explanation. Its techniques (the earlier master, the foreign cut, the regional pressing, the picture of a lost episode) are in "Where a foreign copy survives" and "Find the foreign versions" |
| `dubbing.md` | "A dub often has a title with no relation to the original title" | `techniques/foreign-language.md`, "Local titles" |
| `dubbing.md` | "Give them to the user as contacts" (collectors) | `SKILL.md` and `techniques/contacts.md` |
| `dubbing.md` | "A post with the clip is a public post, so write a draft, and the user posts it" | `SKILL.md`, "People, money and downloads" |
| `dubbing.md` | The Dubbing Fanon Wiki says on its main page that its content is not real | Removed: it is evidence. The trap stays |
| `contacts.md` | Moved in: the rows for Finland (RTVA of KAVI) and France (the INAthèque) of the table of on-site services | `europe.md`, "The Nordic countries" and "France" |
| `latin-america.md`, `south-and-southeast-asia.md`, `canada-australia-new-zealand.md` | The method to open an issue in the Google News Archive | `sources/libraries-and-records.md`. The codes of the papers stay in the region files |
| `south-and-southeast-asia.md`, `middle-east-and-africa.md` | The Buddhist year, the Iranian year and the letters of Persian | `techniques/foreign-language.md`. A short pointer stays |
| `japan.md` | The date of the Yahoo! JAPAN block, 2022-04-06 | Removed: the date helps no search. The block stays |

## The candidates

| ID | File and section | Note |
| --- | --- | --- |
| RA15 | `japan.md`: Lost media wikis and communities | 200. The page list and the list of finds (page 285) answer a script |
| RA16 | `japan.md`: Shops and auctions | Aucfree 403. Aucfan and aucview 503, emergency maintenance. The Wayback Machine lists item pages of `aucview.com` with status 200 |
| RA17 | `japan.md`: Schedules and databases | 200, but the results load with scripts. A headless browser got a protocol error, so the results were not seen |
| RA18 | `japan.md`: Versions, dubs and copies outside Japan | The list of other stations on Wikipedia answers |
| RA19 | `japan.md`: Versions, dubs and copies outside Japan | A method, with no address |
| RA20 | `japan.md`: Libraries and magazines | 200, 124 records for the query |
| RA21 | `japan.md`: Schedules and databases | 200. The file 207 was downloaded and searched, and it gave a correct record |
| RA22 | `japan.md`: Broadcast and film archives | 200, but the list loads with scripts. The same protocol error as RA17 |
| RA23 | `japan.md`: Web archives of Japan | 200, and the search answers a script |
| RA24 | `japan.md`: Video sites | 403, a Cloudflare challenge |
| RA25 | `japan.md`: Versions, dubs and copies outside Japan | A method, with no address |
| RA26 | `japan.md`: Libraries and magazines | 200. The prices are from its price page. Its OPAC gave an empty 202, so the file does not name it |
| RA27 | `japan.md`: Broadcast and film archives | 200, the list of films answers |
| DS28 | `japan.md`: Shops and auctions | The address of the closed search gave 403 and only the notice for readers in the EEA and the UK, so its results were not seen. The file gives this trap. The 180 days are from Aucfan |
| Aucview, from the dropped sites | `japan.md`: Shops and auctions | See RA16 |
| Jauce, from the dropped sites | Out of `japan.md` | The file has two proxy buyers with the same use |
| SK22 | `japan.md`: Web archives of Japan | 200, a list of copies |
| ML16 | `japan.md`: Terms | 失われたメディア and 失われた映画 are in the table. Both pages exist on the Japanese Wikipedia |
| RA1 | `china-and-korea.md`: Korean commercials: the closed database ADIC | The site answers until its last day. The archive has the pages, the pictures, about 940 searches, about 3,300 video addresses and some radio files. One full video of 31 s came from the archive and plays. Most video captures are partial (status 206) |
| RA2 | `china-and-korea.md`: Chinese lost media communities | 200, plain HTML. `lostmediawiki.cn` goes to the same wiki |
| RA3 | `china-and-korea.md`: Korean lost media communities | 200. The full-text search answers a script |
| RA4 | `china-and-korea.md`: Korean lost media communities | 200. The search and the numbers of the tags are in the page |
| RA5 | `china-and-korea.md`: Chinese shops | 200, but both search pages show a script no list |
| RA7 | `china-and-korea.md`: Korean archives, newspapers and video | 200, but the pages load with scripts. No browser was available, so nobody saw a page with listings |
| RA8 | `china-and-korea.md`: Korean archives, newspapers and video | `catalog.loc.gov` gives a challenge (403) |
| RA9 | `china-and-korea.md`: Hong Kong and Taiwan | The three YouTube channels give 404, also at `/user/<name>`. The archive has captures of VCRCommercial. The Facebook page answers |
| RA10 | `china-and-korea.md`: Hong Kong and Taiwan | The description answers. The database refused on 2026-12-21, so no second request |
| RA11 | `china-and-korea.md`: Korean archives, newspapers and video | 200, but the list of results needs a browser |
| RA12 | `china-and-korea.md`: Chinese databases and files | The CCTV list has a plain copy at `williamlong.info` (200), in place of the Bilibili article with the captcha. The Douban list answers (200) |
| RA13 | `china-and-korea.md`: Chinese terms and Korean terms | Complete, with 辽艺 and 편성표 added |
| RA14 | `china-and-korea.md`: Chinese lost media communities | 200 |
| RF13 | `china-and-korea.md`: Chinese shops | The same entry as RA5 |
| DS18 | `china-and-korea.md`: Chinese video sites | The search page of Youku shows a script no results. `lmt search` finds Youku pages |
| RA28 | `russia-and-cis.md`: Schedules and newspapers | The start page gave a time-out one time and 200 in the link check. Channel pages show a browser check to a script. The Wayback Machine has some day pages |
| RA29 | `russia-and-cis.md`: State archives | `gtrf.ru` 200, also its contact page. Two later requests gave a time-out |
| RA30 | `russia-and-cis.md`: Schedules and newspapers | 200, plain HTML, about 1.5 MB |
| RA31 | `russia-and-cis.md`: Lost media wikis and channels | The API gives 200. "дубляж" gave 5 results, and "дубляж фільм" gave 0 |
| RA32 | `russia-and-cis.md`: Old TV and radio | The guide in the web archive gives 200. The address with `id_` gives the text without a frame. The present access rules are not checked |
| RA33 | `russia-and-cis.md`: Films and animation | Both sites 200. The search of Animator.ru needs Windows-1251 |
| RA34 | `russia-and-cis.md`: Films and animation | 200. The centre has a PDF list of its films |
| RA35 | `russia-and-cis.md`: State archives | It closed each connection of a script. `lmt search` and `lmt wayback` find its film pages |
| RA36 | `russia-and-cis.md`: Old TV and radio | The API gives 200 |
| RA37 | `russia-and-cis.md`: Dubs and voice-overs | The API of the source wiki gives 200 |
| RA38 | `russia-and-cis.md`: Dubs and voice-overs | The API of the source wiki gives 200 |
| RA39 | `russia-and-cis.md`: Schedules and newspapers | 200. The day 1998-12-30 has no programmes, and 1998-12-31 has them |
| RA40 | `russia-and-cis.md`: Old TV and radio | It closed each connection of a script |
| RA41 | `russia-and-cis.md`: Schedules and newspapers | The lists give 200. The search gives HTTP 410 |
| CP24 | `russia-and-cis.md`: Music | Only Неизвестные Песни: its address is `https://acc59.ucoz.net/`, 200 |
| Notes on Georgia and Kazakhstan | `russia-and-cis.md`: State archives | One entry on a Soviet film of a republic |
| RE2 | `europe.md`: The Netherlands, Belgium and Luxembourg | 200. The results load with scripts |
| RE3 | `europe.md`: The Nordic countries | The search page gave 200 and loads with scripts. The help page gave a time-out and 503, so I read its capture of 2026-02-07 in the Wayback Machine |
| RE4 | `europe.md`: The Nordic countries, and step 4 of the method | The guide gave a time-out and 503, so I read its capture of 2026-12-21. It also links the old DR schedules at `dr.dk`, which gave 200 |
| RE5 | `europe.md`: Italy | 200 with `http`. The PDF of issue 1 of 1975 has 85 MB (header only) |
| RE6 | `europe.md`: The Nordic countries | 200, JSON, 3,300 hits. The date filter works: 224 hits for December 1976. `contentfragments` gives the text near the words |
| RE7 | `europe.md`: The Nordic countries | 200, record and search read. The search takes a date |
| RE9 | `europe.md`: Germany, Austria and Switzerland, and step 4 of the method | WDR 200, prices read. The contact page of ZDF (200, read) says that ZDF makes copies for commercial use on request, so the text states only this. I found no official page of BR, SWR, SR, NDR or hr about an end of the service, so the text does not name them. SRF (200, page of 2024-03) sends private persons to OneGate, and the licence page of OneGate (200) refuses private use |
| RE13 | `europe.md`: Germany, Austria and Switzerland | 200. The database has a search address, and its results were correct |
| RE15 | `europe.md`: Germany, Austria and Switzerland | 200. The search is a form |
| RE16 | `europe.md`: Italy | 200. One search for "pinocchio" gave 3 films of 1915 to 1942 |
| RE17 | `europe.md`: Spain and Portugal | 200, form read. The results load with scripts |
| RE18 | `europe.md`: Spain and Portugal | 200, search results read |
| RE19 | `europe.md`: Spain and Portugal | 200, the issues of March 1975 listed. I did not confirm its TV listings |
| RE20 | `europe.md`: Germany, Austria and Switzerland; The Netherlands, Belgium and Luxembourg | Both 200. The page images of `letempsarchives.ch` gave 403. I did not confirm the listings of foreign channels, and the text says "can" and "possibly" |
| RE21 | `europe.md`: France | `catalogue.ina.fr` and `inatheque.ina.fr` 200. No search done in the catalogue. `lemonde.fr` not requested |
| RE22 | `europe.md`: France | 200, search results read |
| RE23 | `europe.md`: Central and Eastern Europe | 200, menu and search form read |
| RE24 | `europe.md`: Free programmes of the broadcasters | 200 for ERT, STVR, LRT, RTS, RSI, ORF, Sonuma and ARD Retro. The searches of ERT, RTS, RSI, Sonuma and ARD gave results. RTÉ and IFI go to the UK and Ireland file |
| PC12 | `europe.md`: Spain and Portugal | 200, search results read |
| RF15 | `europe.md`: Central and Eastern Europe | Arkaader 200. Some films have a price |
| CP24 | `europe.md`: Communities that identify songs | The invites come from the wiki of the community, and the invite API of Discord knows both: 196 and 1,037 members. The two subreddit pages gave a challenge, so I did not read them |
| Table of terms | `europe.md`: Terms | All the European terms are in. Added from my own knowledge: usual words for schedules, credits and dubs |
| RO2 | `uk-and-ireland.md`: Missing programmes | Only the UK fact. The page of the Library of Congress gave 200 |
| RO4 | `uk-and-ireland.md`: Listings and records of broadcasts, The BBC and British radio | The Written Archives have a new address, 200. They do not answer personal enquiries |
| RO5 | `uk-and-ireland.md`: The BFI | The page of the BFI gave 200. ITV and Channel 4 are a selection, and BBC1 and BBC2 are complete from 1990-09 |
| RO7, FT2 | `uk-and-ireland.md`: Collectors and communities | One entry for the two. 200, with a contact form |
| RO11, FT13 | `uk-and-ireland.md`: Missing programmes | One entry for the two. 200, with results for two titles. `lostshows.com` gave 200 and is a general site |
| RO14 | `uk-and-ireland.md`: Regional archives | 200. The search address is `watch-listen.library.wales/search?terms=<words>`; with `query=` it ignores the words |
| RO16 | `uk-and-ireland.md`: Ireland and Northern Ireland | Without the story of the find. The page of PRONI gave 200 |
| RO19 | `uk-and-ireland.md`: Regional archives, The ITV companies | MACE, Yorkshire and the North East, The Box, the South East and London gave 200. East Anglia and Scotland gave 405 with a human check. Wessex and Northern Ireland gave 403. The numbers for East Anglia and Scotland are from search results, and the page of BFI Replay confirms the tapes of Grampian |
| RO23, RF9 | `uk-and-ireland.md`: The BBC and British radio | One entry for the two. 200 |
| RO25 | `uk-and-ireland.md`: Listings and records of broadcasts | TVTiP gave 403. The Internet Archive gave 107 texts for "TV Times" |
| RO26 | `uk-and-ireland.md`: Commercials, continuity and idents | The two collections gave 200 |
| RO27, PC9 | `uk-and-ireland.md`: Commercials, continuity and idents | One table for the two. All sites gave 200. `tv-ark.org.uk` goes to `boutell.co.uk` |
| DS49 | `uk-and-ireland.md`: The BBC and British radio | The catalogue gave 200 and needs cookies. The library lists the material that is not available |
| RE24 | `uk-and-ireland.md`: Ireland and Northern Ireland | Only RTÉ Archives and the IFI Archive Player. 200 for each |
| ML17 | `uk-and-ireland.md`: Regional archives | The areas of the archives. The address of the list stays in `sources/directories.md`. Its address for the South West, `swfta.co.uk`, is a domain for sale |
| RE26 | Out of `latin-america.md` | It goes to `media/film-and-tv.md`, as the task says |
| RE27 | `latin-america.md`: Recordings from another country | Technique only. Puerto Rico and Colombia are in the list of countries. No address to check |
| RE28 | Out of `latin-america.md` | It goes to `regions/dubbing.md`, as the task says |
| RE29 | `latin-america.md`: Communities | The API answers, with 2,887 articles. The categories "Material encontrado" and "Doblajes perdidos" answer |
| RE30 | `latin-america.md`: Mexico | 200. The form `expHem.php` gives file numbers: it found one film, and gave HTTP 500 for *Roy del espacio*. The record did not have this form |
| RE31 | `latin-america.md`: Newspapers | 200. The full-text search answers a script: 280 results for "telenovela" in 1975 |
| RE32 | `latin-america.md`: Brazil | 200. The search and the page "Projeto Fragmentos" (30 titles) answer |
| RE33 | `latin-america.md`: Brazil | The host needs `www.`: the address of the record does not resolve. The form page answers, and two form requests gave HTTP 500 |
| RE34 | `latin-america.md`: Brazil | The source only (*O Globo*). 200, but the search needs a browser. The general form on the fans of a performer is out, for the other file |
| RE35 | `latin-america.md`: Chile | 200 for Cinechile and its search, and for the Cineteca Online |
| RE36 | `latin-america.md`: Brazil | 200, also the search and the section "Cadê?" |
| RE37 | `latin-america.md`: Brazil | 200, also the TV Tupi collection |
| RE38 | `latin-america.md`: Argentina | The site still shows links about a crypto wallet, so it is not in the file. The YouTube channel is `@DiFilmArgentina`. The channel `@difilm` is a different person |
| RE39 | `latin-america.md`: Mexico | Tapatalk gives a Cloudflare challenge, and a web search finds its threads of Tele Guía |
| RE40 | `latin-america.md`: Argentina (Ahira), Colombia, Uruguay and Venezuela (Anáforas) | Ahira: 200, also the search. Anáforas: the front page gives 200, and the search and the lists give HTTP 403 |
| RE41 | `latin-america.md`: Chile | 200. The contact is `uchile.cl/cineteca` |
| RF15 | `latin-america.md`: Brazil | Projeto Nitratos only. 200 for the two pages |
| Terms | `latin-america.md`: Titles and terms | All the Spanish and Portuguese terms of the table are in |
| Refusals of the record | `latin-america.md`: Sources that refuse a script and Shops | Checked again one time. `bndigital.bn.gov.br` is out, because the Hemeroteca has its own address that answers. `cubacine.cult.cu` is out, because the host does not resolve |
| RO1 | `canada-australia-new-zealand.md`: Canada: the logs of the CRTC | Tested: the list of a year, one month of YTV (2006-03), one ZIP of the open data (2026-10), and a part of a CSV (2016-01). |
| `ytv-CRTC-Logs` | `canada-australia-new-zealand.md`: Canada: the logs of the CRTC | The item answers. It has one or two text files for each month. |
| RO3, RF11 | `canada-australia-new-zealand.md`: Canada: archives (LAC) | The search gives HTTP 403. `canada.ca` gave no answer, and its pages were read in the Wayback Machine. The order form answers in the link check. |
| RO8 | `canada-australia-new-zealand.md`: Australia: archives | RecordSearch gives HTTP 403. The entry names the place only, because the method is in the file on film and TV. |
| RO10 | `canada-australia-new-zealand.md`: Canada: certified programmes and dubs | Tested: the command finds "Bush Baby" and "Sailor Moon". The last date in the file is 2021-12-22. |
| RO12 | `canada-australia-new-zealand.md`: New Zealand: archives | The item page answers. The search of the site gives a script no results, and DigitalNZ gives the items. |
| RO15 | `canada-australia-new-zealand.md`: Australia: archives | `nfsa.gov.au` gives HTTP 403. |
| RO20 | `canada-australia-new-zealand.md`: New Zealand: listings and communities | 200, read. |
| RO21 | `canada-australia-new-zealand.md`: Australia: listings and communities | 200, read. |
| RO24 | `canada-australia-new-zealand.md`: Canada: listings, stations and communities | Both pages 200, read. |
| RO28 | `canada-australia-new-zealand.md`: Canada: listings, stations and communities | 200, read. |
| RO29 | `canada-australia-new-zealand.md`: The Pacific | Digital Pasifik 200, and its search works. The KVZK collection page gives a browser check. The Tuvalu page gives HTTP 502, and its title is from a search result. |
| RO30 | `canada-australia-new-zealand.md`: New Zealand: archives | The page on access answers: the university, and schools with a Screenrights licence. |
| RO31 | `canada-australia-new-zealand.md`: Canada: listings, stations and communities | The live addresses fail. The Wayback Machine has its pages. |
| RO32 | `canada-australia-new-zealand.md`: Canada: archives | The collections page 200. The catalogue gives HTTP 502. |
| RO34, Trove (DS54) | `canada-australia-new-zealand.md`: Australia: listings and communities | A bot check with status 200. The interface gives 401 with no key. |
| RO35 | `canada-australia-new-zealand.md`: Canada: listings, stations and communities | The item page answered a script, with its title. |
| RO36 | `canada-australia-new-zealand.md`: Australia: archives | 200, tested. |
| Trade Me | `canada-australia-new-zealand.md`: Shops | 200, but the page needs scripts. |
| Gumtree Australia | `canada-australia-new-zealand.md`: Shops | HTTP 403. |
| NZ On Screen | `canada-australia-new-zealand.md`: New Zealand: archives | 200. Its search gives a script the same page for each word. |
| CBC archives page | `canada-australia-new-zealand.md`: Canada: archives | 200. |
| Provincial Archives of Saskatchewan | `canada-australia-new-zealand.md`: Canada: archives | The page on the holdings 200, read. The catalogue gives HTTP 403. |
| Papers Past | `canada-australia-new-zealand.md`: New Zealand: listings and communities | A challenge page with status 200. `sources/libraries-and-records.md` does not have it. |
| Google News Archive, Canadian and Australian papers | `canada-australia-new-zealand.md`: Newspaper scans at Google | The list answers. `sources/libraries-and-records.md` has the archive, and this file has only the addresses of the papers. |
| RS5 | `south-and-southeast-asia.md`: Newspapers | Seven papers with their direct addresses, each HTTP 200 on 2026-12-22. Three are not in the record: *The Sunday Standard* (India), *New Sunday Times*, *The Manila Times*. The list of dates near a date and the address of one issue work. |
| RS8 | `south-and-southeast-asia.md`: India: films | The API works for a word in the title, for a year, and for the two together. The full count is 86,338. The API reads form data, and it needs the JSON content type for a JSON body. |
| RS9 | `south-and-southeast-asia.md`: India: films | HTTP 200. I opened one register: 439 pages, 35 MB, pictures with no text layer. |
| RS10 | `south-and-southeast-asia.md`: India: films | The site of the archive shows no film catalogue. Its contact page is HTTP 200. The Somali film itself is in the file for the Middle East and Africa. |
| RS11 | `south-and-southeast-asia.md`: Web and video search | One `curl` line for the region. The terms gave results on 2026-12-22, with many news clips. |
| RS13 | `south-and-southeast-asia.md`: India: television and radio | In the entry "A programme that Doordarshan does not have". |
| RS14 | `south-and-southeast-asia.md`: Sri Lanka; Singapore and Malaysia | `films.lk` has a search address that works. `asianfilmarchive.org` answers (HTTP 200), and its catalogue has a search address that works. |
| RS15 | `south-and-southeast-asia.md`: India: films | 293 items. The first items are from 1935. The full-text search of the Internet Archive was down. |
| RS16 | `south-and-southeast-asia.md`: India: films | The API works, also with the key `*` for all the text. |
| RS46 | `south-and-southeast-asia.md`: India: films | One line. The site is HTTP 200. |
| RS17 | `south-and-southeast-asia.md`: Singapore and Malaysia | The item `mistin-vcd` exists. The search line gives 68 items. |
| RS18 | `south-and-southeast-asia.md`: The Philippines | Two Facebook groups and one page are added. Facebook sends a script to the log-in page for the groups. |
| RS21 | `south-and-southeast-asia.md`: The Philippines | The API works: 66 articles, last edit 2026-09-02. |
| RS23 | `south-and-southeast-asia.md`: Singapore and Malaysia | HTTP 202 with an empty page. The search address for the user comes from a link in a Lost Media Wiki article. |
| RS24 | `south-and-southeast-asia.md`: Indonesia | Both sites are HTTP 200. The search of `filmindonesia.or.id` works for a script. The results of Irama Nusantara load with scripts. |
| Terms | `south-and-southeast-asia.md`: Terms; Web and video search | All terms of South Asia and Southeast Asia, and a pointer for the Buddhist year. |
| Thai Film Archive (not proposed) | `south-and-southeast-asia.md`: Thailand | In. Its library pages link a public list of holdings (24,782 rows, 59 MB as CSV), and they give the form and the prices for a copy. |
| `pinoyexchange.com` (not proposed) | `south-and-southeast-asia.md`: The Philippines | HTTP 530. The Wayback Machine gave a TLS error on 2026-12-22, so I did not see its captures. |
| Prasar Bharati (not proposed) | `south-and-southeast-asia.md`: India: television and radio | The page of the DD archives has the form and the prices for a copy. Its YouTube channel works. `wavespb.com` is HTTP 403. |
| Carousell and other markets | `south-and-southeast-asia.md`: Shops | Carousell: HTTP 403 with a challenge, for the three countries. `olx.in`: HTTP 403 or no answer. `tokopedia.com`: no answer. `mudah.my` and `ikman.lk` answer, and they are additions. |
| `pakmag.net` (HTTP 503 in the record) | `south-and-southeast-asia.md`: Pakistan | In. HTTP 200, with a list of the films of each year. |
| `pfa.fdcp.ph` (no DNS answer in the record) | `south-and-southeast-asia.md`: The Philippines | In, with its other address `philippinefilmarchive.ph`. It gave HTTP 500, so the entry also gives the route through a web archive. |
| `filmnegara.gov.my`, `finas.gov.my`, `sinematek.id` | Out of `south-and-southeast-asia.md` | Dead in the record (no answer, or no DNS answer). Not tested again. |
| `arkib.gov.my`, `bfa.gov.bd`, `khastara.perpusnas.go.id`, the South Asia Open Archives, `nas.gov.sg`, `eap.bl.uk` | `south-and-southeast-asia.md`: Sources that refuse a script | No usable page: a refusal, or an error of the connection. What each one holds comes from general knowledge |
| RS26, CP23 | `middle-east-and-africa.md`: Lost media wikis | The API answers: 391 articles. The text search and the category list work. The pages give 403. |
| RS28 | `middle-east-and-africa.md`: Newspapers | The list of a date answers a script. The word search gave 504 to a script and 500 in a browser. The site says that a free account is necessary. |
| RS29 | `middle-east-and-africa.md`: Arabic countries | A script gets an empty page. The series page opens in a browser. `lmt search` finds single pages. |
| RS30 | `middle-east-and-africa.md`: Iran | The search works with no key and gives at most 10 videos. The page `aparat.com/api` gave 503. `yt-dlp` failed on one video page ("Unable to extract og:title"). |
| RS31 | `middle-east-and-africa.md`: Lost media wikis, Arabic countries | The API answers: 29 articles, 17 in the category of lost dubs. |
| RS32 | `middle-east-and-africa.md`: Turkey | The category FİLMA LTD. has 22 pages. |
| RS34 | `middle-east-and-africa.md`: Turkey, Arabic countries | Both channels answer, and `yt-dlp` searches in them. |
| RS35 | `middle-east-and-africa.md`: Israel | The search page and the catalogue page answer 200, but the results need scripts. The search worked in a browser. The search of the catalogue was not tested to a result. |
| RS36 | `middle-east-and-africa.md`: Turkey, Arabic countries | The TSA film and magazine searches and the elCinema search give results to a script. |
| RS38 | `middle-east-and-africa.md`: Africa | The page of the archive and the contact page of Arsenal answer 200. |
| RS39 | `middle-east-and-africa.md`: Newspapers | The search of Google Books gave 429 with a captcha. `lmt search` with the date found the issue. Issues of 1969, 1974 and 2006 were seen. |
| RS41 | `middle-east-and-africa.md`: Africa | The item of the record has a different address: `sabc-random-afrikaans-dubbed-sylvester-tweety-episodes`. The file gives the search words. The SABC Media Libraries page answers 200. |
| RS42 | `middle-east-and-africa.md`: Africa | The search page works. The API gives 500. |
| RS44 | `middle-east-and-africa.md`: Africa | 403. |
| RS45 | `middle-east-and-africa.md`: Africa | 1,364 videos, and 1,313 of them have an ID that starts with `youtube-`. |
| RS10, RS43 (African part) | `middle-east-and-africa.md`: Africa | One line. `nfai.nfdcindia.com` answers 200. |
| Terms | `middle-east-and-africa.md`: Terms, Iran | All the terms of the Middle East and Africa are in, with a pointer for the Iranian year. |
| `spacetoon.fandom.com` | `middle-east-and-africa.md`: Lost media wikis | The API answers: 371 articles. |
| `sahibinden.com`, `nadirkitap.com`, `jiji.ng` | `middle-east-and-africa.md`: Shops | 403 with a challenge. |
| `kan.org.il` | `middle-east-and-africa.md`: Israel | 403 with a challenge. |
| `nli.org.il`, `cumhuriyetarsivi.com` | `middle-east-and-africa.md`: Newspapers | 403 with a captcha; a certificate for a different host. |
| `nta.ng`, `kbc.co.ke` | `middle-east-and-africa.md`: Africa | Both answer 200. NTA airs a programme "From the Archives". |
| `sourehcinema.com` | Out of `middle-east-and-africa.md` | It is the site of a production organisation, and no film database was seen. |
| `izlesene.com` | Out of `middle-east-and-africa.md` | TLS error, as on 2026-12-21. |
| `trtarsiv.com`, `nfvsa.gov.za`, `springbokradio.com`, `sinematikyesilcam.com`, `gbcghanaonline.com` | Out of `middle-east-and-africa.md` | Dead or no answer on 2026-12-21. Not requested again. |
| RS1 | `dubbing.md`: Dub databases and Lists of lost and unknown dubs | The API answers: 472 articles. The category "Lost Arabic dubs" has 101 pages |
| RS12 | `dubbing.md`: Dub databases | The API answers: 1,962 articles |
| RS20 | `dubbing.md`: Where a foreign copy survives | A technique. The two languages in the two channels of a Video CD come from the article "Video CD" of Wikipedia. The `ffmpeg` line is tested |
| RS27 | `dubbing.md`: Where a foreign copy survives | A technique, with no example |
| RA6 | `dubbing.md`: Dub databases | The API answers: 5,288 articles |
| RA18 | `dubbing.md`: Where a foreign copy survives | Short and general. `regions/japan.md` names the station |
| RA19 | `dubbing.md`: Where a foreign copy survives | Short and general |
| RA37 | `dubbing.md`: Where a foreign copy survives | Short and general |
| RA38 | `dubbing.md`: Find the foreign versions | Short and general |
| RE11 | `dubbing.md`: Dub databases | The API answers: 20,317 articles |
| RE12 | `dubbing.md`: Dub databases | `iszdb.hu` answers, and its search has a direct address. `magyarszinkron.hu` is a news site. Its database is `szinkronok.hu`, which answers and also has series, so the file gives that address |
| RE14 | `dubbing.md`: Compare the broadcast dates | Answers, also its list of VHS tapes |
| RE28 | `dubbing.md`: Where a foreign copy survives | A technique, with the name of the Brazilian programme as a search word |
| RF5 | `dubbing.md`: Where a foreign copy survives | A technique |
| RF6 | `dubbing.md`: Find the foreign versions | The archived PDF now answers: "SALES-TO-DATE_Cosmic-Cowboys.pdf" lists territories and broadcasters. The `lmt wayback` line found 50 PDF files of that site, and at least 10 are sales lists |
| RO10 | `dubbing.md`: Compare the broadcast dates | A pointer in words. I did not request the CSV |
| `dublaj.fandom.com/tr` | `dubbing.md`: Dub databases | The API answers: 153 articles. The entry says that it is small |
| Six cities | `dubbing.md`: From a voice to a studio | Studio pages of the Dubbing Database support Amman, Beirut, Istanbul and Makati (Manila area), and also Damascus. Its page of Omni Productions supports Hong Kong. The record supports Singapore (Odex, Voiceovers Unlimited) |
| `cnbksy.com`, `maniadb.com`, `web.joongna.com` | `china-and-korea.md`: Chinese databases and files; Korean archives, newspapers and video | No usable page. What each one holds comes from general knowledge |
| `tvdrama-db.com`, `yomidas.yomiuri.co.jp` | `japan.md`: Schedules and databases; Libraries and magazines | 403. The same source of the facts |
| `prlib.ru`, `vsetv.com`, `epg.by` | `russia-and-cis.md`: State archives; Schedules and newspapers | No answer. The same source of the facts |
| `nfb.ca`, `isuma.tv`, `searcharchives.vancouver.ca` | `canada-australia-new-zealand.md`: Canada: archives | 200 (its results need scripts), 504 and 403 |
| `zefys.staatsbibliothek-berlin.de`, `efimeris.nlg.gr` | `europe.md`: Sources that refuse a script | No answer |
| `ricardo.ch`, `kupujemprodajem.com`, `osta.ee`, `vatera.hu` | `europe.md`: Shops that refuse a script | 403 |
| `mmis.hkpl.gov.hk` | Out of `china-and-korea.md` | No answer. The newer address of the same library, `sls.hkpl.gov.hk`, is in the file |
| `classification.gov.au` | Out of `canada-australia-new-zealand.md` | `media/games-and-web.md` has it |
| `memory.culture.tw`, `tnc.ncl.edu.tw` | `china-and-korea.md`: Hong Kong and Taiwan | The two names have no DNS entry. The first site is now at `tcmb.culture.tw` (200). The file gives the second one as a database of libraries, from the guides of the library of the National Taiwan University |
