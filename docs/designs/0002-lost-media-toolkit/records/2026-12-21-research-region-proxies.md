# 2026-12-21: research on region proxies for SearXNG

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

Lost Media Toolkit: region proxies through SearXNG `outgoing.proxies`.
Prototype report, 2026-12-21

All files are in /tmp/claude-1000/s/061605493989/scratchpad/proxy/.
Main files:

- region_search.py: the demo script.
- t/: the test settings, start.sh, q.py, cmp.py and the logs.
- pproxy_socks.log and pproxy_http.log: the proxy logs that are the evidence.

I copied the SearXNG source from search/sx/src into proxy/sxsrc.
It is commit 7338ddb of 2026-12-20, and I installed it in proxy/.venv with uv.
I did not change any file in search/.

I stopped every process that I started, by its pid:

- the 8 test SearXNG processes
- the 3 processes that the script started
- the 2 pproxy listeners (uvx and its child processes)

`pgrep` shows that no searx or pproxy process remains.
I sent about 14 real search requests to SearXNG, with pauses between them.

Engine | Goes through the proxy (SOCKS5 and HTTP, shown in the proxy log)
---|---
google | yes (<https://www.google.com> in the log; the engine itself gave "access denied")
google cse | yes (cse.google.com)
google videos | yes (it gave a CAPTCHA)
bing / bing videos | yes (<https://www.bing.com>)
duckduckgo | yes (html.duckduckgo.com)
brave | yes (search.brave.com)
yahoo | yes (search.yahoo.com; de.search.yahoo.com with language de-DE)
yandex | yes (yandex.com)
youtube, dailymotion, vimeo (videos) | yes
All default engines in general, videos, files, images, news, music, it, science, social media and map | yes, by the dead-port leak test
Engines that need a contact_url (wikipedia, wikidata, osm) | not tested: they did not load

**Q1.**
Yes, the setting works for SOCKS5 (`socks5h://`) and for HTTP.
Current SearXNG uses curl_cffi for all engine traffic.
In searx/network/client.py, `_proxy_kwargs` maps `all://` to the curl_cffi `proxy`, so curl_cffi engines obey the setting.
No engine in searx/engines imports httpx, requests, urllib or aiohttp.
Use `socks5h`, so that DNS also goes through the proxy.
The script changes `socks5://` to `socks5h://`.

**Q2.**
No search request left the machine directly.
I set the proxy to a port with no listener, then ran these searches:

- 12 test engines: 0 results in 0.1 s.
  Each engine showed `"HTTP connection error"` in `unresponsive_engines`.
- All 10 categories with all default engines: 0 results from every engine.

While those searches ran, `ss` showed only loopback sockets for the SearXNG process, and no UDP.
So there was also no DNS leak.
If you search again immediately, the reason changes to `"Suspended: HTTP connection error"`.
The suspension starts at 5 s and grows to a maximum of 120 s.
The SearXNG log does not name the proxy.
The toolkit's message must therefore come from two places:

- a TCP check of the proxy before the search
- the rule "0 results and every reason contains 'connection error'"

**Q3.**
Both options work.

- (a) One process for all regions: there are three ways to give an engine its own proxy, and all three work.
  They are `outgoing.networks.jp` with `network: jp`, a per-engine `proxies:`, and an inline `network: {proxies: …}`.
  Copies such as `bing jp`, marked `disabled: true` and selected with `engines=`, went through the HTTP proxy.
  The normal engines went through the SOCKS5 proxy.
- (b) One process for each region: a second process started in about 0.6 s, or 1.3 s on a cold start.
  It used 56–68 MB RSS when idle and about 80 MB after a search.
  Two processes ran at the same time from one .venv and one source tree.
  Only SEARXNG_SETTINGS_PATH and the port were different.

I recommend (b).
The global `outgoing.proxies` covers every engine and category, and the leak test proved it.
Option (a) needs one copy of each engine for each region.
It also covers only the engines that you list, and a category search silently uses your own address.
The cost of (b) is small.

**Q4.**
These signals work with no proxy:

- `language` gives each engine its locale: google `gl`, bing `mkt`, brave region, yahoo regional domain (de.search.yahoo.com), duckduckgo `kl`.
- Regional engines also exist: niconico, naver, baidu, sogou, seznam, yandex.

I sent "ノストラダムスの大予言 1974 映画" with no language setting and then with ja-JP:

- Only 24 of 71 URLs were the same.
- ja-JP put Japanese blogs and allcinema at the top.
  The default put YouTube and en.wikipedia at the top.
- The count of .jp domains changed little (8 → 9).

For the English query, 16 of 33 URLs were the same, and no .jp results appeared.
Bing gave 0 results each time that a language was set (ja-JP, de-DE), which needs a check.
Niconico gave 0 results.

My judgement: most of the regional effect comes from `language`.
A proxy can add regional ranking from the IP address and geo-locked pages.
I could not measure this.

**Q5.**
These are the ways to get a proxy with no VPN software and no administrator rights:

- `ssh -D 1080 host` to a server that you already have gives a local SOCKS5 proxy.
  It needs no root and costs nothing.
  This is realistic.
- Commercial proxy services (Webshare figures from third-party review pages, so check them):
  - Data-centre proxies cost about $0.02–0.03 for each IP each month, in packs (for example $2.99 for 100).
  - Residential proxies cost about $1.40–7 for each GB.
  - People often report that YouTube and other large sites block data-centre addresses, for example with "confirm you're not a bot".
    This comes from reports, not from documentation.
- SOCKS5 from VPN providers:
  - Mullvad's SOCKS5 proxy works only inside its tunnel (its own documentation).
  - PIA has one Netherlands endpoint only.
  - The sources disagree about whether NordVPN stopped its SOCKS5 service in 2025.
  - Windscribe stopped its SOCKS5 service in 2022.
- wireproxy (windtf/wireproxy, v1.1.3 of 2026-07, last push 2026-11, about 6k stars) runs in userspace with no root.
  It turns a WireGuard config into a local SOCKS5 or HTTP proxy.
  Proton documents WireGuard config downloads for Free users, and reviews list Japan, the US and the Netherlands among the Free countries.

For a hobby user, the realistic options are wireproxy with a WireGuard config from a VPN that they already have (Mullvad, Proton), `ssh -D`, or a cheap data-centre proxy for search only.

**Q6.** yt-dlp options:

- `--proxy URL` sends all yt-dlp traffic through an HTTP, HTTPS or SOCKS proxy.
  Its example is `socks5://user:pass@host:1080/`, and `--proxy ""` forces a direct connection.
- `--geo-verification-proxy URL` is used only "to verify the IP address for some geo-restricted sites".
  The download itself still goes through `--proxy`, or direct.

One region setting can serve both: pass `LMT_PROXY_JP` to `--proxy`.
I did not test whether yt-dlp accepts `socks5h://`, so give it `socks5://` if necessary.

**Design proposal.**

- The user sets one variable for each region: `LMT_PROXY_JP=socks5h://user:pass@host:port`.
  The address can hold a password, so it stays in the environment and never goes into a config file.
- `lmt search --region jp "q"` does these steps:
  1. Read the variable.
  2. Check the proxy with TCP.
  3. Write `state/jp.yml` with mode 0600, `outgoing.proxies` and a fixed port.
  4. Start SearXNG for that region, or use it again if it is already running.
  5. Add `language=ja-JP` from a small table of regions.
  6. Print the results and the proxy, with its password masked.
- With no `--region`, the search uses the normal process.
- `lmt doctor` lists each region with: proxy reachable or not, process running, port.
- Error when the proxy is dead before a search: `error: the proxy for region 'us' (socks5h://host:port) does not answer: Connection refused. No search was sent. Start the proxy, or remove LMT_PROXY_US, or search with no region.`
- Error when the proxy fails during a search: `error: every engine failed to connect through <proxy>. The proxy is down or refuses the connections. No request went out directly.` The command exits with code 2.
- yt-dlp gets `--proxy "$LMT_PROXY_<R>"`.

**Commands:**

```text
cd /tmp/claude-1000/s/061605493989/scratchpad/proxy
uvx --python 3.11 pproxy -l socks5://127.0.0.1:18080 -v &   # pproxy fails on Python 3.15; last push 2024
export LMT_PROXY_JP=socks5://127.0.0.1:18080
uv run region_search.py --doctor
uv run region_search.py --region jp "ノストラダムスの大予言 1974 映画"
uv run region_search.py --stop
```

I ran the script for jp (SOCKS5), de (HTTP with a masked password), us (dead port) and fr (no variable), and with an endpoint that is not a proxy.
Each run gave the output or error that I expected.

**Verdict:** works with limits.
The mechanism is proven and nothing leaked.
The limits are that the user must supply a proxy, and that engines can block data-centre addresses.

**Not verified:**

- Real results from another region.
  My only proxy exited from this machine, which itself goes through the user's VPN.
  So google, google videos and vimeo gave "access denied" or a CAPTCHA either way.
- How much a proxy adds over `language`.
- Whether YouTube blocks data-centre addresses.
- Current prices and NordVPN's SOCKS5 status: these come only from third-party pages.
- Whether yt-dlp works with `socks5h`.
- Wikipedia and the other engines that need a contact_url.
- Why bing gives 0 results when a language is set.
