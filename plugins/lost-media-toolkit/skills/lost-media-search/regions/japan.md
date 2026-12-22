# Japan

This file gives the terms, sites, communities, shops, schedules, libraries and archives for a search for Japanese media.

- Web search
- Terms
- Lost media wikis and communities
- Video sites
- Web archives of Japan
- Shops and auctions
- Schedules and databases
- Libraries and magazines
- Broadcast and film archives
- Versions, dubs and copies outside Japan
- Peer-to-peer networks

Each state of a site is from a check in 2026-12.

## Web search

- **The Japanese setting.**
  Put the Japanese title and one word of the table below in the query, and make one query for each word:

  ```bash
  lmt search 'オバケのQ太郎 未放送' --region jp
  ```

- **Fan drawings of a scene, to confirm a memory**: add `--category images`, because the region `jp` then also searches Pixiv.

- **A foreign name in a Japanese page**: search its katakana form too.

- **Yahoo Japan from the EEA or the UK.**
  All its services, also the auctions, refuse a user or a script there with a notice and HTTP 403.
  Tell such a user before you plan a step on these sites.

## Terms

Sellers, uploaders and forum users write these words.

| Term | Meaning | Use |
| --- | --- | --- |
| ロストメディア, 失われたメディア | lost media | The name of the subject and of its communities. |
| 失われた映画 | lost film | Lists of films and articles about them. |
| 幻の | "phantom" | Media that people remember but cannot see now. |
| 未ソフト化, 未DVD化 | never on home video, not released on DVD | A programme or film with no release. 未DVD化 can still have a VHS or LD release. |
| 未放送, 欠番 | unaired, missing number | An episode that did not air, or that the owner took out of reruns and releases. |
| 封印作品 | sealed work | A work that its owner withdrew. |
| 再放送 | rerun | A later broadcast, often on a local station. |
| 初回放送版 | version of the first broadcast | A first TV dub or a first cut. |
| 吹き替え | dub | The Japanese voices of a foreign film or series. |
| 録画, エアチェック | recording, off-air recording | A copy that a person recorded at home. |
| CM, 番宣, 予告 | commercial, programme promo, trailer or next-episode preview | Short broadcast material. |
| アイキャッチ, OP, ED | eyecatch, opening, ending | The parts of an anime episode that people often upload alone. |
| ローカルCM, ローカル番組 | local commercial, local programme | Material of one regional station. |
| 発掘, 捜索, 情報求む | found, search, information wanted | Words of posts about lost media. |
| 未出, 迷宮入り | not surfaced, unsolved | Words of the communities that search for lost commercials. |
| ラテ欄, 縮刷版 | the radio and TV listings of a newspaper, the reduced-size bound edition | Where to find a broadcast date in a library. |

- **A year in the Japanese era.**
  Listings, sellers and old posts often give it.
  Add 1925 to a year of Shōwa (昭和), and add 1988 to a year of Heisei (平成): 昭和60年 is 1985, and 平成5年 is 1993.

## Lost media wikis and communities

- **The Japanese lost media wiki (ロストメディア日本語非公式wiki).**
  It has articles about Japanese media that the English wiki does not have, and a script can read it.
  Search the titles in the page list `https://w.atwiki.jp/lostmediatranslation/list`.
  The dated list of finds (発掘情報) is `https://w.atwiki.jp/lostmediatranslation/pages/285.html`.
  Trap: it and the English wiki can tell one find in different ways, so read both.
- **The wiki for lost commercials (未出・迷宮入りCM捜索@wiki).**
  Read `https://w.atwiki.jp/commercial/` before you search for a Japanese commercial, because it records what the searchers found and tried.
  It has lists by era (年代別捜索CM一覧) and a page for each commercial, and 捜索完了 means that the commercial is found.
  Trap: it takes a new request only in its 5ch thread, so a request is a public post of the user.
- **5ch, before 2017 2ch.**
  This anonymous board has threads for each programme, era and kind of media.
  `https://5ch.io/`, the present address of `5ch.net`, refuses a script with a Cloudflare challenge.
  Find a thread with a web search, and read its archived copy: `lmt wayback "<server>.2ch.net/test/read.cgi/<board>/<thread>/" --match prefix`, and the same with `5ch.net`.
  Old threads are 過去ログ, and summary blogs (まとめ) copy many threads.
- **Japanese Wikipedia.**
  It gives episode lists with dates, and the stations that carried a programme (ネット局).
  A local station of the list can have aired an episode on a different date.
- **The encyclopedias of Pixiv and Niconico.**
  They have articles about commercials and programmes.
  `dic.pixiv.net` and `dic.nicovideo.jp` refuse a script (HTTP 403), so search with `site:dic.pixiv.net` and `site:dic.nicovideo.jp`.

## Video sites

- **Niconico.**
  It holds many uploads of old TV clips, commercials and anime openings from 2007 on.
  Its official search API needs no key, and this query gives the oldest uploads first:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search" --data-urlencode "q=CM 1989" --data-urlencode "targets=title,description,tags" --data-urlencode "fields=contentId,title,startTime" --data-urlencode "_sort=+startTime" --data-urlencode "_limit=20" --data-urlencode "_context=lost-media-search"
  ```

  `curl --help all` gives each option.
  The page of each video is `https://www.nicovideo.jp/watch/<contentId>`, and yt-dlp downloads from it.

- **A deleted Niconico video.**
  Nicolog keeps a log page of a video: `https://www.nicolog.jp/watch/<contentId>`.
  It refuses a script with a Cloudflare challenge, so give the link to the user.

- **Deleted videos of Japanese YouTube channels**: `https://w.atwiki.jp/sakujohakkutsu/`, a wiki with a page for each channel.

- **YouTube.**
  Uploaders of old commercials often give the year and the station in the title, so search for example `懐かしいCM 1987年`.

- **Bilibili.**
  Many Japanese clips that YouTube and Niconico deleted survive there.
  Search with the Japanese title, and also with the Chinese title.

## Web archives of Japan

- **Megalodon (ウェブ魚拓).**
  Users save single pages there, often blogs, news and board threads.
  `https://megalodon.jp/?url=<address>&all=1` lists the copies of one page, and it answers a script.
- **WARP, the web archive of the National Diet Library.**
  It holds sites of public bodies, universities and organisations, and electronic magazines, with captures from 2000 on.
  Its full-text search answers a script: `https://warp.ndl.go.jp/search?keyword=<words>&target=internet`.
  The words can also be a web address.
  Trap: `target=inlibrary` gives pages that a person can read only inside the library.

## Shops and auctions

- **Yahoo!オークション, live and closed auctions.**
  Its search of closed auctions is `https://auctions.yahoo.co.jp/closedsearch/closedsearch?p=<words>`.
  It shows about the last 180 days.
  Trap: it shows only a notice to a reader in the EEA or the UK, so test it with a common word first.
  Until 2023-11-01 the name was ヤフオク!, and many people still write it, so search both names on the web.
- **Older closed auctions of Yahoo.**
  Two sites keep items with the price and the photos.
  Search the web for the auction ID or the title, and give the links to the user.
  - Aucfan: `https://aucfan.com/search1/q-<words>/s-ya`, with the item pages `https://aucview.com/yahoo/<ID>/`.
    It gives HTTP 503 with a notice of emergency maintenance, and old results need a paid account.
    The Wayback Machine has some items: `lmt wayback "aucview.com/yahoo/<ID>/"`.
  - Aucfree: `https://aucfree.com/items/<ID>`.
    It refuses a script (HTTP 403).
- **Mercari, a flea market.**
  `https://jp.mercari.com/search?keyword=<words>&status=sold_out` gives the sold items, which stay until the seller deletes them.
  The results load with scripts, so use the browser of the harness, or give the link to the user.
  Save the page when you find an item, because its photos and its text are evidence.
- **Suruga-ya, a second-hand shop.**
  It sells anime, games, VHS, LD, doujinshi and magazines: `https://www.suruga-ya.jp/search?category=&search_word=<words>`.
  It refuses a script with a Cloudflare challenge, so give the link to the user.
- **A seller that sends only inside Japan.**
  A proxy buyer buys and sends for a user outside Japan: `https://buyee.jp/` or `https://www.fromjapan.co.jp/`.
  Both refuse a script (HTTP 403).

## Schedules and databases

- **NHK Chronicle (NHKクロニクル), the schedules of NHK from its official records.**
  It covers General TV from 1953, Educational TV from 1959, satellite TV from 1984, and radio from 1992-04-01.
  By title or person: `https://www.nhk.or.jp/archives/chronicle/search/?keyword=<words>`.
  By date: `https://www.nhk.or.jp/archives/chronicle/timetable/?date=<YYYY-MM-DD>&channel=0`, where 0 is General TV and 1 is Educational TV.
  Trap: the results load with scripts, and a browser with no window gets no page, so give the link to the user.
  Trap: it has only the schedules of Tokyo.

- **The data set of the Media Arts Database (メディア芸術データベース).**
  It gives the dates, the count of episodes, the station, the staff and the cast of anime, and data of games and manga.
  Download one part, and search in the file:

  ```bash
  curl -sL -A "lost-media-toolkit" -o files/madb-207.zip "https://github.com/mediaarts-db/dataset/releases/latest/download/metadata207_json.zip"
  unzip -p files/madb-207.zip | jq -c '."@graph"[] | select(tostring | test("ひみつのアッコちゃん"))'
  ```

  Change the number for another part: 207 TV anime series, 208 TV anime specials, 201 TV anime programmes, 202 anime video releases, 205 anime films, 301 game packages, 102 issues of manga magazines.
  `https://mediaarts-db.artmuseums.go.jp/` has the same data, but it shows nothing without scripts.

- **TV Drama Database (テレビドラマデータベース)**, for the station, the dates and the staff of Japanese TV dramas: `https://www.tvdrama-db.com/`.
  It refuses a script (HTTP 403, checked 2026-12), so give the link to the user.

## Libraries and magazines

The National Diet Library (NDL) receives a copy of each publication of Japan, with magazines such as TV guides.

- **NDL Search, for the NDL and many other Japanese libraries.**
  Its API needs no key and gives RSS:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://ndlsearch.ndl.go.jp/api/opensearch" --data-urlencode "title=ウルトラマン 番組" --data-urlencode "cnt=20"
  ```

  Use `title=`, `creator=` or `any=` for the field, and `cnt=` for the count of results.
  Each `<item>` has a `<link>` to the record, and `<openSearch:totalResults>` gives the count.

- **The NDL Digital Collections, scans with a full-text search.**
  `https://dl.ndl.go.jp/search/searchResult?keyword=<words>` searches books, magazines and old sound recordings (歴史的音源).
  The results load with scripts, so use the browser of the harness, or give the link to the user.
  Trap: only a scan with ログインなしで閲覧可能 is open to all.
  送信サービスで閲覧可能 needs a registered user who lives in Japan, and 国立国会図書館内限定 needs a visit.
  For these, give the user the record and its level.

- **The Collaborative Reference Database (レファレンス協同データベース).**
  It holds questions to Japanese libraries with the answers and their sources, for example about an old programme, song or story.
  Its API needs no key and gives XML:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://crd.ndl.go.jp/api/refsearch" --data-urlencode "type=reference" --data-urlencode 'query=anywhere all "アニメ タイトル"' --data-urlencode "results_num=20"
  ```

  Trap: a long everyday phrase gives nothing, so use two or three nouns.

- **Oya Soichi Bunko (大宅壮一文庫), popular magazines.**
  Use it for articles about TV programmes and celebrities that the NDL index does not have.
  `https://www.oya-bunko.or.jp/` sends copies for a fee: 150 JPY for a page and 500 JPY for the order, plus the post.
  Its index of articles is also a paid service, which some libraries have.

- **The archive of the newspaper *Yomiuri Shimbun* (ヨミダス)**: `https://yomidas.yomiuri.co.jp/`.
  It is a paid service that some libraries have, and it refuses a script (HTTP 403, checked 2026-12).

## Broadcast and film archives

- **The Broadcast Library (放送ライブラリー) in Yokohama.**
  The public can watch its TV and radio programmes, commercials and newsreels on site, free of charge.
  Search it before you call a Japanese programme lost: `https://www.bpcj.or.jp/program/search/`.
  For a commercial, search the advertiser, the agency or the production company.
  Trap: the results load with scripts, and a plain request always shows 0 件.
  Open `https://members.bpcj.or.jp/iframe/program/search?word=<words>` in the browser of the harness, or give the link to the user.
- **The NHK project for lost programmes (番組発掘プロジェクト).**
  It collects home recordings of NHK programmes that the NHK archive does not hold.
  Read its list of finds, with filters for the genre and the year, before you call an NHK programme lost: `https://www.nhk.or.jp/archives/hakkutsu/news/`.
  Trap: the list loads with scripts, and a browser with no window gets no page, so give the link to the user.
  A user with an old recording of an NHK programme can offer it to the project.
- **Japanese Animated Film Classics, early animation of the national film archive.**
  `https://animation.filmarchives.jp/works` lists the films by year and by title, free to watch.

## Versions, dubs and copies outside Japan

- **A withdrawn episode.**
  Look for home recordings of KIKU in Hawaii, which aired Japanese programmes with English subtitles.
  `List of Japanese-language television channels` on Wikipedia gives more stations under "Other countries".
- **The first TV dub of a foreign film.**
  Search the title with 初回放送版 and 吹き替え, and ask collectors for open-reel tapes too.
- **More than one version of a withdrawn work.**
  Copies can differ in the cuts, the commercials of the sponsor, the length and the language.
  Search for `<title> バージョン違い`, list the names of the versions, and search each name before you call the work complete.

## Peer-to-peer networks

People shared some Japanese recordings only on the networks of Japan: Winny, Share and Perfect Dark.
The toolkit has no client for them, and you do not run such a program, so give the user this fact as information only.
