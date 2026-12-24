# The search command

`lmt search` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the search works.

`lmt search '<query>'` sends one query to the Kagi Search API, with the key `KAGI_API_KEY`.
Each search costs money, so it follows the rules of `docs/costs.md` for a paid command.
With no key, the command stops with `no_key` (3), and the agent uses the web search of its harness.

| Module | Role |
| --- | --- |
| `commands/search.py` | The options, the checks of their combinations, the text and the JSON result |
| `services/kagi.py` | The request, the reading of the answer, the errors, and the key check of `lmt doctor` |
| `models/search.py` | `Query`, `Row`, `Found`, the names of the kinds, and the fields of each kind of row |
| `models/site_sets.py` | The sets of sites |

## The request

The command sends one `POST` to `https://kagi.com/api/v1/search`, with the key in the header `Authorization`.

| Option | Field of the body | Value |
| --- | --- | --- |
| The query | `query` | The text of the user, with its operators |
| `--kind` | `workflow` | `search` for `web`, or else the name of the kind: `images`, `videos`, `podcasts`, `news` |
| None | `filters.safe_search` | Always `false`, because the default of the service also hides pages of dead hosts and threads of forums |
| `--region` | `filters.region` | The country code in capital letters |
| `--page` | `page` | Only for page 2 and later, up to 10 |
| `--sites` | `lens.sites_included` | The hosts of the set |

- The command checks the options, then the key, then the investigation folder and the cost limit.
  It sends the request only after these checks, so an earlier error costs nothing.
- `--region` takes each code of two letters, and the service refuses a code that does not exist with a clear message.
  The command itself stops for `uk` and names the correct code `gb`.
- `--region` is a weak preference: many results come from other countries, and the service does not translate the query.
- A set and `site:` in the query stop the command with `two_site_filters` (2), because the service obeys only the set and does not tell it.
  `-site:` works with a set.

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
- `date` is the day when the page was made or changed.
  So `after:` also finds an old article that changed, and a query with `before:` or `after:` gives a warning.
- `image.url` is a copy at Kagi, and the page in `url` has the original.
- stdout shows the first 20 rows of `results`, with at most 300 characters of each snippet.
  Known pages were often at places 11 to 20 in the tests, so a shorter list hides them.
- Each search with a result writes a file with all rows and the full snippets, because the user paid for it.
  The file goes into `files/` of the investigation folder whose ledger has the line.
- An empty list gives exit code 0.
  The text gives the causes that fit the query, for example an exact phrase, a site that is gone or a date filter.
  The service gives no reason, so the text also tells that an empty list proves nothing.

## The errors

| Case | Code | Exit code |
| --- | --- | --- |
| The query is empty | `no_query` | 2 |
| `--sites` with `site:` in the query | `two_site_filters` | 2 |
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
- A set has at most 15 hosts.
  The service also took 35 in a test, but a short set keeps its subject clear.
- `angelfire.com` and `tripod.com` are gone, and the index still has their addresses.
  The agent reads these pages in the web archives.
- `reddit.com` is in no set, because `site:reddit.com/r/lostmedia` works.

To add a host, first make one search with `site:<host>` and look for results.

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

- The tests use the recorded answers in `tests/toolkit/recordings/kagi/`: each kind, page 2, a region, a set, an empty list, a wrong region and a wrong key.
- `uv run task record -- kagi` records them again with 11 paid requests.
  The recorder asks for fewer images and podcasts than the command, because the lists are long and the texts of podcasts hold mail addresses.
- The answers for 403, 429 and 500 are made by hand.
- `tests/toolkit/commands/test_live_search.py` sends one paid search.
  A person runs it, and no workflow runs it.
