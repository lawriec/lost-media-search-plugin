# 2026-12-21: research on avenues, regions with a file, part 1 (Japan, China and Korea, Russia and the CIS)

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, the three region files, `regions/dubbing.md`, `techniques/foreign-language.md`, `media/commercials-and-bumpers.md` and `sources/marketplaces.md`.
- The old skill: `references/foreign-language-search.md` and the regional lines of `references/platform-directory.md`.
- Built-in web searches in Japanese, Chinese, Korean, Russian, Ukrainian and English: lost media communities, finds, TV listings, dubs, advertisement archives, film archives and tape collectors.
- The lost media wikis in Japanese, Chinese, Korean, Russian and Ukrainian, with their articles about found media, because these articles tell which route found the media.
- The Lost Media Wiki through its API, with `srwhat=text`.
- Primary pages of archives, libraries, listing sites and shops, with `curl` and the generic User-Agent.
- The search budget of the session ended before four of my searches: the Media Arts Database, Cantonese dubs, Kazakh archives, and the archives of Georgia, Armenia and Belarus.
  I did not go around the limit, so the last three subjects are thin.
- I did not use `lmt search`.
  I used `lmt wayback` three times.

## Candidates

The rows are in three groups, one for each region file.
In each group, the order is the order of value.
"200" is the HTTP status on 2026-12-21.

### China, Taiwan, Hong Kong and Korea

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RA1 | ADIC (광고정보센터), `adic.or.kr`, the Korean advertisement database (high, urgent) | 717,683 advertisements: 130,420 TV, 39,953 radio, 432,683 print. It stops on 2026-12-31, because its budget for 2027 is zero. After that date, use the archived pages. | `https://www.brandbrief.co.kr/site/data/html/2026/12/16/2026121650118.html` | 200. The Wayback Machine has more than 3,000 captures of `adic.or.kr`, and of its older domain `ad.co.kr` from 1997. I did not check if the archive holds the video files. | `regions/china-and-korea.md`, `media/commercials-and-bumpers.md` | no |
| RA2 | Chinese lost media wiki (失传媒体中文维基), `lostmedia.wikidot.com`, also `lostmediawiki.cn` (high) | 1,326 entries with status tags, a dated list of finds, a forum for methods, and a section 寻回履历 that names who holds a copy. The page `/for-search` is a list of search resources. | `https://lostmedia.wikidot.com/list:found` | 200, plain HTML | `regions/china-and-korea.md`, `sources/lost-media-community.md` | no |
| RA3 | Korean lost media wiki (로미위키), `lomi.wiki` (high) | 828 records. An article gives the full history of a search, with each post, date and wrong lead. Its main page links the lost media wikis of other languages. Its old address `lostmediawiki.kr` goes to it. | `https://lomi.wiki/w/미안해요` (a song that was identified in 2025) | 200; `robots.txt` allows the article pages | same files | no |
| RA4 | Lost Media Minor Gallery of DCInside, `gall.dcinside.com/mgallery/board/lists/?id=lostmedia` (high) | The main Korean community, since 2023-09-11. Its tags are search words: 수배 (wanted), 발굴 (found), 백업 (backup), 해결 (solved). It is strong for Korean dubs. | `https://lomi.wiki/w/미안해요` tells that the search started there | 200. TRAP: its `robots.txt` disallows `ClaudeBot`, `Claude-Web`, `anthropic-ai` and `GPTBot`. So give the link to the user. | same files | no |
| RA5 | Old Chinese discs and tapes: Kongfz (孔夫子旧书网, `kongfz.com`) and Xianyu (闲鱼, `goofish.com`) (high) | The route of a real find: the unlicensed Guangzhou dub of "First Blood". Searchers saw a clip on Bilibili, got the look of the VCD box from a Tieba post, then bought the discs from sellers on Xianyu and Kongfz. | `https://lostmedia.wikidot.com/diyidixue` | Both home pages 200. The search page of Kongfz gave a script no list, so give the link to the user. | `regions/china-and-korea.md` | no |
| RA6 | Taiwan Dubbing Wiki (台灣配音維基), `vocustaiwan.fandom.com/zh-tw` (high) | 5,287 articles about dubs made in Taiwan. `regions/dubbing.md` has no database for an East Asian language. | `https://lostmedia.wikidot.com/dianyingban-shengzhixing` links it for a Hakka dub that was found in 2026 | The API works (`/zh-tw/api.php`) | `regions/dubbing.md`, `regions/china-and-korea.md` | no |
| RA7 | Naver News Library, `newslibrary.naver.com` (high) | Scans of Korean newspapers from 1920-03-05 to 1999-12-31, with a date search. A newspaper of the day can give the listings. | The start page states the dates: `https://newslibrary.naver.com/search/searchByDate.naver` | 200. TRAP: its `robots.txt` disallows all robots, so give the user the link and the date. I did not see a listings page. | `regions/china-and-korea.md` | no |
| RA8 | Foreign archives for Korean media: the Library of Congress (high) | In 2021 the Korean Film Archive made a list of about 1,800 Korean items there. It found the lost films "임꺽정" and "예산시악시" (1971) and 22 documentary films. The lesson: search the catalogue of a foreign archive too. | `https://sports.khan.co.kr/article/202506270649003` | 200 | `regions/china-and-korea.md`, `media/film-and-tv.md` | yes, but not for Korea |
| RA9 | VCR Base (香港民間電視片段資料庫), collectors of Hong Kong TV recordings (high) | They collect tapes since 2004. Their YouTube channels are VCRCommercial, VCRClassic and VCRBase. In 2017 these had more than 2,600 clips of commercials, news, cartoons and openings. TVB complaints closed an earlier channel. | `https://www.hk01.com/熱爆話題/65767/80年代香港點過年-電視迷收藏舊片段留住集體回憶` | Article 200. The channels are not checked: the addresses `youtube.com/@VCRBase` and `@VCRClassic` gave 404 on 2026-12-22. | `regions/china-and-korea.md`, `media/commercials-and-bumpers.md` | no |
| RA10 | Database of TV and film periodicals, Hong Kong Baptist University (medium) | TVB Weekly 1967 to 1997 (1,542 issues) and TV brochures, for listings and credits of Hong Kong TV. | `https://www.lib.polyu.edu.hk/node/21211` | The description page 200. The database refused me (403, "Access Denied"). A person must check if the public can read it. | `regions/china-and-korea.md` | no |
| RA11 | Korea Newspaper Archive of the National Library, `nl.go.kr/newspaper` (medium) | 108 newspapers and 8.88 million articles, from 1883 to the 1960s, with a full-text search and a filter for advertisements (광고). | `https://nl.go.kr/newspaper/` | 200 | `regions/china-and-korea.md` | no |
| RA12 | Lists of imported programmes and their Chinese dubs (medium) | A list of foreign films and series that CCTV dubbed and aired from 1979 to 2001, with the Chinese and the original title. Also a list of the dubs of the Shanghai studio, 1950 to 1999. Such a list connects a Chinese memory to the original title. | `https://www.bilibili.com/opus/955154865003167769` and `https://www.douban.com/doulist/43968262/` | From a search result only. The Bilibili article gave a script a captcha page. | `regions/china-and-korea.md`, `regions/dubbing.md` | no |
| RA13 | Search words of Chinese and Korean searchers (medium) | Korean: 로스트 미디어 or 로미 (lost media), 로스트웨이브, 수배, 발굴, 더빙판. Chinese: 失源媒体 (source unknown), 部分发现, 寻回 (recovered), 片源 (source copy), 上译 / 长译 / 京译 / 广译 (which studio made the dub), 陆配 (mainland dub), 客语配音 (Hakka dub). | `https://zh.moegirl.org.cn/失传媒体`, `https://lostmedia.wikidot.com/diyidixue`, RA3 | 200 | `regions/china-and-korea.md` | no |
| RA14 | Moegirl (萌娘百科), the article 失传媒体 (low) | Chinese cases with their status, such as the Chinese dub of "Gundam 0079", of which only episodes 1, 19 and 43 came out. | `https://zh.moegirl.org.cn/失传媒体` | 200 | `regions/china-and-korea.md` | no |

### Japan

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RA15 | Japanese lost media wiki (ロストメディア日本語非公式wiki), `w.atwiki.jp/lostmediatranslation/` (high) | A dated list of finds (発掘情報), articles about Japanese media that are not translations from the English wiki, a page for information, and a forum since 2026-12-09. | `https://w.atwiki.jp/lostmediatranslation/pages/122.html` (a TV commercial of 2012, found in 2025) | 200; `robots.txt` disallows the search and tag search pages, so use the page list | `regions/japan.md`, `sources/lost-media-community.md` | no |
| RA16 | Archives of ended Yahoo Auctions listings: Aucfree (`aucfree.com/items/<ID>`) and Aucfan (`aucview.aucfan.com/yahoo/<ID>`) (high) | Yahoo Auctions items stay there after the sale, with the price and the photos. A script for the alternate last episode of "Versailles no Bara" and an arcade board of "Time Bokan" are documented in this way. Search the ID or the title. | `https://lostmediawiki.com/Versailles_no_Bara_%22Moetsukita_Bara_no_Shouzou%22_(partially_found_alternate_final_episode_of_anime_series;_1980)` | Aucfree refused me (403). Aucfan showed a notice of urgent maintenance (503). Give the links to the user. | `regions/japan.md`, `sources/marketplaces.md` | no |
| RA17 | NHK Chronicle (NHKクロニクル), `nhk.or.jp/archives/chronicle/` (high) | All NHK TV schedules, from the official records: General TV from 1953-01-01, Educational TV from 1959-01-10, satellite from 1984-05-12. Radio from 1992-04-01. Search by title, person or date. It covers Tokyo only. | `https://ndlsearch.ndl.go.jp/rnavi/humanities/post_100060` | 200 | `regions/japan.md` | no |
| RA18 | Japanese-language TV stations outside Japan, and their home tapers (high) | KIKU-TV in Hawaii aired Japanese programmes with English subtitles. A recording of KIKU put the withdrawn episode 93 of "Crayon Shin-chan" online in 2024. An overseas station can air an episode that the owner later withdrew. | `https://lostmediawiki.com/Crayon_Shin-chan_%22Episode_93%22_(found_episode_of_anime_series;_1994)` | The wiki API works. A Japanese home taper had the episode too, and it came out through a trade in 2019. | `regions/japan.md`, `regions/dubbing.md` | no |
| RA19 | Fans who hold the first TV dub of a foreign film (初回放送版の吹き替え) (high) | The TV dubs of the "007" films were released complete in 2012, because fans gave U-matic tapes and open-reel tapes after a public request. The first dub of "Goldfinger" had no master. So ask for sound recordings too, not only for video. | `https://eiga.com/news/20120922/8/` | 200 | `regions/japan.md`, `regions/dubbing.md` | no |
| RA20 | Collaborative Reference Database (レファレンス協同データベース), `crd.ndl.go.jp` (medium) | Questions to Japanese libraries with the full answer and the sources, such as "is there a way to see this old anime". It has an API with no key: `https://crd.ndl.go.jp/api/refsearch`, with `type=reference` and `query=anywhere all "アニメ タイトル"`. | `https://crd.ndl.go.jp/reference/detail?page=ref_view&id=1000192637` | 200. The query gave 124 records. TRAP: a long everyday phrase gave 0, so use nouns. | `regions/japan.md`, `techniques/identifying-media.md` | no |
| RA21 | Data set of the Media Arts Database (メディア芸術データベース) (medium) | Metadata of anime TV programmes, anime video packages, games and manga magazine issues, for download as JSON-LD or Turtle, with free reuse. An agent can search a file and does not need the site, which moved to `mediaarts-db.artmuseums.go.jp`. | `https://github.com/mediaarts-db/dataset` | 200; the site itself shows nothing without JavaScript | `regions/japan.md`, `media/games-and-web.md` | no |
| RA22 | Finds list of the NHK project, `nhk.or.jp/archives/hakkutsu/news/` (medium) | The skill names the project, but not its list of finds. The list has filters for genre and year. Check it before you call an NHK programme lost. | `https://www.nhk.or.jp/archives/hakkutsu/news/` | 200 | `regions/japan.md` | no |
| RA23 | WARP, the web archive of the National Diet Library, `warp.ndl.go.jp` (medium) | A second web archive for Japan, with a filter for the date (from 2000) and for pages that are open on the internet or only inside the library. | `https://warp.ndl.go.jp/` | 200 (`warp.da.ndl.go.jp` goes to it) | `regions/japan.md`, `sources/web-archives.md` | no |
| RA24 | Nicolog, `nicolog.jp` (medium) | A log of Niconico videos. The Japanese wiki uses it as the source for the deleted upload `sm45722477`, a remaster of the withdrawn episode 12 of "Ultraseven". | `https://w.atwiki.jp/lostmediatranslation/pages/284.html` | Refused me (403, Cloudflare), so give the link to the user | `regions/japan.md`, `sources/video-sites.md` | no |
| RA25 | Versions of a withdrawn work: count them before you call it complete (medium) | "Ultraseven" 12 went round as a normal version, a version with the sponsor's commercials, a longer version, and an American dub of TNT. Search for the names of the versions, and not only for the title. | `https://w.atwiki.jp/lostmediatranslation/pages/284.html` | 200 | `regions/japan.md` | - |
| RA26 | Oya Soichi Bunko (大宅壮一文庫), `oya-bunko.or.jp` (low) | A library of popular magazines, with an article index and a paid copy service. Use it for TV and celebrity articles. | `https://www.oya-bunko.or.jp/` | 200; it costs money | `regions/japan.md`, `media/print.md` | no |
| RA27 | Japanese Animated Film Classics, `animation.filmarchives.jp` (low) | Early Japanese animation of the national film archive, free to watch, with a list by year and by artist. | `https://animation.filmarchives.jp/index.html` | 200 | `regions/japan.md`, `media/film-and-tv.md` | no |

### Russia, Ukraine and the CIS

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RA28 | Archive of TV and radio schedules (Архив программ передач), `tvp.netcollect.ru` (high) | Schedules from 1924 to now, for 891 regions, 8,692 channels and 1,827 newspapers, also of Ukraine, Belarus, Kazakhstan and the Baltic states. Use it to prove a broadcast and to find its channel. | `https://dccollection.share.library.harvard.edu/items/show/1721` (Harvard warns that the text cannot be verified); a use in RA29 | Home 200. TRAPS: a day page shows a browser check to a script, so give the user `/prog_day.php?y=1985&m=12&d=15`. The site search gave nothing for "Утренняя почта" in 1985, so an empty result proves nothing. | `regions/russia-and-cis.md`, `media/film-and-tv.md` | no |
| RA29 | A letter to Gosteleradiofond that gives broadcast dates (high) | Searchers of "Адреса молодых" (1976 to 1983) took the dates from RA28 and wrote to the fund. After two days it sent an Excel list of the 17 editions that it holds, and which ones are digitized. The skill names the fund only as a paid service. | `https://lostmedia.fandom.com/ru/wiki/Адреса_молодых_(телепередача,_1976-1983)` | The wiki API works; `gtrf.ru` 200 | `regions/russia-and-cis.md`, `techniques/contacts.md` | no |
| RA30 | Link catalogue of the same site, `tvp.netcollect.ru/links.php` (high) | About 500 links to scans of regional newspapers and to the national libraries of Belarus, Armenia, Azerbaijan, Georgia, Kazakhstan, Kyrgyzstan, Moldova, Ukraine and Uzbekistan. A search does not show such a directory. | `https://tvp.netcollect.ru/links.php` | 200, plain HTML | `regions/russia-and-cis.md`, `sources/libraries-and-records.md` | no |
| RA31 | Ukrainian lost media wiki (Вікі втрачених медіа), `lostmedia.wiki` (high) | 360 articles since 2023: programmes, films, dubs, songs, commercials. Categories for the status and the year of a find. It links a Telegram chat. | `https://lostmedia.wiki/wiki/Чорна_рада_(телесеріал)` (a person put all 9 episodes on YouTube in 2025) | 200. API: `https://lostmedia.wiki/w/api.php`. TRAP: a search with 2 or 3 words gave 0, and the one word "дубляж" gave 18. So use one word, or the category `Знайдені медіа`. | `regions/russia-and-cis.md`, `sources/lost-media-community.md` | no |
| RA32 | U.S. Naval Academy Collection of Soviet and Russian TV, Library of Congress (high) | Several thousand videotapes of Soviet TV, recorded from satellite since 1986: news, children's programmes, concerts, films, and local Russian stations from October 1991. Researchers viewed them in Washington by appointment. | `https://webarchive.library.unt.edu/eot2008/20090109025958/http:/www.loc.gov/rr/mopic/findaid/soviettv.html` (the guide, from 1992) | 200. I did not check the present access rules. | `regions/russia-and-cis.md` | no |
| RA33 | Animator.ru and the forum of Mults.info (high) | Animator.ru is a site about Russian animation with pages on single films. The lost film "Сердце" (1971) had a page there, and then a user posted the film on the forum of Mults.info in 2023. | `https://lostmediawiki.com/Heart_(found_Soviet_animated_short_film;_1971)` | Both home pages 200 | `regions/russia-and-cis.md`, `media/film-and-tv.md` | no |
| RA34 | Dovzhenko Centre (`dovzhenkocentre.org`), private collectors and foreign archives (high) | The Ukrainian version of the cartoon "Чумацький шлях" came from a private collector, and it differs from the Russian version. So search the Ukrainian version of a Soviet work as a separate item. Germany also gave back nine Ukrainian films. | `https://universemagazine.com/dovzhenko-czentr-oczyfruvav-ukrayinomovnu-versiyu-animacziyi-chumaczkyj-shlyah-yaku-vvazhaly-vtrachenoyu/`; Germany from a search result only: `https://life.pravda.com.ua/culture/nimechchina-peredala-ukrajini-dev-yat-vidnaydenih-filmiv-305363/` | 200 | `regions/russia-and-cis.md` | no |
| RA35 | Catalogue of Gosfilmofond, `gosfilmofond.ru/films/` (medium) | A page for each film. The Lost Media Wiki uses such pages as evidence that a copy of a "lost" Soviet film exists. The widescreen version of "Three Plus Two" was found in this archive. | `https://lostmediawiki.com/Yasha_Toporkov_(lost_Soviet_drama_film;_1960)`, `https://gosfilmofond.ru/films/243983/` | 200 for two film pages. The start page goes to the academy of the fund. | `regions/russia-and-cis.md`, `media/film-and-tv.md` | yes |
| RA36 | Telepedia (Телепедия), `telepedia.fandom.com/ru` (medium) | 8,272 articles and 153,400 images about channels and programmes of the region, with programme lists for a channel that show its logo screens. Use it to date a clip and to find an old channel name. | `https://telepedia.fandom.com/ru/wiki/Новий_канал/Архив_программ` | The API works (`/ru/api.php`) | `regions/russia-and-cis.md`, `techniques/media-forensics.md` | no |
| RA37 | Dubs of one regional channel: the uploads of private persons (medium) | 20 episodes of the "Thomas" dub of Channel 6 of Saint Petersburg came from the VK page of one person in 2023. Searchers had the time of the broadcast from a YouTube recording of the channel's schedule screen. | `https://lostmedia.fandom.com/ru/wiki/Паровозик_Томас_(дубляж_от_6_канал_Санкт-Петербург)` | The API works | `regions/russia-and-cis.md`, `regions/dubbing.md` | - |
| RA38 | Dubs in the national languages of Central Asia (medium) | The studio Дөөлөт / Котормо dubbed Russian cartoons into Kyrgyz from 2005 to 2021. The title can change: "Лунтик" is "Айдан". Search the title in the national language. | `https://lostmedia.fandom.com/ru/wiki/Айдан_(киргизский_дубляж_«Лунтика_и_его_друзей»,_2008-2010)` | The API works | `regions/russia-and-cis.md`, `regions/dubbing.md` | - |
| RA39 | Old schedules on the site of Channel One, `1tv.ru/schedule/<YYYY-MM-DD>` (medium) | The schedule of a day with the times and the titles. The link catalogue (RA30) says that it starts on 1998-12-31. A script can read it. | `https://www.1tv.ru/schedule/1998-12-31` | 200 for that day | `regions/russia-and-cis.md` | no |
| RA40 | Old Radio (Старое радио), `staroeradio.ru` (medium) | 36,509 radio plays, programmes and songs, mainly of the Soviet era. | `https://staroeradio.ru/` | 200 | `regions/russia-and-cis.md`, `media/music-and-audio.md` | no |
| RA41 | Iverieli, the digital library of Georgia, `dspace.nplg.gov.ge` (low) | Georgian newspapers, magazines and photos. TRAP: some collections open only inside the library. | `https://dspace.nplg.gov.ge/` | 200 | `regions/russia-and-cis.md` | no |

## What the skill has too thin or wrong

- `regions/japan.md` does not have the word ロストメディア, and `regions/china-and-korea.md` does not have 로스트 미디어.
  These are the names of the communities, and the first search needs them.
- No region file names a lost media wiki of Japan (only the wiki for commercials), China, Korea or Ukraine.
  Each of the four exists, and a script can read it (RA2, RA3, RA15, RA31).
- `regions/china-and-korea.md` has no source for Taiwan and no source for Hong Kong.
  It has only one shop, Gmarket, and no newspaper archive.
- `regions/russia-and-cis.md` has no source of TV listings.
  Its section on Ukraine and the other countries has advice, but no source.
- `regions/russia-and-cis.md` tells of Gosteleradiofond only as a paid service.
  A documented letter got a free list of the editions that it holds (RA29).
- `regions/dubbing.md` has no database for Chinese, Japanese, Korean, Russian or Ukrainian dubs.
- `media/commercials-and-bumpers.md` lists no advertising archive of Asia, and it does not send the reader to `regions/japan.md` for the commercial wiki.
- `regions/japan.md` and `sources/marketplaces.md` do not name the archives of ended Yahoo Auctions listings (RA16).
- `regions/china-and-korea.md` says that the Bilibili search works with no login.
  Two article pages (`/opus/` and `/read/`) gave a script a captcha page, but a video page gave 200.
  So the file needs a line about articles.
- `regions/japan.md` gives `bpcj.or.jp` for the programme search, with no address of the search.
  The address `bpcj.or.jp/search/` now shows a notice that sends the reader to `https://www.bpcj.or.jp/program/search/`.
- The wikis tell one find in different ways.
  For "Crayon Shin-chan" 93, the Japanese page names only the KIKU recording of 2024, and the English page names a Japanese tape of 2019 first.
  So read the pages of two languages.
- `lmt`: no defect found.
  `lmt wayback` gave lists with a resume key for `adic.or.kr` and `ad.co.kr`.
  One connection error came, and the automatic retry corrected it.

## Checked and not proposed

- `tvmuseum.ru`: the address goes to an unrelated site with an error (500).
- `allcinema.net`, `kobis.or.kr`, `pdc.capub.cn`, `belarusfilm.by`, `nfaj.go.jp`, `admt.jp`, `acc-awards.com`, `mandarake.co.jp`: the start pages work, but an agent finds them with one search, and I have no documented find.
- `ors.kmrb.or.kr`, the Korean ratings board: its menu has a lookup of video ratings.
  I did not learn from which year, so a person must check it before use.
- `libraria.ua`: a Ukrainian newspaper archive.
  Its start page shows mainly older titles, so I do not know if it helps for TV.
- `arca.live/b/spooky`: a Korean mystery channel with a lost media tag, but it is broad.
- `toloka.to` (Hurtom): a Ukrainian torrent tracker, start page 200.
  It is a fact only, and a tracker has a legal risk.
- Private anime trackers are also a fact: by the Lost Media Wiki, all 26 episodes of "Hazedon" (1972) came from one in January 2024.
  They have a legal risk.
- A method on the Chinese forum to list Youku videos by number: it uses an unofficial interface, so I do not propose it.

## Not found, and refusals

Not found:

- A database that identifies the single-voice translators of Russian VHS tapes by voice.
- A database of Cantonese dubs: one later search gave only articles about voice actors.
- Finds in the archives of Armenia or Belarus: not searched, because the search limit stopped the work.
- For Georgia and Kazakhstan, see the next section.
- A documented case in which a viewer's recording went back to Gosteleradiofond.

Four more searches of the session that started this research:

- Georgia: Gosfilmofond returns its copies of Georgian films in stages, by an agreement of 2014.
  A batch of 2019, with films from 1926 to 1929, had one film that was thought lost.
  Evidence: `https://agenda.ge/en/news/2019/2862` and `https://agenda.ge/en/news/2020/4028`, from search results only, because the pages gave a script no text.
- Kazakhstan: Gosfilmofond gave three films of 1943, 1959 and 1966 to the state archive of film and sound of Kazakhstan in 2023 (`https://informburo.kz/novosti/gosfilmofond-rossii-peredal-kazaxstanu-tri-izvestnyx-kazaxstanskix-filma-40-60-x-godov`, read).
  The article does not call them lost.
- So for a Soviet film of a republic, search Gosfilmofond and the archive of the republic (RA35).
- The search for a database of single-voice translators gave only general articles.

Refusals on 2026-12-21.
I did not try an address again after its refusal.

| Service | Result |
| --- | --- |
| `digital.lib.hkbu.edu.hk` | 403, "Access Denied" |
| `tvdrama-db.com`, `web.joongna.com`, `maniadb.com`, `aucfree.com` | 403 |
| `nicolog.jp`, `tfai.org.tw`, `carousell.com.hk` | 403, Cloudflare challenge |
| `kazakhfilmstudios.kz`, `tv.aoguai.top` | 403, Cloudflare block |
| `yomidas.yomiuri.co.jp` | 403, Azure firewall |
| `auctions.yahoo.co.jp` | 403. `regions/japan.md` gives the rule by region. |
| `aucview.aucfan.com` | 503, a notice of urgent maintenance |
| `cnbksy.com` (Chinese newspaper index) | 412 |
| `eresources.nlb.gov.sg` (Singapore newspapers) | 202 with an empty page |
| `prlib.ru` | a security check page |
| `tvp.netcollect.ru/prog_day.php` | a browser check page |
| Bilibili articles | a captcha page |
| Arctic Shift (Reddit) | 404 or 500, so it was not used |

No answer (no connection or a time-out): `mmis.hkpl.gov.hk`, `rgakfd.ru`, `rgakfd.gov.ru`, `lostmediawiki.ru`, `aucfan.com`, `tnc.ncl.edu.tw`, `memory.culture.tw`, `epg.by`, `tvprogramme.net`, `vsetv.com`.
They can work for a user in the region, so this does not tell that a site is dead.

A note on `robots.txt`: I opened two pages of the DCInside gallery and the start page of Naver News Library before I read their `robots.txt`.
After I read it, I opened no more pages there.
