# 2026-12-23: research on the Kagi API

A research report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Kagi API: research for `lmt search`

Date of each check: 2026-12-23.
No key was used, so no search ran.
Nothing here tells how good the results are.

Marks:

- **Doc**: the documentation or the terms of the service tell it.
- **Staff**: a Kagi employee wrote it in the forum or on GitHub.
- **User**: a user reported it.
  It is not confirmed.
- **Test**: I sent a request with no key and read the answer.
- **Not found**: the pages that I read do not tell it.

Main sources:

- OpenAPI specification: <https://kagi.com/api/docs/_spec/openapi.yaml> (the page is <https://kagi.com/api/docs>)
- API portal: <https://help.kagi.com/kagi/api/overview.html> (changed 2026-12-21)
- Quick start: <https://help.kagi.com/kagi/api/quick-start.html> (changed 2026-11-26)
- Price: <https://kagi.com/api/pricing>
- API terms: <https://kagi.com/privacy/api> (effective 2026-09-22)
- Changelog: <https://kagi.com/changelog>

### 0. The points that decide the design

1. Kagi has one search endpoint, `POST https://kagi.com/api/v1/search`, for web, images, videos, news and podcasts.
   It costs $12 for 1,000 requests.
2. The terms forbid a client to "store, cache, or build a database of Results beyond the transient caching needed to operate your application".
   They also forbid a "persistent copy".
   `lmt` writes the full result list to a file, and the skill keeps a search log.
   This needs a decision (section 8).
3. The API is a "public preview" since 2026-05-21.
   I found no announcement of the final release.
4. There is no category for files or torrents, and none for music.
   There is no choice of an engine.
5. Kagi does not name Naver, Baidu or Seznam.
   It names Yandex.
6. `before` and `after` are real parameters, so date filters stay after Google ends `google cse`.

### 1. The APIs

| API | Endpoint | State | Price |
| --- | --- | --- | --- |
| Search (web) | `POST /api/v1/search`, `workflow: search` (default) | v1, public preview | $12 / 1,000 requests |
| Images | same, `workflow: images` | same | same (the price page puts all kinds in one price) |
| Videos | same, `workflow: videos` | same | same |
| News | same, `workflow: news` | same | same |
| Podcasts | same, `workflow: podcasts` | same | same |
| Extract | `POST /api/v1/extract` | v1, public preview | $4 / 1,000 pages |
| Extract in a search | `extract.count` (1 to 10) in the search request | v1 | adds the Extract price for each page; no charge when there was nothing to extract |
| Enrichment, web (Teclis) | `GET /api/v0/enrich/web?q=` | v0. Not in the v1 specification | $2 / 1,000, only when there is a result |
| Enrichment, news (TinyGem) | `GET /api/v0/enrich/news?q=` | v0 | $2 / 1,000, only when there is a result |
| Universal Summarizer | `GET` or `POST /api/v0/summarize` | v0. "Not yet available in v1" | $0.030 / 1,000 tokens (at most 10,000 tokens billed); model Muriel $1 for each summary |
| FastGPT | `POST /api/v0/fastgpt` | v0 | $15 / 1,000 |
| Small Web feed | `GET /api/v1/smallweb/feed/` | open, no key | free |
| Search v0 (legacy) | `GET /api/v0/search?q=` | legacy. Kagi tells you to use v1 | $25 / 1,000 |

Sources: <https://kagi.com/api/pricing>, the specification, <https://help.kagi.com/kagi/api/enrich.html>, <https://help.kagi.com/kagi/api/summarizer.html>, <https://help.kagi.com/kagi/api/fastgpt.html>, <https://help.kagi.com/kagi/api/smallweb.html>, <https://help.kagi.com/kagi/api/search-legacy.html>, <https://help.kagi.com/kagi/api/overview.html>.

- **Invitation.**
  Not necessary.
  The changelog of 2026-05-21 says "Search API preview opens to all users".
  The preview of April 2026 had a waiting list.
- **Final release.**
  Not found.
  The changelog of May says that "the official announcement" comes later.
  The terms say that the API "is under active development".
- **The v1 specification holds only `/search` and `/extract`.**
- **Test:** `/api/v0/enrich/web`, `/api/v0/search` and `/api/v0/summarize` still answer (401 with no key).
  `/api/v1/enrich/web` gives 404.
- **Not found:** if a v1 key works for the v0 enrichment endpoints, and when v0 ends.
- The Small Web feed is an Atom feed of new posts.
  The only parameter is `limit`.
  It is not a search.
  **Test:** it answered with no key.
- Trap: the page <https://help.kagi.com/kagi/api/api-portal.html> is old.
  It shows `GET /api/v1/search?q=` and `Authorization: Bot`.
  A forum user reports that `GET` on v1 gives 404 (<https://kagifeedback.org/d/12016>).
  Use the specification.

### 2. The search request and the result

All facts in this section are from the specification, if no other source is given.

#### Request (a JSON body)

| Parameter | Meaning |
| --- | --- |
| `query` | The only necessary field |
| `workflow` | `search`, `images`, `videos`, `news`, `podcasts` |
| `limit` | 1 to 1024. It only cuts the answer. It does not ask for more: "the API always gives you the most results we can get in a single pass" |
| `page` | 1 to 10 |
| `timeout` | 0.5 to 4 seconds. A low value can give weaker results |
| `format` | `json` or `markdown` (experimental) |
| `filters.region` | ISO 3166-1 country code of two letters |
| `filters.after`, `filters.before` | A date. The page was "published or updated" after or before it |
| `filters.safe_search` | true or false. **The default is true** |
| `lens_id` | A lens of Kagi, or a shared lens of the user |
| `lens` | An inline lens: `sites_included`, `sites_excluded`, `keywords_included`, `keywords_excluded`, `file_type`, `time_after`, `time_before`, `time_relative` (`day`, `week`, `month`), `search_region` (a country, or `no_region`) |
| `extract` | `count` (1 to 10) and `timeout` (0.5 to 4 s). The page text replaces `snippet` |
| `personalizations.domains` | At most 1,000 rules: `block`, `lower`, `raise`, `pin` |
| `personalizations.regexes` | At most 1,000 rules that change the address of a result |

- **Language:** there is no parameter.
  Only the region.
  The price page says "country, and language filters", but the specification has no language filter.
- **Sort:** no parameter.
- **Time range `year`:** not in `time_relative`.
  Calculate a date for `filters.after`.
- `filters` has priority over the lens.
  The lens has priority over an operator such as `site:` in the query.
- A lens on the web site has at most 10 included and 10 excluded sites, and 5 keywords of each kind.
  "Lenses do not yet support image or video searches" (<https://help.kagi.com/kagi/features/lenses.html>).
  The specification gives no such limit for the inline lens.

#### Result

Each result has `url` and `title`.
It can have `snippet`, `time` ("created or last updated"), `image` (`url`, `width`, `height`) and `props` (free metadata).
The example answer shows `props.language`, `language_probability`, `group_id`, `paywalled`, `ai_generated` and `question`.

The answer groups the results in `data`: `search`, `image`, `video`, `podcast`, `podcast_creator`, `news`, `adjacent_question`, `direct_answer`, `interesting_news`, `interesting_finds` (Small Web), `infobox`, `code`, `package_tracking`, `public_records`, `weather`, `related_search`, `listicle`, `web_archive`.

- A search with `workflow: search` can hold several groups in one call (specification; source of the MCP server).
- `web_archive` holds "archived websites that may not be available anymore".
  This is interesting for lost media.
  How often it is filled: not found.
- **Trap:** titles and snippets can hold `<strong>` tags and HTML entities.
  The MCP server removes them (<https://github.com/kagisearch/kagimcp/issues/36>).
- The result does not name the engine or the index that gave it.
  The specification has no such field.

#### Number of results and the next page

- Number of results in one call: **not found**.
  The specification says only "the most results we can get in a single pass".
- Next page: `page: 2` and so on, at most 10.
  There is no field for "more results".
- Each page is one more request.
  That a page costs the same as a search: the price is "for each request", so I expect this, but no page says it.

#### Suggestions

- `related_search` gives "searches that are related to the current search".
  The changelog of 2026-06-16 says that it is new in the API.
- `adjacent_question` gives related questions with an answer page.
- There is no autocomplete endpoint in the specification.
- If `related_search` is filled for an obscure query or another language: not found.

### 3. Search operators

The help page <https://help.kagi.com/kagi/features/search-operators.html> is for the **web site**.
It lists: `filetype:`, `site:`, `inurl:`, `intitle:`, `"..."`, `( )`, `AND`, `OR`, `+`, `-`, `*`.

| Operator | Web site | API |
| --- | --- | --- |
| `site:` | Doc | Doc, indirectly: the specification names "`site:` operators" in the "search terms" |
| `@r` (snap for a site) | Doc | Doc: there is an example in the specification |
| `-word` | Doc | Not told |
| `-site:` | Not in the list, but `-` is | Not told. Use `lens.sites_excluded` |
| `"..."`, `OR`, `( )`, `*` | Doc | Not told |
| `intitle:`, `inurl:` | Doc | Not told, and no parameter replaces them |
| `filetype:` | Doc | Not told. Use `lens.file_type` |
| `before:`, `after:` | Not in the list | Not told. Use `filters` |

- The introduction of the specification says that the API "supports most of the features that we offer through our web UI".
  It has no list of operators.
- **Staff**, 2026-08-31: `before:` and `after:` "should already work".
  Kagi changes its date filters into operators for many of its sources.
  The handling "is not as consistent or as robust as it could be" until a new search system is public (<https://kagifeedback.org/d/11379>).
- **Staff**, 2026-12-20: the new system "solves this", but it is not fully live (<https://kagifeedback.org/d/6310>).
- **Staff**, 2023: some indexes do not support the date, so Kagi gives the "best effort" (<https://kagifeedback.org/d/1946>).
- Thus a test with a key is necessary for each operator, as the repo did for the present engines.

### 4. Account settings and the API

- Doc: the Search API "inherits settings from your account", for example blocked and promoted sites, and the snippet length (<https://help.kagi.com/kagi/api/search.html>).
- Doc: this is an option of each key: "Inherit account settings in API requests" (<https://help.kagi.com/kagi/api/overview.html>).
- **User**, with a Kagi reply: the key that Kagi makes automatically has this option off (<https://kagifeedback.org/d/10667>, <https://kagifeedback.org/d/11825>).
- Consequence: with the option on, two users can get different results for the same query.
  A blocked site of the user then goes missing with no sign in the answer.
- Not found: the full list of inherited settings, and if the account region, safe search and redirects are in it.

What an API client can control in each request:

| Setting | Parameter |
| --- | --- |
| Raise, lower, block, pin a site | `personalizations.domains` |
| Redirects | `personalizations.regexes` |
| A lens | `lens` or `lens_id` |
| Region | `filters.region` or `lens.search_region` |
| Safe search | `filters.safe_search` |

Not controllable, because the specification has no parameter: verbatim mode, snippet length, the choice of sources, grouped results.

**Trap, `lens_id`:** a user reported on 2026-10-15 that `lens_id` does not apply the lens.
The API seems to add its text to the query, so a search gives pages about the town Lens.
The issue is open and has no reply from Kagi (<https://github.com/kagisearch/kagimcp/issues/39>).
The inline `lens` object is a different field, and the report does not say that it fails.

Built-in lenses that would fit: Forums (`1`), Small Web (`107`), and "Usenet/Archive", which searches Usenet archives and Archive.org collections outside the web archive.
The MCP source gives the numbers of the first two.
The number of Usenet/Archive: not found.
Sources: <https://help.kagi.com/kagi/features/lenses.html>, <https://github.com/kagisearch/kagimcp/blob/main/src/kagimcp/server.py>.

### 5. The sources of the results

- <https://help.kagi.com/kagi/search-details/search-sources.html> names its own indexes Teclis (web) and TinyGem (news), and Small Web.
  It names Marginalia, Wolfram Alpha, Apple, Wikipedia, Open Meteo, Yelp and TripAdvisor.
  It says "all major search result providers worldwide", with no names.
  A query typically calls "a dozen or so" sources.
- The Kagi blog of 2026-01-21 is more exact (<https://blog.kagi.com/waiting-dawn-search>):
  - Direct licence: **Mojeek, Brave, Yandex**, Wikipedia, TripAdvisor, Yelp, Apple, Wolfram Alpha.
  - Own: the Small Web index.
  - **Google and Bing:** no direct licence.
    Kagi uses "third-party API providers" for result pages.
    It wants to stop this as soon as it gets direct access.
- Risk: in December 2025 Google sued SerpApi, a company of this kind (the same blog post).
  If such providers stop, the Google part of Kagi can become weaker.
  This is my conclusion.
- **Japan, Korea, China, Czech Republic:** Naver, Baidu, Seznam and Yahoo Japan are not named as a source.
  Not found.
  **Russia:** Yandex is named.
- The blog talks about Kagi Search.
  The specification says only that the API gives results "from many different sources, including our in-house indexes".
  If the API uses each of these sources: not found.

### 6. Money and the key

- **Prices:** section 1.
- **Example:** 100 searches cost $1.20. 100 searches with 3 extracted pages each cost $2.40.
  These are my calculations.
- **Free tier:** none on the price page.
  On 2026-05-21 each subscriber got $5 of API credit once (changelog).
  A credit for a new account: not found.
- **Payment model:** pay per use.
  The invoice comes at $100 of use, or at the end of the monthly cycle.
  The billing page also shows a "Pre-Paid API Credit" that the user can top up.
  - The documents do not fully agree.
    The overview says "top up at any time to keep using the API" and also "You are invoiced when your usage reaches $100".
    If prepaid credit with no card is sufficient for a new user: not found.
  - Old v0 credit also works for v1.
- **Limit of spend:** yes.
  The billing page has "Set Usage Limit: Set a spending cap in USD".
  The specification has the answer 429 for "Rate limited or usage limit exhausted".
  So it is a hard stop, as far as the documents tell.
- **Subscription:** API use "is billed separately from a Kagi subscription".
  An account is necessary, and the quick start sends you to the trial sign-up (`plan_id=trial`).
  No page asks for a paid plan.
  No page says directly that none is necessary.
  The subscription gives no API searches (<https://kagifeedback.org/d/10021> asks for this).
- **How to get a key:** (1) make a Kagi account; (2) open <https://kagi.com/api>; (3) add a payment method at <https://kagi.com/api/billing>; (4) copy the key at <https://kagi.com/api/keys>.
  In a family or team plan, only the owner can do this.
- A key can have a limit to some products and to some IP addresses.

### 7. Limits

- Rate limit and concurrency: **no numbers found.**
  The terms say "Rate limits and quotas apply per plan and may be adjusted".
  The price page offers "Custom rate limits" for companies.
- At the limit: status **429**, with the error object.
  The same status is for the rate limit and for the spending cap.
  Only the text or the code can separate them.
  The codes for 429: not found.
- Headers: the documentation names only `X-Kagi-Trace`.
  `Retry-After` or rate headers: not found.
  The official MCP server obeys `Retry-After` if it comes, and it retries 429, 500, 502, 503 and 504 twice.
- Trap for `lmt`: a retry after 429 does not help when the spending cap is reached.

### 8. The API terms

Source: <https://kagi.com/privacy/api>, effective 2026-09-22.

- **Storage.**
  You may not "store, cache, or build a database of Results beyond the transient caching needed to operate your application".
  You may not make "a persistent copy", and "you may not bulk download, scrape, or archive Results".
  The terms give no number of hours or days.
- **At the end of the licence** you must delete cached results.
- **AI agents.**
  Permitted: "including sending Results to an AI model to answer your users' queries".
  Results are "search results, translations, and summaries".
- **Redistribution.**
  You may not resell, proxy, redistribute or publish the API or raw results "as a standalone product, bulk feed, dataset, or substitute for direct Kagi API access".
- **Training.**
  Not for a model or a service that competes with Kagi.
  You may also not collect results for a training or evaluation dataset.
- **Limits.**
  You may not go around a rate limit or a quota.
- **Exceptions** are possible by a written agreement (<developers@kagi.com>).
- **Privacy.**
  Kagi says that it does not store queries against the account.
  Logs stay 7 days, and samples of errors stay 90 days (<https://kagi.com/privacy>).

What this can mean for the toolkit (my reading, not legal advice):

- `lmt` writes the full result list to a file.
  A file that stays in an investigation folder looks like a "persistent copy".
  A temporary file that the tool removes looks like transient caching.
- A search log with the query, the date and the addresses that the agent opened and judged is the user's own work.
  The terms do not name this case.
  A question to <developers@kagi.com> would settle it.
- The repo keeps recorded answers of real services for its tests (`tests/toolkit/recordings/`).
  Recorded Kagi answers in a public repo look like a persistent copy and a publication.
  Use made-up answers in the form of the specification, or ask Kagi.
- Benchmarks and a survey with saved results touch the words "evaluation dataset".

### 9. The Extract API

Source: the specification, if no other source is given.

- It gets pages and gives Markdown.
  The body is `pages: [{"url": ...}]`, with 1 to **10 URLs** in one request.
- Price: $4 / 1,000 pages.
  If a failed page costs money: not found.
- `url` must use **HTTPS**.
  The introduction says "HTTP(s)", but the field says HTTPS only.
  Some old sites have HTTP only, so this matters for lost media.
- `format`: `json`, or `markdown` (experimental).
  There is no HTML and no raw file.
- `timeout`: 0.5 to 10 seconds for the full batch.
  The pages load at the same time.
- Each page has `url`, `markdown`, or `error` with the reason.
  There is also a list `errors`.
- **Crawl:** no. It reads only the given pages.
  It keeps the links in the Markdown "to enable deeper crawling flows" (changelog), so the client must follow them.
- **JavaScript:** not found.
  Users report no content for Discourse topic pages and for OpenRouter, and one thinks that the reader got an empty app shell (<https://kagifeedback.org/d/11252>, <https://kagifeedback.org/d/10627>).
- **Challenge, log-in, paywall:** not found in the documentation.
  Users report that Reddit refuses it with 403 (<https://kagifeedback.org/d/10788>, <https://kagifeedback.org/d/11858>).
- **PDF and other files:** not found.
- **Trust:** one user reports an entry in the text that the page did not have, three times the same (<https://kagifeedback.org/d/11769>, 2026-10-26, no answer there).
  It is one report, and it can have another cause.
  For evidence, read the page itself.
- Staff corrected an error in August 2026: one slow page made the full batch empty (<https://kagifeedback.org/d/11176>).

### 10. Client libraries

- **v1 Python client:** <https://github.com/kagisearch/kagi-openapi-python> (the old name `kagi-api-python` sends you there).
  It is made by a generator from the specification.
  - It covers `/search` and `/extract`.
  - It is **not on PyPI**.
    An open pull request of 2026-05-14 prepares this.
    The install is `pip install git+https://...`, and the import name is `openapi_client`.
  - No release and no tag.
    The last commit is 2026-05-26.
    Two people made the commits.
  - It needs `urllib3`, `python-dateutil`, `pydantic` and `typing-extensions`.
  - Issue 5 (open, 2026-10-05): `workflow: images` sometimes fails with a validation error in the client.
- **`kagiapi` on PyPI:** version 0.2.1, 2024-05-11, one owner.
  The repository is <https://github.com/kagisearch/kagiapi>, which the v0 page names.
  It is for v0, so do not use it.
- The name `kagi` on PyPI is a different project (a Django app).
- Other languages: Go, Rust, TypeScript, from the same generator.
- **MCP server:** `kagimcp` on PyPI, 1.2.0 of 2026-11-23, two owners, <https://github.com/kagisearch/kagimcp>.
  Hosted at <https://mcp.kagi.com/mcp> with OAuth or a key.
  It has two tools: search and extract.
- My judgment: one POST request with the HTTP client of the toolkit is simpler than this library.

### 11. Authentication and errors

- Header: `Authorization: Bearer <key>` for v1.
  The v0 endpoints use `Authorization: Bot <key>`.
- Statuses in the specification: 400 (bad parameter), 401 (key), 403 (IP address not permitted), 429 (rate limit or spending cap), 500.
- Form: `meta` (with `trace`), `data: null`, and a list of errors with `code`, `url`, `message` and `location`.
- **Trap:** the specification names the list `error`.
  The real answer has **`errors`**.
  Test on 2026-12-23, a POST with no key, status 401:

```json
{"meta":{"trace":"45dd...","ms":0,"node":"us-central1"},"data":null,"errors":[{"code":"general.no_authorization_provided","url":"https://kagi.com/api#todo","message":"No Authorization header provided. It must be of form `Bearer TOKEN`, where `TOKEN` is a valid API key."}]}
```

- The code in the example of the specification is `'2'`.
  The real code is a word with a namespace.
  Read both names of the list, and do not depend on the example.
- The status when there is no credit in v1: not found.
  In v0, a user reported 400 (<https://kagifeedback.org/d/9075>).

### 12. Comparison with the Brave Search API

| | Kagi | Brave |
| --- | --- | --- |
| Price | $12 / 1,000 | $5 / 1,000 |
| Free part | none on the price page | $5 of credit each month, about 1,000 searches |
| Payment | invoice at $100 or each month, or top-up | prepaid credit; a card is necessary |
| Kinds | web, images, videos, news, podcasts | web, images, videos, news; suggest and spellcheck cost $5 / 10,000 |
| Results in one call | not found | web 20, news 50, videos 50, images 200 |
| Pages | 10 | 10 (images: no pages) |
| Date | `after`, `before`, day, week, month | `freshness`: day, week, month, year, or a range of dates (not for images) |
| Region | each ISO country code | 37 countries and `ALL`, with a language parameter. It has JP, KR, CN and RU. It does not have CZ |
| Operators for the API | not documented for the API | documented: `site:`, `filetype:`, `ext:`, `intitle:`, `inbody:`, `inpage:`, `lang:`, `loc:`, `"..."`, `+`, `-`, `AND`, `OR`, `NOT`. "Experimental". No `inurl:`, and no `before:` or `after:` |
| Rate limit | not found | 50 requests a second, with `X-RateLimit-*` headers. 402 means no credit or the user's own limit, so it is separate from 429 |
| Storage | only transient | only transient; storage rights need a custom plan |
| Indexes | many, with Brave and Yandex | its own index only |

Sources: <https://api-dashboard.search.brave.com/documentation/pricing>, <https://api-dashboard.search.brave.com/documentation/resources/search-operators>, <https://api-dashboard.search.brave.com/documentation/guides/rate-limiting>, <https://api-dashboard.search.brave.com/openapi.json>, <https://api-dashboard.search.brave.com/documentation/resources/terms-of-service> (2026-09-01), <https://brave.com/search/api/>.

So the terms about storage do not separate the two services.

### 13. Judgment: the present `lmt search` and Kagi

| Feature now | With Kagi | Verdict |
| --- | --- | --- |
| Category `general` | `workflow: search` | Replaced. Fewer indexes that the user can see, but Google-type results, Yandex, Brave, Mojeek, Marginalia and Small Web in one call |
| Category `videos` | `workflow: videos` | Replaced in part. The search inside YouTube, Dailymotion, Vimeo, Odysee, Bilibili and PeerTube goes away. The sources of Kagi's video search: not found |
| Category `images` | `workflow: images` | Replaced in part. Flickr, Imgur, Pinterest and Wikimedia Commons have no direct search |
| Category `news` | `workflow: news`, and `interesting_news` | Replaced |
| Category `files` | none | **Lost.** No torrent index. A web search with `site:` is weak for this |
| Category `music` | none. `podcasts` is a different thing | **Lost.** No Bandcamp, SoundCloud, Mixcloud or Genius |
| `--region` as a filter | `filters.region` | Replaced, with all countries |
| `--region` with engines of the country | no named Naver, Baidu, 360 Search, Quark, Sogou, Seznam, `ina` and others | **Lost**, except Yandex. How good Kagi is for these languages: not known |
| `LMT_PROXY_<REGION>` for the search | the address of the user has no effect that the documents tell | Lost, and probably not useful any more |
| `--time-range` day, week, month | `time_relative` | Replaced |
| `--time-range year` | `filters.after` with a date | Replaced |
| `--page` | `page`, 1 to 10 | Replaced. Each page costs money |
| Query suggestions | `related_search`, `adjacent_question` | Replaced. Now it does not depend on Yahoo. Test it with obscure queries |
| `--engines` | none | **Lost.** Also the direct search of Wiby, Neocities, BoardReader and more |
| `unresponsive_engines`, `empty_engines` | no such field | **Lost.** The agent cannot see that a source did not answer, so an empty list proves less |
| `"..."`, `OR`, `-word`, `intitle:`, `inurl:` | on the web site, yes | Probably replaced. Needs a test with a key |
| `site:`, `-site:`, `filetype:`, `before:`, `after:` | parameters exist | Replaced, and better than now. Because Google's `google cse` can stop on 2027-01-01, this is the largest gain |
| Yandex forms `date:` and `mime:` | not documented | Lost, but the parameters do the same |

New:

- `extract.count`: the text of the first 1 to 10 pages in the same call.
- `web_archive`, `interesting_finds` and `public_records` groups.
- Inline lens: a list of sites for one search, for example the lost media wikis and forums.
- Domain rules in each request: lower the sites that fill the list.
- `props.language`, `paywalled` and `ai_generated` for a result.
- No install, no local process, no first run of one minute, no captcha and no `Suspended:`.

New costs and risks:

- Each user needs an account, a payment method and a key.
  This goes against "few API keys, few accounts", so the skill needs a route with no key.
  The built-in web search of the harness is that route.
- Money: a deep investigation with 200 calls costs $2.40.
- The storage clause (section 8).
- A preview API with some differences between the documents and the real answers.
- One company replaces many separate engines.
  A failure of Kagi stops the full search.

Recommendations:

1. Set `filters.safe_search` explicitly.
   The default `true` can hide results with no sign.
2. Use the inline `lens`, and not `lens_id`, until the reported error is corrected.
3. Tell the user to set a spending cap.
   Show the number of calls or the cost in the output.
4. Do not retry after 429 without a check of the message.
5. Give the torrent and music sites another route in the skill, or accept the loss clearly.
6. For Korea, China and the Czech Republic, send the agent to the site of the engine, or keep a small direct route.
7. Ask Kagi about the search log and about recorded test answers before the release.

Tests to do with a key (about 30 calls, about $0.40):

- each operator, alone, with an obscure title;
- `-site:` against `lens.sites_excluded`;
- `before` with a date in the past;
- the number of results for each workflow, and page 2 against page 1;
- `related_search` for an obscure title, and for a Japanese and a Czech title;
- region `JP`, `KR`, `CN` and `CZ` with titles in the original script;
- the headers of an answer, and the answer when the spending cap is reached;
- Extract for an old forum page, an HTTP-only page and a PDF.
