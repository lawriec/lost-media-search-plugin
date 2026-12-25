# The search command

`lmt search` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the search works.

`lmt search '<query>'` sends one query to the Kagi Search API, with the key `KAGI_API_KEY`.
Each search costs money, so it follows the rules of `docs/costs.md` for a paid command.
With no key, the command stops with `no_key` (3), and the agent uses the web search of its harness.
`lmt forum search` sends the same request for each of three community sites, and `docs/community.md` tells about it.

| Module | Role |
| --- | --- |
| `commands/search.py` | The help with the sets of sites, the warning for an empty result, and the result |
| `commands/search_text.py` | The line of a result, the short snippet, and the warnings for dates, also for `lmt forum search` |
| `commands/search_options.py` | The options, the checks of their combinations, and the query that they make |
| `services/kagi.py` | The request, the reading of the answer, the errors, and the key check of `lmt doctor` |
| `models/search.py` | `Query`, `Row`, `Found`, the names of the kinds, and the fields of each kind of row |
| `models/site_sets.py` | The sets of sites |

## The request

The command sends one `POST` to `https://kagi.com/api/v1/search`, with the key in the header `Authorization`.

| Option | Field of the body | Value |
| --- | --- | --- |
| The query | `query` | The text of the user, with its operators |
| `--from` | `filters.after` | The day before the first day of the period |
| `--to` | `filters.before` | The day after the last day of the period |
| `--kind` | `workflow` | `search` for `web`, or else the name of the kind: `images`, `videos`, `podcasts`, `news` |
| None | `filters.safe_search` | Always `false`, because the default of the service also hides pages of dead hosts and threads of forums |
| `--region` | `filters.region` | The country code in capital letters |
| `--page` | `page` | Only for page 2 and later, up to 10 |
| `--site` | `lens.sites_included` | Each site, each part of a site and each host of a set, one time |
| `--not-site` | `lens.sites_excluded` | The same, for the sites to remove |
| `--filetype` | `lens.file_type` | The extension in small letters, with no dot |

- Each option sends a field that the reference of the service documents.
  For the two fields of sites, the reference names domains.
  A part of a site also works in them, and the service does not document it, so the help says so.
- The reference gives no list of operators for the query.
  The help of the service documents `"..."`, `-word`, `intitle:`, `site:` and `filetype:` for its web search, and it documents `before:` and `after:` nowhere.
- The command checks the options, then the key, then the investigation folder and the cost limit.
  It sends the request only after these checks, so an earlier error costs nothing.
- `--region` takes each code of two letters, and the service refuses a code that does not exist with a clear message.
  The command itself stops for `uk` and names the correct code `gb`.
- `--region` is a weak preference: many results come from other countries, and the service does not translate the query.
- `--from` and `--to` take a year, a month or a day, with or without hyphens, and the period includes its first and its last day.
  The service counts from midnight, and a page with only a day has the time of midnight.
  So `filters.after` and `filters.before` each leave out their own day, and the same day in the two fields gives nothing.
  The command thus asks for one day more on each side, and it removes the rows of `results` of the day before the period.
  A row with no date stays, and so does a row of another day, because the service filters by the day when a page was made or changed and shows only one of the two.
- A comma separates two sites, so a part of a site cannot hold one.
- `--site` and `--not-site` take one value or more: a host, a part of a site such as `reddit.com/r/lostmedia`, or the name of a set, and the command removes a scheme, `www.` and a `/` at the end.
  A site in `--site` and in `--not-site` stops the command.
- An option and its operator in the query stop the command.
  `site:` with `--site`, `--not-site` or `--filetype` gives `two_site_filters`: the reference says that these fields go before a `site:` of the query, and in a test the service obeyed only the set.
  `--from` or `--to` with `before:` or `after:` gives `two_date_filters`, and `--filetype` with `filetype:` gives `two_type_filters`, because the service does not tell which of the two it obeys.
  `-site:` works with `--site`.
- `before:` or `after:` in a query with no period option goes to the service, and a warning names `--to` or `--from`.

## The result

The answer holds one list for each group that has a result.

| Kind | Group for `results` | Other groups |
| --- | --- | --- |
| `web` | `search` | `video` as `videos`, `web_archive` as `archived` |
| `images`, `news` | `image`, `news` | None |
| `videos` | `video` | `video_creator` as `channels` |
| `podcasts` | `podcast` | `podcast_creator` as `channels` |

- The command leaves out each other group, because these are mostly noise.
- It keeps the order of the service.
  In a title and a snippet, it removes the HTML tags and decodes the entities.
- `date` is the day when the page was made or changed, and it has a time only when the service gives one.
  So a period also finds an old article that changed, and a search with a period gives a warning.
- `image.url` is a copy at Kagi, and the page in `url` has the original.
- stdout shows the first 20 rows of `results`, with at most 300 characters of each snippet.
  Known pages were often at places 11 to 20 in the tests, so a shorter list hides them.
  The first line gives the number of the results and the path of the file, because an agent can cut the end of the output.
- The result repeats the filters in `since`, `until`, `site`, `not_site` and `filetype`.
- The service gives the length of a video as text, such as `45:02`, and `duration` has it as a number of seconds.
- Each search with a result writes a file with all rows and the full snippets, because the user paid for it.
  Only the rows of the day before a period are not in it.
  The file goes into `files/` of the investigation folder whose ledger has the line.
- An empty list gives exit code 0.
  The text gives the causes that fit the query, for example an exact phrase, a site that is gone or a date filter.
  The service gives no reason, so the text also tells that an empty list proves nothing.

## The errors

| Case | Code | Exit code |
| --- | --- | --- |
| The query is empty | `no_query` | 2 |
| `--site`, `--not-site` or `--filetype` with `site:` in the query | `two_site_filters` | 2 |
| The same site in `--site` and in `--not-site` | `invalid_input` | 2 |
| `--from` or `--to` with `before:` or `after:` in the query | `two_date_filters` | 2 |
| `--filetype` with `filetype:` in the query | `two_type_filters` | 2 |
| `--from` is after `--to` | `bad_range` | 2 |
| `KAGI_API_KEY` is not set | `no_key` | 3 |
| Status 400, with the words of the service | `bad_query` | 2 |
| Status 401, or a character in the key that no key has | `bad_key` | 3 |
| Status 403: the key does not permit this IP address | `address_refused` | 4 |
| Status 429 after the retries | `kagi_limit` | 5 |
| Status 500 or no answer, after the retries | As `docs/http.md` tells | 4 |

- The service has one status, 429, for its rate limit and for the spending cap of the account.
  So the message gives the words of the service, and the next step tells about the two causes.
- `docs/costs.md` gives the errors of the ledger and of the cost limit.
- The service does not tell if a request with an error costs money, and the ledger gets no line for it.
  The same is true for a request with no answer in its time limit, which the client sends again.
- A row of the answer with no address is left out, and a field with a wrong type becomes null, so the rest of a paid answer stays.
  An answer with no list of results stops with `bad_answer` (4), because an empty list would look like a dead end.
- When the ledger cannot get the line after the answer, the error also gives the titles and the addresses.

## The sets of sites

A set in `models/site_sets.py` has a name, one line of description and its hosts.
The help of the command lists them, and the skill tells when each one helps.

- A host covers its subdomains.
- The hosts are a list in the request, and not a lens in the account of the user.
- A set works for each kind.
- A part of a site works in the list, also together with a host.
- A set has at most 15 hosts.
  The service also took 35 in a test, but a short set keeps its subject clear.
- `angelfire.com` and `tripod.com` are gone, and the index still has their addresses.
  The agent reads these pages in the web archives.
- `reddit.com` is in no set, because `--site reddit.com/r/lostmedia` works.

To add a host, first make one search with `--site <host>` and look for results.

## The service

- The price is in `models/prices.py`, and it is the same for each kind.
- An answer usually takes 1 to 5 s.
- The operators that work are `"..."`, `-word`, `site:` with a path, `-site:`, `(site:A OR site:B)`, `intitle:`, `filetype:`, `before:` and `after:`.
  `OR` between words lets general pages in, and `inurl:` gives very short lists.
- The kind `news` often gives few results or none.
- A key can take the settings of its account, for example blocked sites.
  A site is then missing from the results with no sign.

`services/kagi.py` is the one module that knows the names and the errors of Kagi.
A second search service is a second module with the function `search(query, ledger) -> Found`, a price, and a choice in `commands/search.py`.
No option and no field has the name of a service.

## The check in lmt doctor

`Kagi key` tells if the key is set.
It sends no request, because a search costs money, so it does not show a wrong key.
With no key, the state is `skip`, and the remedy gives the steps to get a key and a spending cap.

## Tests

- The tests use the recorded answers in `tests/toolkit/recordings/kagi/`: each kind, page 2, a region, a set, a period, a part of a site, a type of file, an empty list, a wrong region and a wrong key.
  A test compares the request of the command with the recorded request for the period, the part of a site and the type of file.
- `uv run task record -- kagi` records them again with 14 paid requests.
  The recorder asks for fewer images and podcasts than the command, because the lists are long and the texts of podcasts hold mail addresses.
- The answers for 403, 429 and 500 are made by hand.
- `tests/toolkit/commands/test_live_search.py` sends two paid searches, one of them for `lmt forum search`.
  A person runs it, and no workflow runs it.
