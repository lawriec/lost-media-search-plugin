# 2026-12-23: research on direct routes to the engines of SearXNG

A research report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format, the place and the name of one network, and one path of a temporary folder.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Direct routes in place of the engines of SearXNG

Date of each test and each page: 2026-12-23, unless a line tells another date.
The computer was on a VPN.
The User-Agent of each test was `lost-media-toolkit`.
No test used a key or an account.

### The result in short

1. Most engines that answered in the survey also answer a plain `curl` line with no key.
   SearXNG is not necessary for them.
2. The torrent indexes need no SearXNG.
   The Pirate Bay (`apibay.org`), BT4G (RSS), Bitsearch and Nyaa (RSS) gave the info hash of each result.
3. Entries in the skill are sufficient.
   I see no evidence yet for a new command of `lmt`.
4. The largest real loss is Yandex with its operators, and the search of many indexes in one call.
   Naver is no loss: its page for the cafes answers.
5. Four statements of the present skill are wrong or incomplete today.
   See "Corrections for the present skill".

### How to read the tables

- "Survey" is `docs/designs/0002-lost-media-toolkit/records/2026-12-22-survey-search-engines.md`.
- "Never answered" means: it gave no result in the survey.
  As you asked, I did not look for a replacement.
- "Uses" gives the files of the skill, and the count of lines that depend on `lmt search` for the engine.
  A line with a general `--region` or `--category` counts for each engine of that group.
- The commands below are short forms.
  `UA` stands for `-A "lost-media-toolkit"`.
  `<q>` is the query in URL form.
- Each address was tested.
  The `jq` and `grep` parts ran on the saved answers, and not as one full line with `curl`.

The skill names few of these engines.
All lines with `--category`, `--engines` or `--region` in the skill text:

| File | Lines |
| --- | --- |
| `sources/web-search.md` | 14 |
| `regions/russia-and-cis.md` | 7 |
| `regions/china-and-korea.md` | 5 |
| `sources/file-hosts-and-torrents.md`, `regions/japan.md`, `regions/europe.md`, `regions/canada-australia-new-zealand.md`, `regions/middle-east-and-africa.md` | 2 each |
| `sources/video-sites.md`, `regions/latin-america.md`, `regions/south-and-southeast-asia.md`, `regions/uk-and-ireland.md` | 1 each |

### 1. The tables

#### Group 1: torrent indexes

Uses of the group: `sources/file-hosts-and-torrents.md` line 182 (`--category files`), and one line of text in `sources/web-search.md`.
The skill already has direct entries for Filemood, BT4G and Nyaa.

| Engine | Direct route | Test today | Hash or magnet | Key | Recommendation |
| --- | --- | --- | --- | --- | --- |
| `piratebay` | `https://apibay.org/q.php?q=<q>&cat=0` | 200, JSON. `Doctor Who`: 100 results. `Doctor Who 1967`: 15 | Info hash | No | Entry |
| `bt4g` | `https://bt4gprx.com/search?q=<q>&page=rss` | 200, RSS. `Doctor Who`: 15. `nickelodeon pinwheel`: 2 | Magnet and hash | No | Entry. Replace the present one, which says that BT4G refuses a script |
| `nyaa` | `https://nyaa.si/?page=rss&q=<q>` | 200, RSS. `Doraemon`: 75 | Hash, and the address of the `.torrent` file | No | Entry (the skill has it) |
| `kickass` | `https://kickasstorrents.to/usearch/<q>/1/` | First request: 200, 20 results, after 19 s. Second request: no answer in 30 s | No magnet in the list. Not tested on the page of a result | No | Accept the loss |
| `1337x`, `btdigg`, `tokyotoshokan`, `findfiles` | | Never answered | | | Accept the loss |
| `wikicommons.files` | See `wikicommons.audio` in group 2 | | It is no torrent index | No | Entry |

More indexes that are not in the present search, or that are off there:

| Index | Direct route | Test today | Hash or magnet | Recommendation |
| --- | --- | --- | --- | --- |
| Bitsearch (the new site of `solidtorrents`) | `https://bitsearch.eu/search?q=<q>` | 200, HTML. `Doctor Who 1967`: 20 of 22 results on the page. `nickelodeon pinwheel`: 0 | Magnet | Entry |
| Filemood | `https://filemood.com/result?q=<q>` | 200, HTML. `pinwheel nickelodeon`: about 7 files. The second request, some minutes later: 429 | Hash in the address of each result | Keep the entry. One request, then give the user the link |
| Knaben, an index of other indexes | v1: `POST https://api.knaben.org/v1`. v2: `GET https://api.knaben.org/v2/search?q=<q>&dead` | v1: 200, JSON. `Doctor Who 1967`: 13. `Doraemon 1979`: 74 (66 from Nyaa, 8 from The Pirate Bay). v2: read, not tested | Hash and magnet | A candidate, not now. See below |
| Torrents-CSV | `https://torrents-csv.com/service/search?q=<q>&size=100` | 200, JSON. `Doctor Who 1967`: 6, of which 2 are Doctor Who | Hash | No. It is small, and it finds pages with one word of the query |
| AnimeTosho | `feed.animetosho.org` | The host name does not resolve | | No |

What the indexes gave for the same query, `Doctor Who 1967`:

| Index | Results | Hashes that no other index gave |
| --- | --- | --- |
| The Pirate Bay | 15 | 0 |
| BT4G | 15 (one page) | 7 |
| Bitsearch | 20 (one page) | 8 |
| Knaben | 13 | 0 |
| Torrents-CSV | 6 | 5, but most are other films |
| All | 36 different hashes | |

- So BT4G and Bitsearch add most, and no index replaces the others.
- For the obscure query `nickelodeon pinwheel`, only BT4G (2) and Filemood (about 7 files) gave results.
  The Pirate Bay, Knaben, Bitsearch and Torrents-CSV gave 0.
  Filemood found files inside a collection, among them saved pages about the search for "Clock Man".
  For lost media, the search in file names is thus worth more than one more list of titles.
- Trap of `apibay.org`: with no result it gives one false result with `"id":"0"`, the name `No results returned` and a hash of zeros.
  Filter it: `jq -r '.[] | select(.id != "0") | "\(.info_hash) \(.seeders) \(.size) \(.name)"'`.
- Knaben tells its API users to use v2 (page `https://knaben.org/api/v2/`). v2 has a list of trackers with `rutracker` and `1337x`, and it leaves out a torrent with 0 seeds until you add `dead`.
  If its answers hold Rutracker, it closes a real hole of the skill for Russian media.
  This needs one test.
  My answers of v1 held only The Pirate Bay and Nyaa.

#### Group 2: music

Uses of the group: no command in the skill, and one line of text in `sources/web-search.md`.
`media/music-and-audio.md` (line 141) searches with `site:soundcloud.com` and `site:bandcamp.com`.

| Engine | Direct route | Test today | Key | Recommendation |
| --- | --- | --- | --- | --- |
| `soundcloud` | `yt-dlp --flat-playlist ... "scsearch10:<words>"` | 10 results for `pirate radio 1985`, with title, artist and length (yt-dlp 2026.12.12). The first ones were new songs with the title "Pirate Radio" | No | yt-dlp prefix |
| `mixcloud` | `https://api.mixcloud.com/search/?q=<q>&type=cloudcast` | 200, JSON. `pirate radio 1985`: 14 results. The first five were recordings of radio stations of 1985, such as Radio Nova | No. The page `https://www.mixcloud.com/developers/` says: "Authentication: None to read" | Entry. It is the best new source of this group: recordings of old radio |
| `wikicommons.audio` | `https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=filetype:audio%20<q>&prop=imageinfo&iiprop=url` | 200, JSON, 20 results. The second request (`list=search`, images) gave the status 200 with the error `cirrussearch-too-busy-error` | No | One entry for audio, images and other files (`filetype:audio`, `filetype:bitmap`). Trap: read `error`, because the status stays 200 |
| `bandcamp` | None found | Never answered | | `site:bandcamp.com` |
| `genius` | The API at `https://docs.genius.com/`. Not tested | Never answered | Free key. The page says that an API client belongs to a signed-in account. If all countries can sign up: not found | `site:genius.com`, which the skill has. No key |

#### Group 3: the search inside video sites

Uses of the group: `sources/video-sites.md` line 327, `sources/web-search.md` (one command and two lines of text), `regions/china-and-korea.md` lines 49, 78 and 80, `regions/europe.md` line 94.

| Engine | Direct route | Test today | Key | Recommendation |
| --- | --- | --- | --- | --- |
| `youtube` | `yt-dlp --flat-playlist ... "ytsearch10:<words>"` | 10 results for `Pinwheel Nickelodeon 1980`, all about the subject. Two requests to YouTube | No | yt-dlp prefix (the skill has it) |
| `dailymotion` | `https://api.dailymotion.com/videos?search=<q>&fields=id,title,created_time,duration,url&limit=20` | 200, JSON, 20 results | No | Entry (the skill has it) |
| `odysee` | `https://lighthouse.odysee.tv/search?s=<q>&size=20&from=0&include=channel,title,duration,release_time&mediaType=video` | 200, JSON. `vhs commercials 1988`: 10 of 10 asked, the first six were old commercials. `lost media commercial`: 20, most with no relation | No. No document found, so it can change | Entry. The page of a video is `https://odysee.com/<name>:<claimId>` |
| `sepiasearch` | `https://sepiasearch.org/api/v1/search/videos?search=<q>&count=20` | 200, JSON. 20 of 473 | No | Entry (the skill has it) |
| `bilibili` | `https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword=<q>&page=1` | 200, JSON, 20 results with ID, date, length and uploader | No. No document found | Entry |
| `bilibili`, by yt-dlp | `yt-dlp --flat-playlist "bilisearch5:<words>"` | 5 results, but only numbers: the title is `NA` | No | Do not use it for a search |
| Niconico | `https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search?...` | 200, JSON. 20 of 636 for `CM 1989` | No. Official: `https://site.nicovideo.jp/search-api-docs/snapshot` | Entry (the skill has it) |
| Niconico, by yt-dlp | `nicosearch10:<words>` | 0 results and no error, for `懐かしいCM 1989` | No | Do not use it. It looks like a dead end and is not one |
| `acfun` | `https://www.acfun.cn/search?keyword=<q>` | 200, HTML, 86 different video links (`/v/ac<number>`), with the titles in `content_id...title` | No | Entry. No browser is necessary |
| `iqiyi` | `https://mesh.if.iqiyi.com/portal/lw/search/homePageV3?key=<q>&pageNum=1&pageSize=25` | 200, JSON, 47 videos with title and address. Some addresses lead to Tencent Video | No. No document found | Entry, short |
| `mediathekviewweb` | `https://mediathekviewweb.de/feed?query=<q>` (RSS), or `POST https://mediathekviewweb.de/api/query` | 200. RSS: 23 items. API: 15 of 23 | No | Entry in `regions/europe.md`. It has only programmes that are online now |
| `ina` | `https://www.ina.fr/recherche?q=<q>` | 200, HTML. It says 230 results for `Les Shadoks`, and the page holds 5 links to articles | No | Entry (the table for Europe has the address). Remove the line with `lmt search` |
| `vimeo`, `rumble`, `bitchute` | | Never answered | | `site:` in the web search. Kagi videos can also show them (not tested) |

#### Group 4: engines of a country

Uses of the group: 10 lines with `--region` in `regions/*.md` name no engine and only need a region filter.
`filters.region` of Kagi replaces them.
These lines need an engine of the country: `regions/china-and-korea.md` 48, 49, 78, 80 and 172, `regions/europe.md` 94 and 247, `regions/russia-and-cis.md` 50 and 54, `regions/japan.md` 29, and the list in `sources/web-search.md`.

| Engine | Direct route | Test today | Key | Recommendation |
| --- | --- | --- | --- | --- |
| `naver` | Cafes: `https://search.naver.com/search.naver?ssc=tab.cafe.all&query=<q>`. Blogs: `ssc=tab.blog.all` | Cafes: 200, 30 posts for `로스트미디어`. Blogs: the address comes from the page itself, not tested | No | Entry |
| `naver`, API | `https://naverapihub.apigw.ntruss.com/search/v1/blog` | Not tested, because it needs a key | See below | No key |
| Kakao / Daum API | `https://dapi.kakao.com/v2/search/web`, also `cafe` and `blog` | Not tested, because it needs a key | See below | Optional, later |
| `360search` | `curl -sL -b '' UA "https://www.so.com/s?q=<q>"` | 200, HTML. 5 pages for `失传媒体` in `data-mdurl`. With no cookies, the site sends a 302 to the same address | No | Entry |
| `quark` | `https://quark.sm.cn/s?q=<q>&layout=html&page=1` | 200, HTML with JSON. The answers go with the query, but most addresses are redirects of `page.sm.cn` | No | Accept the loss. 360 Search gives real addresses |
| `seznam` | `https://search.seznam.cz/?q=<q>&noredirect=1` | 200, HTML, two of two requests. 7 sites for `O parádivé Sally` | No | Entry |
| `yandex` | `https://yandex.com/search/site/?text=<q>&searchid=3131712&web=1&frame=1&tmpl_version=releases&lang=ru` | 200, HTML. Good forum threads for `помогите вспомнить передачу`. `date:<20120101` gave another list, with 301 answers | No | Your decision. See below |
| Yandex Video | `https://yandex.ru/video/search?text=<q>` | 200. The line of the skill finds 22 videos | No | Entry (the skill has it) |
| `pixiv` | `https://www.pixiv.net/ajax/search/illustrations/<q>?word=<q>&order=date_d&mode=all&p=1&s_mode=s_tag_full` | 200, JSON. 60 of 557 | No. No document found | Entry in `regions/japan.md` |
| `baidu`, `sogou`, `fastbot`, `reloado`, `yandex music` | | Never answered | | Accept the loss. For Baidu, the skill already gives the user the link |

**The Yandex address.**
It is the site search of Yandex with the number `3131712`, which SearXNG has in its code.
I did not find who owns the number.
It is the same kind of loan as the Google engine that ends on 2027-01-01, so it can stop with no notice.
The usual search page gives a script a captcha, as the skill tells (not tested again).
The official Yandex Search API needs a billing account.
Its documents (`aistudio.yandex.ru`) sent me to a captcha, so I have no first-hand facts.
A third-party page (`https://systemslab.su/en/papers/poisk-dlya-claude-code-v-rossii/`) gives 488 rubles for 1,000 requests, with no free limit and with Russian billing.
If a person outside Russia can pay: not found.

**The Naver API.**

- The old portal gives no new key since 2026-07-31, and old keys stop on 2027-06-30 (blog `https://www.minibiz.kr/2026/09/api-hub-api.html`; the second date also in `https://keywordcockpit.com/naver-api-hub-migration/`).
- The new place is NAVER API HUB in NAVER Cloud.
  Search is free, with at most 25,000 calls each day (official: `https://www.ncloud.com/product/applicationService/naverApiHub`).
  The page says that a temporary free offer can change later.
- One user reports that the sign-up did not end before he registered a credit card (`https://keywordcockpit.com/naver-api-hub-migration/`, 2026-08-27).
- If a person outside Korea can sign up: not found.
- Judgment: this is too much friction, because the page of Naver answers with no key.

**The Kakao API.**

- It searches the web, videos, images, blogs, books and cafes of Daum.
  The free limit is 30,000 calls each day for each kind, 50,000 in total (`https://developers.kakao.com/docs/en/getting-started/quota`).
- It needs a Kakao account, a developer account and an app (`https://developers.kakao.com/docs/en/tutorial/start`).
  The pages tell no rule about the country.
  If a person outside Korea can get the key: not found.

#### Group 5: the small web and special engines

Uses of the group: `sources/web-search.md` line 32 (`--engines wiby`) and its list of engines.
Each plain search also asks them.

| Engine | Direct route | Test today | Key | Recommendation |
| --- | --- | --- | --- | --- |
| `wiby` | `https://wiby.me/json/?q=<q>` | 200, JSON. `Pinwheel Nickelodeon`: 2, and the first is the programme list of April 1982 | No | Entry (the skill has the address) |
| `neocities` | `https://neocities.org/search?q=<q>` | 200, HTML, 10 marked results for `Pinwheel Nickelodeon`, among them fan pages about the channel | No | Entry |
| `rawweb` | `https://api.rawweb.org/api/search?keyword=<q>&page=1&lang=*` | 200, JSON, 48 in total for `doctor who missing episodes`. The first two are blogs about British television | No | One line at most: Kagi has its own index of the small web |
| `encyclosearch` | `https://encyclosearch.org/encyclosphere/search?q=<q>&page=1&resultsPerPage=15` | 200, JSON, 15 of 27 | No | Accept the loss. It gives wikis that a web search also gives |
| `openlibrary` | `https://openlibrary.org/search.json?q=<q>&fields=key,title,first_publish_year,ia&limit=10` | 200, JSON, 10 of 51 | No | Entry (`sources/libraries-and-records.md` line 165 has it) |
| `boardreader` | Read the session number from the front page, then `https://boardreader.com/return.php?query=<q>&page=1&language=English&session_id=<number>` | 200, JSON, 10 results. For `doctor who missing episodes`, the first five had no relation, or only a weak one | No | Accept the loss |
| Marginalia | `https://api2.marginalia-search.com/search?query=<q>` with the header `API-Key` | Not tested. SearXNG did not load it | A shared key `public`, which "often hits a rate limit", or a free key by e-mail (`https://about.marginalia-search.com/article/api/`) | Keep the link for the user. It has a filter for the year of a page, so it is the best candidate if you permit the word `public` |
| `searchmysite`, `unobtanium` | | Never answered | | Accept the loss |

#### Group 6: image sites

Uses of the group: `regions/japan.md` line 29 (Pixiv), and one line of text in `sources/web-search.md`.
`sources/directories.md` line 172 uses `site:pinterest.com`.
`techniques/identifying-media.md` uses Flickr for one account.

| Engine | Direct route | Test today | Key | Recommendation |
| --- | --- | --- | --- | --- |
| `flickr` | `https://www.flickr.com/search?text=<q>` | 200, HTML, with about 22 photos and their titles in the data of the page. The IDs and the owners are in separate fields, so a short line cannot make the links | No | Entry with the address |
| `flickr`, feed | `https://www.flickr.com/services/feeds/photos_public.gne?format=json&nojsoncallback=1&tags=<tag>` | 200, JSON, the 20 newest photos with a tag. Weak for old media | No | No |
| `flickr`, API | `flickr.photos.search` | Not tested | New keys only with a paid Pro account (`https://awplife.com/how-to-get-flickr-api-key/`; also the maintainer of gallery-dl, 2025-05-22, `https://github.com/mikf/gallery-dl/issues/7564`). The help page of Flickr refused my request | No |
| `openverse` | `https://api.openverse.org/v1/images/?q=<q>&page_size=20` | 200, JSON, 20 of 240. All 20 came from Flickr | No | Entry: the easiest way to the free photos of Flickr |
| `deviantart` | `https://www.deviantart.com/search?q=<q>` | 200, HTML, 24 links. The RSS address refused (403) | No | One line |
| `artstation` | `https://www.artstation.com/api/v2/search/projects.json?query=<q>&page=1&per_page=20` | 200, JSON, 20 of 5,191 | No | One line, or accept the loss |
| `wikicommons.images` | See group 2 | The API answered for audio. The image query got "too busy" | No | Entry, together with audio |
| `pinterest` | The address that SearXNG uses | 403 "Invalid Resource Request" | | `site:pinterest.com`, which the skill has |
| `imgur` | | Never answered | | Accept the loss |

### 2. The losses that stay, in order of importance

1. **Yandex as a web search, with `date:` and `mime:`.**
   It found the most new pages in the survey (8 to 13 for each query), and it is the best engine for Russian.
   Old forum threads, from before a title became popular, are a main lead.
   Kagi names Yandex as a source (`research-kagi.md`), but if its operators work there is not known.
   The direct address works today and has no guarantee.
2. **Many indexes with one call.**
   A plain search asked about 20 indexes.
   With direct routes, the agent must think of each one and call it.
   The danger is not the missing address, but a step that the agent leaves out.
3. **The deep web of China (Baidu, Sogou, Tieba).**
   Closed forums and old posts are there.
   But this is no new loss, because Baidu and Sogou gave nothing before.
4. **DHT indexes (BTDigg).**
   They show torrents that no site lists.
   BT4G and Filemood replace a part.
   BTDigg never answered, so this is no new loss.
5. **Bandcamp, Vimeo, Rumble, BitChute and Imgur.**
   Lost music and reels are there, but these engines never answered here.
   `site:` and the videos of Kagi are the only routes.
6. **Old forums by BoardReader.**
   The idea is good, but the results today were new and had weak relation.
   A web search with the forum name is better.
7. **Kickass, Quark, EncycloSearch, RawWeb.**
   Another route gives most of their pages.
   The loss is small.

### 3. The form: entries, a script or a command

**Entries in the skill are sufficient.**
The reasons:

- Each good index answers one plain request, and `curl` with `jq` or `grep` gives the hash.
  No index needs a session, a signature or a state.
- `lmt torrent info` takes the hash as a magnet link: `magnet:?xt=urn:btih:<hash>`.
  So the agent does not need a full magnet.
- Three lines cover the need: The Pirate Bay, BT4G and Bitsearch.
  Nyaa is for Japanese media, and Filemood is for file names.
- To join the results, the agent compares the hashes.
  For 15 to 20 results of each index, this is easy.
- A command makes the toolkit responsible for sites that change or go away often.
  In one day, `kickasstorrents.to` failed one of two times, Filemood refused the second request, and AnimeTosho had no host.
  An entry with a date costs less to correct.

**What would change my judgment.**
Any one of these is evidence for the next step, a small script in the skill, and not a command:

- Evaluations show that agents ask one index and then record a dead end.
- Agents often make errors with the false result of `apibay.org` or with `&amp;` in the magnets.
- Windows users have no `jq` or `grep`.
  The other lines of the skill have the same problem.

I would write one table "Indexes to ask", with the address, the kind of answer and the trap, and the rule: "Ask all of them before you record a dead end."
The same form is good for the video sites: one table with one address for each site.

**One other idea: Knaben v2** gives many trackers with one request.
If a test shows Rutracker and 1337x in its answers, one entry can replace the lines for The Pirate Bay and Nyaa.
Do not use it as the only index, because it found nothing for the obscure query, and one site can go away.

### 4. The five countries

I have no Kagi key, so **Kagi with a region filter is not tested.**
As a weak substitute, I sent the same query to the built-in web search of the harness, with no region filter.
It is one query for each country, so it shows a direction and not a proof.

| Country | Best route to the native engine | The general engine in its place |
| --- | --- | --- |
| Japan | None. SearXNG had no Japanese web engine. Yahoo! JAPAN and its Q&A site Chiebukuro refuse the United Kingdom and the EEA (403, with a notice that is valid since 2022-04-06). Niconico and Pixiv have direct routes | Good. `オバケのQ太郎 未放送` gave 9 Japanese pages, one of them a question of Chiebukuro |
| Korea | The cafe page of Naver, with no key | Good for wikis, weak for forums. `로스트미디어` gave Namuwiki, lostmedia.kr and FM Korea, but no post of a Naver cafe or blog. Naver gave 30 cafe posts. **Keep the direct route** |
| China | 360 Search with `-L -b ''`, then the search of Bilibili | Good for this query: Moegirl, the Chinese lost media wiki, Zhihu and Baidu Baike. 360 Search gave only 5 pages, but two were new: a group of Douban and an article of Bilibili |
| Russia | Yandex Video (its page answers), and the site search of Yandex (no guarantee) | Good. `помогите вспомнить передачу` gave staroetv.su, old-games.ru and the forum of KinoPoisk. The general search did not test a filter for old dates |
| Czech Republic | The page of Seznam, with no key | Weak. `O parádivé Sally` gave 9 pages, and none on a Czech domain. Seznam gave 7 sites, 6 of them Czech, such as csfd.cz, fdb.cz, kinobox.cz and archivtv.cz. In the survey, Seznam gave 3 to 5 new pages for each query. **Keep the direct route** |

- `research-kagi.md` found no sign that Naver, Baidu, Seznam or Yahoo!
  JAPAN is a source of Kagi.
  Yandex is a named source.
- About the quality of Kagi in these languages, I found no evidence that I can trust.
  One page on a site of Alibaba gives numbers for Japanese, but the search summary shows no method, so I do not use it.
- Test with a key: the five queries of this table, with `filters.region`, and count the pages on native sites.

### Corrections for the present skill

These errors do not depend on the decision about SearXNG:

1. `sources/file-hosts-and-torrents.md`: BT4G "refuses a script with a Cloudflare challenge".
   Its RSS address answered 3 of 3 requests.
2. `regions/china-and-korea.md` line 174: `where=blog` does not limit the search to blogs.
   The page was the general page of Naver, and `where=article` gave almost the same page.
   The page itself links to `ssc=tab.blog.all` and `ssc=tab.cafe.all`.
3. `regions/china-and-korea.md` line 80: AcFun "needs a browser".
   A plain request gave 86 videos.
4. `regions/china-and-korea.md` line 71: `https://search.bilibili.com/all` sends a script to `/zh-Hans/all`, so `curl` needs `-L`.
   The API gives better data.

### Limits of this research

- One or two queries went to each site, on one day, from one VPN address.
  A home address can get other answers.
- About 100 requests with `curl` went to 62 hosts, at most 3 to each host.
  One more request asked `ipinfo.io` for the country of this computer. yt-dlp sent the requests for its four searches.
- Two times I did not keep your rules fully:
  - `aistudio.yandex.ru` got a second request after its first answer sent me to a captcha.
    My script did not see the redirect as a refusal.
    I corrected the script and sent nothing more.
  - yt-dlp sent 10 requests to the image host of SoundCloud (`i1.sndcdn.com`), one for the picture of each result.
- `bilisearch` of yt-dlp makes its own cookie number (`buvid3`) for Bilibili.
  The API address needs no cookie.
- Refusals today: `filemood.com` (429, second request), `www.pinterest.com`, `backend.deviantart.com`, `search.yahoo.co.jp`, `chiebukuro.yahoo.co.jp` and `www.flickrhelp.com` (403), `aistudio.yandex.ru` (captcha), and `openapi.naver.com` (401, no key).
- I also sent 13 queries to the web search tool of the harness: 5 for the comparison of the countries, and 8 to find pages.
  The facts about Naver, Kakao and Flickr come from pages that I read, with the addresses above.
- The scripts and the saved answers were in a temporary folder.
