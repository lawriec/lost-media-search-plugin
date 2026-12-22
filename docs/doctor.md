# The command lmt doctor

`docs/toolkit.md` tells how the toolkit `lmt` works: the start command, the output contract, the shared core and the tests.
This file tells what `lmt doctor` checks, what each state means, and what a check proves.

`lmt doctor` has one form: it runs all checks, and it has no option that selects a group.
A command can fail because of the set-up or because of a service, and one run shows the two.
The checks run at the same time, so a group of them is not much faster than all of them.

## The states

Each check gives `name`, `state`, `detail` and `remedy`, in plain text and in the list `checks` of the JSON result.

| State | Meaning | `remedy` |
| --- | --- | --- |
| `ok` | The call worked | Empty |
| `fail` | A defect that the user can correct on this computer | How to correct it |
| `refused` | The service works, and it refuses this client or this network address: a question for a sign-in, a challenge, or a status such as 401, 403, 412 or 429. `detail` has the answer of the service | What to do in place of the service |
| `down` | The service gives an error or no answer | What to do in place of the service. With no answer, it also names the hosts that the network must permit |
| `skip` | An optional part is not set up, or the check needs another one that did not pass | How to set it up, or empty |

- The exit code is 3, with the code `checks_failed`, only when a check has the state `fail`.
  A service that refuses or is down is not a defect of the set-up, so the exit code is then 0.
- One warning names each service with the state `refused` or `down`, and the summary names them too.
- A closed network looks the same as a service that is down.
  When each service is `down`, the cause is the network of this computer.
- A state is true for the moment of the run.
  YouTube and the index of Common Crawl can change their state within minutes.

## The checks

The checks of the local set-up run first.
The first run gets yt-dlp and ia from PyPI, and the checks of the video sites have a short time limit.

| Check | Call | Service module |
| --- | --- | --- |
| state folder | Write and delete a file in the state folder | `local_setup.py` |
| uv | `uv --version` | `local_setup.py` |
| ffmpeg | `ffmpeg -version`, with the program of `imageio_ffmpeg.get_ffmpeg_exe()` | `local_setup.py` |
| yt-dlp | `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --version` | `local_setup.py` |
| ia | `uvx --from internetarchive ia --version` | `local_setup.py` |

The other checks run after them, all at the same time.

| Check | Call | Service module |
| --- | --- | --- |
| SearXNG | Start the local SearXNG, and send one query. `detail` names the search engines that answered, and those that did not | `searxng.py` |
| `LMT_PROXY_<REGION>`, one check for each variable | A TCP check of the proxy, and one query through it | `searxng.py` |
| contact address | `LMT_CONTACT` is set. If not, the state is `skip` | `searxng.py` |
| YouTube, YouTube captions | One run of yt-dlp reads one video, and downloads its captions | `video_sites.py` |
| Dailymotion, Vimeo, Niconico, Bilibili | yt-dlp reads one video | `video_sites.py` |
| Internet Archive search | One search for one item, with the interface that `ia search` uses | `web_services.py` |
| Wikipedia, Lost Media Wiki, Lost Media Archive | One search with the interface of the wiki | `web_services.py` |
| Reddit archive | The newest post of one subreddit in Arctic Shift | `web_services.py` |
| Wayback | The availability API and one CDX line for `example.com` | `wayback_machine.py` |
| Common Crawl | The number of index pages for `example.com` in the newest crawl. The list of crawls is one more request when its cache is too old | `common_crawl.py` |
| Gemini key | `GEMINI_API_KEY` is set, and a warning when `GOOGLE_API_KEY` is also set | `gemini.py` |
| Gemini model | A lookup of the selected model, and the list of models while the default is in use. With no key, the state is `skip` | `gemini.py` |
| torrent | Load `libtorrent`. With no extra, the state is `skip` | `torrent.py` |

A service has a check when many parts of the skill use it.
A video site has one when at least two files of the skill name it, on at least seven lines.
Wikidata has none, because it has the same servers and the same owner as Wikipedia.

## The requests

- A check sends its request one time, with `http.Client(probe=True)` or with no retries in yt-dlp.
  So a `down` can come from a short error that the command itself gets past with its retries.
- After a refusal, the check sends nothing more to the service, and it tries no other route.
- An HTTP check waits up to 20 s for an answer, and yt-dlp gets 30 s for one site.
  A run takes about 10 s, or up to about 35 s when a service does not answer.
  The first run also installs SearXNG, yt-dlp and ia, which takes about one minute.

## The video sites

- yt-dlp starts with the start command of the skill, and it reads the configuration file of the user.
  So the check of YouTube uses the cookies file of a user who set one there.
  The toolkit itself reads no cookies and has no option for them.
- The other sites get `--no-cookies`.
  yt-dlp writes the cookies file at its end, so two processes at the same time can damage it.
- The check downloads no video.
  It proves that yt-dlp reads the data of a video, with the address of its file.
  It does not prove a download, because the file comes from other servers, which can refuse the request.
- The check of the captions downloads one captions file into a temporary folder.
  YouTube gives the captions from a different address than the data, with a different limit, so the one can work without the other.
  When YouTube refuses the data, yt-dlp does not ask for the captions, and the two checks have the same state.
- When the error of yt-dlp has "not a bot", YouTube asks for a sign-in.
  The remedy gives `lmt ask` and `lmt transcribe`, and the cookies file of a second account.
- An error that is no refusal and no failure of the network has the state `fail`, because an old yt-dlp gives such errors, and `uvx --refresh` corrects it.
- yt-dlp can repeat a line of the cookies file in a warning and in an error.
  So `detail` shows only a line that starts with `ERROR:` and the name of the site.
  For each other end with no video, the detail is "yt-dlp gave no video", and the remedy is the configuration file and the cookies file.

## How to add a check

A service module gives its checks with its function `doctor_checks()`, which is a list of functions.
Each function gives one `Check` of `models/results.py`, or a list of them when one call proves two things.
`commands/doctor.py` holds the order of the modules.

- `results.service_problem` makes the check from an error: `refused` for `ServiceRefusedError` and `RateLimitedError`, `down` for another `ServiceFailedError`, and `fail` for the other errors.
- A plain request that needs only a JSON answer is one more `Service` in `web_services.py`, and the recorder `web_services` then records its answer.
- When a check raises a toolkit error, the doctor changes it into a failure with the name of the check function, so the other checks still run.
