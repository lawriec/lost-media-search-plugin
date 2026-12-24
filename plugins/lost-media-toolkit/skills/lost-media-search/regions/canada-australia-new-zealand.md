# Canada, Australia, New Zealand and the Pacific

This file gives the broadcast logs, the archives, the listings and the collectors for media from Canada, Australia, New Zealand and the Pacific.

- Start here
- Canada: the logs of the CRTC
- Canada: certified programmes and dubs
- Canada: archives
- Canada: listings, stations and communities
- Australia: archives
- Australia: listings and communities
- New Zealand: archives
- New Zealand: listings and communities
- The Pacific
- Newspaper scans at Google
- Shops

Each address answered a script in 2026-12, if its entry does not say something else.

## Start here

| Media | First step |
| --- | --- |
| Canadian TV, commercials and bumpers from 1999-08 on | The logs of the CRTC |
| An English or French dub made in Canada, or a Canadian series from 1960 on | The list of certified programmes |
| Older Canadian TV | The newspaper listings, then Library and Archives Canada and the provincial archive |
| Australian TV | The listings, then the two national archives and ACMI |
| New Zealand TV and radio | Ngā Taonga, through the API of DigitalNZ |

For a web search, use `lmt search` with no region first.
Then add `--region ca`, `--region au` or `--region nz`, which prefers pages of the country.

## Canada: the logs of the CRTC

Each TV station and channel of Canada files a log with the CRTC, the regulator, each month.
A log gives each programme, commercial, promo and bumper, with its time to the second.
Use it to prove a broadcast or to count the episodes that aired.
It also gives the first and the last broadcast, and who paid for a commercial.

| Years | Where | Form |
| --- | --- | --- |
| 1999-08 to 2015-12 | The Internet Archive item `crtc-logs` | One ZIP for each year, with one small ZIP for each channel and month |
| 2000-02 to 2015-11, YTV only | The Internet Archive item `ytv-CRTC-Logs` | One text file of about 4 MB for each month, or two for a month |
| 2014-09 to 2018-09 | The open data page of the CRTC | One CSV of almost 1 GB for each month, with all channels |
| 2018-01 on, about two months behind | The same page | One ZIP of 75 to 100 MB for each month, with one text file for each channel |

The open data page is `https://open.canada.ca/data/en/dataset/800106c1-0b08-401e-8be2-ac45d62e662e`.
Tell the user the size before you download a month from it.

### Read one month of one channel, 1999 to 2015

1. Find the file in the list of the year, here YTV in 2006-03:

   ```bash
   curl -sL -A "lost-media-toolkit" "https://archive.org/download/crtc-logs/2006.zip/" | grep -o '200603%2F[^"]*' | grep -i "ytv"
   ```

2. Download only that file, and write the useful columns to a text file:

   ```bash
   curl -sL -A "lost-media-toolkit" "https://archive.org/download/crtc-logs/2006.zip/200603%2FYTV_0603_YTV_0603.zip" -o files/ytv-200603.zip
   unzip -p files/ytv-200603.zip | tr -d '\000\r' | LC_ALL=C awk '{print substr($0,10,6), substr($0,16,6), substr($0,28,6), substr($0,1,3), substr($0,34,100), substr($0,146,6)}' > files/ytv-200603.txt
   ```

3. Search in the text file, for example `grep -i "mischief city" files/ytv-200603.txt`.

The columns are the date, the start, the duration, the line type, the title with the episode title, and the production number.

- **The folders of the item, such as `2006/200603`.**
  Trap: they stop at 100 files for each month, so use the list of the ZIP file.
- **2015-12 is not complete.**
  For a channel that is not there, use the CSV of the month from the open data page.
- **No file with the name of the channel.**
  The name can be a call sign (`CBLT`), a short name (`FAMCH`, `TLTOON`) or a name with no channel (`Nov99.zip`).
  A channel can also have two files for one month, so read both.
- **The date is the day of the broadcast, from 06:00 to 05:59.**
  A line at 00:30 with the date `060301` aired on 2 March.
- **The end and the duration.**
  Some older logs, such as those of 1999 and 2003, give only a start and a duration for commercials and promos.

### Read a month from the open data page

From 2018-01, the ZIP holds one file for each channel, and each column is three places later:

```bash
curl -L -A "lost-media-toolkit" "https://applications.crtc.gc.ca/OpenData/Television%20Logs/STAR2/2026/2026-10.zip" -o files/logs-2026-10.zip
unzip -p files/logs-2026-10.zip '*CBLT*' | tr -d '\000\r' | LC_ALL=C awk '{print substr($0,13,6), substr($0,19,6), substr($0,31,6), substr($0,2,3), substr($0,37,100), substr($0,149,6)}'
```

For 2016-01 to 2017-12, only the CSV exists.
Find the number of the channel in `LogIdentifier.csv`, in `https://applications.crtc.gc.ca/OpenData/Television%20Logs/ReferenceTables/ReferenceTables.zip`, then filter by it, here 3894 for YTV:

```bash
curl -L -C - -A "lost-media-toolkit" "https://applications.crtc.gc.ca/OpenData/Television%20Logs/BroadcastLogs_2016_Q1_M1.csv" -o files/logs-2016-01.csv
tr '\r' '\n' < files/logs-2016-01.csv | LC_ALL=C awk -F'|' '$2 == 3894 {print $3, $21, $16, $13, $20, $22, $19}'
```

- The download can take 15 minutes.
- In the CSV, the line type is a number.
  19 is `PGR`, 3 is `COM`, 20 is `PRC`, 21 is `PRO`, 7 is `ID` and 8 is `INT`.
- **Some files are UTF-16.**
  A `grep` on the raw file finds nothing, so keep the `tr -d '\000\r'`.
- **A channel is not in the ZIP.**
  Its log is possibly late, as for YTV in the ZIP of 2026-10, so try again some weeks later.
- **A TLS error from `applications.crtc.gc.ca`.**
  The server drops some connections, so wait a minute and try one time more.

### The line types

| Type | Meaning |
| --- | --- |
| `PGR` | A programme. `PFS` is its first segment, and `SEG` is a later segment |
| `PGI` | An infomercial |
| `COM` | A commercial, with the advertiser and often the name of the campaign. `LOC` is a local commercial |
| `SPO` | A sponsor message |
| `PRC` | A promo for a Canadian programme |
| `PRO` | A promo for a programme that is not Canadian, and other promos of the channel |
| `ID` | A station ident, a bumper or a disclaimer |
| `INT` | An interstitial, such as a segment with the host. Later logs do not have it |
| `PSA` | A public service announcement |
| `NRN` | No recognised nationality: often a public service announcement or an interstitial |
| `MVC` | A music video |
| `OFF`, `OFT` | Off the air, planned or from a fault |

- **A count of the broadcasts of a programme**: count the `PGR` and `PFS` lines, and not the `SEG` lines.
- **What a line does not tell.**
  Many `ID` and promo lines have only a general title, such as "YTV BUMPER", or no title.
  Use the exact time to find the segment in a home recording.
- **A number after the title.**
  A number that starts with `C` or `D` is in the list of certified programmes below.
  `A`, `B` and `P` numbers are from other Canadian bodies, such as the tax credit office, and are not in that list.
- **The country, in column 153 of the logs to 2015.**
  1 is Canada, 2 the United States, 3 the United Kingdom, 4 France, and 5 or 7 another country.
- **A dub made in Canada, in column 163 of the logs to 2015.**
  1 is a dub of a programme in English, French or an indigenous language, and 2 is a dub from another language.
  The codes 5, 6 and 7 also name a dub made in Canada.
- **A log that is in no place.**
  The user can ask the CRTC or the broadcaster for the extract of the dates.

## Canada: certified programmes and dubs

- **The list of the CRTC, 1960 to 2021.**
  It gives the exact title, the count of episodes, the run time and the date of a Canadian programme.
  Use it also to date a dub.
  The file has 7 MB, in UTF-16, with a carriage return at the end of each line, so a plain `grep` finds nothing.
  This command finds a title:

  ```bash
  curl -sS -A "lost-media-toolkit" "https://applications.crtc.gc.ca/opendata/canrec/canrec.CSV" | iconv -f UTF-16 -t UTF-8 | tr '\r' '\n' | grep -iE "bush baby|sailor moon"
  ```

  The first fields are the title with its episode numbers, the number, the points, the count of episodes and the category.
  Then come the run time, the credit in percent, and the date.

- **A number that starts with `D`, with a credit of 25, 33 or 50.**
  It is a foreign programme with a dub made in Canada.
  The episode numbers in its title tell how many episodes the dub has, for example "(#66-82)".
  Trap: the date is the date of the certificate, and the first broadcast can be earlier or later.

- **From a log to the list.**
  Search the list for the `C` or `D` number of a log line.
  The title in a log can be shorter than the certified title.

- **Who made it: the certified productions of the tax credit, 1995 on.**
  `https://open.canada.ca/data/en/dataset/43a63c4f-b08e-4c53-99bb-20b90b83c6c0` gives two CSV files with each title and its production companies.
  Use them to find a contact, a pilot, or a series that never aired.
  Trap: the company is often a firm for one series, such as "Zoo Diaries II Inc.".
  Then search for its parent.

## Canada: archives

- **Library and Archives Canada (LAC).**
  It can hold the only copy of a Canadian film or programme.
  Its search, `https://recherche-collection-search.bac-lac.gc.ca/eng/Home/Index`, refuses a script (HTTP 403).
  Trap: the form opens in a browser, but the results show a check for a person (checked 2026-12).
  So give the user the link and the words.
  Give words in English and in French, in "Film, video and sound", with a date in the form `1979-08-17` or `1979-08-*`.
  Note the item number (ISN), and search again for the accession or the fonds of a good result.
  Trap: the search for archives does not have the published videos, which are in the library catalogue Aurora.

- **See an item at LAC in Ottawa.**
  When there is no viewing copy, LAC makes one with no charge in 6 to 10 weeks.
  The user sends a Material Retrieval Request with the title and the ISN.

- **Order a copy from LAC.**
  1. Find the title and the ISN.
  2. Find the owner of the rights, and get a written permission.
  3. The user sends the order form, `https://reproduction.bac-lac.gc.ca/en/`, with the permission.

  LAC copies full items only, as MP4 or MOV, from 16 mm and 35 mm film, VHS and discs.
  It gives a limit of 50 working days.
  `https://www.canada.ca/en/library-archives/services/public/copy/online.html` gives the rules and the prices.
  `canada.ca` often gives a script no answer, so read the page with `lmt archive get`.

- **A provincial archive, for local news and local programmes.**
  Search for `"<call sign>" fonds`, because Canadian catalogues call a collection a "fonds".
  `https://archivescanada.accesstomemory.ca/` searches many archives, but it refuses a script and a browser (checked 2026-12).
  So give the user the link.

- **Saskatchewan.**
  The Provincial Archives hold several thousand news items of CFQC Saskatoon, CKCK Regina and CBKT Regina, 1956 to 1979.
  `https://www.saskarchives.com/collection/other-types-records` tells what they hold.
  Their catalogue, `https://search.saskarchives.com/`, refuses a script (HTTP 403) and is not complete, so the user asks the reference service.

- **British Columbia**: search the web for `"CHEK TV fonds"`.
  MemoryBC and the catalogue of the BC Archives do not open for a script.

- **La Cinémathèque québécoise, for Quebec.**
  It holds 40,000 films and videos, 30,000 TV programmes, and 23,000 scripts and production papers: `https://www.cinematheque.qc.ca/fr/collections/`.
  Its catalogue is `https://cq-ais.axiellhosting.com/search/simple`.
  The Médiathèque Guy-L.-Coté answers questions at `mediatheque@cinematheque.qc.ca`.

- **The National Film Board of Canada (NFB)**: `https://www.nfb.ca/search/?q=<words>` searches its films, and many of them are free to watch.
  Trap: its results load with scripts, so use a browser.

- **Inuit films and TV**: IsumaTV, `https://www.isuma.tv/`, which gave HTTP 504 in 2026-12, so read it in a web archive.

- **Vancouver**: the City of Vancouver Archives, `https://searcharchives.vancouver.ca/`, refuse a script (HTTP 403), so use a browser.

- **CBC**: `https://www.cbc.ca/archives` shows selected clips, and not a catalogue.
  So an empty result there does not prove that a programme is lost.

## Canada: listings, stations and communities

- **CBC Times**: `https://www.worldradiohistory.com/CBC-Times.htm`, the weekly guide of CBC radio and TV, Prairie edition from 1948.
  Trap: many issues are missing.
- **La Semaine à Radio-Canada**: `https://www.worldradiohistory.com/CBC-La-Semaine-A-Radio-Canada.htm`, the weekly guide of the French service, 257 issues from 1950 on.
- **The TV supplements of *La Presse*, Montreal.**
  *Télé-Presse* and *Télé Plus* give the French channels of each day.
  Search the web for `La Presse "Télé Plus" <date> numerique.banq.qc.ca`, because each issue has its own page at BAnQ, such as `https://numerique.banq.qc.ca/patrimoine/details/52327/2187684`.
  Trap: BAnQ sometimes gives a script a browser check, and some pages of the supplements are missing.
- **Old home pages of YTV**: `lmt archive list ytv.com --from 1996 --to 1999` lists captures from 1997-04 on, which show what the channel aired.
- **The history and the owners of a station.**
  The History of Canadian Broadcasting has a page for each station and for many programmes.
  York University holds it now, at `https://broadcasting-history.apps01.yorku.ca/`.
  It gave a browser the text "Service Temporarily Unavailable" (checked 2026-12-24).
  So list its old pages with `lmt archive list broadcasting-history.ca --match domain --collapse urlkey`.
- **Retrontario, a collector of Ontario TV.**
  It has station recordings, commercials and idents at `https://retrontario.com/` and `https://www.youtube.com/user/retrontario`.
  Its list `https://retrontario.com/most-wanted/` names items that also a specialist did not find, so an item there is much searched.
- **Quebec**: r/lostmediaQC, a small subreddit in French.
- **French terms of Quebec**: `télé-horaire` (TV listing), `émission jeunesse` (children's programme), `annonce` (commercial), `médias perdus` (lost media).

## Australia: archives

Two national archives hold TV, and their holdings are different.
So an empty result in one does not end the search.

- **The National Film and Sound Archive (NFSA).**
  It holds films, TV, radio, commercials and records.
  Its site and its catalogue refuse a script (HTTP 403).
  Search the web with `site:nfsa.gov.au`, or open the catalogue, `https://pro.nfsa.gov.au/collection_search/new`, in a browser.

- **The National Archives of Australia.**
  It holds tapes and files of the ABC, of SBS and of government bodies.
  Its catalogue, RecordSearch, refuses a script (HTTP 403), so open `https://recordsearch.naa.gov.au/` in a browser.

- **The files of the film censor, at the National Archives of Australia.**
  Use them for a foreign programme or film that Australia bought.
  The censor kept records and also some of the film pieces that it cut, so a cut scene can survive when the episode does not.
  Search RecordSearch for the title, and for the censorship board with the year.

- **ACMI, the museum of the screen in Melbourne.**
  Its open API needs no key, and gives films, TV, commercials and games:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://api.acmi.net.au/search/" --data-urlencode "query=television commercial" | jq -r '.count, (.results[] | "\(.id) | \(.title) | \(.headline_credit)")'
  ```

  `https://api.acmi.net.au/works/<id>/` gives the description, and `holdings` names the carrier, such as "VHS; Access Print".
  Trap: the search matches each word alone, so read the titles and not the count.

## Australia: listings and communities

- **Trove, the newspapers and magazines of the National Library.**
  For the TV era, use *The Canberra Times* (1926 to 1995) and *The Australian Women's Weekly* (1933 to 1982).
  Trove gives a script a bot check.
  Search with `lmt search '<title> television' --site trove.nla.gov.au --region au`, and read a page with `lmt archive get`.
  For a full search, open `https://trove.nla.gov.au/search?keyword=<words>` in a browser.
  Its API, version 3, needs a free key of the user.

- **The Sydney Morning Herald and The Age**: see the newspaper scans at Google below.

- **Television.AU**: `https://televisionau.com/classic-tv-guides` has typed listings of selected days from 1956 on, by state, with the first weeks of new stations.
  `https://televisionau.com/?s=<title>` searches the site, which also has articles on programmes that never aired.
  Trap: the listings are the plan, and not the broadcast.

- **Scans of the magazine *TV Week***: the Internet Archive has issues of the Brisbane edition from the late 1970s and early 1980s.

  ```bash
  uvx --from internetarchive ia search 'title:"TV Week" AND title:(Brisbane OR Melbourne OR Sydney)' -f title
  ```

- **Repeats of British series.**
  Australia repeated many British series, so its listings can give the episode titles and the count of episodes that it bought.

- **Lost Australian media, by category**: `Category:Lost Australia` and `Category:Lost Australia Media` on the Lost Media Archive, with `lmt wiki category`.
  The same wiki has `Category:Lost Canada`.

## New Zealand: archives

- **Ngā Taonga Sound & Vision, the national archive of film, TV and radio.**
  It holds the TVNZ archive, Māori broadcasts, commercials, radio, and the TV3 news of 1989 to 2024.
  An item page gives the episode title, the broadcast date, the duration and the credits, also when the video is not online: `https://www.ngataonga.org.nz/search-use-collection/search/F52438/`.
  Trap: its own search runs in a browser and gives a script no results.
  So search with DigitalNZ or with `site:ngataonga.org.nz`.

- **DigitalNZ, one search over the archives of New Zealand.**
  Its official API gives the items of Ngā Taonga and NZ On Screen with their addresses:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://api.digitalnz.org/records.json" --data-urlencode "text=tv commercial" --data-urlencode "and[content_partner][]=Ngā Taonga Sound & Vision" --data-urlencode "per_page=50" | jq -r '.search.result_count, (.search.results[] | "\(.title) | \(.landing_url)")'
  ```

  Remove the line of the partner to search all of them.
  Trap: with no key, it can refuse requests after some calls (HTTP 403), so wait some seconds between them.
  Its newspapers stop in the 1940s, so do not use it for TV listings.

- **See or copy an item of Ngā Taonga.**
  The user sends the form `https://www.ngataonga.org.nz/search-use-collection/make-a-request/`, which can need the permission of the owner and a fee.
  The viewing service in Wellington is closed from 2026-12-21, and a temporary place is planned for early 2027: `https://www.ngataonga.org.nz/search-use-collection/visit-in-person/`.

- **NZ On Screen**: `https://www.nzonscreen.com/` shows free titles, with credits and background.
  Trap: its search page gives a script the same page for each word, so search with DigitalNZ.

- **The Chapman Archive, University of Auckland.**
  It holds full New Zealand TV and radio programmes that a professor recorded from the air, with election nights from 1966 on.
  Only its university has access online.
  Schools and universities of New Zealand with a Screenrights licence can ask for a programme: `https://collections.library.auckland.ac.nz/tv-radio/about`.

## New Zealand: listings and communities

- **Papers Past, the newspapers and magazines of the National Library.**
  For the TV era, use *The Press* of Christchurch, to 1995.
  The *New Zealand Listener*, from 1939 to at least 1965, had the radio and TV schedules.
  The site gives a script a challenge page with status 200.
  Search the web with `site:paperspast.natlib.govt.nz`, read a page with `lmt archive get`, or use a browser.
  The address of a day is `https://paperspast.natlib.govt.nz/newspapers/press/1983/06/01`.
- **KiwiTV, a private site on New Zealand TV.**
  It has a page for each programme and person: `https://www.kiwitv.org.nz/`.
  Listings of selected days from 1960 to 1997 are at `https://www.kiwitv.org.nz/history-mainmenu-50/listings-from-thought-the-years`.
  `https://www.kiwitv.org.nz/faqs-mainmenu-44/423-new-zealands-qlostq-tv-shows` names series that are mostly missing, such as *Pukemanu*, *Alpha Plan* and *Happen Inn*.
- **Where the old programmes survive.**
  Look for home recordings from 1975 on, also on Betamax, and for programmes that were made on film.

## The Pacific

Many Pacific recordings are in archives of other countries.

- **Digital Pasifik**: `https://digitalpasifik.org/search?search_term=<words>` searches collections of many countries, with filters for the island, the type and "Online".
  Trap: another name for the parameter gives all the items and no error.
- **American Samoa.**
  The American Archive of Public Broadcasting holds more than 6,000 tapes of the station KVZK.
  Its page `https://americanarchive.org/participating-orgs/NCSG55132` answers a script.
  The collection page, `https://americanarchive.org/special_collections/kvzk-collection`, gives a script and a browser a check for a person (checked 2026-12).
  So give the user the link.
- **Tuvalu**: the University of Auckland has the catalogue "Tuvalu Media Corporation recordings", at `https://archives.library.auckland.ac.nz/resources/tuvalu_media_corporation_recordings`.
  It gave HTTP 502 in 2026-12, so try it again later.
  The Archive of Māori and Pacific Sound of the same university is a contact for the recordings.
- **Programmes about the Pacific made in New Zealand**: search for the series *Tagata Pasifika* and the island on Digital Pasifik.

## Newspaper scans at Google

The Google News Archive has long runs of these papers from the TV era.
Open a paper with `https://news.google.com/newspapers?nid=<nid>`.
The file about libraries and records tells how to open an issue by its date.

| Paper | `nid` | Last year |
| --- | --- | --- |
| The Montreal Gazette | `Fr8DH2VBP9sC` | 2006 |
| Le Devoir, Montreal | `Qh5Z_vBjo80C` | 1998 |
| Ottawa Citizen | `QBJtjoHflPwC` | 1990 |
| The Phoenix, Saskatoon | `3eDEwZmXtlkC` | 1988 |
| The Leader-Post, Regina | `w9EjUEod0xMC` | 1987 |
| The Calgary Herald | `Hx6RvaqUy9IC` | 1987 |
| The Vancouver Sun | `ifIdVpG6JtcC` | 1987 |
| Edmonton Journal | `gYAb_yFic6IC` | 1986 |
| The Windsor Star | `SAguW2jnL4UC` | 1986 |
| The Sydney Morning Herald | `lL5f5cZgq8MC` | 1989 |
| The Age, Melbourne | `MDQ-9Oe3GGUC` | 1989 |

## Shops

- **Canada**: Kijiji, `https://www.kijiji.ca/b-canada/vhs/k0l0`, which answers a script (checked 2026-12).
- **New Zealand**: Trade Me, `https://www.trademe.co.nz/a/search?search_string=vhs`.
  The page needs scripts, so use a browser.
- **Australia**: Gumtree, `https://www.gumtree.com.au/s-vhs/k0`.
  It refuses a script and a browser (HTTP 403, checked 2026-12).
  So give the user the link.
