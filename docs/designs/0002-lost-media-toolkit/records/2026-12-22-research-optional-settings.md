# 2026-12-22: research on optional settings

The maintainer asked which settings of the tools and of the services the product does not offer or does not document now.
Each setting here is an option of the user, and nothing here becomes necessary.
All checks are from 2026-12-22.

PRD 0002 says that `GEMINI_API_KEY` is the one key, and it puts image search and music identification with a key in its list of ideas.
So each row with a new key needs a decision of the maintainer before a build.

## The settings with the most value

| Order | Setting | Reason |
| --- | --- | --- |
| 1 | Filmot API key | It searches the spoken words of YouTube videos, and it keeps the titles of deleted videos. No other service in this survey does this. |
| 2 | Discogs token | It opens the search, the notes, the credits and the photo addresses of releases. Discogs refuses each request with no token. |
| 3 | AudioTag key | It names a recording from a short sound. Now the user must do this step. |
| 4 | Google Books key | It searches the text of books and magazines with a snippet. Now a script cannot search the site, and the skill uses a web search with `site:books.google.com`. |
| 5 | The proxy variables and the certificate variables | They cost nothing and need no new key. Without the correct ones, some tools fail in a company network or in a closed sandbox. |

Nobody tested settings 1 to 4 with a key.
Before a build, one person must make a free account for each one and try it on some solved investigations.
The maintainer must also read the storage rule of Discogs.

## The settings

"Doctor" is an optional variable that `lmt doctor` reports.
"Guide" is a line in the install guide only.
"Out" means that the product does not add the setting.
"401 with no key" is the answer to one request with no key.
A variable name with the mark * is a proposal, because no source gives a standard name.

| Tool or service | Setting | What it opens for a search | Cost and risk for the user | How checked | Recommendation |
| --- | --- | --- | --- | --- | --- |
| Filmot | Key, `FILMOT_API_KEY`* | Search of the words in captions, by phrase, channel, date and language. Search of titles, also of videos that are deleted now. The search of words loses the deleted videos after some time, and videos with few views can be missing. `video-sites.md` gives only a link for the user. | Free account: "a monthly API credit allowance", with no public number. The two official price lists do not agree: 5 or 10 credits for a general caption search. One person runs the service. | FAQ, terms and API file read. 401 with no key | **Doctor.** The terms ask a program to use the API. |
| Discogs | Personal token, `DISCOGS_TOKEN`* | Search and data of releases. `music-and-audio.md` now sends the agent to archived copies or to the user. | Free account, 60 requests a minute. The token acts as the user. The terms do not permit a client to keep content "longer than is necessary", or to show content that is "more than six (6) hours older" than the site. | Developer page and terms read in archived copies, because the live page gave 403. Two calls with no token gave 401 | **Doctor.** Titles, notes, credits and identifiers are free data (CC0) in the same terms, so the storage rule is a smaller problem than for YouTube. |
| AudioTag | Key, `AUDIOTAG_API_KEY`* | The name of a released recording from 10 to 30 s of sound. `identifying-media.md` now asks the user to play the sound to a phone. | Free to 3 hours of sound each month, with no card. The sound goes to a third party. | API page, FAQ and terms read. The record `2026-12-21-research-music-and-audio.md` counts 18 sentences about a solution that name it | **Doctor.** Its web page needs no key, and the skill can name it now. |
| Google Books | Key of a Google Cloud project, `GOOGLE_BOOKS_API_KEY`* | Search with a text snippet, also in magazines. `libraries-and-records.md` says that the site refuses a script, and it uses a web search with `site:books.google.com`. | A post of a user gives 1,000 requests a day, and Google gives no number. It is not verified that no card is necessary. | Documentation read. 429 with no key, with a limit of 0 a day | **Doctor.** |
| Tools behind a proxy | `HTTPS_PROXY`, and `http_proxy` in small letters for `lmt frame` | Each command in a company network or in a closed sandbox | A password in the address is a secret in the environment. A SOCKS address does not work: `lmt` and `ia` stop. | Tested, see "Proxies and certificates" | **Guide.** |
| Tools with a company certificate | `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, and `--compat-options no-certifi` in the configuration file of yt-dlp | Each command, but not `lmt frame` with an https URL on Linux | None. `SSL_CERT_FILE` replaces the default list, so the file must hold the public certificates and the one of the company. | Tested. The option of yt-dlp was on the command line. | **Guide.** |
| GitHub | A login of `gh`, or `GH_TOKEN` | The search of code: file names, dead addresses and lists in public repositories | Free, 10 code searches a minute | Documentation read. 401 with no token | **Guide.** Many users have this login. |
| CourtListener | Token | Court opinions and case files of the United States, which can name a contract or an owner | Free, 125 requests a day | Documentation read. 401 with no token | **Guide.** It is for an investigation with a known company. |
| National Archives Catalog (United States) | Key, which a person asks for by e-mail | Descriptions and scanned text of government films and papers | Free, 10,000 queries a month. The answer takes time. | Documentation read | **Guide.** |
| Tumblr | Consumer key of an application, `TUMBLR_API_KEY`* | The posts of a blog or of a tag, and the reblogs of a post. `forums-and-old-web.md` says that a blog refuses a script. | Free, 5,000 calls a day. The API agreement was not readable, and it can have a rule about AI. | API documentation read. 401 with no key | **Out** until the maintainer reads the agreement. Then **Doctor**. |
| YouTube Data API | Key of its own project, `YOUTUBE_API_KEY`* | Exact date limits, 50 videos or 100 comment threads in one request, and probably data when YouTube refuses `yt-dlp`. It does not tell a deleted video from a private one. | Free: 100 searches and 10,000 units a day. The policies limit storage to 30 days, and they forbid a client to "encourage" others to scrape YouTube. | Documentation and policies read. 403 with no key | **Out.** A product that uses `yt-dlp` and keeps records does not agree with these policies. |
| Google Cloud Vision | Key of a project with billing | The pages that hold a given picture, with no browser. The old plugin had it. | 1,000 pictures a month are free, then 3.50 USD for each 1,000. A card is necessary. | Price page and set-up page read. 403 with no key | **Out.** It is the official choice if the maintainer accepts a card. |
| SerpApi | Key | Google Lens and Google results | Free, 250 searches a month. It scrapes Google, and the free plan has no legal cover. | Price page and legal page read. 401 with no key | **Out.** The PRD excludes each unofficial interface. |
| `yt-dlp`: YouTube | Cookies file of a second Google account | Videos with an age limit, for members or in a private list, and sometimes a refused address | A ban of the account, and a sign-in on disk | Wiki and FAQ read | **Guide**: a line about the configuration file of `yt-dlp`, which the branch `feat/youtube-cookies-option` writes. The plugin has no cookie code. |
| `yt-dlp`: other sites | Cookies or a login in `.netrc` | See "yt-dlp" | A ban of the account, and a password on disk | Code of version 2026.12.12 read | **Out.** The user can open such a video in a browser. |
| `yt-dlp`: YouTube | A PO Token, or a plugin that makes one | See "yt-dlp" | A server or a script of other people | PO Token Guide read | **Out.** Its purpose is to pass a check for bots. |
| `yt-dlp` | `--proxy` with the address of `LMT_PROXY_<REGION>` | A video that only one country can see | The password is in the command line, and some sites refuse a proxy | README read | **Out.** The PRD gives this proxy to the search only. |
| `yt-dlp` | `XDG_CONFIG_HOME`, or `APPDATA` on Windows | Nothing by itself: another folder for the configuration file | None | README and code read | **Out** as a setting. A line about the file is sufficient. |
| uv | `UV_TLS_CA_STORE=system` | The certificates of the system on Linux, in place of the list in uv. On macOS and Windows, uv uses the system by default. | None | Documentation read. The error of uv in the test names the same option | **Out.** `SSL_CERT_FILE` does this for more tools. |
| uv | `UV_DEFAULT_INDEX`, `UV_PYTHON_INSTALL_MIRROR` | The install through a mirror, when pypi.org or github.com is closed | None. SearXNG still comes from github.com. | Documentation read | **Out** until a user needs it. |
| Internet Archive | Account | A file of the lending library gives 401 or 403 with no account. A loan needs the account of the user in a browser. An upload needs the account of the user. | Not examined | Facts of the skill | **Out**: a decision of the maintainer (2026-12-22). |
| SearXNG: `marginalia` | Key by e-mail | Small and old sites, with a filter for old pages | Free for a use that is not commercial | Documentation read | **Out** until there is evidence. It is the first engine with a key to try. |
| SearXNG: `exaapi`, or Tavily | Key | A second index | Free: 10 USD of credit, or 1,000 credits, each month, with no card | Price pages read. Exa gave 402 with no key | **Out.** The maintainer decided against more search keys, and this survey found no reason to change that. |
| SearXNG: `braveapi` | Key | The Brave index with no refusal | A card is necessary, and the terms forbid stored results | Terms read. 422 with no key | **Out.** |
| SearXNG: `parallelapi`, `jina`, `kagi`, `yandex api` | Key | A second index | Parallel: a card. Jina: one grant that ends. Kagi: no free level. Yandex: not verified, because its pages gave a captcha. | Price pages read | **Out.** |
| SearXNG: `youtube_api`, `flickr_api`, `freesound`, `spotify` | Key | `youtube_api` adds only the upload date, and it has no pages and no time range. `flickr_api` adds little. Freesound finds stock sounds. | Spotify needs a paid account | Code and price pages read | **Out.** |
| SearXNG: `torznab` | Address and key of a Jackett server | Many torrent sites, also private ones | The user must run a server | Code read | **Out.** |
| Trove (Australia) | Key | Data of records only. The text of an article needs an agreement with the library. | The library stopped the keys of a known researcher | 401 with no key. the post of the researcher read. The terms were not readable | **Out.** The skill can name `site:trove.nla.gov.au`. |
| Europeana, Digital Public Library of America (DPLA), Smithsonian, New York Public Library, Deutsche Digitale Bibliothek, DigitalNZ | Key | One search over many collections | Free | DigitalNZ gave 200 with no key, and an earlier record shows 403 after two calls. The other five gave 401 or 403. | **Out.** No record shows a find that came from the search of one of them. |
| United States patent and trademark office (USPTO) | Key for the trademark status interface (TSDR) or for the Open Data Portal | Trademark and patent data for a script | Free, but a second source says that it needs an identity check with ID.me | 401 with no key. The page about the key needs JavaScript | **Out.** |
| Naver, Kakao | Key | Korean blogs and cafes | Free. Naver checks a phone number. | Documentation read | **Out.** The engine `naver` needs no key. |
| Last.fm, SoundCloud, MobyGames, TheTVDB | Key | Data of released media | A paid account or subscription for each | Terms or price pages read | **Out.** |
| X, PACER (court files of the United States), Mojeek (web search) | Key | Posts, court files, web results | Money for each use, or a card | Price pages read | **Out.** |
| TMDB | Key | Data of known films | Free. The terms forbid a use "in connection with, or for training, a machine learning or artificial intelligence based Application". | Terms read | **Out.** |
| OMDb, IGDB, RAWG, Genius, Flickr, Trakt, setlist.fm, Companies House | Key | Data of known titles, songs, pictures or companies | Free | Documentation read, for Genius in an archived copy | **Out.** Other sources of the skill give the same facts. |
| AcoustID | Key | The name of a full recording | Free. A second key becomes necessary on 2027-01-01. | FAQ read: "Can the service identify short audio snippets? No, it can't." | **Out.** |
| AudD, ACRCloud | Key | The name of a recording | A trial that ends, then money | Price page of AudD, home page of ACRCloud | **Out.** AudioTag has a free level each month. |
| trace.moe, Stack Exchange, Jina reader | Key or sponsor | Only a higher limit | From 1 USD a month for trace.moe | Documentation read | **Out.** The limit with no key is sufficient. |
| SauceNAO, TinEye, Vimeo, eBay | Key | Pictures, videos and sales | TinEye is paid. The limits or the terms of the others are not verified. | The pages about the limits refused a script or needed JavaScript | **Out** until a person reads them. |
| Bluesky | Account and an app password | The search of posts | A second secret | 403 for a search with no login | **Out.** The site is new, so it has few old traces. |
| Twitch, Shazam, BoardGameGeek, The Guardian, Serper, Whoxy, VirusTotal, SecurityTrails, Telegram, Discord | Key or account | Little: channels, one newspaper, a trial, old owners of a domain, or closed groups | An application, a phone number, a work e-mail address, or terms against a script | Documentation read, but the price page of SecurityTrails gave 403 | **Out.** |
| Reddit, Etsy, WorldCat, Bing, Google Programmable Search, Giant Bomb, HathiTrust Data API | Key | Nothing for a new user | Closed to new users, or ended | Documentation read, a news page for Reddit, and only the text of a web search for HathiTrust | **Out.** |

## yt-dlp

The wiki has a section on accounts only for YouTube.
It says that cookies are only necessary "for content that requires an account to access, such as private playlists, age-restricted videos and members-only content".
The code of version 2026.12.12 also asks for a sign-in on these sites of the skill:

| Site | A sign-in is for |
| --- | --- |
| VK Video | Videos with an age limit, and videos for registered users |
| Niconico | Sensitive videos, and videos for channel members or premium members |
| Bilibili | Subtitles. A premium account also gives higher quality and some series. |
| Vimeo | Some addresses: "Authentication may be needed due to your location", for example in Europe |
| TikTok | Private posts, and some posts that send a reader to the login page |
| OK (`ok.ru`) | Videos with restricted access |
| Dailymotion, Odysee | Optional. The code reads the cookies of the site when they are there. |

The code asks for no sign-in on Rutube.

**The PO Token.**
A "Proof of Origin" token is a value that YouTube wants with the requests of some clients.
BotGuard on the web, DroidGuard on Android and iOSGuard on iOS make it.
`yt-dlp` cannot make it.
Most tokens are for one video only, so it is not practical to copy a token by hand.
The guide recommends a provider plugin, for example `bgutil-ytdlp-pot-provider`, with a server in Docker, or with Node.js or Deno and git.
The plugin says that it "does not guarantee bypassing 403 errors or bot checks".
By default, `yt-dlp` uses clients that need no token now.
The wiki adds: "some formats and features may not be available without the token(s)".

**What `yt-dlp` reads.**

- The proxy variables of Python: `http_proxy`, `https_proxy`, `all_proxy` and `no_proxy`, also in capitals.
  With only `HTTP_PROXY`, it also uses that proxy for https.
- `XDG_CONFIG_HOME`, `XDG_CACHE_HOME` and `APPDATA` for its folders, and `YTDLP_NO_PLUGINS`.
- `yt-dlp.conf` in the current folder, when there is no `-P`, then the file of the user, for example `~/.config/yt-dlp/config`, then the file in `/etc`.
  So a file `yt-dlp.conf` in an investigation folder changes each call there.
- `~/.netrc`, only with `--netrc`.

It does not read `SSL_CERT_FILE` by default, because it takes the certificates of the package `certifi`.

## SearXNG

The pinned commit is `7338ddb`.
The table above gives its engines with a key that can help a search for media.
It does not give the engines for research papers, translation, calculation, other AI models or a server of the user.
It also does not give `discourse`, `github code`, `wallhaven`, `chatnoir` and `readerfunded`, where the key is for one site or is optional.
No engine for a library or an archive has a key.

A user cannot set the key of an engine now:

- The toolkit writes the settings file again at each start, from a constant.
- It removes each variable `SEARXNG_...`.
- An engine with a key does not load, so `--engines` stops with `unknown_engine`.

The engine `keenable` needs no key for 1,000 requests an hour, and it has its own index.
Its terms say "for your personal use only", and they forbid "data mining, robots, scraping".

**A risk with a date.**
The engine `google cse` uses the search engine ID of another site, which searches the entire web.
Google says that such an engine "can continue to use this option until January 1, 2027" (`https://support.google.com/programmable-search/answer/12397162`).
So the engine can stop on 2027-01-01.
The skill uses it for `before:`, `after:`, `intitle:` and `filetype:`, so these can also stop.
This is a conclusion: Google does not say what the address answers after that day.
No key repairs this, because the JSON API is closed to new customers.

## Proxies and certificates

The test used a proxy on this computer that decrypts each https connection with a certificate of a test authority.
Some company proxies work in this way.
It ran on Linux only.
"Yes" means that the tool obeyed the variable: the request came to the proxy, the tool accepted the certificate, or, for `NO_PROXY`, no request came to the proxy.
"No" means that the tool did not use the variable.
"Stops" means that the command stopped with an error before a request.
"Tries" means that the tool tried to connect to the SOCKS address, because the test had no SOCKS proxy.

| Variable | uv | curl | yt-dlp | `ia` | HTTP client of `lmt` | Local SearXNG | `lmt frame` with a URL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `HTTPS_PROXY` | yes | yes | yes | yes | yes | yes | **no** |
| `https_proxy` | yes | yes | yes | yes | yes | not tested | **no** |
| `http_proxy` | not tested | not tested | not tested | not tested | not tested | not tested | yes, for http and https |
| `HTTP_PROXY` only, for https | no | no | yes | no | no | no | no |
| `ALL_PROXY` with `http://` | yes | yes | yes | yes | yes | not tested | **no** |
| `ALL_PROXY` with `socks5h://` | tries | not tested | tries | **stops** | **stops** | not tested | not tested |
| `NO_PROXY` | yes | yes | yes | yes | yes | yes | `no_proxy`: yes |
| `SSL_CERT_FILE` | yes | yes | **no** | **no** | yes | yes | **no** |
| `REQUESTS_CA_BUNDLE` | no | no | no | yes | no | not tested | no, by the code |
| `CURL_CA_BUNDLE` | no | yes | no | yes | no | not tested | no, by the code |

- With `--compat-options no-certifi`, yt-dlp accepts `SSL_CERT_FILE`.
  The test did not cover the requests that yt-dlp sends as a browser, with `curl-cffi`.
- The toolkit gives its full environment to uv, ffmpeg, yt-dlp and `ia`.
  It gives it to SearXNG without the keys, the region proxies, and the variables `SEARXNG_...` and of Python.
  So these programs get the variables correctly.
- No message of `lmt` or uv in these tests showed the password of the proxy.
- The code for torrents sets no proxy (code read, not tested).

The test found these defects of the toolkit, and this survey changes no code:

1. `lmt frame` with a URL reads only `http_proxy` in small letters, because ffmpeg does so.
   With `HTTPS_PROXY`, it tries a direct connection, and it fails with "Input/output error" in a closed network.
2. `lmt frame` with an https URL ignores `SSL_CERT_FILE` on Linux, because the code always gives the file of `certifi`.
3. When `ALL_PROXY` or `HTTPS_PROXY` is a SOCKS address, each command that uses the HTTP client stops with the code `defect`.
   The cause is that the Python package `socksio` is not installed.
   This also occurs when `HTTPS_PROXY` is a good http proxy and only `ALL_PROXY` is SOCKS.
   A wrong scheme also gives `defect`.
4. A SearXNG process keeps the environment that it had at its start.
   After a change of `HTTPS_PROXY`, the next search did not use the proxy.
   `lmt search --stop` corrects this.
5. When a certificate is not trusted, the client tries four more times, which takes about 35 s for each host.
   The next step of the error does not name a certificate.
   In this state, `lmt doctor` did not end in 58 s.
   A proxy that does not answer also gets the retries, but `docs/http.md` says that a proxy error stops at once.

The sandbox of Claude Code (`sandbox-runtime`, source read) sets the proxy variables in capitals and in small letters.
Its `ALL_PROXY` has an http address.
It can also set the three certificate variables of the table.
So there, by this test, `lmt frame` gets its proxy.
yt-dlp and `lmt frame` fail only when the sandbox decrypts the https connections with its own certificate.

## The old plugin

Version 1.2.1 used these settings in its configuration, and other names were only plans in its `TODO.md` and in `references/open-apis.md`.

| Setting | Its result | In the new product |
| --- | --- | --- |
| `GEMINI_API_KEY` | Questions about audio and video | The same |
| `SEARXNG_URL`, and OpenVPN files with a VPN account | Web search, also from another country | The same, with `lmt search` and `LMT_PROXY_<REGION>`. The old text also used a VPN to get another address after a refusal, and the new product does not do this by decision. |
| `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_REFRESH_TOKEN` | Threads of Reddit | The same with Arctic Shift, but the newest days are missing |
| `TAVILY_API_KEY` | Search, the text of pages that need JavaScript, and a list of the pages of a site | The search is the same while the engine `google cse` works. The text of such a page needs an archived copy or a browser. A new page with no capture does not show in a list. |
| `GOOGLE_VISION_API_KEY` | The pages that hold a picture, with no browser | **Not possible.** The user or a browser does this step, and trace.moe finds only anime. |
| `YTDLP_COOKIES_FROM_BROWSER`, `YTDLP_COOKIES_FILE`, `YTDLP_COOKIES_BASE64` | Videos of YouTube that need an account, and YouTube when it asks for a sign-in | **Not possible** now for a video that needs an account. For a public video, `lmt ask` and `lmt transcribe` help in part. The cookies file of the branch `feat/youtube-cookies-option` gives both. |

## Improvements with no key

The survey also found routes that need no setting:

- The web page of AudioTag, for the user.
- `site:trove.nla.gov.au` in a web search, because the skill does not name Trove.
- The Wikipedia Library also gives the British Newspaper Archive, NewspaperArchive and ProQuest, and the skill names only Newspapers.com.
- The search page of Companies House answers a script, and it helps to trace a studio in the United Kingdom.

The Dailymotion search of the skill uses an interface that Dailymotion calls "Legacy API".
It works now, and its new version has no public key.

## What is not verified

- No key and no account was used, so each limit and each result with a key comes from the documentation.

- The sign-up forms were not opened.
  "No card" stands only where a page says it.

- The free credits of Filmot, and the daily limit of Google Books from Google itself.

- The terms about AI of Tumblr, eBay and Trove.

- The answer of the YouTube Data API when YouTube refuses `yt-dlp` from the same address.

- The proxy tests on macOS and on Windows.

- These services refused a page to a script:
  - With 403: Discogs, SauceNAO, MobyGames, Giant Bomb, Genius, a page of Trakt, TinEye, eBay, Reddit, DPLA, HathiTrust, SecurityTrails and the developer site of Yahoo Japan.
  - With a captcha or a check for bots: Yandex and Trove.

  For Discogs, Genius, MobyGames and Giant Bomb, an archived copy was readable.

## Main addresses

- `yt-dlp`: `https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide`, `https://github.com/yt-dlp/yt-dlp/wiki/FAQ`, `https://github.com/yt-dlp/yt-dlp#configuration`
- Filmot: `https://filmot.com/faq`, `https://filmot.com/terms`
- Discogs: `https://www.discogs.com/developers`, `https://support.discogs.com/hc/en-us/articles/360009334593-API-Terms-of-Use`
- AudioTag: `https://audiotag.info/apisection`, `https://audiotag.info/faq`
- Google Books: `https://developers.google.com/books/docs/v1/using`
- YouTube Data API: `https://developers.google.com/youtube/data/determine_quota_cost`, `https://developers.google.com/youtube/terms/developer-policies`
- Google Cloud Vision: `https://cloud.google.com/vision/pricing`
- Tumblr: `https://raw.githubusercontent.com/tumblr/docs/master/api.md`
- Trove: `https://groups.google.com/g/2cultures/c/uAFeq1klFuk`
- Certificates and proxies: `https://docs.astral.sh/uv/reference/environment/`, `https://www.python-httpx.org/environment_variables/`, `https://requests.readthedocs.io/en/latest/user/advanced/`, `https://ffmpeg.org/ffmpeg-protocols.html`, `https://curl.se/docs/manpage.html`
