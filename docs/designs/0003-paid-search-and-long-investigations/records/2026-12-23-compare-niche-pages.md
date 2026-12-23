# 2026-12-23: Kagi against Brave for deep pages on small sites

The report of a comparison for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format.
A file that the text names by a relative path, such as `raw/061.json` or `scripts/`, was in a temporary folder, and it is not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Kagi and Brave: which API finds more deep pages on niche sites and on sites that are not in English?

### 1. The run

- Date: 2026-12-23, 14:08 to 14:14 UTC.
- Kagi: 58 calls (52 + 6), 0.70 USD at 0.012 USD for each call.
  The probe is at 227 of 240 calls.
- Brave: 63 calls (52 + 11), 0.32 USD at 0.005 USD for each call.
  The probe is at its limit, 250 of 250 calls.
- Failures: 0.
  All 121 calls gave status 200.
  The modules refused no call.
- I sent one request for each page and did not send a refused request again with a different name.
  These sites did not give a page, and they are not in the test:
  - Status 401, 403 or 429: toonhound.com, tv-timewarp.co.uk, retro-media-tv.de, dabingforum.cz, 22-91.ru, librewiki.net, extmovie.com, latarniaforums.yuku.com, maniadb.com (album pages), fernsehenderddr.de, dvdprime.com.
  - A browser check or an empty answer: djuna.kr, missingepisodes.proboards.com.
  - A server error or no connection: pgr21.com, tvmuseum.ru, dohtem.com, siglandia.net, pdxhistory.com, kiddiematinee.com, lostlevels.org, oocities.org, milwaukee-horror-hosts.com, carosello.tv, zx.cz, arcadeitalia.net, parkoz.com, roobarbsforum.net, forums.mst3k.com.
  - The search engine Marginalia refused each query with status 429.
    I sent 6 queries, and then 15 more in a second run.
    The second run was an error: I had to stop after the first refusals.

### 2. The method

1. I read sites directly and selected 52 pages on 51 sites: 26 niche pages in English and 26 pages in 10 other languages.
2. I wrote the address, the facts, the query and the accepted other addresses of each page to `targets.json` before the first API call.
   The file did not change after that (`targets.sha256`).
3. Each query has 4 to 9 words in the language of the page, and no operator.
4. I sent each query one time to each API.
   Kagi gave 33 results for each call on average, and Brave gave 19 (its maximum is 20).
5. "Found" means that a result has the address of the page.
   The host, `www.`, `m.`, `http`, the fragment and the end slash are normalised.
6. In the second step I sent `site:<host>` and two words of the page, for 11 of the Brave misses and for the 6 Kagi misses.

The routes: my own knowledge of a site and then its index 23, the seed files of the skill and then the index of the site 10, Wiby 8, Hatena Bookmark 4, the link list of a site 3, the Neocities search 3, the RawWeb index 1.

### 3. All 52 targets

"no" means that the API gave no page of the site. "site only" means that it gave a different page of the site.
The page was never only in another result group.
The address of each page is in `targets.json`.

| id | group | site | query | Kagi rank | Brave rank | second step |
|---|---|---|---|---|---|---|
| n01 | niche | detroitmemories.homestead.com | Maureen Bailey WJR youth chorus Detroit 1950 memories members | no | no | Kagi: other pages only |
| n02 | niche | big13.net | 1959 Tampa horror movie host couple Ed Peg Scott | 12 | no | Brave: other pages only |
| n03 | niche | jedisparadise.co.uk | 1982 cartoon dog narrated Roy Kinnear Goblin Gobble Sadie | 13 | 3 | - |
| n04 | niche | sfxb.co.uk | X-Bomber CGI demo screenplay 2001 EDF freighters Mars Alliance | 1 | 1 | - |
| n05 | niche | percyfaith.info | Joe Brechner founding WGAY Silver Spring radio station memories | 3 | site only | Brave: rank 1 |
| n06 | niche | mwotrc.com | Joy Boys fan letters McDonald's commercial 1963 Rockville kid | 1 | 1 | - |
| n07 | niche | atariprotos.com | unreleased 1983 Atari 2600 Dukes of Hazzard Mark Hahn | 4 | 4 | - |
| n08 | niche | gamesthatwerent.com | cancelled Beyond Belief C64 game 1993 horizontally scrolling Rubicon | 1 | 1 | - |
| n09 | niche | clevelandclassicmedia.blogspot.com | 1958 Cleveland Christian FM station first program schedule Moody | 1 | 1 | - |
| n10 | niche | kindertrauma.com | 1970s TV movie abused boy ghost girl hit car | 2 | no (same document at another address: 1) | - |
| n11 | niche | tvforum.co.uk | Crisis Command plague episode 2004 BBC Four discussion | 10 | 3 | - |
| n12 | niche | curiousbritishtelly.co.uk | Coal Hole Club Grumbleweeds 1973 BBC1 children's show | 5 | 2 | - |
| n13 | niche | platypuscomix.com | 1983 CBS Saturday morning preview special Boss Hogg video | 21 | 9 | - |
| n14 | niche | geocities.restorativland.org | 1990s anti-Barney homepage cease and desist Lyons Partnership sounds | no | no | Kagi: other pages only |
| n15 | niche | inthe00s.com | 1987 Fox teen spy show Jonathan Ward Eleanor Donahue | no | no | Kagi: rank 3 |
| n16 | niche | turnipnet.com | Ray Alan ventriloquist puppet Mikki Martian 1958 Biddy Baxter | 1 | 1 | - |
| n17 | niche | 70slivekidvid.com | McDuff ghost sheepdog veterinarian 1976 NBC Jack Lester cast | 12 | 4 | - |
| n18 | niche | egorschamber.com | Macabra horror movie hostess Omaha Nebraska 1982 1985 | 6 | 1 | - |
| n19 | niche | textfiles.com | Liquid Television MTV 1991 episode guide 1992 Edgar Slack | 16 | no | Brave: rank 1 |
| n20 | niche | digger.org | Rob Sleath Windmill games Digger programmer unreleased PeeWee | 1 | 1 | - |
| n21 | niche | vipondweb.neocities.org | Patty Maloney rare TV roles Don't Call Us pilot | 14 | no | Brave: other pages only |
| n22 | niche | iroiro.neocities.org | 30 minute OVA shoujo manga Kusuko Mishima review | 1 | 1 | - |
| n23 | niche | upallnight.neocities.org | Pizza Hut Halloween commercials Pizza Head Goosebumps Casper puppets | 1 | 1 | - |
| n24 | niche | bsnpubs.com | Tops Records Los Angeles 1947 Carl Doshay soundalike label | 1 | 1 | - |
| n25 | niche | rugratonline.free.fr | Nickelodeon TV Guide schedule May 1987 Turkey Television Spartakus | 1 | 1 | - |
| n26 | niche | erbzine.com | 1936 Tarzan radio serial Burton-Ashleigh expedition lost city Tohr | 1 | 1 | - |
| f01 | Japanese | w.atwiki.jp | 1992年 日本テレビ 早朝 CM 君が代 ロック 家庭教師 放送中止 | 1 | 1 | - |
| f02 | Japanese | www2u.biglobe.ne.jp | 発売中止 スーパーファミコン クトゥルーレポート ヴィジット 幻のソフト | 1 | no | Brave: a link below result 1 |
| f03 | Japanese | kanchan707.blog.fc2.com | 九州 ローカルCM 歌手 山崎真公子 肥前夢街道 なんばん往来 | 1 | 1 | - |
| f04 | Japanese | asahi-net.or.jp | 金子吉延 子役 1955年生まれ 劇団あすなろ 出演作 リスト | 4 | 2 | - |
| f05 | Japanese | webzakki.com | スーパーカセットビジョン 少年時代 ハイスコア ノート ネビュラ 思い出 | 1 | site only | Brave: other pages only |
| f06 | Russian | staroetv.su | реклама Менатеп 1991 молчащий диктор Центральное телевидение Известия | 1 | 1 | - |
| f07 | Russian | mults.info | мультфильм Караваев 1971 Госавтоинспекция правила движения три квитанции | 19 | 3 | - |
| f08 | Russian | forum.arjlover.net | Макар Следопыт полная версия вырезанная сцена 2 серия DVD | 1 | 1 | - |
| f09 | Russian | zxpress.ru | ZX Spectrum 1997 обзор Return Home 4 Андрей Казаков | 3 | site only | Brave: other pages only |
| f10 | Korean | nemo838.tistory.com | 화이트 다이아몬드 고전 롤플레잉 게임 윈도우95 실행 방법 | 4 | 5 | - |
| f11 | Korean | mirugi.com | 박찬욱 올드보이 2003 인터뷰 아즈망가 대왕 멋지다 마사루 | site only | no | Kagi: other pages only |
| f12 | Korean | mirugi.com | 로미오의 푸른 하늘 29화 알프레도 마지막 대사 | 10 | no | Brave: other pages only |
| f13 | Chinese | bbs.peiyin.com | 血洗乐园 1973 长影 译制 配音演员 陆建艺 孙敖 | no (same document at another address: 1) | site only | Kagi: other pages only |
| f14 | Chinese | chawyehsu.com | 虚幻勇士 动画 字幕组 Code Lyoko China 论坛 回忆 | 1 | 1 | - |
| f15 | Chinese | tvcmbase.com | 八達通 2005 日日賞 香港 電視廣告 | 3 | 1 | - |
| f16 | German | zeichentrickserien.de | Walross Antje Janosch Zeichentrickserie 2003 Rumskuddelkoog Folgen | 3 | no | Brave: other pages only |
| f17 | German | fernsehmuseum-hamburg.de | Familie Schölermann Folge Vater Prokurist Geburtstag Mutter Hühnerbraten | 1 | no | Brave: other pages only |
| f18 | German | tvforen.de | Gerhard Klarner Spielshow 80er Nachrichten vertonte Satzzeichen vorgelesen | no | no | Kagi: other pages only |
| f19 | French | planete-jeunesse.com | marionnettes Guignol 1974 ORTF Luigi Tirelli Pierre Willemin série | 1 | 1 | - |
| f20 | French | bide-et-musique.com | générique Momo et Ursul 1979 disque CBS Francis Scaglia | 1 | 1 | - |
| f21 | French | lesanneesrecre.fr | Poochie caniche Mattel 1983 Récré A2 dessin animé | 1 | 1 | - |
| f22 | Spanish or Portuguese | infantv.com.br | Zebrinha loteria esportiva Fantástico 1975 Borjalo voz dubladora | 8 | 3 | - |
| f23 | Spanish or Portuguese | brincabrincando.com | série juvenil RTP2 1996 Sérgio Godinho genérico significado palavras | 13 | no | Brave: rank 1 |
| f24 | Spanish or Portuguese | computeremuzone.com | juego Spectrum Filemón busca Mortadelo Alfonso Borro 1988 | 1 | no (same document at another address: 1) | - |
| f25 | Polish | nostalgia.pl | program popularnonaukowy Roman Kanciruk czołówka Jarre Equinoxe | 5 | 2 | - |
| f26 | Italian | sigletv.net | Ispettore Nasy cartone 1980 Marco Pagot sigla Giorgio Laneve | 1 | 1 | - |

### 4. The counts

| Group | Pages | First 10: Kagi / Brave | First 20: Kagi / Brave | Anywhere: Kagi / Brave | The two | Kagi only | Brave only | None |
|---|---|---|---|---|---|---|---|---|
| All | 52 | 38 / 33 | 45 / 33 | 46 / 33 | 33 | 13 | 0 | 6 |
| Niche, English | 26 | 17 / 18 | 22 / 18 | 23 / 18 | 18 | 5 | 0 | 3 |
| Not English | 26 | 21 / 15 | 23 / 15 | 23 / 15 | 15 | 8 | 0 | 3 |
| Japanese | 5 | 5 / 3 | 5 / 3 | 5 / 3 | 3 | 2 | 0 | 0 |
| Russian | 4 | 3 / 3 | 4 / 3 | 4 / 3 | 3 | 1 | 0 | 0 |
| Korean | 3 | 2 / 1 | 2 / 1 | 2 / 1 | 1 | 1 | 0 | 1 |
| Chinese | 3 | 2 / 2 | 2 / 2 | 2 / 2 | 2 | 0 | 0 | 1 |
| German | 3 | 2 / 0 | 2 / 0 | 2 / 0 | 0 | 2 | 0 | 1 |
| French | 3 | 3 / 3 | 3 / 3 | 3 / 3 | 3 | 0 | 0 | 0 |
| Spanish or Portuguese | 3 | 2 / 1 | 3 / 1 | 3 / 1 | 1 | 2 | 0 | 0 |
| Polish | 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 | 0 | 0 | 0 |
| Italian | 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 | 0 | 0 | 0 |

The last four columns use "anywhere".
The languages have 1 to 5 pages each, so a row for one language proves nothing.

**The rank.**
For the 33 pages that the two APIs found, Brave gave the better rank for 11, Kagi for 1, and 21 were equal.
The page was at rank 1 for 24 queries with Kagi and for 22 with Brave.

**The same document at another address.**
Three misses in the strict count are the target document at an address that was not in my list: n10 and f24 for Brave, and f13 for Kagi.
I saw this only after the run, so the strict count stays the main result.
With these three, "anywhere" is Kagi 47 and Brave 35.

### 5. The exact McNemar test

| Pages | Measure | Kagi only | Brave only | p |
|---|---|---|---|---|
| 52 | First 20 | 13 | 1 | 0.0018 |
| 52 | Anywhere in the call | 13 | 0 | 0.0002 |
| 52 + the earlier 14 | First 20 | 17 | 1 | 0.0001 |
| 52 + the earlier 14 | Anywhere in the call | 17 | 0 | 0.00002 |

More tests, which the task did not ask for:

| Pages | Measure | Kagi only | Brave only | p |
|---|---|---|---|---|
| 52 | First 10 | 9 | 4 | 0.27 |
| 26 niche, English | First 20 | 5 | 1 | 0.22 |
| 26 niche, English | Anywhere | 5 | 0 | 0.06 |
| 26 not English | First 20 and anywhere | 8 | 0 | 0.008 |
| 52, with the same document at another address | First 20 | 12 | 1 | 0.003 |
| 52, with the same document at another address | Anywhere | 12 | 0 | 0.0005 |

The first 10 results show no clear difference.
Two effects work against each other there.
Of the 13 pages that only Kagi found, 9 are in its first 10 and 4 are at ranks 12 to 16.
But 4 pages (n03, n13, n17, f07) are in the first 10 of Brave and only at ranks 12 to 21 of Kagi.
The earlier 14 pages came from a different selection, and most of them have a link from one large wiki.
Thus the test on 66 pages mixes two samples.

### 6. The pages that each API misses

**Brave missed 19 pages.**
Kagi found 13 of them.

- For 6 of the 13, Brave has the document.
  The `site:` query gave n05, n19 and f23 at rank 1, and f02 as a link below result 1.
  The main run gave n10 and f24 at another address.
  For four of these six the ranking failed, not the index.
- For 7 of the 13 (n02, n21, f05, f09, f12, f16, f17), the `site:` query gave only other pages of the same site.
  Brave knows these 7 sites, but it did not show the deep page.
  This agrees with an index that holds fewer deep pages of a site.
  It is not proof that the page is absent.
- The kinds of page: an inner page of a hobby site, an old Japanese home page, an episode page or a series page of a German site, an article in a Russian disk magazine, and a plain text file.

**Kagi missed 6 pages, and Brave missed the same 6.**

- For 2 of the 6, Kagi has the document: n15 (rank 3 with `site:`) and f13 (at another address, rank 1 in the main run).
- For 4 of the 6 (n01, n14, f11, f18), the `site:` query gave only other pages of the site.
- The kinds of page: two forum threads, a page of a GeoCities mirror, a page of an old Homestead site, a Korean blog post, and a Chinese forum thread.
- I had no Brave calls left to do the second step for these 6 pages.

### 7. The answer

1. Kagi finds more of these pages: 46 of 52, and Brave finds 33 of 52.
   Brave found no page that Kagi missed.
2. The difference is clearest for the pages that are not in English: 23 of 26 against 15 of 26.
3. For niche pages in English the direction is the same (23 against 18), but this sample is too small to be sure.
4. In the first 10 results the two are near each other (38 against 33), and Brave often gives the better rank.
   Thus the full advantage of Kagi needs a reader who looks at 20 results.
5. How sure: high that Kagi finds more in one call, on pages of this type.
   Low for each single language, and low for the exact size of the difference.
   If the choice is one API for this work, this test supports Kagi.

### 8. The limits of this test

- One agent did all the work: I read each page and then wrote its query.
  A real searcher knows less, so the true rates are probably lower for the two APIs.
- 23 of the 52 pages came from my own knowledge, and 10 from the seed files of the skill.
  Such sites are possibly better known than a random niche site.
  Kagi found 19 of these 23 and Brave 12.
  For the 19 pages from the other routes, Kagi found 18 and Brave 14.
- The sample has only pages that are on-line, that let a simple client read them, and that have their text in the HTML.
- One call of Kagi costs 2.4 times one call of Brave.
  I did not ask for a second page of Brave results, so I do not know how many of the 13 pages it holds.
  Two Brave calls cost 0.010 USD, less than one Kagi call.
- Kagi gives more results for each call.
  This is not the reason for the difference: only one page (n13) was below rank 20 at Kagi.
- One run on one day, with safe search off, no country and no language parameter.
  A country or a language parameter can change the result of the two APIs.
- The sizes for each language are 1 to 5 pages.
- The test measures only if a known page is found.
  It does not measure the quality of the other results.
