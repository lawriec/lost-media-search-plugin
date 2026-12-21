# China and Korea

This file gives the search engines, video sites, forums, databases and shops that hold Chinese and Korean media, the terms that find it, and the sites that refuse automated readers.

- Chinese: scripts and terms
- Chinese search engines
- Chinese video sites
- Chinese forums and databases
- Baidu Wangpan
- Korean: terms
- Korean search engines and communities
- Korean archives and video
- Korean shops

## Chinese: scripts and terms

- Mainland China writes simplified characters, and Taiwan and Hong Kong write traditional characters.
  Search in both, because a programme of Taiwan or Hong Kong often has a mainland re-upload with a simplified title.
- Hong Kong media is often in Cantonese (粤语), and a Mandarin dub (国语配音) can have a different title.
  A dub made in Taiwan is 台配.

| Term | Meaning |
| --- | --- |
| 怀旧, 童年回忆 | nostalgia, childhood memory |
| 广告, 片头, 片尾 | commercial, opening, ending |
| 录像带, 录像 | videotape, recording |
| 电视台, 动画片 | TV station, cartoon |
| 失传, 绝版 | lost (of a work), out of print |
| 失传媒体 | lost media |
| 搬运 | a re-upload from another site |
| 生肉, 熟肉 | raw (no subtitles), with Chinese subtitles |
| 求资源, 寻找 | asking for files, looking for |

## Chinese search engines

- Baidu (`baidu.com`) indexes the Chinese web much more deeply than other engines.
  It gave a captcha to a plain request (checked 2026-12).
- A web search with the Chinese language setting finds part of the Chinese web, but it misses many forum posts.
- When you need a deeper search, give the user the exact Baidu query, and ask the user to open it and give you the results.

## Chinese video sites

- Bilibili (`bilibili.com`) keeps many re-uploads of media that YouTube and Niconico deleted, often Japanese anime, commercials and music videos.
  Search it when other video sites give nothing for Japanese or international media.
- Search Bilibili with the Chinese title, the original title and the term 搬运.
  The description of a re-upload often names its source (来源), which can lead to an older copy.
- The search page `https://search.bilibili.com/all?keyword=<term>` gave video IDs (`BV...`) to a plain request (checked 2026-12).
- yt-dlp got HTTP 412 from Bilibili from a VPN address, because of the risk control of the site (checked 2026-12).
  If a download fails in this way, tell the user, and give the link.
- Youku, iQIYI and Sohu Video (`tv.sohu.com`) are licensed streaming services, and they answered a plain request (checked 2026-12).
  Their programme pages list the episodes of a Chinese series, so they can confirm that a series and an episode existed.

## Chinese forums and databases

- Baidu Tieba (`tieba.baidu.com`) has one forum (吧) for each subject.
  Some of its groups preserve closed online games and services, also Japanese ones, and they share asset packages and offline copies.
  Tieba gave a security check (HTTP 403) to a plain request, also through the page translation of Google (checked 2026-12).
  Find posts with a web search with `site:tieba.baidu.com`, then give the links to the user.
- Douban (`douban.com`) is the main Chinese database of films, TV series, books and music, with episode lists and comments.
  It has entries for Chinese media that no English database lists.
  A plain request for an entry went to a security check (checked 2026-12), so find entries with a web search with `site:douban.com`.
- Moegirl (`zh.moegirl.org.cn`) is a Chinese wiki about anime, comics and games, and it answered a plain request (checked 2026-12).
- Baidu Baike (`baike.baidu.com`) is a Chinese encyclopedia with pages for many TV programmes.
- Weibo sent a plain request to a visitor check (checked 2026-12).
  Find posts with a web search, or give the link to the user.

## Baidu Wangpan

Baidu Wangpan (百度网盘, `pan.baidu.com`) is a Chinese file host.
Links to it in forum posts often hold files that are nowhere else.
A download needs a Baidu account with a Chinese phone number.
Give the user the link and this fact.

## Korean: terms

Search in Hangul, because Korean pages seldom give a romanized title.

| Term | Meaning |
| --- | --- |
| 옛날 광고, 추억의 광고 | old commercial, nostalgic commercial |
| 추억의 만화 | nostalgic cartoon |
| 방영, 재방송 | broadcast, rerun |
| 녹화, 비디오 | recording, videotape |
| 미방영, 결방 | unaired, a broadcast that did not happen |
| 유실 | lost (of a tape or an episode) |
| 더빙, 한국판 | dub, Korean version |
| 오프닝, 엔딩 | opening, ending |
| 찾습니다, 아시는 분 | I am looking for, does anyone know |

Many Japanese cartoons aired in Korea with a Korean title and no credit to Japan.
So a Korean viewer can remember a Japanese cartoon as Korean.

## Korean search engines and communities

- Naver (`naver.com`) is the main Korean search engine and portal.
  Its search page gave results with links to Naver Blog posts to a plain request (checked 2026-12).
- Naver Blog, Naver Cafe and Naver Knowledge iN (지식iN) hold most Korean discussion of old media.
- A Naver Cafe or a Daum Cafe is a forum, and a cafe can open a post only to its members.
  When a result needs a membership, give the link to the user.
- Daum (`daum.net`) is the second Korean portal, with its own cafes.
- Namu Wiki (`namu.wiki`) is a large Korean wiki with detailed pages about programmes, and it lists lost episodes as 유실.
  It gave a challenge (HTTP 403) to a plain request (checked 2026-12), so use an archived copy or give the link to the user.

## Korean archives and video

- The Korean Film Archive (`koreafilm.or.kr`) keeps the Korean Movie Database KMDb (`kmdb.or.kr`), with credits and release data of Korean films.
  Its YouTube channel "Korean Classic Film" shows classic Korean films for free.
- KBS shows old programmes on its YouTube channel "옛날티비 : KBS Archive" (checked 2026-12).
  Search that channel before you call a KBS programme lost.

## Korean shops

- Bunjang (번개장터, `bunjang.co.kr`) is a second-hand market, and it answered a plain request (checked 2026-12).
- Gmarket (`gmarket.co.kr`) gave HTTP 403 to a plain request (checked 2026-12), so give the link to the user.
- A purchase is the user's decision.
