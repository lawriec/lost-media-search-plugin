# 2026-12-23: facts from the saved answers of the tests

A report for PRD 0003, from the design session.
The specification uses these facts, and no report of an agent in this folder holds them.
The design session calculated each one on 2026-12-23 from the answers that the tests of that day saved.
The saved answers and the scripts were in a temporary folder, and they are not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## 1. Kagi

The data is the list of calls of the Kagi probes, and the saved answer of each call.
`2026-12-23-probe-kagi-search.md` describes calls 1 to 134.
`2026-12-23-compare-kagi-brave.md` and `2026-12-23-compare-niche-pages.md` describe the later calls.

| Fact | Value |
| --- | --- |
| Calls | 227, from 12:53 to 14:14 UTC |
| Status | 200 for each call |
| Cost | 2.724 USD, which is 227 x 0.012 USD |
| Time of a call, all 227 | A median of 1.76 s, a minimum of 0.31 s and a maximum of 4.33 s |
| Time of a call, the first 134 | A median of 1.92 s |
| Pace of the client | 0.6 s or more between two calls |

Call 139 asked for `(site:neocities.org OR site:geocities.ws OR site:angelfire.com OR site:tripod.com) Vin Scelsa radio show recordings`, with safe search off.
Its answer has 25 results: 5 of `neocities.org`, 7 of `geocities.ws`, 6 of `angelfire.com` and 7 of `tripod.com`.
Calls 53 and 69 asked for `site:angelfire.com cartoon episode guide` and `site:angelfire.com cartoon`, with the default safe search.
Each of the two answers is empty.

The table gives the number of results, in all groups of all 227 answers, whose host is the named host or a subdomain of it.
The hosts are those of the three sets of sites that the specification proposes.

| Set | Host and number of results |
| --- | --- |
| `wikis` | `lostmediawiki.com` 228, `lostmediaarchive.fandom.com` 64, `lostmedia.fandom.com` 5, `lostmedia.wikidot.com` 3, `lostmediawiki.ru` 4, `tvtropes.org` 97, `avid.wiki` 6, `tcrf.net` 0, `hiddenpalace.org` 2, `unseen64.net` 1 |
| `forums` | `forums.lostmediawiki.com` 76, `proboards.com` 7, `tapatalk.com` 3, `originaltrilogy.com` 7, `tvforum.co.uk` 2, `tvforen.de` 48, `animesuperhero.com` 2, `forum.arjlover.net` 3 |
| `old-hosts` | `oocities.org` 79, `geocities.ws` 56, `geocities.restorativland.org` 29, `neocities.org` 18, `angelfire.com` 7, `tripod.com` 7, `homestead.com` 2, `free.fr` 1, `web.fc2.com` 3, `biglobe.ne.jp` 3 |

The number for `lostmediawiki.com` includes the 76 results of its forum.
No query of the probes named `tcrf.net`.

## 2. The torrent indexes

The data is the saved answers of the test in `2026-12-23-research-direct-routes.md`, from 10:45 to 10:48 UTC.

- **The Pirate Bay.**
  A search with no result gave one row, with the `id` 0, the name "No results returned" and a hash of 40 zeros.
- **BT4G.**
  The RSS answer of the first search has 15 items.
  An item has a title, a magnet link, an address, a date and a description.
  The description holds the name, the size as text, the kind and the hash.
  No field gives the seeds.
- **Bitsearch.**
  The page of the first search has 40 magnet links for 20 different hashes, so each hash is there two times.
  Each `=` of a magnet link is written as `&#x3D;`.
  A date has the form month, day, year, such as `10/28/2018`.
- **The size.**
  One torrent is in the answers of three indexes.
  The Pirate Bay gives its size as 297,994,240 bytes.
  BT4G gives `284.19MB`, and Bitsearch gives `284.19 MB`.
  297,994,240 divided by 1,048,576 is 284.19, so these two indexes count in units of 1,024.

## 3. Common Crawl

The data is the log of one run of the prototype in `2026-12-23-prototype-commoncrawl-index.md`.
The run looked for one address in each of the 131 crawls, with reads of 64 KiB from `cluster.idx`.
It started each search at the relative position of the crawl before.

| Fact | Value |
| --- | --- |
| Range requests to `cluster.idx` for one crawl | 1 to 13, with a median of 5 |
| Crawls that needed 1 request | 7 |
| Crawls that needed 13 requests | 2: `CC-MAIN-2012` and `CC-MAIN-2018-34` |
| Range requests to `cluster.idx`, all crawls | 697 |

## 4. The browser

Playwright installed a Chromium for the test in `2026-12-23-probe-browser-pages.md`.
Its folder, `chromium-1260`, has 426 MB on the Linux computer of the test.
The size of the download was not measured.
