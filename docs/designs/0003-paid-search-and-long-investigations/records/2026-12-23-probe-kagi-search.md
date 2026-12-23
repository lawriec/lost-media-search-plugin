# 2026-12-23: probe of the Kagi Search API

The report of a probe for PRD 0003, from an agent that the design session started.
The probe sent real searches with the key of the maintainer.
The text is word for word, apart from the format.
A file that the text names by a relative path, such as `raw/061.json` or `scripts/`, was in a temporary folder, and it is not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Probe of the Kagi Search API for `lmt search`

A number such as #61 is the number of a call.
The raw answer of the call is in `raw/061.json`.

### 1. The run

| Fact | Value |
| --- | --- |
| Date | 2026-12-23, 12:53 to 13:07 UTC |
| Calls | 134 (119 web searches, 15 for images, videos, news and podcasts) |
| Cost | 1.61 USD (134 x 0.012 USD, calculated from `ledger.jsonl`). The API does not tell the cost. |
| Time of a call | median 1.9 s, minimum 0.3 s, maximum 4.3 s |
| Failures | 0. Each call gave status 200. |

8 web searches gave status 200 and an empty result list: #34, #53, #54, #69, #70, #72, #81, #83.
Sections 3 and 7 explain them.

### 2. Mechanics

| Question | Result | Calls |
| --- | --- | --- |
| Results in one call | 20, 24 and 29 for the three queries. In all 111 web calls for page 1 with no `limit`: median 27, maximum 44. | #1, #4, #7 |
| Page 2 | 22, 29 and 51 results, with 19, 27 and 46 new addresses | #2, #5, #8 |
| Page 3 | 21, 24 and 56 results, with 10, 23 and 48 new addresses | #3, #6, #9 |
| `limit: 50` | No effect: the same 24 results as with no limit | #10 |
| `limit: 5` | Cuts each group to 5, not only `search` | #11 |
| Same query again | At once: the same list in the same order. After some minutes: 19 of 20, and 31 of 31 addresses are the same. | #12, #28, #29 |
| `timeout: 4` | The same 26 results as with no `timeout` (one test) | #132 |
| Images | 256 and 343 results. Many come from YouTube (75 and 109). No snippet. The image address and size are there. | #13, #14 |
| Videos | 47 and 50 results. YouTube gives 39 and 48. The others are TikTok, Bilibili, Archive.org and Facebook. Fields: `duration`, `creator_name`, `view_count`, `time`. A group `video_creator` has 11 channels. | #15, #16 |
| Videos, page 2 | 43 results, 16 new | #129 |
| Videos with included sites | Works: 69 from archive.org and 44 from dailymotion.com. `site:` in the query gives the same counts. | #126, #127 |
| Videos with `filters.before` | Works: 10 of 10 results are in the range | #125 |
| Images with included sites | Works: 88 from archive.org and 62 from flickr.com | #128 |
| News | 3 of 4 queries gave no result. The fourth gave 1 result. | #17, #18, #27, #130 |
| Podcasts | 6 and 17 results, most from Apple Podcasts and podcast hosts | #19, #20 |

**The groups in 119 web calls** (all pages):

| Group | Calls with the group | What it holds |
| --- | --- | --- |
| `search` | 111 | The result list |
| `video` | 79 | 1 to 6 videos |
| `related_search` | 59 | See below |
| `infobox` | 53 | A Wikipedia article each time |
| `image` | 46 | Up to 28 images |
| `interesting_finds` | 5 | Nothing useful: "Show HN" pages and similar |
| `listicle` | 3 | "10 forgotten cartoons" pages |
| `web_archive` | 1 | One Wayback Machine page of 2003 about lost films (#24) |
| `public_records`, `adjacent_question`, `direct_answer`, `interesting_news` | 0 | - |

- `web_archive` is almost always empty.
  The tool cannot depend on it.
  The title of the one page fits the query.
  I did not open it.
- `related_search` is weak for obscure queries.
  Good: "clockman lost media".
  Bad: "day dresses sally fashion" for `About Dressy Sally`, and titles of Korean laws for a Korean film (#87, #88).
- `time` is there for 1,537 of 3,038 results (51%).
- The median length of a snippet is 155 characters, but 124 snippets have more than 1,000 characters.
  The longest has 4,182.

**Safe search.**
The default gives the same list as `true` (#7 and #21).

| Query | Results, true and false | Same addresses | Only with false (examples) |
| --- | --- | --- | --- |
| Saki Sanobashi Go for a Punch | 29, 35 | 26 | vndb.org, igdb.com, an archive.org item, newgrounds.com |
| lost adult film 1970s missing reels | 31, 32 | 20 | r/lostmedia threads, pinklabel.tv, the one `web_archive` page |
| banned nude scene uncut television broadcast 1980s | 28, 37 | 27 | an archive.org item, tvtropes.org, mrskin.com |
| Four usual queries (a2, e1, e3, c1) | 40/39, 28/31, 24/23, 32/33 | 31, 25, 20, 32 | an r/lostmedia thread, dangerousminds.net |

With `true`, pages that are not adult pages go missing.
For e3, an r/lostmedia thread about "Clockman" and a Know Your Meme video page come only with `false`, and the known page goes from rank 8 to rank 3.
With `false`, some other addresses go missing, so the lists also differ for another reason.
The known page stayed in the list for all four usual queries.

### 3. Operators and parameters

"Text" is the title, the snippet and the address together.

| Operator or parameter | Check | Numbers | Verdict |
| --- | --- | --- | --- |
| `"exact phrase"` | The phrase is in the text | 21/21 and 31/31. Without quotes: 5/33 and 11/31. An invented phrase gives 0 results. | obeyed |
| `-word` | The word is not in the text | 0/17 and 0/12 have it. Without the operator: 2/31 and 20/29. | obeyed |
| `(A OR B)` with words | A or B is in the text | 19/29 and 29/38. 6 of the 10 failures of the first query are general pages about "animated". | partly |
| `(site:A OR site:B)` | Each result is from A or B, and both are there | 28/28: 14 from tvtropes.org, 14 from lostmediawiki.com | obeyed |
| `intitle:` | The word is in the title | 22/22 and 14/14. Without: 19/23 and 6/32. | obeyed |
| `inurl:` | The word is in the address | 3/3 and 1/1. The same words without it find 24 and 4 such addresses. | obeyed, but the lists are very short |
| `site:` | Each result is from the site | 26/26 | obeyed |
| `lens.sites_included` | Same check | 25/25, 23 the same as with `site:` | obeyed |
| `site:` with a path (`reddit.com/r/lostmedia`) | Each result is from the subreddit | 20/20 and 19/19 | obeyed |
| `-site:` (three sites) | No result is from the sites | 0/28. Without: 9/26. The groups `video` and `image` also obey. | obeyed |
| `lens.sites_excluded` | Same check | 0/29 | obeyed |
| `filetype:pdf` | The address shows a PDF | 21/22. Without: 1/38. The other one is a Library of Congress address with no file ending. | obeyed |
| `lens.file_type` | Same check | 20/21 | obeyed |
| `before:` | `time` is in the range | 28/28 | obeyed |
| `filters.before`, `lens.time_before` | Same check | 28/28 each, the same counts and dates as `before:` | obeyed |
| `after:` | `time` is in the range | 24/24, and 7 more results have no `time` | obeyed |
| `filters.after` | Same check | 24/24, and 5 more results have no `time` | obeyed |
| `after` and `before` together | Same check | 22/22 | obeyed |
| `lens.time_relative` `month`, `week` | `time` is in the last month or week | 20/22 and 22/24. 6 and 3 more have no `time`. | partly |
| `filters.after` with a date one month ago | Same check | 20/22 | partly |
| `lens_id: 1` (Forums) | The list changes to forums | 10 results, all from reddit.com | obeyed, but weak |
| `lens_id: 107` (Small Web) | The list changes to small sites | 0 results for 2 queries | not usable |
| Inline lens with 15 sites | Each result is from the 15 sites, and the last site counts | 20/20. When only site 15 is real: 24 results, all from it. | obeyed. No limit found up to 15. |
| `personalizations` `block` | The site goes away | Two calls. reddit.com stays with 5 results. | not obeyed |
| `personalizations` `raise`, `pin` | The site moves up | Rank 10 stays 10 (raise, pin). A second call with `pin` for 3 sites moves none. | not obeyed |
| `personalizations` `lower` | The site moves down | Ranks 5 to 9 stay | not obeyed |

- With `before`, each result has a `time`.
  Thus pages with no known date go missing.
- The two results out of the range in the "month" test are the same two pages of one blog.
  The three calls of this test used the query `lost media`.
- I do not know why `personalizations` has no effect.
  A setting of the key can be the cause.

### 4. Regions

"Language" is the share of results with `props.language` of the country.
"Country" is the share of sites with the country domain or a large site of the country (my list, in `scripts/p3.py`).

| Title | No region: results, language, country | With region: results, language, country | Same addresses | English title with region: language, country |
| --- | --- | --- | --- | --- |
| Japanese, 黄金バット (JP) | 31, 84%, 32% | 25, 96%, 36% | 21 | 10%, 7% |
| Korean, 로보트 태권브이 (KR) | 38, 89%, 55% | 38, 89%, 58% | 32 | 15%, 24% |
| Chinese, 铁扇公主 (CN) | 26, 77%, 42% | 18, 94%, 61% | 14 | 16%, 9% |
| Russian, Тайна третьей планеты (RU) | 32, 91%, 72% | 37, 92%, 65% | 21 | 26%, 29% |
| Czech, O parádivé Sally (CZ) | 34, 44%, 50% | 15, 7%, 27% | 13 | 0%, 7% |

- **Limit or order?**
  Neither.
  The region is not a limit: with a region, 35% to 73% of the results are from other sites.
  It is also not only an order: each list has 2 to 16 addresses that the other one does not have.
  It is a weak preference that changes the list.
- The script of the title does almost all the work.
  With no region, 77% to 91% of the results are in the language for JP, KR, CN and RU.
- A region does not translate.
  For an English title it brings few local pages (0% to 26%).
- With no region, the English titles for Japan and Czechia gave 1 of 30 and 0 of 27 results in the language.
- The Czech list with region CZ is shorter (15 against 34) and has fewer Czech pages.
  It still holds the page on csfd.cz, fdb.cz and the Lost Media Wiki.
- I first sent a wrong Czech title (`O zlobivé Sally`, #96 and #97).
  The row uses the correct title (#101, #102).
  Both lists hold the correct film on csfd.cz for the wrong title too.
- One query for each country is a small sample.

### 5. Known pages

I wrote each known page in `scripts/known.py` before I sent the queries.
"Rank" is the first rank in the group `search`.

| Id | Query | Known page | Kagi | Built-in web search | Present command |
| --- | --- | --- | --- | --- | --- |
| a1 | The Rimini Riddle Irish puppet series RTE episodes | Lost Media Wiki article | 2 | 1 | 2 of 70 |
| a2 | Blips children's TV series 2004 Spanish British | Lost Media Wiki article | 5 | 5 | 31 of 74 |
| a3 | Smokey is the Bandit original version Jackie Gleason both roles footage | Lost Media Wiki article | 3 | - | - |
| b1 | (site:geocities.ws OR site:oocities.org) AFN Berlin television radio history | The AFN Berlin fan site | 1 | - | - |
| b2 | (site:oocities.org OR site:geocities.ws) Mick Wayne Junior's Eyes guitarist | The Mick Wayne page | 1 | **no** (another oocities.org page about the band is there) | 3 of 38 |
| b3 | (site:neocities.org OR site:geocities.ws OR site:angelfire.com OR site:tripod.com) Vin Scelsa radio show recordings | vindication.neocities.org | 1 | - | - |
| c1 | Morecambe and Wise "Running Wild" 1954 recording survives | A thread on missingepisodes.proboards.com | 11 | - | - |
| c2 | Dr. No uncut version first Betamax VHS release 1982 | A thread on originaltrilogy.com | 1 | 2 (another address of the thread) | 1 of 62 |
| c3 | discovery of 131 episodes "Big Boy Now" missing British television | A thread on missingepisodes.proboards.com | 3 | - | - |
| d1 | site:reddit.com British cartoon Toy Symphony found after:2026-01-01 | One r/lostmedia thread of 2026-04-26 | 1 | **no** (no reddit.com result) | 8 of 43 |
| d2 | site:reddit.com/r/lostmedia found commercial (after 2026-01-01) | Any r/lostmedia thread of 2026 | 1 (20 of 20) | - | - |
| d3 | site:reddit.com/r/tipofmytongue cartoon 1990s VHS (after 2026-01-01) | Any r/tipofmytongue thread of 2026 | 1 (19 of 19) | - | - |
| e1 | old children's show cartoon girl in bed sees cracks in the wall turn into animals... | An article about "Cracks" | 3 | 1 | 2 of 69 |
| e2 | unaired tv pilot teenage boy travels to medieval fantasy land with a knight... | An article about "Jake's Journey" | 1 | 1 | 3 of 65 |
| e3 | creepy cartoon from early 80s nickelodeon boy in bed taken away by a clock man... | An article about "About Dressy Sally" | 8 | - | - |
| f1 | Milan Klikar režisér animátor filmografie | His page on fdb.cz, csfd.cz or filmovyprehled.cz | 1 | - | - |
| f2 | Dorothy Moskowitz singer Sesame Street cartoon Cracks interview | Her article on Wikipedia or Muppet Wiki | 4 | 1 | 7 of 59 |
| f3 | Jodorowsky's Dune documentary press kit filetype:pdf | The PDF on sonyclassics.com | 8 | - | - |

**The counts:**

| | Known page in the list | In the first 20 |
| --- | --- | --- |
| Kagi, all 18 queries | 18 of 18 | 18 of 18 (15 in the first 5) |
| Kagi, the 8 shared queries | 8 of 8 | 8 of 8 |
| Built-in web search (Claude Code `WebSearch`, standard mode) | 6 of 8 | 6 of 8 |
| Present command (`lmt search`, SearXNG) | 8 of 8 | 7 of 8 |

- **These queries do not separate Kagi from the present command.**
  Both find the known page 8 of 8 times.
  Kagi gives a shorter list with a better rank for a2, d1, e2, b2 and f2.
  The present command has a better rank for e1.
  They are equal for a1 and c2.
- The built-in web search refuses `reddit.com` as an allowed site (error 400, "not accessible to our user agent").
  For lost media this is its largest gap.
- What Kagi gives of a Reddit thread: the title, a short part of the text and the date.
  For d1 to d3, 58 of 58 results have a snippet and a date of 2026.
- The present command took 1.4 to 9.1 s for each query, and gave 38 to 74 results.
  The first call took 2.7 s, because SearXNG was installed already.
- Engines that did not answer in the present command.
  In all 8 queries: duckduckgo, luxxle, qwant, searchmysite, xprivo, zapmeta ("access denied") and unobtanium ("HTTP error").
  In 7 queries: readerfunded (timeout).
  In 3 queries: purili (HTTP error).
  `google cse`, yahoo, keenable and yandex answered each time, and yandex was empty for b2.
- `lmt search --stop` stopped the process at the end.

### 6. Proposed defaults for `lmt search`

| Default | Evidence |
| --- | --- |
| Send `filters.safe_search: false` always | The default `true` hides pages that are not adult pages, for example an r/lostmedia thread about "Clockman" (section 2). |
| Send no `limit`. Show all results of the call in the file, and the first 20 in the output. | `limit` cannot give more results. 18 of 18 known pages are in the first 20, and 15 are in the first 5. |
| One page. `--page` for more. | Page 2 brings 19 to 46 new addresses, and page 3 still brings 10 to 48. Each page costs one call. No known page needed page 2. |
| Show `search`, `video` and `web_archive`. Show the address of `infobox`. | `web_archive` came one time, and its page fits the query. `infobox` is Wikipedia each time. |
| Show `related_search` as a hint only, or not at all. Do not show `listicle` and `interesting_finds`. | Many suggestions have no relation to the subject (section 2). |
| No region if the user gives none | The script of the title gives the language. A region removes 6 to 21 addresses of the list and adds 2 to 16. |
| `--region` as a second search, not as a filter | It adds 2 to 16 new addresses for the same title. |
| Teach in the skill: `"..."`, `-word`, `site:`, `-site:`, `(site:A OR site:B)`, `intitle:`, `filetype:`, `before:`, `after:` | Each one is obeyed (section 3). |
| Teach with a warning: `OR` between words, `inurl:` | `OR` lets general pages in. `inurl:` gives 1 to 3 results. |
| Parameters are not necessary to replace an operator | `site:`, `filetype:`, `before:` and `after:` give the same or almost the same lists as the parameters. Flags such as `--site`, `--after` and `--before` are only easier to use and to test. |
| Use the inline `lens` for a list of sites. Do not use `lens_id`. | 15 sites work in one call. Lens 107 gives nothing, and lens 1 gives only Reddit. |
| Do not use `personalizations` | It has no effect in 6 calls. |
| Keep `--kind videos` and `--kind images`. Leave out news, or mark it as weak. | News gave 0 results for 3 of 4 queries. |

### 7. Traps that an agent must know

1. **Angelfire and Tripod are gone.**
   `site:angelfire.com` and `site:tripod.com` give 0 results.
   The hosts have no address in DNS on 2026-12-23.
   The Archive Team wiki tells that the user sites stopped in January 2026.
   Use the Wayback Machine for them. geocities.ws, oocities.org and neocities.org work.
2. **An empty list is not an error.**
   The status is 200 and `data` is `{}`.
   The API does not tell the reason: a dead site, a lens that does not work and a phrase that no page has look the same.
3. A date filter removes pages with no known date, at least with `before`.
   An old personal site often has no `time` (section 5, b1 to b3).
4. `time` is "created or updated".
   A Wikipedia article has the date of its last change.
   Thus `after` finds old articles that changed, and `before` can hide them (I conclude the second part from the dates, with no separate test).
5. `limit` cuts each group, not only `search`.
6. A snippet can be very long (up to 4,182 characters).
   Cut it in the output.
7. Titles and snippets hold HTML tags and entities.
8. The same page can come with two addresses, for example two forms of a Lost Media Wiki title.
9. The first results for a famous title are Wikipedia.
   The Lost Media Wiki article is often at rank 2 to 5.
10. A forum thread can be at rank 11 (c1).
    Read more than the first 10 results.
11. A search with a wrong title can still find the correct film, so read the titles of the results.

### 8. The limits of this probe

- **The known pages are easy to find.**
  11 of the 18 come from external links of Wikipedia, so other pages link to them.
  Those of f1, f2 and f3 come from my own knowledge, and f1 accepts three sites.
  The result 18 of 18 does not prove that Kagi finds a page that nobody links to.
- The known page of d1 comes from an earlier answer of Kagi (#60), and that of e3 from call 1.
  Thus these two tests are circular.
  For d2 and d3, any thread of 2026 counts.
  I tried to find Reddit threads in another way, but Reddit, Arctic Shift and Pullpush did not answer usefully.
- 8 queries are too few for a statement about a small difference between the three tools.
- Each operator has 1 to 3 queries.
  One country has one title.
- I did not open the result pages.
  "Obeyed" means that the title, the snippet, the address or `time` shows it.
- The tests ran on one day, with one key and one account.
  I do not know the settings of the key.
- Not tested: `extract`, the rate limit, the spending cap and its error, `lens.keywords_included`, `lens.keywords_excluded`, `personalizations.regexes`, `format: markdown`, `*`, `AND`, `+`, pages 4 to 10, more than 15 sites in a lens, and other lens numbers.
