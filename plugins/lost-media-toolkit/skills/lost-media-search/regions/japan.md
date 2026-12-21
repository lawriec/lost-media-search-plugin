# Japan

This file gives the search engines, video sites, communities, shops, auctions and archives that hold Japanese media, and the Japanese terms that find it.

- Search engines
- Terms
- Video sites
- Communities and wikis
- Shops and auctions
- The National Diet Library
- Broadcast archives
- Peer-to-peer networks

## Search engines

- Do the web search in Japanese, with the Japanese language setting.
  With that setting, Japanese blogs, forum copies and film databases come to the top.
- The services of Yahoo Japan are not available to users in the EEA and the UK since 2022-04-06.
  A plain request from the test machine got this notice and HTTP 403 (checked 2026-12).
  This also stops the auctions of Yahoo Japan for such a user, so tell the user this fact before you plan a step on these sites.
- Search the Japanese title, and not a translation of the English title.
  A Japanese release often has a title that has no relation to its English title.

## Terms

Add these words to the title or to a short description.
Sellers, uploaders and forum users write them.

| Term | Meaning | Use |
| --- | --- | --- |
| 幻の | "phantom" | Media that people remember but cannot see now. |
| 未ソフト化 | never on home video | A programme or film with no VHS, LD or DVD release. |
| 未放送, 欠番 | unaired, missing number | An episode that did not air, or that the owner took out of reruns and releases. |
| 封印作品 | sealed work | A work that its owner withdrew. |
| 再放送 | rerun | A later broadcast, often on a local station. |
| 録画, エアチェック | recording, off-air recording | A copy that a person recorded at home. |
| CM, 番宣, 予告 | commercial, programme promo, trailer or next-episode preview | Short broadcast material. |
| アイキャッチ, OP, ED | eyecatch, opening, ending | The parts of an anime episode that people often upload alone. |
| ローカルCM, ローカル番組 | local commercial, local programme | Material of one regional station. |
| 発掘, 捜索, 情報求む | found, search, information wanted | Words of posts about lost media. |
| 未出, 迷宮入り | not surfaced, unsolved | Words of the communities that search for lost commercials. |
| ラテ欄, 縮刷版 | the radio and TV listings of a newspaper, the reduced-size bound edition | Where to find a broadcast date in a library. |

- Listings, sellers and old posts often give the year in the Japanese era.
  Add 1925 to a year of Shōwa (昭和), and add 1988 to a year of Heisei (平成): 昭和60年 is 1985, and 平成5年 is 1993.
- Search the katakana form and the romaji form of a foreign name, because a Japanese page writes it in katakana.

## Video sites

- Niconico (`nicovideo.jp`) holds many uploads of old TV clips, commercials and anime openings from 2007 on.
  The ID of an upload by a user starts with `sm`.
- The search of Niconico through yt-dlp gave 0 items (checked 2026-12).
  Use the official search API of Niconico in its place.
  It needs no key, and it sorts by the upload date, so the oldest uploads come first:

```bash
curl -sG -A "generic-research-client/1.0" "https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search" --data-urlencode "q=CM 1989" --data-urlencode "targets=title,description,tags" --data-urlencode "fields=contentId,title,startTime" --data-urlencode "_sort=+startTime" --data-urlencode "_limit=20" --data-urlencode "_context=lost-media-search"
```

- The result is JSON, and the page of each video is `https://www.nicovideo.jp/watch/<contentId>`.
  Download a video with yt-dlp from that page.
- Many Japanese clips that YouTube and Niconico deleted survive as re-uploads on Bilibili, a Chinese video site.
  Search there with the Japanese title, and also with the Chinese title.
- Search YouTube in Japanese too.
  Uploaders of old commercials often give the year and the station in the title, for example `懐かしいCM 1987年`.

## Communities and wikis

- 5ch (before 2017, 2ch) is the large anonymous board of Japan, with threads for each programme, era and kind of media.
  The address `5ch.net` now goes to `5ch.io`, and it gave a Cloudflare challenge to a plain request (checked 2026-12).
  Find threads with a web search, and read archived copies of them.
  Summary blogs (まとめ) copy many threads, and old threads are "過去ログ".
- The wiki 未出・迷宮入りCM捜索@wiki (`https://w.atwiki.jp/commercial/`) supports a series of 5ch threads that search for Japanese commercials, since 2006.
  It has lists of searched commercials by era (年代別捜索CM一覧), a page for each commercial, and the mark 捜索完了 when a commercial is found.
  It answered a plain request (checked 2026-12).
  Read it before you search for a Japanese commercial, because it records what the searchers found and tried.
  The wiki asks for new requests in the 5ch thread and not in its comments, so a request is a public post that the user makes.
- Japanese Wikipedia gives episode lists with dates, and the list of stations that carried a programme (ネット局).
  A local station in the list can have aired an episode at a different date.
- Pixiv (`pixiv.net`) holds fan drawings, and its encyclopedia (`dic.pixiv.net`) has articles about commercials and programmes.
  A drawing of a scene can confirm a memory when no video survives.
- The encyclopedia of Niconico (`dic.nicovideo.jp`) refused a plain request (HTTP 403, checked 2026-12).
  Use an archived copy, or give the link to the user.

## Shops and auctions

- Yahoo!オークション is the main auction site of Japan.
  Until 2023-11-01 its name was ヤフオク!, and many people still use that name, so search both names.
- Mercari (`jp.mercari.com`) is a flea-market service.
  A sold item usually stays visible with the mark "SOLD", until the seller deletes it.
  Its photos and its description are evidence, so save the page when you find it.
- Suruga-ya (`suruga-ya.jp`) is a large second-hand shop for hobby goods: anime, games, VHS, LD, doujinshi and magazines.
  It gave a Cloudflare challenge to a plain request (checked 2026-12), so give the link to the user.
- Mandarake (`mandarake.co.jp`) sells second-hand anime, manga and collector goods, and it answered a plain request (checked 2026-12).
- A Japanese shop often sends only inside Japan.
  A proxy buyer, such as Buyee or FROM JAPAN, buys and sends for a user outside Japan.
  Both refused a plain request (HTTP 403, checked 2026-12).
  A purchase through a proxy buyer costs money, so it is the user's decision.

## The National Diet Library

The National Diet Library (NDL) receives a copy of each publication of Japan, with magazines such as TV guides.

- NDL Search (`ndlsearch.ndl.go.jp`) searches the NDL and many other Japanese libraries.
  Its old host `iss.ndl.go.jp` is gone.
  Its OpenSearch API needs no key, and it gives RSS 2.0:

```bash
curl -sG -A "generic-research-client/1.0" "https://ndlsearch.ndl.go.jp/api/opensearch" --data-urlencode "title=ウルトラマン 番組" --data-urlencode "cnt=20"
```

- Use `title=`, `creator=` or `any=` for the field, and `cnt=` for the count of results.
  Each `<item>` has a `<link>` to the record, and the field `<openSearch:totalResults>` gives the count.
- The NDL Digital Collections (`dl.ndl.go.jp`) hold scans of books and magazines, with a full-text search.
  A scan has one of three levels of access: open on the internet, open through the individual delivery service, or open only inside the library.
  The individual delivery service is only for registered users who live in Japan.
  So when a scan is not open on the internet, give the user the record and the level of access.

## Broadcast archives

- The Broadcast Library (放送ライブラリー, `bpcj.or.jp`) in Yokohama keeps TV and radio programmes and commercials, and the public can watch them in the library.
  Its online search (番組検索) tells if it holds a programme or a commercial (checked 2026-12).
  Search it before you call a Japanese programme lost, because a hit means that a copy exists.
- NHK runs the 番組発掘プロジェクト, which collects home recordings of NHK programmes that its archive does not hold (checked 2026-12).
  A user with an old recording of an NHK programme can offer it to the project.
  The offer is the user's decision.

## Peer-to-peer networks

Japan has its own peer-to-peer networks, such as Winny, Share and Perfect Dark, and some Japanese recordings went round only there.
The toolkit has no client for them, and you do not run such a program.
So give the user this fact as information only.
