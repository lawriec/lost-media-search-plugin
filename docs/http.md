# The HTTP client of the toolkit

`docs/toolkit.md` tells how the toolkit `lmt` works: the start command, the output contract, the shared core and the tests.
This file tells how the toolkit sends a request: the time limits, the pacing, the retries, the downloads, the proxy and the certificates.
The client is `client/http.py`, in the layer `client`, so each service can use it.

`http.Client` is the one client for the services of the web.
Two things do not use it.
A video at a URL uses the same httpx client from `network.session()`, as `docs/media.md` tells.
Chromium sends the requests of `lmt browser`, as `docs/browser.md` tells.

- The User-Agent is `lost-media-toolkit/<version>`.
- `HostPolicy` in `client/policies.py` gives the rules for one host: the connect time limit, the read time limit, the minimum interval, the number of tries, the first wait, the shortest wait, the statuses that mean a rate limit, and the temporary errors in a good answer.
  `POLICIES` holds the archive hosts, the search service, the torrent indexes and the forum of the Lost Media Wiki, and a caller can give its own policy.
- Before each request to a host with an interval, `state.pace` waits for the rest of the interval.
  The time of the last request is in a file of the state folder, under a lock, so the pacing works across processes.
- The client sends a request again after 429, 500, 502, 503, 504, a network error, a protocol error of the server, or a time-out, also while the body arrives.
  Another transport error, for example a refusal of the proxy, stops the command at once with exit code 4.
  A failure of the proxy or of the certificate also stops at once, as the next section tells.
  The wait starts at the first wait of the host, doubles, has up to 25% jitter, and stops at 60 s.
  Each retry is one line on stderr.
- A rate limit whose status is not in that list, such as the 403 of `data.commoncrawl.org`, stops the command at once with exit code 5.
- `Retry-After`, in seconds or as a date, replaces the wait, but not with less than the shortest wait of the host.
  A `Retry-After` of more than 120 s stops the command at once with exit code 5.
- `HostPolicy.temporary` reads a good answer, and gives the reason when its body holds a temporary error.
  The client then sends the request again with the same waits.
  After the last try, the answer comes back, so that the service gives its own error.
- After the last retry, a rate limit gives exit code 5, and another status or no answer gives exit code 4.
- Another status, such as 404, comes back to the command, because it can mean "no captures".
  `check_ok` stops at a status that the command does not allow, and `json_body` also stops when the body is not JSON, for example an error page in HTML.
- `download` writes a body to a temporary file a part at a time, and puts it at its path only when the full body arrived.
  Its `allow` names statuses that are not a success but still have a body to keep, such as an archived 404 page.
  Its `most` is the largest size in bytes, which stops the download with `bad_answer`, also when the server names no length.
  After an error, there is no file.
- `redirects` of `HostPolicy` tells where a redirect can go: `everywhere`, `site` for a host with the same last two names, or `none`.
  The Internet Archive, the forum of the Lost Media Wiki and `fandom_api.py` have `site`, so the client sends nothing to another site after a redirect, and gives `bad_answer`.
  The model service has `none`, because its requests hold a key.
- A redirect gets no wait of its own.
  For example, a zip file of `archive.org` comes from a server such as `ia800406.us.archive.org`.
- `get_part` gets a range of bytes of a file.
  A server that ignores the range gives the code `no_range`, and the client does not read the full file.
- `post` sends JSON data, or the bytes of a file when `body` is a `Path`.
  A file goes out a part at a time, and each attempt reads it from the start.
  The function in `refused` sees each response that the client sends again before the wait, and raises an error when a retry cannot help, for example at a daily limit.
- `Client(probe=True)` is the client of a check of `lmt doctor`: it sends each request one time, and it waits at most 20 s for data.
- `check_ok` raises `ServiceRefusedError` for 401, for 403 and for a challenge of Cloudflare or of the firewall of Amazon.
  A challenge gets no retry with each status, because only a browser can pass it.
- An answer that httpx cannot read, for example with too many redirects, has the code `bad_answer`.
- `attempts(response)` gives how many times the client sent the request.

The rules of each host:

| Host | Interval | Tries and first wait | Rate limit |
| --- | --- | --- | --- |
| `web.archive.org`, `archive.org` | 2.5 s | 5, 2 s | 429 |
| `index.commoncrawl.org` | 1 s | 5, 2 s | 429 |
| `data.commoncrawl.org` | 0.5 s | 3, 10 s, and never less than 10 s | 403, 429 and 503 |
| `kagi.com` | 0.6 s | 5, 2 s | 429 |
| `apibay.org`, `bt4gprx.com`, `bitsearch.eu`, `nyaa.si`, `filemood.com` | 5 s | 2, 7 s, and never less than 7 s | 429 |
| `forums.lostmediawiki.com` | 10 s | 3, 10 s | 429 |
| Each wiki, also Wikidata, with the policy of `wiki_api.py` | 5 s | 5, 2 s | 429, and the temporary errors that `docs/wiki.md` names |
| Another host | None | 5, 2 s | 429 |
| Each host of `lmt browser` | 5 s between two pages | 1 | None |

## The proxy and the certificates

A company network or a closed sandbox can need a proxy, and its own certificates.
`client/network.py` holds the transport `Network` below the client, which finds the way of each request, also after a redirect.
yt-dlp, ia and uv are other programs: they get the same environment and read it themselves.

| Variable | Use |
| --- | --- |
| `HTTP_PROXY`, `HTTPS_PROXY` | The proxy for the addresses with `http` and with `https` |
| `ALL_PROXY` | The proxy for each address whose scheme has no variable of its own |
| `NO_PROXY` | The hosts with no proxy, with commas between them. `example.org` is also for its subdomains, `.example.org` is only for them, `example.org:8080` is for one port, and `*` is for each host. A scheme in an entry has no effect |
| `SSL_CERT_FILE` | A PEM file with the certificates that the client trusts, in place of the ones of `certifi`. It must also hold the public certificates |
| `SSL_CERT_DIR` | A folder with these certificates, when there is no `SSL_CERT_FILE`. The toolkit does not check the folder |

- The name of a proxy variable can also be in small letters, and that variable comes first.
  With no variable, the client uses the proxy setting of Windows or of macOS.
- The address of a proxy starts with `http://` or `https://`, and an address with no scheme gets `http://`.
- A SOCKS proxy stops the command, but only when the request needs it.
  httpx needs one more package for SOCKS, and it has no time limit for the first messages to such a proxy.
  Thus the command would wait with no end for a proxy that accepts the connection and does not answer.
- A request to 127.0.0.1 never uses a proxy, because a proxy cannot reach a process on this computer.
- httpx gives a dead proxy the same error as a dead host.
  So after a failed connection, a TCP check asks if the proxy accepts a connection.
  When it does, the client sends the request again.

| Code | Exit code | When |
| --- | --- | --- |
| `bad_proxy` | 3 | A proxy variable does not hold the address of a proxy. The message does not show the value, which can hold a password |
| `proxy_not_supported` | 3 | The proxy for the request is a SOCKS proxy |
| `bad_certificate_file` | 3 | The file of `SSL_CERT_FILE` does not exist, or has no certificate |
| `dead_proxy` | 4 | The proxy accepts no connection |
| `proxy_password` | 4 | The proxy answers with the status 407, so it does not accept the user name and the password |
| `certificate_not_trusted` | 4 | The client does not trust the certificate of the host. The next step names `SSL_CERT_FILE` |

- Each message names the variable, but `certificate_not_trusted` names the host.
- The last three codes are a `NetworkBlockedError` and not a `ServiceFailedError`.
  So a service that continues after a failed request stops here, because the cause is usually the same for its next request.
  `lmt archive` with two archives asks each one, and the error of a call where the two fail has the next step of each.
  `lmt torrent search` continues after `certificate_not_trusted`, because each index is another site.
- For a check of `lmt doctor`, `certificate_not_trusted` is the state `down`, because the site or the network can be the cause.
  The checks yt-dlp and ia give `fail` for it when `uvx` cannot get the tool.
  Each other code is the state `fail`, with the next step as the remedy.
- The tests in `tests/toolkit/client/test_http_local.py` use the real proxy of `tests/toolkit/local_proxy.py` on 127.0.0.1, and a server with a certificate that nobody knows.
