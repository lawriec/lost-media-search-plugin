# The HTTP client of the toolkit

`docs/toolkit.md` tells how the toolkit `lmt` works: the start command, the output contract, the shared core and the tests.
This file tells how the toolkit sends a request: the time limits, the pacing, the retries and the download of a file.
The client is `client/http.py`, in the layer `client`, so each service can use it.

`http.Client` is the one client for the services of the web.
Only a video at a URL does not use it: PyAV reads the parts of the file itself, as `docs/media.md` tells.

- The User-Agent is `lost-media-toolkit/<version>`.
- `HostPolicy` gives the connect time limit, the read time limit and the minimum interval for one host.
  `POLICIES` holds the archive hosts, and a caller can give its own policy, for example for the local SearXNG.
- A request to 127.0.0.1 never uses a proxy variable of the environment, such as `HTTP_PROXY`, because a proxy cannot reach a process on this computer.
- Before each request to a host with an interval, `state.pace` waits for the rest of the interval.
  The time of the last request is in a file of the state folder, under a lock, so the pacing works across processes.
- `HostPolicy` can also name one temporary error of a host: a status and a part of its body.
  The index of Common Crawl gives a closed connection of its own storage as a 400 with the text "Connection reset by peer", so the client sends that request again.
- The client sends a request again after 429, 500, 502, 503, 504, a network error, a protocol error of the server, or a time-out, also while the body arrives.
  Another transport error, for example a proxy error, stops the command at once with exit code 4.
  The wait starts at 2 s, doubles, has up to 25% jitter, and stops at 60 s.
  There are at most 4 retries, and each retry is one line on stderr.
- `Retry-After`, in seconds or as a date, replaces the wait.
  A `Retry-After` of more than 120 s stops the command at once with exit code 5.
- After the last retry, 429 gives exit code 5, and another status or no answer gives exit code 4.
- Another status, such as 404, comes back to the command, because it can mean "no captures".
  `check_ok` stops at a status that the command does not allow, and `json_body` also stops when the body is not JSON, for example an error page in HTML.
- `download` writes a body to a temporary file a part at a time, and puts it at its path only when the full body arrived.
  Its `allow` names statuses that are not a success but still have a body to keep, such as an archived 404 page.
  After an error, there is no file.
- `post` sends JSON data, or the bytes of a file when `body` is a `Path`.
  A file goes out a part at a time, and each attempt reads it from the start.
  The function in `refused` sees each response that the client sends again before the wait, and raises an error when a retry cannot help, for example at a daily limit.
- `Client(probe=True)` is the client of a check of `lmt doctor`: it sends each request one time, and it waits at most 20 s for data.
- `check_ok` raises `ServiceRefusedError` for 401, for 403 and for a challenge of Cloudflare or of the firewall of Amazon.
  A challenge gets no retry with each status, because only a browser can pass it.
- An answer that httpx cannot read, for example with too many redirects, has the code `bad_answer`.
- `attempts(response)` gives how many times the client sent the request.
