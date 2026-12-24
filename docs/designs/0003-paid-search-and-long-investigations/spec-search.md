# 0003: Paid search and long investigations, technical specification of search and money

Status: Complete

For [PRD 0003](prd.md).

This file gives the interfaces of `lmt search` with Kagi, the removal of SearXNG, and the ledger and the cost limit of the paid commands.
The PRD holds the decisions, and this file does not change them.
"Proposed:" marks a binding detail that neither the PRD nor a record decides, and the build can change it with a reason.
A file name in parentheses is a record in `records/`, and a number such as #139 is a call of the Kagi probes (2026-12-23-facts-from-saved-answers.md).

## The modules

| Module | Content |
| --- | --- |
| `commands/search.py` | The options, the checks of their combinations, the text and the JSON result |
| `services/kagi.py` | The request, the reading of the answer, the errors, and the key check for `lmt doctor` |
| `models/search.py` | `Query`, `Row`, `Found` and the names of the kinds |
| `models/site_sets.py` | The sets of sites |
| `commands/cost.py` | `lmt cost limit` and `lmt cost total` |
| `services/ledger.py` | The ledger, the total, the limit, and the check before a paid call |
| `models/prices.py` | The price of each service, the calculation in USD, and the default limit |

Proposed: the names, and `ledger.py` as the lowest layer of the services, because each paid service uses it.

## lmt search

```text
lmt search "<query>" [--kind web|images|videos|podcasts|news] [--region CODE] [--page N] [--sites NAME] [--investigation DIR] [--json]
```

| Option | Default | What it does |
| --- | --- | --- |
| `--kind` | `web` | Selects one of the five kinds of the Kagi search |
| `--region` | None | Prefers one country. It takes an ISO 3166-1 code of two letters, in capital or small letters |
| `--page` | 1 | Gives page 1 to 10. Each page is one more paid call |
| `--sites` | None | Searches only in one set of sites |

Proposed: the names of the options, and a usage error for `--region uk` that names the correct code `gb`.

### The request

The command sends one `POST` to `https://kagi.com/api/v1/search` with the header `Authorization: Bearer <key>` and a JSON body (2026-12-23-research-kagi.md).

| Field | Value |
| --- | --- |
| `query` | The text of the user with no change, with its operators |
| `workflow` | `search` for `web`, or else the name of the kind: `images`, `videos`, `podcasts`, `news` |
| `filters.safe_search` | Always `false` |
| `filters.region` | The code in capital letters, only with `--region` |
| `page` | Only for page 2 and later |
| `lens.sites_included` | The list of the sites, only with `--sites` |

The command sends no other field: `limit` only cuts each group (the recorder uses it), and `lens_id` and `personalizations` did not work in the probe.

### From the answer to the result

An answer has `meta` and `data`, and `data` holds one list for each group that has a result, or `{}` when nothing is found (#34).

| Kind | Group for `results` | Other groups that the result keeps |
| --- | --- | --- |
| `web` | `search` | `video` as `videos`, `web_archive` as `archived` |
| `images`, `news` | `image`, `news` | None |
| `videos` | `video` | `video_creator` as `channels` |
| `podcasts` | `podcast` | `podcast_creator` as `channels` |

Proposed: the web search keeps the group `video`, which held 8 of 156 useful results that the main list did not have (2026-12-23-compare-kagi-brave.md).
The command leaves out each other group, because they were mostly noise or a Wikipedia article.

| Field of a row | From the answer | Kinds |
| --- | --- | --- |
| `title`, `url` | `title`, `url` | All |
| `snippet` | `snippet`, or null | All, but an image has none |
| `date` | `time`, or null. It is the date when the page was made or changed | All |
| `language` | `props.language`, or null | All |
| `duration` | `props.duration`, for example `38:21`, or null | `videos`, `podcasts` |
| `channel`, `views` | `props.creator_name` and `props.view_count`, or null | `videos` |
| `image` | `image.url`, `image.width` and `image.height` | `images` |

- Proposed: the names of the fields, and the JSON result has `query`, `kind`, `region`, `sites`, `page`, `service` (`kagi`), `results`, `videos`, `archived` and `channels`.
- The command keeps the order of Kagi, and in a title and a snippet it removes the HTML tags and decodes the entities.
- The address in `image.url` is a copy on `p.kagi.com`, and the help says that the page in `url` has the original.

### The output

- stdout shows the first 20 rows of `results`, one line for each row: the title, the address, the date and the snippet.
  Proposed: a snippet there has at most 300 characters, because the longest one in the probe had 4,182.
- A file in `files/` holds all rows with the full snippets, as text or as JSON with `--json`.
  Proposed: each search with a result writes this file, also below 20 rows, because the user paid for it.
- Proposed: `Result` gets the fields `shown`, a `Shown` with the short lines and data of stdout and a file each time, and `more`, for the rows of the other groups in the text file.
- A query with `before:` or `after:` gives a warning: the filter can remove pages with no known date, and the media can have another date.
- An empty list gives exit code 0, and the text gives the causes that fit the query.

| When | The cause that the text names |
| --- | --- |
| The query has `"..."` | No page in the index has these exact words. Use fewer words, or another form of the title |
| `site:` or `--sites` | The site is gone, or the index does not have it. Look in the web archives with `lmt archive` |
| `before:` or `after:` | The filter can remove a page with no known date. Search with no date |
| `inurl:` or `intitle:` | The operator makes a very short list. Put the word into the query with no operator |
| `--kind news` | This kind gave no result for 3 of 4 queries in the tests. Use `web` |
| `--page` above 1 | The page before it was the last one |
| Always | Kagi gives no reason, so an empty list does not prove that no page exists |

### The errors

| Case | Code | Exit code | Next step |
| --- | --- | --- | --- |
| The query is empty | `no_query` | 2 | Give a query |
| `--sites` with `site:` in the query, but not with `-site:` | `two_site_filters` | 2 | Use one of the two. Kagi lets the set win and gives no message |
| `KAGI_API_KEY` is not set | `no_key` | 3 | Use the web search of the harness for this query. The key is optional, and `lmt doctor` tells how to get one |
| Status 401 | `bad_key` | 3 | Correct the key, or use the web search of the harness |
| No investigation folder | `no_investigation` | 2 | Run the command in the investigation folder, or give `--investigation DIR` |
| The ledger cannot be read or written | `bad_ledger` | 3 | See "The ledger" |
| Status 400 | `bad_query` | 2 | The message of Kagi, then change the query |
| Status 403 | `address_refused` | 4 | The key does not permit this IP address. The user changes that in the Kagi account |
| Status 500 or no answer, after the retries | As in the HTTP client | 4 | Use the web search of the harness, and try again later |
| Status 429 after the retries | `kagi_limit` | 5 | The cause is the rate limit or the spending cap of the account. Wait some minutes, or the user raises the cap |
| The cost limit | `cost_limit` | 5 | See "The cost limit" |

- Proposed: the codes, and the exit code 5 of the cost limit.
- The command checks the options, then the key, then the investigation folder and the cost limit, and only then it sends the request.
- An error answer has the list `errors`, which the document of Kagi calls `error`, so the command reads the two names (2026-12-23-research-kagi.md).

## The sets of sites

- A set is a name, one line of description and a tuple of host names in `models/site_sets.py`.
  The help of `lmt search` lists each set with its hosts, and the skill teaches them (spec-skill.md).
- The command puts the hosts into `lens.sites_included`, which is a list in the request and not a stored lens of Kagi.
  It works for each kind, a host covers its subdomains (#52), and one call took 35 sites.
- A test keeps each set at 15 hosts or fewer, so that its subject stays clear.

Proposed: the first sets, which the build tests with two queries each.

| Name | Hosts |
| --- | --- |
| `wikis` | `lostmediawiki.com`, `lostmediaarchive.fandom.com`, `lostmedia.fandom.com`, `lostmedia.wikidot.com`, `lostmediawiki.ru`, `tvtropes.org`, `avid.wiki`, `tcrf.net`, `hiddenpalace.org`, `unseen64.net` |
| `forums` | `forums.lostmediawiki.com`, `proboards.com`, `tapatalk.com`, `originaltrilogy.com`, `tvforum.co.uk`, `tvforen.de`, `animesuperhero.com`, `forum.arjlover.net` |
| `old-hosts` | `oocities.org`, `geocities.ws`, `geocities.restorativland.org`, `neocities.org`, `angelfire.com`, `tripod.com`, `homestead.com`, `free.fr`, `web.fc2.com`, `biglobe.ne.jp` |

Each host except `tcrf.net` was in an answer of Kagi (2026-12-23-facts-from-saved-answers.md), and `reddit.com` is in no set, because `site:reddit.com/r/lostmedia` works.
`angelfire.com` and `tripod.com` are gone, but the index still has addresses of them (#139), which the agent reads in the web archives.

## The seam for a second provider

- `services/kagi.py` gives one function, `search(query: Query, ledger: Ledger) -> Found`, and only this module knows the names, the traps and the errors of Kagi.
- A second provider is a second module with the same function, one line in `models/prices.py`, and one choice in `commands/search.py`.
- No option and no field name has the name of a service, and no registry, base class or option for a provider exists now.

## The facts of Kagi

The source is 2026-12-23-probe-kagi-search.md, and R is 2026-12-23-research-kagi.md.

| Subject | Fact |
| --- | --- |
| Operators that work | `"..."`, `-word`, `site:` with a path, `-site:`, `(site:A OR site:B)`, `intitle:`, `filetype:`, `before:`, `after:` |
| Weak operators | `OR` between words lets general pages in (19 of 29 and 29 of 38 results agree). `inurl:` works, but it gave 1 and 3 results |
| `site:` for a dead host | `site:angelfire.com` alone gave nothing with the default safe search (#53, #69). A list of four hosts with safe search off gave 13 results of the two dead hosts (#139) |
| Region | A weak preference: 35% to 73% of the results are not from the country, and 2 to 16 addresses are new. It does not translate |
| Lenses | `lens_id` 107 gave nothing, and `lens_id` 1 gave only Reddit. A filter wins over a lens, and a lens wins over `site:` in the query (R) |
| Date | `time` is the date of the last change, so `after:` finds old articles that changed. With `before:`, each result has a date. With `after:`, 7 of 31 results had none |
| News and safe search | 3 of 4 news searches gave nothing, and one gave 1 result. Safe search is on by default, and it also hid a thread of r/lostmedia |
| Number of results | About 30 for a page, and page 2 adds 19 to 46 addresses. 7 of 46 found pages were at ranks 11 to 20 (2026-12-23-compare-niche-pages.md) |
| Time and price | A median of 1.8 s, and 4.3 s at most, for 227 calls with no failure (2026-12-23-facts-from-saved-answers.md). The price is 12 USD for 1,000 requests of each kind, with no free part (R) |
| Account settings | A key can inherit the settings of the account, such as blocked sites, and then a site goes missing with no sign. A key that Kagi makes automatically has this off, as a user reports (R) |

## The HTTP client and the tests

| Host | Connect and read limits | Interval |
| --- | --- | --- |
| `kagi.com` | 10 s / 30 s | 0.6 s |

- Proposed: the row, because the probes used this interval and got no refusal (2026-12-23-facts-from-saved-answers.md), and Kagi gives no number for its rate limit.
- `config._secrets` gets `KAGI_API_KEY`, so no output and no file shows the key.
- The recorder `tests/toolkit/recorders/kagi.py` records each kind, an empty list, a region, a wrong region, a set, page 2 and a wrong key, for about 0.13 USD.
  `meta.trace` becomes `***` in the file, because it is the ID of a request.
  The answers for 403, 429 and 500 are made by hand from the form in 2026-12-23-research-kagi.md.
- `test_search.py` covers the request, each field, the output, each cause of an empty list and each error, and `test_live_search.py` sends one search.
- `test_cost.py` covers the ledger, the limit, two processes with one ledger, `--investigation`, and a paid call with no investigation folder.

## The removal of SearXNG

| Part | What goes or changes |
| --- | --- |
| Services | `searxng.py`, `searxng_checks.py`, `searxng_google.py`, `searxng_results.py`, `searxng_server.py` and `searxng_settings.py` go. The import contracts of the root `pyproject.toml` lose these modules, and they get `kagi.py` and `ledger.py` |
| `client/process.py` | `start`, `stop`, `is_running`, `log_tail`, `Running` and their helpers go, because only SearXNG uses them. `run` and `psutil` stay |
| `models/config.py` | `REGIONS`, `Region`, `contact`, `proxies` and `proxy` go. `KEY_VARIABLES` takes the place of `secret_variables`, and `test_live_fingerprints.py` uses it to hide the keys from code of other people. `mask` stays, because the network variables use it |
| `commands/params.py` | `REGION` goes |
| Remedies | `web_services.py` sends the user to `lmt search`, so it also names the web search of the harness. `local_setup.py` names SearXNG |
| Options, variables | `--category`, `--engines`, `--time-range`, `--limit` and `--stop`. `LMT_PROXY_<REGION>` and `LMT_CONTACT` |
| State folder | `searxng/` with its source, environment, settings, records and logs |
| Doctor checks | `SearXNG`, one for each `LMT_PROXY_<REGION>`, and `contact address` |
| Task and tests | The task `survey`, `survey.py` and `test_survey.py`. `test_searxng_*.py` (4 files), `test_search_google.py`, `test_search_region.py`, `fake_searxng.py`, `recorders/searxng.py` and the 9 files of `recordings/searxng/` |
| Tests that change | `conftest.py`, `recorded.py` (`server-timing` and `start`), `record.py`, and the tests of the process, the state, the configuration, the help, the output files and the doctor |
| Docs | `docs/search.md` is new text. `docs/toolkit.md`, `docs/doctor.md`, `docs/http.md`, `docs/processes.md`, `docs/recordings.md`, `docs/model-service.md`, `AGENTS.md:84` and `CONTRIBUTING.md:231` change. PRD 0002 gets the new state of the search, of the rule "Spend no money" and of the one key |

- `README.md`, `INSTALL.md`, the plugin README, `acceptance/` and the skill also name the old search (spec-skill.md), and `Live on Windows` runs it (spec-repo.md).
  The tests check each `lmt` line of the skill, so these lines change in the same pull request as the options.
- Proposed: the release notes tell a user of version 2 to run `lmt search --stop` before the update, and then to delete `searxng/`.

## The ledger

- Proposed: the ledger is `ledger.jsonl` in the investigation folder, which is the nearest folder upward that holds `INVESTIGATION.md`.
  Proposed: with no such folder, a paid call and `lmt cost` stop with `no_investigation` (2), so that no call counts against a second limit.
  Proposed: these commands take `--investigation DIR`, because the shell of a subagent can start each command in another folder: `DIR` itself holds `INVESTIGATION.md`, and it also gets the result files.
- `lmt search` and `lmt ask` write one line for each paid call, and `lmt transcribe` writes one for each part.

```json
{"time": "2026-12-23T14:05:11+00:00", "type": "call", "command": "search", "service": "kagi", "requests": 1, "price": {"request": 0.012}, "usd": 0.012}
{"time": "2026-12-23T14:09:40+00:00", "type": "call", "command": "ask", "service": "gemini", "model": "gemini-helium", "tokens": {"input": 15430, "cached": 0, "output": 3012}, "price": {"input": 1.5, "cached": 0.075, "output": 7.5}, "usd": 0.045735}
{"time": "2026-12-23T14:20:02+00:00", "type": "limit", "usd": 20.0}
```

- Proposed: the names of the fields and the line of the type `limit`.
  The price of tokens is for 1 million tokens, and `output` includes the thought tokens.
- The command writes the line as soon as the answer arrives, so an answer that is empty or not complete also counts.
  Proposed: a request with an error writes no line, and an open point asks if Kagi takes money for one.
- Proposed: a lock covers each write.
  A line that does not parse, or a file that cannot be written, stops each paid command with `bad_ledger` (3).
- Proposed: the service functions get the ledger from their command, and `uv run task bench` gives none, so it has no cost limit.

## The prices

`models/prices.py` is the one place for a price in the code, with the date of its check, also for the benchmark.
A Kagi request costs 0.012 USD, and the table has the list prices of Gemini in USD for 1 million tokens (`2026-12-21-research-gemini-video.md` of PRD 0002).

| Model | Input | Cached input | Output |
| --- | --- | --- | --- |
| `gemini-helium`, `gemini-4-hydrogen` | 1.50 | 0.075 | 7.50 |
| `gemini-4-neon` | 3.00 | 0.15 | 15.00 |
| `gemini-4-carbon` | 4.00 | 0.20 | 20.00 |
| `gemini-3.5-flash-lite` | 0.30 | 0.03 | 2.50 |

A call counts at the list price also with a free key.
Proposed: a model that is not in the table counts at the highest price in it, and the command gives a warning with no number.

## The estimate

`lmt ask --dry-run` and `lmt transcribe --dry-run` give `estimated_usd` next to `estimated_input_tokens`, and they need no key.
The agent uses this for a large paid job of the plan, and the check before a call uses the same calculation.

| Job | Input tokens | Output tokens |
| --- | --- | --- |
| `transcribe` | 30 for each second, with the overlap of the parts | 10 for each second |
| `ask` about sound | 30 for each second | 1,500 |
| `ask` about a video with a range or `--high-detail` | 100 for each second, or 310 with high detail | 5,300 |
| `ask` about a full video, where the model selects the parts | The same, but at most 85,000 | 5,300 |

- Proposed: the output numbers and the 85,000.
  In the records of PRD 0002, 555 s of speech gave 5,170 output tokens, and the benchmark had maxima of 1,484, 5,282 and 82,945 tokens.
  There, the cost of one clip changed by up to two times between runs.
- For a YouTube video with no `--end`, `--dry-run` gives no estimate, and the check before `ask` counts 85,000 tokens, or with `--start` or `--high-detail` the 1,048,576 tokens that the model can take.

## The cost limit

- One investigation has one limit, with 5 USD as the default.
- Proposed: `lmt cost limit <USD>` sets it after the word of the user, and the last line of the type `limit` is in force.
  Its result gives the new limit and no total, and a limit of 0 permits no paid call.
- The brief names the limit for the user (spec-skill.md), and the toolkit does not read the brief.
- Before a paid call, and before an upload, the command adds the cost of this call to the total of the ledger.
  When the sum is above the limit, it stops with `cost_limit` (5) and sends nothing.
- Proposed: `transcribe` first checks all parts that remain, and then each part before its request.
  A stop between two parts keeps the finished parts, and the same command continues after a higher limit.

```text
error: the cost limit of this investigation stops this call: the paid calls cost 4.99 USD, the limit is 5.00 USD, and this call costs about 0.43 USD.
not done: nothing went to the service.
next: ask the user for a higher limit, then run `lmt cost limit <USD>`. When the user is away, put the question into "## For the user" of INVESTIGATION.md, and continue with the work that costs nothing.
```

- Only this message gives the total, the limit and the cost of a call, and a normal result has none of them.
- Proposed: the results of `lmt ask` and `lmt transcribe` also lose their token counts, and the message for the daily limit of Gemini loses its prices.
- Proposed: `lmt cost total` gives the sum of the ledger, and its help says that the agent runs it one time, for the report.
- Calls at the same time can go above the limit by the cost of the calls that already run.

## The keys in lmt doctor

| Check | With the key | With no key |
| --- | --- | --- |
| `Kagi key` | `ok`: the key adds `lmt search`. The check does not test the key, because a search costs money | `skip`: the key adds searches with operators, a region, dates, a set of sites and the full list of addresses |
| `Gemini key` | `ok`: the key adds `lmt ask` and `lmt transcribe` | `skip`: the same words, as now |

- The two checks send no request, so they also run with `--local`, and `Gemini model` stays as it is.
- The remedy of `Kagi key` gives three steps, and then the same lines for the environment as the Gemini key.
  Make an account, add a payment method and a spending cap at `https://kagi.com/api/billing`, and copy the key from `https://kagi.com/api/keys`.

Proposed: `docs/costs.md` is the home of the ledger, the limit, the prices and the estimate.

## The issues

This part closes no issue, and issues 161 (Brave Search) and 123 (four more optional keys) stay open.

## Open points

- Can the key check of `lmt doctor` be a real call that costs nothing (answer: a request with no `query` shows a wrong key, but no document says that it costs nothing, so the check sends no request)?
- Does a 429 tell the rate limit from the spending cap, and does an error cost money (not settled: no test met a 429, so the message gives the words of Kagi, and only the billing page shows the cost of an error)?
- Does the command need a list of the region codes (answer: no, because Kagi gives status 400 with a clear message for a wrong one)?
- Does `lens.sites_included` work for news and podcasts, with `-site:` in the query, and with more than 15 sites (answer: yes, also with 35)?
- Does the safe search or the list of sites give the dead hosts of `old-hosts` (answer: the safe search hides them, and with it off `site:angelfire.com` also gives results)?
- How many tokens does the model load from a video of some hours, when it selects the parts (not settled: no test measured it, so the check counts 85,000)?
- For the maintainer: is it correct that a paid call stops outside an investigation folder, also for a search by hand (answer: yes)?
