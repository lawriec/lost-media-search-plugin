# The search command

`lmt search` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the search works.

## The command

`lmt search "<query>"` sends one query to a SearXNG process on this computer, which asks the search engines.

- `--category` selects the engines of one category.
  `--engines` names the engines, so it does not go with `--category`.
- `--region jp` sends `language=ja-JP`.
  It also adds the engines of the region for the category, as the section "The engines" tells.
  An engine that has a language or a country changes it into its own parameters, for example `gl=JP` and `hl=ja` for Google.
  Yahoo has no site for some countries, such as Japan, and `seznam` and `naver` have no such parameter.
  `config.REGIONS` holds the language of each region code.
- The result gives the results, the engines that answered, the engines that did not answer with the reason of each one, and the suggestions.
  In a result, `magnet` is the magnet link of a torrent, or null.
- The text puts the engines with the same reason together.
- `empty_engines` names each engine that answered with no result, and the text gives them also.
  Some sites refuse with a page that SearXNG reads as an empty answer, for example Bandcamp and BTDigg.
- The best result comes first, and `services/searxng_results.py` calculates the score from the place of the page in each engine and from the weight of the best engine.
  SearXNG itself puts the results of one kind together, so there a good result can stand behind weak ones.
  Its score also multiplies the weights of all engines, so an engine with a low weight pulls down a page that a good engine also found.
- One page is one result.
  SearXNG joins two results only when their addresses are the same, and the command also joins them when they differ in `http`, `www.` or a last `/`.
  The result then has all engines and all places.
  In the category `images`, this joins the images of one page.
- `--limit` keeps the first results of the page.
  With no limit, a plain search gives about 60 to 220 results, so the full list goes to a file, and the output has the first 5.
- `--stop` ends each process that the toolkit started.
  It takes no query and no other option of a search.

## Cases where an empty result would be false

SearXNG gives an empty list, or a list from other engines, with no error.
The command finds each of these cases:

| Case | What SearXNG does | What the command does |
| --- | --- | --- |
| A name of an engine that SearXNG does not have | It uses its default engines | It reads the names from `/config` first, and stops with `unknown_engine` (2) and near names |
| An engine with no second page or no time range, as `/config` tells | It leaves the engine out | The engine goes into `unresponsive_engines` with the reason |
| `yandex` with `-site:` in the query | It gives only pages of the site that the query removes | It does not ask the engine, and gives the reason |
| `yahoo` with `--time-range year` | It gives results of any date, because the engine has no year | It does not ask the engine, and gives the reason |
| A page after the last page of an engine, or an engine that did not load | It leaves the engine out | The engine is not in the header `Server-Timing` of the answer, so it goes into `unresponsive_engines` |
| No engine has the page or the time range | It gives an empty list | It stops with `option_without_engine` (2) |
| Each index of `LARGE_INDEXES` refused, and only small indexes, `wikipedia` or `wikidata` answered, with nothing | It gives an empty list | In the category `general` with no `--engines`, it stops with `engines_failed` (4), or with `option_without_engine` (2) when they only have no such page |
| A query such as `sum 41` or `random color` | It computes an answer, and asks no engine | It stops with `query_is_a_command` (2) |
| `google cse` or `google cse images` answers with nothing, because the engine stopped | It gives an empty list | It sends one more query, which has many pages, when the page is the first one or no engine gave a result. When this also gives nothing, the engine goes into `unresponsive_engines`, with a warning. When Google refuses this query, the engine goes there with that reason |
| Each engine failed | It gives an empty list | It stops with `engines_failed` (4) and each reason |
| Each engine failed to connect through a proxy | It gives an empty list, and its log does not name the proxy | It stops with `proxy_failed` (4) and the proxy with no password |
| The engine `bing` with a region | It gives an empty list | It stops with `engine_without_region` (2) before the search |
| A result with no host in its address, as `brave` gives | It gives the result | It leaves the result out, with a warning |
| A word such as `!!w`, `!bing`, `:fr` or `<3` in the query | It uses another site, other engines, another language or another time limit | It stops with `query_is_a_command` (2) before the search |

When an engine refuses a request, SearXNG does not ask it again for some minutes or hours, and the reason then starts with `Suspended:`.
The command does not go around this.

## The engines

`services/searxng_settings.py` holds the settings that make SearXNG fit the search for lost media.
SearXNG has about 360 engines, and by default it asks few of them.
An engine is on in the toolkit when it needs no key, it helps to find lost media, and its answers go with the query.
An engine that refuses the address of one user can answer another user, so a refusal does not turn an engine off.

| Category | The engines that each search asks |
| --- | --- |
| `general` | Large indexes: `google cse`, `yahoo`, `duckduckgo`, `qwant`, `yandex`. Other indexes: `keenable`, `xprivo`, `mwmbl`, `readerfunded`, `fynd`, `luxxle`, `purili`, `zapmeta`. The small and the old web: `wiby`, `neocities`, `rawweb`, `searchmysite`, `unobtanium`. Forums, encyclopedias and books: `boardreader`, `encyclosearch`, `openlibrary` |
| `videos` | `youtube`, `bing videos`, `brave.videos`, `google videos`, `duckduckgo videos`, `qwant videos`, `luxxle videos`, `findfiles videos`, `dailymotion`, `vimeo`, `odysee`, `rumble`, `bitchute`, `bilibili`, `sepiasearch` (PeerTube) and `wikicommons.videos` |
| `files` | `piratebay`, `bt4g`, `kickass`, `1337x`, `btdigg`, `nyaa`, `tokyotoshokan`, `findfiles` and `wikicommons.files` |
| `images` | `google cse images`, `bing images`, `yandex images`, `brave.images`, `duckduckgo images`, `qwant images`, `luxxle images`, `findfiles images`, `flickr`, `openverse`, `imgur`, `ipernity`, `pinterest`, `deviantart`, `artstation` and `wikicommons.images` |
| `news` | `bing news`, `brave.news`, `google news`, `duckduckgo news`, `qwant news`, `luxxle news`, `yahoo news`, `reuters` and `wikinews` |
| `music` | `youtube`, `bandcamp`, `soundcloud`, `mixcloud`, `genius`, `findfiles music` and `wikicommons.audio` |

A region adds the engines of `REGION_ENGINES`, because their answers are good only in the language of the region:

| Region | Engines |
| --- | --- |
| `cn`, `hk`, `tw` | `360search`, `baidu`, `quark`, `sogou`; for videos `360search videos`, `sogou videos`, `acfun`, `iqiyi`; for images `baidu images`, `quark images`; for news `chinaso news`, `sina`, `sogou wechat` |
| `at`, `ch`, `de` | `fastbot`, `reloado`, `mediathekviewweb` (videos), `tagesschau` (news) |
| `cz` | `seznam` |
| `fr` | `ina` (videos) |
| `it` | `ansa` and `il post` (news) |
| `jp` | `pixiv` (images) |
| `kr` | `naver`, `naver images`, `naver news` |
| `no` | `abcnyheter` |
| `ru` | `yandex music` |

- These engines are off in SearXNG, so the command names each engine of the search when a region adds one.
- The settings do not load the engines of `CHALLENGE_ENGINES`, such as `mojeek` and `startpage`.
  Their code solves the captcha or the challenge of the site, and a captcha is a refusal.
- An engine that needs a key and an engine for a shadow library stays off.
- `brave` is off, because it gives a redirect with no host in place of each address.
  `brave.videos`, `brave.images` and `brave.news` give good addresses.
- `solidtorrents` is off, because the site has a new form that the engine does not read.
- The settings replace the engine `ina`, because the engine of SearXNG leaves out the first page of the site.
- `swisscows` is off, because its code makes the signature that the site asks for to keep programs out.
- `HEAVY` and `LIGHT` give a weight to some engines.
  With no weight, the first result of a small index has the same score as the first result of Google.

When you change `COMMIT`, run the survey, and look at each engine again.

### The last day of google cse

The engines `google cse` and `google cse images` use the search engine ID of another site, which can search the full web.
Google ends this kind of search [on 2027-01-01](https://support.google.com/programmable-search/answer/12397162), and does not tell what a search gives after that day.
`services/searxng_google.py` finds the end in two ways: an empty answer to a query that has many pages, and an error such as `server API error`.
From the last day on, each reason is a sign, because it is not known which answer Google then gives.
Before that day, a refusal such as `too many requests` is no sign, because the engine answers again later.
The command then gives a warning with the date, and `lmt doctor` gives the date in the detail of its check.

- No category needs these engines: `yahoo`, `yandex` and `keenable` each give results for a plain search with no other engine.
- Of the engines that answered a test, only `google cse` obeys `intitle:`, `filetype:`, `before:` and `after:`.
  `yandex` has its own forms for a date and a type of file: `date:<20120101` and `mime:pdf`.
- `google` is off.
  It asks the same index by another address, so with the two engines on, a search would go around a refusal of `google cse`.

### The survey

`uv run task survey` sends one query to each engine that needs no key, and writes a table to a file.
It asks the engines of the categories of `lmt search`, and of films, shops, social media and podcasts, which `lmt search` does not have.
It leaves out the engines of `CHALLENGE_ENGINES`, and the engines that need a server of the user.
The table gives for each engine if `lmt search` asks it, if it answers, refuses or has an error, the number of results, and the time.
It takes about 10 minutes, and it uses a temporary folder in place of the state folder.
Run it from the address of a home, because engines refuse the address of a VPN or a data center more often.

### Bing

The web search of Bing gives a page that says "no results" when the request names a country (`cc` or `mkt`) that is not the country of the IP address.
With no country, or with the country of the address, it gives results that have no relation to a longer query.
SearXNG cannot correct this, because the page comes from Bing.
Thus the settings turn `bing` off, and the command refuses it for a region.
The engines `bing videos`, `bing images` and `bing news` give good results with a language, so they are on.

## The time of a search

A search waits for its slowest engine, because SearXNG gives one time limit to all engines of a search.
The limit is at most 8 s: some engines need 3 to 7 s, and SearXNG gives 3 s by default.
A search usually takes 1 to 7 s in the category `general`, and 1 to 3 s in each other category.
When an engine does not answer, the search takes about 8 s.
An engine that needs more than the limit stays out of the answer, with the reason `timeout`.
An empty answer of `google cse` adds the time of one more query to one engine, after the wait of 2 s between two queries.
The settings leave the wait after a refusal as SearXNG has it.

## A region with a proxy

When `LMT_PROXY_<REGION>` exists, a search for that region has its own SearXNG process, with the proxy in `outgoing.proxies`.

- Before each search, a TCP check asks if the proxy accepts a connection.
  If it does not, the command stops with `dead_proxy` (4), and it sends nothing and starts nothing.
- An address with another scheme than `socks5`, `socks5h`, `http` or `https`, with no port, or with a character such as `#` in the password, gives `bad_proxy` (3).
- The proxy is global for the process, because a proxy for each engine lets a category search go out directly.
- The process does not get `NO_PROXY` and `no_proxy`.
  The network library of SearXNG obeys these variables, and then it sends a request around the proxy of the settings.
- With no such variable, a region uses the process `default`.

## The local SearXNG

`services/searxng_server.py` installs SearXNG, writes its settings, and starts and stops its processes.
One lock covers all of this, so two commands at the same time make one install and one process.

- The source comes from the archive file of one commit on GitHub, so git is not necessary.
  `COMMIT` names the commit.
  Only the folder `searx` and `requirements.txt` come out of the archive, because another folder has names that Windows refuses.
- `uv` makes the environment on Python 3.13 and installs `requirements.txt` of the commit.
  That file locks only the direct packages, so `--exclude-newer` with the date of the commit keeps the other packages at their versions of that day.
  When you change `COMMIT`, change `PACKAGES_UNTIL` also, and record the answers again.
- SearXNG does not support Windows officially, but it runs there.
  It imports the module `pwd`, which Python on Windows does not have, for one message about Valkey.
  Thus on Windows the install writes an empty module `pwd.py` into the environment, and the source stays as it is.
  When you change `COMMIT`, start the workflow `Live on Windows` for the branch, which shows that SearXNG still runs there.
- An install that did not reach its end runs again at the next search, and a failure gives `searxng_not_installed` (3).
  A dead proxy and a certificate that is not trusted keep their own error, as `docs/http.md` tells.
  An error of the disk has its own next step, because on Windows another program can keep a file open.
  A new commit stops each process, removes the old source, and installs again.
- The settings start from the default settings of SearXNG.
  They add JSON as a format, a new secret key, the address 127.0.0.1 and a free port, and they turn off the limiter and Valkey.
  They select the engines, and they turn off the engines that translate words or change money.
- The settings load no plugin of SearXNG.
  One plugin cleans the address of each result, and it removes the topic from the address of some old forums, such as `index.php?/topic/1234-name/&page=2`.
  The other plugins give an answer that is no result, such as a time.
- They do not load `radio browser`, because it looks up a host name at the start, around the proxy of a region.
- The engines `wikipedia`, `wikidata` and `openstreetmap` load only with a contact address, which their services ask for.
  By default the settings have none, because the toolkit gives no address of a person or a project to a service.
  The user sets `LMT_CONTACT` to an e-mail address or a web page, and the settings give it as `contact_url`.
  SearXNG puts the address in its User-Agent for `wikipedia`, `wikidata`, `keenable`, `mwmbl` and `readerfunded`, which are then in each plain search.
  The engine `openstreetmap` sends it only to Wikidata.
  Some other engines, such as `photon`, also send it when `--engines` names them.
- The settings change `wikipedia` and `wikidata` to give a result in the list.
  By default they give only a box for a web page, which the JSON has in another field.
  `wikipedia` finds only a page whose title is the query, and `openstreetmap` is in no category of `--category`, so `--engines` must name it.
- A process listens on its port only when it is ready, so the command waits for the port, up to 120 s.
  A computer with no free port gives `no_free_port` (3).
  A process that stops or does not listen gives `searxng_not_started` (4), with the end of its log.
- A process runs on after the command, and the next search uses it.
  It starts again when the commit, the settings, the contact address or the proxy changed, or when its port does not answer.
  It also starts again when a variable for a proxy or for certificates changed, because a process keeps the environment of its start.
  `NO_PROXY` does not count for the process of a region, which does not get it.
  When two terminals have different variables, a search in one of them can thus stop a search that runs in the other one.
- On Windows, the variable `SSL_CERT_FILE` gives the process its CA file by a path with no user name, because the network library cannot open a path with a character that the code page of the system does not have.
  A CA file that the user set stays.
- The process does not get the keys, the variables `LMT_PROXY_<REGION>`, the variables `SEARXNG_...`, and the variables of Python that change its modules.
  A variable `SEARXNG_...` would replace a value of the settings, such as the port.

| Path in the state folder | Content |
| --- | --- |
| `searxng/src/<commit>/` | The source |
| `searxng/venv/` | The environment, with the file `searxng-commit` that shows a complete install |
| `searxng/<name>.yml` | The settings of the process `default` or of a region, with mode 0600, because they can hold the password of a proxy and the contact address. JSON is also YAML, so the file is JSON |
| `searxng/<name>.json` | The pid, the start time, the port, and a hash of the commit, the settings, the contact address, the proxy, and the variables for a proxy and for certificates |
| `searxng/<name>.log` | The output of the process since its last start |
| `searxng/<name>.tmp/` | The temporary folder of the process, for the cache of SearXNG |

`--stop` removes the settings and the record of each process.

## The checks in lmt doctor

- `SearXNG` starts the process `default`, so it also installs SearXNG when it is not there.
  Then it sends one query to `google cse`, `yahoo` and `yandex` only.
  They use three different indexes of the full web: Google, Bing and Yandex.
  A plain search asks many more engines, so the check keeps the load low.
  It names the engines that gave a result, and the engines that gave none with the reason.
- The query of the check is also the query that shows if the engines of Google stopped, so an empty answer needs no second query.
- `LMT_PROXY_<REGION>` does only the TCP check: it starts no process and sends no search.
  Thus it does not show a wrong password, which the first search for the region shows.
  There is one check for each variable, and a code that is not in `config.REGIONS` fails.
- When one of the three engines gives a result, the state is `ok`.
  When none does, the state is `refused` if each one refuses, and `down` in each other case.
  The remedy is then the web search of the harness, and it names the hosts of the engines when no engine got a connection.
- A bad answer of the local process has the state `fail`, and the remedy is a restart.
  For each other failure, the remedy is the next step of the error.
- `contact address` tells that `wikipedia`, `wikidata` and `openstreetmap` are off, with the state `skip`, and how to turn them on.
  With `LMT_CONTACT`, the state is `ok`, and the check does not show the address.

## The modules

| Module | Use |
| --- | --- |
| `commands/search.py` | The options, the checks of the option combinations, and the results |
| `services/searxng.py` | The proxy check, the query, and the checks of the answer |
| `services/searxng_results.py` | The form of the results, the joined pages and the order |
| `services/searxng_google.py` | The check that shows if the engines of Google stopped |
| `services/searxng_checks.py` | The checks for `lmt doctor` |
| `services/searxng_server.py` | The install and the processes |
| `services/searxng_settings.py` | The engines, the engines of each region, the weights and the time limit |
| `client/ports.py` | The TCP check of a host and a port, and a free port |

The command sends at most one search each 2 s to the local SearXNG, across processes.

## Tests

- The tests replace the processes, the TCP ports, the clock and HTTP: `tests/toolkit/fake_searxng.py` and `fake_web.py` are the replacements.
- The answers are recorded answers in `tests/toolkit/recordings/searxng/`.
  `uv run task record -- searxng` starts the SearXNG of the toolkit and records them again.
- The live tests in `tests/toolkit/commands/test_live_search.py` install SearXNG in an empty state folder.
  They also show that the process continues after `uvx` ends, and that `--stop` leaves no process.
  One of them sets `NO_PROXY=*` and a proxy that closes each connection, and shows that no engine gives a result.
- The workflow `Live on Windows` runs these tests.
  A person starts it with `gh workflow run live.yml --ref <branch>`, and GitHub accepts this only when `main` has the workflow.
