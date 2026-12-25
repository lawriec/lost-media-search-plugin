# The command lmt doctor

`docs/toolkit.md` tells how the toolkit `lmt` works: the start command, the output contract, the shared core and the tests.
This file tells what `lmt doctor` checks, what each state means, and what a check proves.

`lmt doctor` runs all checks, because a command can fail because of the set-up or because of a service, and one run shows the two.
`lmt doctor --local` runs only the checks that send no request to a service: the checks of the set-up, the Kagi key, the Gemini key, torrent and browser.
It is for a closed network and for CI.
yt-dlp and ia still come from PyPI at their first run.

`lmt doctor --only <name>` runs one check, for example after a command that failed.
"One check" below tells about it.

## The states

Each check gives `name`, `state`, `detail` and `remedy`, in plain text and in the list `checks` of the JSON result.

| State | Meaning | `remedy` |
| --- | --- | --- |
| `ok` | The call worked | Empty |
| `fail` | A defect that the user can correct on this computer | How to correct it |
| `refused` | The service works, and it refuses this client or this network address: a question for a sign-in, a challenge for a browser, a rate limit, or the status 401, 403 or 429. For a video site, the status 412 and a block of the country are also refusals. For the Gemini model, 401 and 403 give `fail`, because the key is the cause, unless the service refuses the country. `detail` has the answer of the service | What to do in place of the service |
| `down` | The service gives an error or no answer | What to do in place of the service. With no answer, it also names the hosts that the network must permit |
| `skip` | An optional part is not set up, or the check needs another one that did not pass | How to set it up, or empty |

- The exit code is 3, with the code `checks_failed`, only when a check has the state `fail`.
  A service that refuses or is down is not a defect of the set-up, so the exit code is then 0.
- One warning names each service with the state `refused` or `down`.
- A closed network looks the same as a service that is down.
  So the check `network` fails when no video site, web service, wiki, archive, torrent index or community site answers or refuses, because the cause is then the network of this computer.
- A dead proxy, a wrong password of the proxy, or a wrong variable gives the state `fail` to each HTTP check.
  yt-dlp reads the variables itself.
  So a dead proxy or a wrong password gives `down` to the checks of the video sites.
- A certificate that is not trusted gives `down`: the cause can be the site, or a proxy that decrypts the connections, and the remedy tells about the two.
  yt-dlp does not read `SSL_CERT_FILE`, so the remedy of a video site gives its option `--compat-options no-certifi`, which makes it do so.
  The checks yt-dlp and ia give `fail` when `uvx` cannot get the tool.
- A state is true for the moment of the run.
  YouTube and the Wayback Machine can change their state within minutes.

## The checks

The checks of the local set-up run first.
The first run gets yt-dlp and ia from PyPI, and the checks of the video sites have a short time limit.

| Check | Call | Service module |
| --- | --- | --- |
| state folder | Write and delete a file in the state folder | `local_setup.py` |
| env file | Read the `.env` file. It is `ok` with no file, and it tells when other users of the computer can read it. A file that cannot be read, a wrong line and an unknown name are `skip`, because the file is optional | `local_setup.py` |
| uv | `uv --version` | `local_setup.py` |
| ffmpeg | `ffmpeg -version`, with the program of `imageio_ffmpeg.get_ffmpeg_exe()` | `local_setup.py` |
| yt-dlp | `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --version` | `local_setup.py` |
| ia | `uvx --from internetarchive ia --version` | `local_setup.py` |
| proxy and certificates | Read the variables of the network, such as `HTTPS_PROXY` and `SSL_CERT_FILE`, with no request | `local_setup.py` |

The other checks run after them, all at the same time.
Those from YouTube to Reddit captures give the state of `network`, which sends no request.

| Check | Call | Service module |
| --- | --- | --- |
| network | At least one service on the web answers or refuses | `commands/doctor.py` |
| YouTube, YouTube captions | One run of yt-dlp reads one video, and downloads its captions | `video_sites.py` |
| Dailymotion, Vimeo, Niconico, Bilibili | yt-dlp reads one video | `video_sites.py` |
| Internet Archive search | One search for one item, with the interface that `ia search` uses with `-p rows` or `-p page` | `web_services.py` |
| Reddit archive | The newest post of one subreddit in Arctic Shift | `web_services.py` |
| Wikipedia, Lost Media Wiki, Lost Media Archive | One search with the interface of the wiki | `wiki.py` |
| Wayback | The availability API and one CDX line for `example.com` | `wayback_machine.py` |
| Common Crawl | The start of the index of the newest crawl. The list of crawls is one more request when its cache is too old, and a warning tells when the list is an old one | `common_crawl.py` |
| torrent indexes | One search for the free film Sintel in each index but Filemood, which can refuse a second request. The state is `ok` when one index finds the film, and `detail` has the error of each other one | `torrent_indexes.py` |
| LMW forum | One page of an old thread of the forum of the Lost Media Wiki | `community_checks.py` |
| Fandom Discussions | The two newest threads of the Lost Media Archive | `community_checks.py` |
| Reddit captures | One capture of a thread of Reddit in the Wayback Machine. Reddit gets no request | `community_checks.py` |
| Kagi key | `KAGI_API_KEY` is set, and from which place, with no request, because a search costs money. With no key, the state is `skip`, because only `search` and `forum search` need it, and `remedy` tells how to get one. A key with a character that is not permitted gives `fail` | `kagi.py` |
| Gemini key | `GEMINI_API_KEY` is set, and from which place, and a warning when `GOOGLE_API_KEY` is also set. With no key, the state is `skip`, because only `ask` and `transcribe` need it, and `remedy` tells how to get one. A key with a character that is not permitted gives `fail` | `gemini.py` |
| Gemini model | A lookup of the selected model, and the list of models while the default is in use. With no key, the state is `skip` | `gemini.py` |
| torrent | Load `libtorrent`. With no extra, the state is `skip` | `torrent.py` |
| browser | Open an empty page in Chromium. With no extra, no display or no Chromium, the state is `skip`, and the check downloads nothing | `web_page.py` |

A service has a check when many parts of the skill use it.
Each community site has one, because its reader uses the pages of the site, and the site can change them on each day.
The check reads the answer with the parser of the reader, so an answer in an unknown form gives `down`.
A thread that somebody deleted also gives `down`, because the set-up is still good.
A video site has one when at least two files of the skill name it, on at least seven lines.
The torrent indexes have one check together, because such a site often stops or refuses.
Wikidata has none, because its interface runs on the same system as the one of Wikipedia.

## One check

`lmt doctor --only <name>` sends the requests of one check, and a service that already refuses gets no other request.

- The name is the one that the doctor prints, such as `YouTube captions`, or the same name in small letters with hyphens, such as `youtube-captions`.
  The option takes one name or more with commas, and it can repeat.
- A name that no check has gives the code `unknown_check` with exit code 2, and the next step gives all the names.
- The result has only the checks with these names, and it has no line `network`, because that state comes from many checks.
  So `network` is not a name for `--only`.
- One run of yt-dlp gives YouTube and YouTube captions, so `--only` with one of the two names makes the same requests as with both.
- `--only` does not go with `--local`.
- With no other check before it, a check of a video site can also wait for the download of yt-dlp from PyPI.
  When yt-dlp was never on this computer, the time limit can then end, and the state is `down`.

## The requests

- A check sends each of its requests one time, with `http.Client(probe=True)` or with no retries in yt-dlp.
  So a `down` can come from a short error that the command itself gets past with its retries.
- After a refusal, the check sends nothing more to the service, and it tries no other route.
  One run of yt-dlp can send more than one request, as each command of the skill does.
- An HTTP check waits up to 10 s for a connection and up to 20 s for data, and yt-dlp gets 30 s for one site.
  A run takes about 10 s when the services answer.
  Such a run sends about 32 requests to the web: 15 of yt-dlp for the five video sites, and 17 to the web services, the wikis, the archives, the torrent indexes, the community sites and Gemini.
  Wayback, Common Crawl and Gemini send up to two requests, one after the other, so a run with a slow service can take one minute.
  The first run also gets yt-dlp and ia, which takes about one minute.
- CI sends none of these requests: its tests replace the services, and its start tests use `--local`.
  The live test `tests/toolkit/commands/test_live_doctor.py` runs all checks, and a person starts it.

## The video sites

- yt-dlp has the same extras as the start command of the skill, and it reads the configuration file of the user.
  It does not get the options file `toolkit/yt-dlp.conf`, because that file is for downloads: it waits before each file, and it saves files into the investigation.
  So the check of YouTube uses the cookies file of a user who set one there.
  The toolkit itself reads no cookies and has no option for them.
- The other sites get `--no-cookies`.
  yt-dlp writes the cookies file at its end, so two processes at the same time can damage it.
- The check downloads no video.
  It proves that yt-dlp reads the data of a video, with the address of its file.
  It does not prove a download, because the file comes from other servers, which can refuse the request.
- The check of the captions downloads one captions file, which a person made, into a temporary folder.
  It does not read automatic captions.
  YouTube gives the captions from a different address than the data, with a different limit, so the one can work without the other.
  When YouTube refuses the data, yt-dlp does not ask for the captions, and the two checks have the same state.
- With no folder for temporary files, no program starts, and the remedy of each program tells about `TMPDIR`.
- When uvx cannot get yt-dlp, each site has the state `skip`, and the check yt-dlp has the remedy.
- When the error of yt-dlp has "not a bot", YouTube asks for a sign-in.
  The remedy gives, in this order, a try with no VPN, `lmt ask` or `lmt transcribe`, and the cookies file of a second account.
- `video_sites.py` knows a refusal and a failure of the network by the words of yt-dlp.
  Another error has the state `fail`, because an old yt-dlp gives such errors, and `uvx --refresh` corrects it.
- yt-dlp can repeat a line of the cookies file in a warning and in an error.
  So `detail` shows only a line that starts with `ERROR:` and the name of the site.
  A time-out gives `down`, and the detail gives the time limit.
  For each other end with no video, the detail is "yt-dlp gave no video", and the remedy is the configuration file, and for YouTube also the cookies file.

## How to add a check

A service module gives its checks with its function `doctor_checks()`, which is a list of `DoctorCheck` of `models/results.py`.
Each `DoctorCheck` has these fields:

- `names` holds the names as the doctor prints them.
  It has more than one name when one call proves two things.
- `run` is the function that makes the call, and it gives one `Check` for each name.
- `local` is true for a check that sends no request to a service, and `lmt doctor --local` runs these checks.

`commands/doctor.py` holds the order of the modules, and it tells which modules give the state of `network`.

- `results.service_problem` makes the check from an error: `refused` for `ServiceRefusedError` and `RateLimitedError`, `down` for another `ServiceFailedError` and for the code `certificate_not_trusted`, and `fail` for the other errors.
  `instead` is what to do in place of the service, and `later` is the advice that only a service that is down gets.
- A plain request that needs only a JSON answer is one more `Service` in `web_services.py`, and the recorder `web_services` then records its answer.
- When a check function raises a toolkit error, the doctor gives each name of the check the state `fail`, so the other checks still run.
