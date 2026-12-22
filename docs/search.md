# The search command

`lmt search` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the search works.

## The command

`lmt search "<query>"` sends one query to a SearXNG process on this computer, which asks the search engines.

- `--category` selects the engines of one category.
  `--engines` names the engines, so it does not go with `--category`.
- `--region jp` sends `language=ja-JP`.
  An engine that has a language or a country changes it into its own parameters, for example `gl=JP` and `hl=ja` for Google.
  Yahoo has no site for some countries, such as Japan, and `seznam` and `naver` have no such parameter.
  `config.REGIONS` holds the language of each region code.
- The result gives the results, the engines that answered, the engines that did not answer with the reason of each one, and the suggestions.
  In a result, `magnet` is the magnet link of a torrent, or null.
- `--limit` keeps the first results of the page.
- `--stop` ends each process that the toolkit started.
  It takes no query and no other option of a search.

## Cases where an empty result would be false

SearXNG gives an empty list, or a list from other engines, with no error.
The command finds each of these cases:

| Case | What SearXNG does | What the command does |
| --- | --- | --- |
| A name of an engine that SearXNG does not have | It uses its default engines | It reads the names from `/config` first, and stops with `unknown_engine` (2) and near names |
| An engine with no second page or no time range, as `/config` tells | It leaves the engine out | The engine goes into `unresponsive_engines` with the reason |
| `yahoo` with `--time-range year` | It gives results of any date, because the engine has no year | It does not ask the engine, and gives the reason |
| A page after the last page of an engine, or an engine that did not load | It leaves the engine out | The engine is not in the header `Server-Timing` of the answer, so it goes into `unresponsive_engines` |
| No engine has the page or the time range | It gives an empty list | It stops with `option_without_engine` (2) |
| Each index refused, and only `wikipedia` or `wikidata` answered, with nothing | It gives an empty list, because no page has the query as its title | It stops with `engines_failed` (4), unless `--engines` named the engine |
| Each engine failed | It gives an empty list | It stops with `engines_failed` (4) and each reason |
| Each engine failed to connect through a proxy | It gives an empty list, and its log does not name the proxy | It stops with `proxy_failed` (4) and the proxy with no password |
| The engine `bing` with a region | It gives an empty list | It stops with `engine_without_region` (2) before the search |
| A result with no host in its address, as `brave` gives | It gives the result | It leaves the result out, with a warning |
| A word such as `!!w`, `!bing`, `:fr` or `<3` in the query | It uses another site, other engines, another language or another time limit | It stops with `query_is_a_command` (2) before the search |

When an engine refuses a request, SearXNG does not ask it again for some minutes or hours, and the reason then starts with `Suspended:`.
The command does not go around this.

### Bing

The web search of Bing gives a page that says "no results" when the request names a country (`cc` or `mkt`) that is not the country of the IP address.
With no country, or with the country of the address, it gives results that have no relation to a longer query.
SearXNG cannot correct this, because the page comes from Bing.
Thus the settings turn `bing` off, and the command refuses it for a region.
The engines `bing videos`, `bing images` and `bing news` give good results with a language, so they are on.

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
  When you change `COMMIT`, start the workflow `Live on each system` for the branch, which shows that SearXNG still runs on Windows and on macOS.
- An install that did not reach its end runs again at the next search, and a failure gives `searxng_not_installed` (3).
  An error of the disk has its own next step, because on Windows another program can keep a file open.
  A new commit stops each process, removes the old source, and installs again.
- The settings start from the default settings of SearXNG.
  They add JSON as a format, a new secret key, the address 127.0.0.1 and a free port, and they turn off the limiter and Valkey.
  They turn `yahoo` on, because it is a second index and it gives suggestions, and they turn off the engines that translate words or change money.
  They do not load `radio browser`, because it looks up a host name at the start, around the proxy of a region.
- The engines `wikipedia`, `wikidata` and `openstreetmap` load only with a contact address, which their services ask for.
  By default the settings have none, because the toolkit gives no address of a person or a project to a service.
  The user sets `LMT_CONTACT` to an e-mail address or a web page, and the settings give it as `contact_url`.
  SearXNG puts the address in its User-Agent for Wikipedia and Wikidata, which are then in each plain search.
  The engine `openstreetmap` sends it only to Wikidata.
  Some other engines, such as `mwmbl` and `photon`, also send it when `--engines` names them.
- The settings change `wikipedia` and `wikidata` to give a result in the list.
  By default they give only a box for a web page, which the JSON has in another field.
  `wikipedia` finds only a page whose title is the query, and `openstreetmap` is in no category of `--category`, so `--engines` must name it.
- A process listens on its port only when it is ready, so the command waits for the port, up to 120 s.
  A process that stops or does not listen gives `searxng_not_started` (4), with the end of its log.
- A process runs on after the command, and the next search uses it.
  It starts again when the commit, the engines, the contact address or the proxy of the region changed, or when its port does not answer.
  It also starts again when a variable for a proxy or for certificates changed, because a process keeps the environment of its start.
- On Windows, the variable `SSL_CERT_FILE` gives the process its CA file by a path with no user name, because the network library cannot open a path with a character that the code page of the system does not have.
  A CA file that the user set stays.
- The process does not get the keys, the variables `LMT_PROXY_<REGION>`, the variables `SEARXNG_...`, and the variables of Python that change its modules.
  A variable `SEARXNG_...` would replace a value of the settings, such as the port.

| Path in the state folder | Content |
| --- | --- |
| `searxng/src/<commit>/` | The source |
| `searxng/venv/` | The environment, with the file `searxng-commit` that shows a complete install |
| `searxng/<name>.yml` | The settings of the process `default` or of a region, with mode 0600, because they can hold the password of a proxy and the contact address. JSON is also YAML, so the file is JSON |
| `searxng/<name>.json` | The pid, the start time, the port, and a hash of the commit, the engines, the contact address, the proxy, and the variables for a proxy and for certificates |
| `searxng/<name>.log` | The output of the process since its last start |
| `searxng/<name>.tmp/` | The temporary folder of the process, for the cache of SearXNG |

`--stop` removes the settings and the record of each process.

## The checks in lmt doctor

- `SearXNG` starts the process `default` and sends one query, so it also installs SearXNG when it is not there.
- `LMT_PROXY_<REGION>` does the TCP check and sends one query through the process of the region.
  There is one check for each variable, and a code that is not in `config.REGIONS` fails.
- The remedy of these checks is the next step of the error.
- `contact address` tells that `wikipedia`, `wikidata` and `openstreetmap` are off, with the state `skip`, and how to turn them on.
  With `LMT_CONTACT`, the state is `ok`, and the check does not show the address.

## The modules

| Module | Use |
| --- | --- |
| `commands/search.py` | The options, the checks of the option combinations, and the results |
| `services/searxng.py` | The proxy check, the query, the checks of the answer, and the doctor checks |
| `services/searxng_server.py` | The install, the settings and the processes |
| `client/ports.py` | The TCP check of a host and a port, and a free port |

The command sends at most one search each 2 s to the local SearXNG, across processes.

## Tests

- The tests replace the processes, the TCP ports, the clock and HTTP: `tests/toolkit/fake_searxng.py` and `fake_web.py` are the replacements.
- The answers are recorded answers in `tests/toolkit/recordings/searxng/`.
  `uv run task record -- searxng` starts the SearXNG of the toolkit and records them again.
- The live tests in `tests/toolkit/commands/test_live_search.py` install SearXNG in an empty state folder.
  They also show that the process continues after `uvx` ends, and that `--stop` leaves no process.
  One of them sets `NO_PROXY=*` and a proxy that closes each connection, and shows that no engine gives a result.
- The workflow `Live on each system` runs these tests on Windows and on macOS.
  A person starts it with `gh workflow run live.yml --ref <branch>`, and GitHub accepts this only when `main` has the workflow.
