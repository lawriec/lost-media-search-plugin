# 2026-12-23: Kagi against Brave

The report of a comparison for PRD 0003, from an agent that the design session started.
The comparison sent real searches with the keys of the maintainer.
The text is word for word, apart from the format.
A file that the text names by a relative path, such as `raw/061.json` or `scripts/`, was in a temporary folder, and it is not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Brave Search and Kagi Search for `lmt search`

"b30" is Brave call 30, and its raw answer is `brave-probe/raw/030.json`. "k135" is Kagi call 135, in `kagi-probe/raw/135.json`.
All searches use safe search off, unless a row says something else.
Brave calls ask for `count=20`, which is the maximum.

**The main result.**
One Kagi call holds almost all of the first page of Brave, and about 14 more results.
In 38 pairs of calls, 652 of 709 Brave results (92%) are in the Kagi result list, and 674 (95%) are in any group of the Kagi answer.
Thus the two lists are not independent, and a join of the two adds little.

### 1. The run

| | Brave | Kagi |
| --- | --- | --- |
| Date and time (UTC, 2026-12-23) | 13:21 to 13:40 | New calls: 13:27 to 13:36 |
| Calls | 187 (172 web, 8 `llm_context`, 3 news, 2 images, 2 videos) | 35 new, 169 in total |
| Cost, from the ledgers | 0.94 USD | 0.42 USD new, 2.03 USD in total |
| Failures (status not 200) | 0 | 0 |
| Empty web lists | 9 page 1 calls | 0 in the new calls |

The cost is the list price multiplied by the calls.
For Brave, the free credit can cover it.
The nine empty Brave lists: an invented phrase (b34), `inurl:` (b46, b47, b55), `lang:ja` and `loc:` (b68, b69, b110, b112), and a changed query (b143).

### 2. The feature table

(d) = documented, (m) = measured.
The Kagi values come from the Kagi probe and from the 35 new calls.
The Kagi price is the price in the module of the probe.

| Feature | Brave | Kagi |
| --- | --- | --- |
| Price of a call | 0.005 USD (d) | 0.012 USD (d) |
| Price of 1,000 results | 0.25 USD, at 20 for each call (m) | 0.39 USD, at 31 for each call (m) |
| Free part | 5 USD each month, thus 1,000 calls (d) | Not examined |
| Results in one call | Maximum 20 (d), median 20 (m) | Median 31 in 38 calls (m). No parameter for more (m) |
| Pages | `offset` 0 to 9 (d). Page 2 brings 20, 20, 20 new addresses, and page 3 brings 2, 20, 20 (m) | `page` (d). Page 2 brings 19 to 46 new, page 3 brings 10 to 48 (m) |
| Kinds | Web, images, videos, news, LLM context (d) | Web, images, videos, news, podcasts (d) |
| Images | 200 and 200 results, no date (m) | 256 and 343 (m) |
| Videos | 40 and 50. YouTube gives 39 and 50 (m) | 47 and 50. YouTube gives 39 and 48. Also TikTok, Bilibili, Archive.org (m) |
| News | 4, 10 and 11 results (m) | 0 for these 3 queries (m) |
| Date filter | `freshness` with a range: 4 of 4 tests correct. `before:` and `after:` have no effect (m) | `before:`, `after:` and the filters work (m) |
| Region and language | 38 countries, no CZ. 52 languages (d) | Region code, also CZ (m) |
| Operators | Section 3. Brave calls them "experimental" (d) | Section 3 |
| Site sets | 15 sites with `OR` or with a goggle (m) | 15 sites with a lens (m) |
| Safe search | `off`, `moderate`, `strict` (d). The default is `moderate` (d, m) | `true`, `false`. The default is `true` (m) |
| Results with a date | 62% in all page 1 calls. 62% in the 38 pairs (m) | 51% in the first probe. 46% in the 38 pairs (m) |
| Snippet length | Median 131 characters. With the extra snippets 794, maximum 3,026 (m) | Median 160, maximum 4,182 (m) |
| Groups | `videos` in 76 of 146 page 1 calls, `infobox` 49, `discussions` 39, `faq` 5 (m) | `video`, `image`, `infobox`, `related_search`, seldom `web_archive` (m) |
| Time of a call | Median 1.1 s, maximum 2.0 s (m) | Median 1.9 s, maximum 4.3 s (m) |
| Empty list | Status 200, and no key `web`. `query.bad_results` is true (m) | Status 200, and `data` is `{}` (m) |
| Rate limit | 50 requests a second (d), and the headers show it (m) | No header shows it (m). Not tested |
| Index | "A large independent index" (d) | Not in the files that I have. The lists show that it holds the first page of Brave and a second source (m) |

**Why I say that Kagi holds Brave data (measured, not documented):**

- 92% of the Brave results are in the Kagi list of the same query.
- 390 shared results have a date in both.
  362 of them (93%) have the same date.
- For 534 of 652 shared results (82%), the start of the Kagi snippet is in the text of the Brave snippets.
- Kagi does not hold page 2 of Brave: in 6 queries, 5 of about 118 new results of page 2 are in the Kagi list.

**Safe search of Brave:**

| Query | Results: off, moderate, strict | Same as off: moderate, strict | Lost with `strict` |
| --- | --- | --- | --- |
| Saki Sanobashi Go for a Punch | 20, 20, 20 | 19, 18 | Two vndb.org pages |
| lost adult film 1970s missing reels | 20, 20, 16 | 20, 12 | Two r/lostmedia threads, r/Lost_Film, a Wayback Machine page |
| banned nude scene uncut television broadcast 1980s | 20, 20, 19 | 20, 18 | mrskin.com |

The default list is the same as `moderate`, and here also the same as `off` (b23, b26).
Thus the Brave default hides much less than the Kagi default.

### 3. Operators and parameters of Brave

"Text" is the title, the snippet, the extra snippets and the address.
Each operator has 1 to 3 queries.

| Operator or parameter | Numbers for Brave | Brave | Kagi |
| --- | --- | --- | --- |
| `"phrase"` | 15/19, 19/20 and 14/19 in the text. Without quotes 5/19 and 10/20. An invented phrase gives 0 results (b30 to b34, b53) | obeyed. The page body can hold the phrase for the others | obeyed |
| `"phrase"` together with word `OR` | 0/20 and 0/20 have the phrase (b41, b54) | **not obeyed**: the phrase becomes usual words | not tested in this way |
| `"phrase"` with `(site:A OR site:B)` | 16/20 have the phrase, but all 20 are from A (b75) | obeyed | not tested |
| `-word` | 0/20 and 0/20. Without 3/20 and 16/19 (b36 to b39) | obeyed | obeyed |
| `(A OR B)` with words | 18/20 and 20/20 (b40, b41) | obeyed | partly |
| `(site:A OR site:B)` | 16/16: 11 and 5 (b52) | obeyed | obeyed |
| `intitle:` | 20/20 and 13/13. Without 19/20 and 3/20 (b42 to b45) | obeyed | obeyed |
| `inurl:` | 0 results for 3 queries (b46, b47, b55) | **not usable**: it empties the list. Brave does not document it | obeyed, short lists |
| `site:` | 16/16 (b49) | obeyed | obeyed |
| `site:` with a path | 20/20 (b50) | obeyed | obeyed |
| `-site:` (3 sites) | 0/20. Without 10/20 (b48, b51) | obeyed | obeyed |
| `filetype:pdf` | 11/12. Without 0/19 (b56, b58) | obeyed | obeyed |
| `ext:pdf` | 11/11 (b57) | obeyed | not tested |
| `before:` | 0/11 dates in the range (b60) | **not obeyed**, and no message | obeyed |
| `after:` | 19/19 in one query, but 4/19 in the second, where the plain query gives 2/19 (b61, b73, b74) | **not obeyed**. It only works as words | obeyed |
| `freshness` with a range | 20/20, 20/20 and 14/14 (b62 to b64) | obeyed | (its filters) obeyed |
| `freshness=pm` | 19/19 (b65) | obeyed | partly |
| `inbody:` | 17/19. Without 18/20 (b66, b45) | not proved: the check does not separate them | - |
| `lang:` | 20/20 Czech, 20/20 Japanese. An English query with `lang:ja` gives 0 results (b67, b68, b111) | obeyed | - |
| `loc:` | 0 results for 3 queries, and one is the example of the documentation, `niagara falls loc:ca` (b69, b110, b112) | **not usable** | - |
| `+word` | 19/20. Without 12/20 (b70, b71) | obeyed | not tested |
| `NOT site:` | 0/20 (b72) | obeyed | - |

- `query.search_operators` shows `applied`, `cleaned_query` (the query without the operators) and `sites`.
  For `before:` and `after:` the field is not there.
  Thus the field shows if Brave knows the operator.
  It does not show that the operator gives a result: for `inurl:` and `loc:` it says `applied: true`.
- `operators_fallback=true`: the invented phrase gives 20 results with no relation, and `applied` is then `false` (b35).
  Keep the default `false`.
- **Site sets.**
  15 sites with `OR` in one query: 20/20 are from the sites (b85).
  When only site 15 is real, 12/12 are from it (b86).
- **Goggle, discard all but a set** (`$discard`, then one `$boost,site=...` for each site): 20/20 from the set, and 19 of 20 are the same as with `OR` (b87).
  A second test with old hosts gave the same picture (b91, b92).
  Thus a goggle gives nothing more than `OR` for this use.
- **Goggle, only boost.**
  `$boost=10` for 3 sites: 17 of 17 results are from the 3 sites, and 16 are not in pages 1 to 3 of the plain query (b88 to b90).
  `$boost=2` still gives 14 of 17 from these sites (b113).
  Thus a goggle brings new results, and does not only change the order.
  It pushes the other sites out.
- **Spell check.**
  Rare titles stay as they are: `Smokey is the Bandit`, `Saki Sanobashi`, `O parádivé Sally` have no `altered`, and the lists are the same.
  The wrong `Clockmann Pinweel` becomes `clockman pinwheel`.
  But `site:flexitoon.blogspot.com Katmandoo Katitude`, two real names, becomes `kathmandu latitude`, and the list is empty (b143).
  With `spellcheck=false` it gives 4 results (b158).

### 4. Regions

"Lang" is the share in the language of the country, and "sites" is the share of sites of the country (list of the Kagi probe).
I count the first 20 results of each API.
The Kagi calls are the saved calls with the Kagi default for safe search.
One title for each country is a small sample.

| Title | Brave, no region: lang, sites | Brave, region: lang, sites | Shared | Kagi, no region | Kagi, region | English title with region: Brave, Kagi (lang) |
| --- | --- | --- | --- | --- | --- | --- |
| JP | 80%, 20% | 100%, 25% | 16 | 80%, 40% | 95%, 45% | 16%, 5% |
| KR | 85%, 60% | 90%, 70% | 16 | 95%, 55% | 95%, 55% | 6%, 10% |
| CN | 74%, 47% | 89%, 63% | 15 | 80%, 50% | 94%, 61% | 0%, 5% |
| RU | 89%, 63% | 100%, 74% | 15 | 90%, 75% | 95%, 65% | 5%, 25% |
| CZ (Brave: only `search_lang=cs`) | 37%, 42% | 37%, 42% | 19 of 19 | 70%, 70% | 7%, 27% | 0%, 0% |

- In the two APIs the script of the title does the work.
  The region changes about 4 of 20 results in Brave, for JP, KR, CN and RU.
- `search_lang=cs` alone changes nothing.
  `lang:cs` in the query does work (20/20, b67).
- A region does not translate an English title in either API.
- The Brave default is `country=US`.
  With `country=ALL`, the lists of 8 queries are almost the same (17 to 20 shared), and no missing page came (b180 to b187).

### 5. Known pages

Rank in the first 20. "-" means not there.
For d1 to d3, Brave gets `freshness` in place of the date filter.

| Id | Kagi | Brave | | Id | Kagi | Brave |
| --- | --- | --- | --- | --- | --- | --- |
| a1 | 2 | 1 | | d1 | 1 | 1 |
| a2 | 3 | 3 | | d2 | 1 | 1 |
| a3 | 3 | 3 | | d3 | 1 | 1 |
| b1 | 1 | 1 | | e1 | 3 | 2 |
| b2 | 1 | 1 | | e2 | 1 | **-** |
| b3 | 1 | 1 | | e3 | 3 | 2 |
| c1 | 12 | 17 | | f1 | 1 | 1 |
| c2 | 2 | 1 | | f2 | 4 | 8 |
| c3 | 3 | **-** | | f3 | **-** (rank 23) | 2 |

| | Kagi | Brave |
| --- | --- | --- |
| In the first 20 | 17 of 18 | 16 of 18 |
| In the first 5 | 16 | 14 |
| At rank 1 | 8 | 9 |
| In the whole call | 18 of 18 | 16 of 18 |

- c3 (a thread on missingepisodes.proboards.com): a Brave call for this site also does not show the thread (b160).
  Brave knows other threads of the forum.
- e2 (a description of "Jake's Journey"): Brave has the pages, at rank 1 and 3 when the query has the title (b161).
  It does not find them from the description.
- d1 in Brave with `after:` in the query also gives rank 1 (b132).

### 6. Overlap

The host is in lower case, with no `www.`, `m.` or `old.`, and with no fragment, tracking parameters or end slash.
Values are the median, and the range in brackets.

| Set | First 10: shared, only Kagi, only Brave | First 20: shared, only Kagi, only Brave |
| --- | --- | --- |
| 18 known-page queries | 5 (2-10), 5 (0-8), 5 (0-8) | 10.5 (2-19), 9.5 (0-18), 7 (1-12) |
| 15 region queries | 5 (2-7), 5 (3-8), 5 (3-8) | 10 (5-16), 10 (2-11), 10 (3-14) |
| 12 other queries | 4.5 (2-8), 5.5 (2-8), 5.5 (2-8) | 12 (3-16), 8 (4-14), 7 (3-17) |
| 6 new queries | 3.5 (2-5), 6.5 (5-8), 6.5 (5-8) | 10 (3-15), 10 (5-17), 9.5 (5-15) |
| 14 hard queries | 5 (2-6), 5 (4-8), 5 (4-8) | 10.5 (6-14), 9.5 (6-14), 9 (6-14) |

These numbers alone mislead.
A result that is "only Brave" in the first 20 is usually lower in the Kagi list:

| Set | Brave results in the whole Kagi list | In any Kagi group |
| --- | --- | --- |
| 38 pairs with the same settings (known, new, hard) | 652 of 709 (92%) | 674 (95%) |
| 15 region queries (Kagi default safe search) | 244 of 291 (84%) | 251 (86%) |
| 12 other queries (Kagi default safe search) | 180 of 233 (77%) | 189 (81%) |

- The last two sets use old Kagi calls with safe search on.
  I think that this makes their share lower, but I did not test it.
- For the Reddit queries d1 to d3, the first 10 are the same pages in the two APIs, and for d2 and d3 the order is the same too.
- In the 18 queries, only Kagi gives (first 20): oocities.org and geocities.ws (22 pages), facebook.com (13 pages in 9 queries), reddit.com (8), imdb.com (6), ebay.com (6 in one query).
- In the 18 queries, only Brave gives (first 20): oocities.org and geocities.ws (11), YouTube (7), fandom.com (7), tvtropes.org (4), blogs (7).
- YouTube: Brave puts the videos in the usual list (16 in the first 10 of 24 queries).
  Kagi puts most of them in the group `video` (2 in the first 10).

### 7. The blind quality marks

24 queries, 359 rows, one judge (this agent).
The marks went to `quality_marks.json` before the script read the key.

| | Kagi | Brave |
| --- | --- | --- |
| Rows in the first 10 | 240 | 231 (two short lists: c3 has 7, f3 has 4) |
| Mean mark of a row | 1.18 | 1.28 |
| Mean, with an empty place as 0 | 1.18 | 1.23 |
| Rows with mark 2 | 102 | 111 |
| Rows with mark 0 | 59 | 47 |
| Queries that it wins (mean mark) | 7: a3, b1, b2, c3, e2, n2, n5 | 12: b3, c1, c2, e1, e3, f1, f2, f3, n1, n3, n4, n6 |
| Mark 2 in the first 10 of only this API | 45 | 54 |

There are 5 ties (a1, a2, d1, d2, d3), and the two APIs share 57 rows with mark 2.

- **The difference is not proved.**
  The mean difference is 0.09 for Brave, and the 95% range of a bootstrap over the queries is -0.08 to 0.27.
- Brave wins f3 only because its list has 4 rows.
  Kagi has more useful rows there (2 against 1).
- Kagi loses n1 (a cereal commercial) because its first 10 hold few YouTube videos.
  The group `video` of the same Kagi answer has 4 of the 7 that are missing.
- Kagi is better on old personal sites (b1 and b2: 1.1 and 1.0 against 0.2 and 0.2).

**What one whole call holds.**
The two first-10 lists together have 156 rows with mark 2:

| One call | Rows of the 156 | Share |
| --- | --- | --- |
| Kagi, the whole list and the group `video` | 147 | 94% |
| Kagi, the whole list | 139 | 89% |
| Kagi, the first 20 | 121 | 78% |
| Brave, the 20 results | 123 | 79% |

Thus the order of Brave is as good, and Kagi wins by its length.

### 8. Hard pages

I found the pages with Wiby (3) and with the external links of Lost Media Wiki articles (11).
Each one gave status 200 to one request on 2026-12-23.
`scripts/hard.py` existed before the queries.
"Site" is the rank of any page of the same site.

| Id | Page | Kagi | Brave | Does Brave have the page? |
| --- | --- | --- | --- | --- |
| h1 | dcmemories.com, a children's TV host | 2 | - (site 4) | A `site:` call shows its sister pages, not this page |
| h2 | Cartoon Scrapbook, Barbapapa 1981 | 5 | 7 | |
| h3 | flexitoon.blogspot.com, cat puppets | 2 | - (site 1) | Rank 1 is the month page of the blog, which holds the same post. A `site:` call does not show the page |
| h4 | Classic Nickelodeon blog, George James | 1 | 1 | |
| h5 | ronsouth.blogspot.com, Yume Yume No Ato | 2 | - | Yes |
| h6 | sonicdatabase.com, e-mail interview | 1 | 1 | |
| h7 | A Krofft fact file of 1996 (text file) | 1 | 1 | |
| h8 | The Test Card Gallery, ITA | 1 | 1 | |
| h9 | Philippine commercials blog, Caronia | 1 | 1 | |
| h10 | Spaghetti Western forum, one thread | 2 | - (site 2) | A `site:` call shows other threads only |
| h11 | tvforen.de thread, German | - | - | Yes. Kagi has it too |
| h12 | antoniogenna.net, Italian | 1 | 1 | |
| h13 | Planète Jeunesse thread, French | 1 | 1 | |
| h14 | A Rakuten blog, Japanese | 1 | 1 | |

| | Kagi | Brave |
| --- | --- | --- |
| The page in the first 20 | 13 of 14 | 9 of 14 |
| A page of the site in the first 20 | 13 of 14 | 12 of 14 |

- Page 2 of Brave shows none of the 5 missing pages, and it also does not show e2.
- Known and hard pages together: Kagi 30 of 32, Brave 25 of 32.
  Only Kagi has 6 of them, and only Brave has 1 (which Kagi has at rank 23).
  For so few pages the difference can be chance (sign test, p = 0.13).
- The pages were less hard than I planned: Kagi has 8 of them at rank 1.
  Eleven of them have a link from the Lost Media Wiki.

### 9. What only one API has

**Only Brave:**

- **`llm_context`: the text of the pages, for the same 0.005 USD** (8 calls, b162 to b169, all status 200, median 1.1 s).
  - One default call gives 9 to 19 sources and 20,000 to 30,000 characters.
    The median for each source is 710 to 1,920 characters, and the longest is 12,416.
  - With the maximum values (50 addresses, 32,768 tokens), one call gave 48 sources and 121,138 characters.
  - It gives text for lostmediawiki.com, tvtropes.org, muppet.fandom.com, discogs.com, reddit.com and missingepisodes.proboards.com.
    The text looks like the real page: article sentences, track and label data of Discogs, forum posts with name and date, an edited Reddit post.
    I did not open the pages, so I did not compare the text.
  - It gives extracts that fit the query, and not always the whole page.
- **`discussions`**: in 39 of 146 page 1 calls, with 1 to 14 entries.
  133 of 237 entries are not in the usual list of the same call.
  Almost all are Reddit threads.
  The fields are title, address, description, language and the time of the fetch.
  `result_filter=discussions` gives only this group, and gave nothing for one of 4 queries.
- **`extra_snippets`** come without the parameter, for 80% of the results.
  They raise the text of a result from 131 to 794 characters (median).
  `false` stops them.
- `query.altered` shows a changed query.
  `query.more_results_available` was `false` in 21 calls, most of them with strict operators.
  `query.search_operators` shows the operators that Brave knows.
- Also: goggles, `lang:`, news that gives results, and the headers of the rate limit.

**Only Kagi:**

- About 14 more web results for each call (527 in 38 calls): Facebook groups, more Reddit threads, more old GeoCities copies, archive.org.
- `before:` and `after:` in the query, `inurl:`, podcasts, videos from sites other than YouTube, and the region CZ.
- One call gives the videos, the images and the web list. (Brave also gives a group `videos` in half of the calls.)

### 10. Judgment

**Which API is the better default for lost media?
Kagi, for a user who has the two keys.**

- It finds more: 30 of 32 known and hard pages against 25, and 94% of the useful rows in one call against 79%.
- The gap is on old personal sites, forum threads and descriptions with no title.
  These are the usual lost media work.
- The evidence is moderate, not strong.
  The marks of the first 10 do not separate the two APIs, and the page counts are small.
- Brave is the better default when the price decides: 0.42 of the price, faster, more dates, longer snippets, and equal quality in the first 10.

**What does the other one add as a second source for the same query?**

- Brave after Kagi: almost nothing.
  9 of the 156 useful rows are in no Kagi group, in 24 queries (0.12 USD).
  Four of the 9 are YouTube pages.
- Kagi after Brave: 33 of the 156 useful rows, in 24 queries (0.29 USD), and 6 of the 32 known and hard pages.

**Is "ask the two and join the lists" worth 0.017 USD for a query?
No.** Kagi alone gives about 95% of the Brave list for 0.012 USD.
A better use of 0.005 USD is one `llm_context` call, or a second query with other words.
If the user wants to save money, ask Brave first, and ask Kagi only when Brave does not find it.

**What does a user get who has only the free credit of Brave?**
1,000 calls each month, for web searches and `llm_context` together.
In this test: 16 of 18 known pages, 9 of 14 hard pages, and a first 10 as good as Kagi.
The user loses the longer list.
This is a good free start.

### 11. Proposed defaults for a Brave provider

| Default | Evidence |
| --- | --- |
| Use Kagi when its key is there, and Brave when only its key is there. Do not join the lists. | Sections 6 and 10 |
| `count=20`, page 1. `--page` for more, with `offset`. | Page 2 brings 20 new results, but none of 6 missing pages |
| `safesearch=off` | The default is almost the same. `strict` hides r/lostmedia threads |
| `spellcheck=false`. Show a hint if the list is empty. | It changed two real names into other words (b143). The change can empty a list with no message in it |
| Leave `extra_snippets` on. Cut the text of each result in the output. | 794 characters against 131 |
| `text_decorations=false` | It removes the marks. I did not test it |
| `--after` and `--before` become `freshness=YYYY-MM-DDtoYYYY-MM-DD`. Take `before:` and `after:` out of the query, or stop with a message. | Brave ignores them (b60, b74) |
| Stop with a message for `inurl:` and `loc:` | They empty the list |
| `--site` more than one time becomes `(site:A OR site:B)` | 15 sites work |
| Warn about a phrase together with a word `OR`. Send two searches. | 0 of 40 results have the phrase |
| `operators_fallback=false` | With `true`, results with no relation come |
| No region if the user gives none. `--region` sets `country` and `search_lang`. For Czech, add `lang:cs`. | Section 4 |
| Show `web`, `videos` and `discussions`. Join the addresses. | 133 of 237 discussions are not in the list |
| Offer `llm_context` as its own option, for example to read a site that refuses a plain request. This helps a Kagi user too. | Section 9 |

### 12. Traps of Brave

1. `before:` and `after:` do nothing, and there is no error.
   `after:2026-01-01` can look correct, because the words change the list.
2. `inurl:` and `loc:` give an empty list, and the answer says that the operator is applied.
3. A quoted phrase loses its effect when the query also has `OR` between words.
4. The spell check can change a rare name.
   Read `query.altered`.
5. An empty list has status 200, and the key `web` is not there.
6. A `freshness` range gives only pages with a date (133 of 133 in 7 calls).
   Thus old personal pages with no date go missing.
7. The date is the last change of a page or the date of the work: a film page on IMDb has the date of the film (1977-05-27).
8. `(site:A OR site:B)` can give only one of the sites.
   All 20 results came from Reddit in b75.
9. A `$boost` goggle can push all other sites out.
10. `offset` is a page number, and pages can overlap: page 3 gave only 2 new addresses in one query.
11. Default `search_lang` is `en` and default `country` is `US`.
    Titles in another script still work.
12. A blog post can come as the page of its month (h3).

### 13. The limits

- The marks come from one judge, from the title, the snippet and the address alone.
  The mark is not a check of the page.
- The judge was not fully blind.
  I saw the Brave lists of c3 and e2 before I gave the marks.
  Without these two queries the means are 1.22 (Kagi) and 1.35 (Brave).
  I also saw some answers of `llm_context` before.
  The form of a title or a snippet can show the API.
  I removed the largest sign ("on Reddit:").
- The quality test counts only the first 10 of the Kagi group `search`.
  It does not count the group `video`.
  This lowers the mark of Kagi for commercials.
- The 156 useful rows come from the first 10 of each API.
  Useful pages below rank 10 of the two are not counted.
- The known pages of d1 and e3 came from Kagi answers (Kagi probe).
  This helps Kagi. d2 and d3 accept any thread of 2026.
- For h1, h3 and h10, one `site:` call with two words does not prove that Brave does not have the page.
- The region queries and the 12 other queries use old Kagi calls with safe search on.
- The statement "Kagi holds Brave data" comes from the lists.
  I did not find a document about it, and I did not ask Kagi.
  It can change on any day.
- The path of an address keeps its capital letters.
  Thus `Diner` and `diner` on oocities.org count as two pages, and the real overlap is a little higher.
- One day, one key for each API, one place.
  Each operator has 1 to 3 queries.
- Not tested: the error of a used credit, the rate limit, the Kagi `extract` function against `llm_context`, hosted goggles, `inpage:`, more than 15 sites, `ui_lang`, POST requests.

### Files

`results.json` holds the numbers of parts B, C and D for each query.
`quality_sheet.txt`, `quality_marks.json` and `quality_key.json` hold the blind test.
The scripts are in `scripts/`.
