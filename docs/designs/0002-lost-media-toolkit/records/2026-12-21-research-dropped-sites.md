# 2026-12-21: research on avenues, the 120 dropped sites

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.
The counts, the order of value, the evidence and the defects are in [the results for the 120 dropped sites](2026-12-21-research-dropped-sites-results.md).

## What I read

- The old skill: each line that names one of the 120 sites.
- The skill: `SKILL.md`, `sources/marketplaces.md`, `sources/libraries-and-records.md`, `sources/file-hosts-and-torrents.md`, `sources/web-search.md`, `media/music-and-audio.md`, `media/print.md`, `media/games-and-web.md`, and parts of the other files.
  A search of all files for each site and for its name.
- One slow request to each site except `network.com`, with the User-Agent `generic-research-client/1.0`, and the title and the text of the answer.
- A second request where the first gave no result for a technical reason, and small calls to the APIs with no key.
- The Lost Media Wiki (LMW) API, `list=exturlusage`: how many articles link to each site, and the text around the link in about 70 articles.
- Seven web searches.
  Then the search budget of the session ended, so some rows say "not known if it moved".

## How to read the table

- The date of each state is 2026-12-21.
  Some sites answer by country.
- "LMW" with a number is the count of pages of the Lost Media Wiki that link to the site.
  Some of these are notice pages, and a link is not always a find.
- "put back": the site gets its own lines in the file. "directory only": the site gets one line in a list. "leave out": the reason says why. "dead": the site or its function is gone, or it gives no service today.
- "In the skill" means that the comparison by domain name put the site in the list in error.

## The 120 sites

### Search engines and web tools

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS1 | `wiby.me` | 200, live; its JSON search gave 12 results for "nickelodeon" | Small hand-made pages in the style of the 1990s web | put back | A separate index of the personal sites that large engines rank low. No key: `wiby.me/json/?q=<words>`. `sources/web-search.md` |
| DS2 | `mojeek.com` | 200, live; `robots.txt` disallows `/search` | A general search with its own crawler | directory only | An independent index. The user opens the search. `sources/web-search.md` |
| DS3 | `metager.org` | 200, live | A meta-search | leave out | Its free tier ended in September 2024 (Wikipedia). |
| DS4 | `dogpile.com` | 200, live | A meta-search | leave out | `lmt search` already asks more than one engine. |
| DS5 | `startpage.com` | 200, but a bot check (Anubis) | Results of Google | leave out | It has no index of its own. |
| DS6 | `indieseek.xyz` | 403 for a script | A small directory of independent sites | leave out | Not read. Wiby has the same purpose and works. |
| DS7 | `yahoo.co.jp` | 403 | Japanese portal | leave out | In `regions/japan.md` by name, with its rule by region. |
| DS8 | `images.google.com` | 200, live | Image search | leave out | The skill gives Google Lens. |
| DS9 | `pinterest.com` | 200, live | Copies of pictures whose first page is gone | directory only | 4 LMW articles. One of them has a still of a lost scene that a searcher found there. `techniques/identifying-media.md` |
| DS10 | `translate.google.com` | 200, live | Translation | leave out | The agent translates by itself. |
| DS11 | `deepl.com` | 200, live | Translation | leave out | The agent translates by itself. |
| DS12 | `archive.is` | 200, but a CAPTCHA | Page captures | leave out | In `sources/web-archives.md` as archive.today. 73 LMW articles link to it, so its row is correct. |
| DS13 | `ghostarchive.org` | 522 (timeout) three times in 12 minutes | Copies of pages and of YouTube videos, with playback | directory only | 16 LMW articles use it. The video finder of the skill asks it, but no row names it. `sources/web-archives.md` |

### Video sites

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS14 | `filmot.com` | 200, live | Captions and metadata of YouTube | leave out | In the skill now, `sources/video-sites.md`. |
| DS15 | `findyoutubevideo.thetechrobo.ca` | 200, live | Finder for deleted videos | leave out | In the skill now, `sources/video-sites.md`. |
| DS16 | `odysee.com` | 200, live | Copies of YouTube channels | leave out | In `sources/video-sites.md` by name. |
| DS17 | `tiktok.com` | 200, live | Short videos | leave out | In `sources/video-sites.md` by name. |
| DS18 | `youku.com` | 200, live | Chinese TV and user uploads | leave out | In `regions/china-and-korea.md` by name. See the defects. |
| DS19 | `douyin.com` | 200, an empty page for a script | Chinese short videos | leave out | No search for a script, and no documented find. |
| DS20 | `kuaishou.com` | 200, only an error in JSON | Chinese short videos | leave out | No search for a script, and no documented find. |
| DS21 | `france.tv` | 200, live | Replay of French public TV | leave out | New programmes mostly. INA, in the skill, holds the old ones. |

### TV and film archives

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS22 | `gdeltproject.org` | 200; its TV API gave a CNN clip of 2015, with no key | Caption search of the TV News Archive: 159 stations, 2009 to 2024-10 | put back | The skill has no search of broadcast captions. *Kid Clones* on LMW has an episode with only GDELT pictures of a channel in Oman. `media/film-and-tv.md` |
| DS23 | `nick.com` | 200, goes to the site of the country | Old game and schedule pages in the Wayback Machine | directory only | 129 captures under `nick.com/tv/schedule`, but mostly the top frame, with a list of shows and no times. The path of the old skill, `/schedule`, has none. `media/film-and-tv.md` |
| DS24 | `cinema.ucla.edu` | 200, live | 170,000 TV programmes, 350,000 films, KTLA news film | put back | The skill has Paley and Vanderbilt, not UCLA. Search in UC Library Search; viewing by appointment. `media/film-and-tv.md` |
| DS25 | `paleycenter.org` | 200, live | TV and radio, on site | leave out | In `media/film-and-tv.md` by name, with no address. 20 LMW articles. |
| DS26 | `tvnews.vanderbilt.edu` | 200, a page of scripts | US network news from 1968 | leave out | In `media/film-and-tv.md` by name, with no address. |
| DS27 | `efgproject.eu` | 200, a project page of 2011 | It only points to the portal | leave out | The portal `europeanfilmgateway.eu` is in `regions/europe.md`. |

### Auctions and shops

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS28 | `auctions.yahoo.co.jp` | 403 | Japanese auctions, live and closed | put back | In the skill by name, but with no address and no search of closed auctions. *Empress Chung* came from here in October 2025. `regions/japan.md` |
| DS29 | `buyee.jp` | 403 | Proxy buyer | leave out | In `regions/japan.md` by name. Its item pages can show a past auction (*The Seven Colors*). |
| DS30 | `fromjapan.co.jp` | 403 | Proxy buyer | leave out | In `regions/japan.md` by name. |
| DS31 | `jauce.com` | 403 | Proxy buyer | leave out | The skill has two proxy buyers. |
| DS32 | `japamart.com` | 200, live | Proxy buyer | leave out | The skill has two proxy buyers. |
| DS33 | `ekkiy.com` | 200, live | One search over the eBay sites of the world | put back | It also translates the words. The skill tells the user to search each country alone. For the user. `sources/marketplaces.md` |
| DS34 | `eworldsearch.com` | 200 with no `www.`; the `www.` name does not resolve | One search over 13 eBay sites | directory only | A second choice after Ekkiy. `sources/marketplaces.md` |
| DS35 | `globalesearch.com` | 200, a page of scripts | One search over the eBay sites | leave out | The same as the two above. |
| DS36 | `ebay.co.uk` | 403 | eBay of the country | leave out | The rule in `sources/marketplaces.md` covers it. 7 LMW articles. |
| DS37 | `ebay.ca` | 403 | eBay of the country | leave out | The same rule. 3 LMW articles. |
| DS38 | `ebay.fr` | 403 | eBay of the country | leave out | The same rule. 2 LMW articles. |
| DS39 | `ebay.it` | 403 | eBay of the country | leave out | The same rule. 1 LMW article. |
| DS40 | `ebay.es` | 403 | eBay of the country | leave out | The same rule. |
| DS41 | `ebay.com.au` | 403 | eBay of the country | leave out | The same rule. |
| DS42 | `auction.co.kr` | 403, a bot check in Korean | Korean open market | directory only | The skill has only Gmarket. Some of its pages copy eBay items (*Big Bag*). `regions/china-and-korea.md` |
| DS43 | `comics.ha.com` | 403 | Animation art and comics | leave out | `ha.com` is in `sources/marketplaces.md`. 9 LMW articles use this sub-domain. |
| DS44 | `invaluable.com` | 200, live; its terms forbid robots | Past lots of many auction houses | put back | It showed cels of a lost Nintendo test animation (*Roses "World of Nintendo"*). Use `site:invaluable.com`. `sources/marketplaces.md` |
| DS45 | `barnebys.com` | 200, live; its `robots.txt` forbids crawling | One search over many auction houses, with results | directory only | For the user, to find small houses. `sources/marketplaces.md` |
| DS46 | `catawiki.com` | 403 | European auctions of collector items | directory only | No European house is in the skill. No documented find. `sources/marketplaces.md` |

### Libraries

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS47 | `kvk.bibliothek.kit.edu` | 200, but a script challenge | One search over many library catalogues, mostly European | put back | WorldCat asks for an account, and the skill has no other union catalogue. For the user. `sources/libraries-and-records.md` |
| DS48 | `discover.libraryhub.jisc.ac.uk` | 403 | Union catalogue of UK research libraries | put back | The skill has no UK library catalogue. The scope is from the old skill, not checked. `sources/libraries-and-records.md` |
| DS49 | `bl.uk` | 200, live | Sound and moving image: UK radio recorded off air since 1963 | put back | The skill has no part of the British Library. Catalogue: `sami.bl.uk`. Some services are off since the 2023 attack. `sources/libraries-and-records.md` |
| DS50 | `rsl.ru` | 200; the catalogue `search.rsl.ru` also 200 | Russian State Library | directory only | The skill has no Russian library for print and listings. `regions/russia-and-cis.md` |
| DS51 | `viaf.org` | 200; a record gave 57 other forms of one name, with no key | Name forms of a person in many languages | put back | The skill gives only the VIAF number through Wikidata. This also helps for a person with no Wikidata item. `sources/wikis.md` |
| DS52 | `lobid.org` | No answer: TLS error, two times | German authority file (GND) | leave out | Wikidata and VIAF give the GND number. Not known if it moved. |
| DS53 | `googleapis.com` | 429 at the first call: daily quota used | Google Books API | leave out | With no key it does not work. The skill has other routes to Google Books. |

### Newspapers

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS54 | `trove.nla.gov.au` | 200, but a bot check (Anubis) | More than 700 Australian papers, *The Women's Weekly* 1933 to 1982, the Australian web archive | put back | 20 LMW articles. The skill has no Australian source. Use `site:trove.nla.gov.au`. `sources/libraries-and-records.md` |
| DS55 | `britishnewspaperarchive.co.uk` | 403; it now goes to `britishnewspaperarchive.com` | UK papers, 1700s to 2000s, paid | put back | 66 LMW articles, the most of the newspaper sources. The skill has no UK newspaper source. `sources/libraries-and-records.md` |
| DS56 | `chroniclingamerica.loc.gov` | 403, goes to `loc.gov` | US papers | leave out | In `sources/libraries-and-records.md`. |
| DS57 | `elephind.com` | 403 | One search over 1,600 US papers of 24 collections | put back | It closed in 2023 and came back in September 2025. It joins the state projects that the skill names one by one. `sources/libraries-and-records.md` |
| DS58 | `proquest.com` | 302, a loop of redirects | Paid newspaper and trade databases | directory only | Free through many libraries, so it is a step of the user. 4 LMW articles. `sources/libraries-and-records.md` |
| DS59 | `accessworldnews.com` | No answer: the certificate is out of date | Paid full text of modern papers (NewsBank) | directory only | Name the service, not this address. Chronicling America ends in 1963. `sources/libraries-and-records.md` |
| DS60 | `genealogybank.com` | 200, live | Paid US papers | leave out | Newspapers.com has the same function. |
| DS61 | `shsmo.org` | 200, live | Missouri papers | leave out | The rule on state projects covers it. |

### Books, magazines and print

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS62 | `gutenberg.org` | 200, live | Public domain books | leave out | Not lost, and an agent knows it. |
| DS63 | `standardebooks.org` | 200, live | Public domain books | leave out | Not lost, and an agent knows it. |
| DS64 | `abebooks.com` | 200, live | Second-hand books | leave out | viaLibri and BookFinder in `media/print.md` search many sellers. |
| DS65 | `alibris.com` | 403 | Second-hand books | leave out | The same reason. |
| DS66 | `biblio.com` | 403 | Second-hand books | leave out | The same reason. |
| DS67 | `rarebookhub.com` | 200, a page of scripts | Prices of rare books | leave out | It gives prices, not media. |
| DS68 | `ebsco.com` | 200, a company page | Paid magazine databases | leave out | A page for libraries, with no public search. |

### Music

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS69 | `soundcloud.com` | 200, live; `robots.txt` closes user pages to AI readers | Uploads of artists and fans | put back | 71 LMW articles. *Living It Sheraton* and the Seth Green audio of *Mars Needs Moms* came out here. Use `site:soundcloud.com`. `media/music-and-audio.md` |
| DS70 | `bandcamp.com` | 200, live; `robots.txt` disallows `/search` | Self-released music and late releases of lost music | put back | 26 LMW articles. *Fire Hazard* and *Weird Herald* came out here. Use `site:bandcamp.com`. `media/music-and-audio.md` |
| DS71 | `genius.com` | 403 | Lyrics, with pages for unreleased songs | directory only | 23 LMW articles. A page can prove a title or a line of a lost song. `media/music-and-audio.md` |
| DS72 | `acoustid.org` | 200; the API answers, and needs a free application key | Identifies a recording from its fingerprint | directory only | Useful for a full file with no tags. Linked to MusicBrainz. `media/music-and-audio.md` |
| DS73 | `cdandlp.com` | 403 | French and European record market | directory only | 1 LMW article (*The Fire Within*). The old skill says that it has audio excerpts: not checked. `media/music-and-audio.md` |
| DS74 | `e.snmc.io` | 200, a notice | The picture server of RateYourMusic | leave out | RateYourMusic is in `media/music-and-audio.md`. |
| DS75 | `vocaloidlyrics.fandom.com` | 410 Gone from its API | Vocaloid lyrics | dead | Not known if it moved. VocaDB is in the skill. |
| DS76 | `azlyrics.com` | 200, live | Lyrics | leave out | A web search of the line finds it. |
| DS77 | `musixmatch.com` | 200, now a page for companies | Lyrics | leave out | The same reason. |
| DS78 | `tunebat.com` | 200, live | Key and speed of known songs | leave out | Only for songs that have a name already. |
| DS79 | `songbpm.com` | 200, live | Speed of known songs | leave out | The same reason. |

### Games

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS80 | `adb.arcadeitalia.net` | 200; its API gave the data of Pac-Man, with no key | Arcade games: history, flyers, pictures, clones | put back | The skill has no arcade database, and MobyGames refuses scripts. `media/games-and-web.md` |
| DS81 | `igdb.com` | 403 | Game data | leave out | MobyGames is in the skill, and the API needs an account. |
| DS82 | `screenscraper.fr` | 200, live; its API needs a developer account (403) | Covers and videos for front ends | leave out | It holds known games only. |

### Torrents, FTP and files

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS83 | `academictorrents.com` | 200; the full list is public as `database.xml` (3,709 items) | Datasets: Reddit by subreddit to 2025-12, GeoCities, RARBG and MagnetDB lists | put back | A second route when Arctic Shift fails, and lists of names of old torrents. `sources/file-hosts-and-torrents.md` |
| DS84 | `solidtorrents.to` | 200, now `bitsearch.eu`; a test search gave 100 results | A torrent search over the DHT | directory only | It answers a script, but BT4G and Filemood refuse. Risk: hostile advertisements. `sources/file-hosts-and-torrents.md` |
| DS85 | `1337x.to` | 403 | Torrents | leave out | A general piracy tracker that refuses scripts. |
| DS86 | `snowfl.com` | 200, a page of scripts | Torrent meta-search | leave out | It has no index of its own. |
| DS87 | `xtorx.com` | 200, live | Links to other torrent searches | leave out | It has no index of its own. |
| DS88 | `torrends.to` | 200, live | List of torrent sites, with proxies | leave out | It sends users to unblocking proxies, which the skill rejects. |
| DS89 | `filesearching.com` | 200; it states 14,873,057 files | Search of file names on FTP servers | put back | A third FTP index. `robots.txt` closes the search to scripts, so give the link to the user. The age of the index is not known. `sources/file-hosts-and-torrents.md` |
| DS90 | `freewareweb.com` | 200, live; its FTP search form is still there | Freeware, and an old FTP search | leave out | The search was not tested. No sign that its index is alive. |
| DS91 | `dropbox.com` | 200, live | Shared files | put back | 18 LMW articles; finds such as *The Honeyrods* and *White Sessions* are there. The table of file hosts does not have it. `sources/file-hosts-and-torrents.md` |
| DS92 | `sourceforge.net` | 403 | Open source programs and lists | leave out | An agent knows it. LMW uses it for emulators. |

### Forums, chat and social directories

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS93 | `tapatalk.com` | 403 | Small forums, also those of Yuku, which it moved in July 2017 | directory only | 17 LMW articles, for example a horror film board. The skill names it only for a dub forum. `sources/forums-and-old-web.md` |
| DS94 | `twitter.com` | 200, goes to `x.com` | Old posts | directory only | More than 288 LMW pages. The archive has the old name: 411 captures under one test account. The skill gives only `site:x.com`. `sources/forums-and-old-web.md` |
| DS95 | `disboard.org` | 200, live; the search page answers | Search of public Discord servers | put back | The skill says "the user joins and asks", but not how to find a server. `sources/forums-and-old-web.md` |
| DS96 | `top.gg` | 403 | Discord bots and servers | leave out | Disboard is sufficient. |
| DS97 | `discord.me` | 200, live | Discord servers | leave out | Disboard is sufficient. |
| DS98 | `discadia.com` | 200, only a cookie check | Discord servers | leave out | Disboard is sufficient. |
| DS99 | `tgstat.com` | 403 | Catalogue of Telegram channels | put back | The skill reads a channel, but it has no way to find one. For the user. `sources/forums-and-old-web.md` |
| DS100 | `xtea.io` | 200, but a personal blog | It was a Telegram search | dead | The search is gone. A post of 2020 tells how the author made it. |
| DS101 | `anvaka.github.io` | 200, live | Map of related subreddits | directory only | It finds small subreddits near a known one. For the user, in a browser. `sources/lost-media-community.md` |
| DS102 | `findaforum.net` | 503 at both addresses | Directory of forums | dead | No service today. Not known if it moved. |
| DS103 | `xenforo.com` | 403 | A forum thread with a list of large forums | leave out | The skill finds forums by their software. |
| DS104 | `netsplit.de` | 200, but empty for a script | Index of IRC channels | leave out | It lists live channels, not old talk. |
| DS105 | `irchelp.org` | 200, live | Help for IRC | leave out | It holds no media talk. |

### Mailing lists

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS106 | `mail-archive.com` | 200; it states 197,028,784 posts; a search for "lost film" gave posts to 2025 | Search over many lists, also on film | put back | The skill has only the addresses of single lists. Its `robots.txt` allows readers. `sources/forums-and-old-web.md` |
| DS107 | `marc.info` | 200, live; `robots.txt` disallows unnamed readers | Lists on software | leave out | Its list names show almost no media. |

### Wikis and Wikipedia

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS108 | `bulbapedia.bulbagarden.net` | 200; the API works, 66,607 articles | *Pokémon* in all media | directory only | 19 LMW articles. It is not on Fandom, so the Fandom rule does not find it. `sources/wikis.md` |
| DS109 | `mariowiki.com` | 200; 36,731 articles; `robots.txt` disallows its API | *Mario* in all media | directory only | 38 LMW articles. Also not on Fandom. `sources/wikis.md` |
| DS110 | `memory-alpha.fandom.com` | 200; the API works | *Star Trek* | leave out | The Fandom section covers the method. |
| DS111 | `starwars.fandom.com` | 200; the API works | *Star Wars* | leave out | The Fandom section covers the method. 5 LMW articles. |
| DS112 | `ja.wikipedia.org` | 429 at the first call | Japanese Wikipedia | leave out | In `sources/wikis.md` (change `en`) and `regions/japan.md`. |
| DS113 | `de.wikipedia.org` | 200; a search works | German Wikipedia | leave out | In `sources/wikis.md` (change `en`). |
| DS114 | `ru.wikipedia.org` | 200; a search works | Russian Wikipedia | leave out | In `sources/wikis.md` (change `en`). |

### Identification

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS115 | `iqdb.org` | 200, but its search needs scripts and cookies | Search of drawn art over many image boards | directory only | A second index after SauceNAO. Some of its boards hold adult pictures. `techniques/identifying-media.md` |
| DS116 | `exif.regex.info` | 404, and the home page gives "unknown host" | Photo data in the browser | dead | The skill reads EXIF data with Pillow. |
| DS117 | `synchron-forum.com` | The name does not resolve, with and without `www.` | German board to name dub voices | dead | Not known if it moved. The Synchronkartei home page has no link to a forum. |

### Examples, not sources

| ID | Site | State | What it gives | Mark | Reason, and the file |
| --- | --- | --- | --- | --- | --- |
| DS118 | `jamesharlow.com` | 404, an unused Wix address | Nothing | leave out | An example, not a source. |
| DS119 | `network.com` | Not requested | Nothing | leave out | An example, not a source. |
| DS120 | `wikiname.fandom.com` | 200, goes to an unrelated wiki | Nothing | leave out | An example, not a source. |
