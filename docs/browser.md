# The browser command

`lmt browser` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how `lmt browser` opens a page, which rules its code holds, and how Chromium gets onto the computer.

The command opens one page one time in a visible Chromium, for an app that has no browser.
It is not for a page that a browser of the harness refused.
It starts with the extra `browser`:

```text
uvx --python 3.13 --from "<skill folder>/toolkit[browser]" lmt browser <URL>
```

`commands/browser.py` holds the options and the result.
`services/web_page.py` holds the job: the checks before the visit, the pace, the files, and the test for a check on the page.
`client/browser.py` holds each call to Playwright.

## The rules in the code

No option changes a rule.

| Rule | In the code |
| --- | --- |
| A visible window | There is no option for a browser with no window |
| The true client name | The command sets no User-Agent, no header, no language and no start script, and `navigator.webdriver` stays `true` |
| An empty profile | Playwright makes a new profile for each run and deletes it at the end, so no cookie and no sign-in stays. When the driver itself stops, the folder of the profile can stay in the temporary folder |
| No action on the page | The command does not click, type or scroll. A check that passes with no action is permitted |
| One page | The command opens one `http` or `https` address and follows its redirects. It closes each new window and accepts no download |
| The sandbox of Chromium | It is on, because the command opens unknown pages. When Chromium does not start with it, the command stops |

## A run

1. The command checks the extra, the address, the display, and the paths of `--out` or the folder `files/`.
   Only Linux can have no display: `DISPLAY` or `WAYLAND_DISPLAY` must have a value.
2. It waits for the rest of the 5 s since its last visit to the host.
   `state.pace` also keeps the requests of the HTTP client to a host with an interval.
3. It runs the install of Chromium, which downloads only what is missing, and starts Chromium.
4. It waits up to 30 s for the document, and then the time of `--wait` (0 to 60 s, and 5 s by default) for the scripts.
5. It reads the page, makes the screenshot, closes the browser and writes the files.

- One script reads the page through `wait_for_function`, because this call has a time limit.
  A script of the page can run with no end, and `evaluate` would then wait for it.
  The script gives one text in JSON, so that the read of the result does not go to the page again.
  It hides each `toJSON` that a library of the page adds, such as the one of Prototype.js 1.6.
- The script reads the title and the body through the prototype of the document, because an element with the name `title` or `body` hides them.
- Playwright needs the `Map` of the page.
  A page that puts its own object in that place, such as `https://www.svenskfilmdatabas.se/`, gives `page_failed` with the text "Map is not a constructor".
- The text file has the title, the address, the visible text and the links.
  The result and the messages give at most 200 characters of the title.
  Each link is there one time, with its full address and its text.
  A frame, a player, an audio and a video are also links.
- The text of a frame and of a shadow root is not in the file.
  An old site with frames thus gives only links, and the agent opens the link of a frame.
- `--screenshot` saves a PNG of the window, which is 1280 by 720 pixels.
  `--full-page` saves the full height of the page, to at most 10,000 pixels.
  A screenshot that fails gives a warning, and the text stays.
- With `--out PATH`, the text goes to this path and the screenshot to `PATH.png`.

The result has `url`, `final_url`, `title`, `status`, `client` (the User-Agent), `characters`, `link_count`, `check_seen`, `path` and `screenshot_path`.
`status` is the status of the first answer and no proof: a site can give 403 and then show its page.

`check_seen` is true when two things are true at the end:

- The page shows one of the marks of a check in the table below.
- The page has at most 1,000 characters of text, because an article can hold the words of a check.

| Mark | Where it is | Check |
| --- | --- | --- |
| `cf-mitigated`, `x-amzn-waf-action` | A header of the last document | Cloudflare, and the firewall of Amazon |
| The words of `CHECKS` in `services/web_page.py` | The title or the text | Cloudflare, Amazon, Reddit, Fastly, Anubis, Baidu, and the pages that some archives and shops made for a check |
| The addresses of `CHECK_FRAMES` in `services/web_page.py` | The address of a frame, on a page with no text | DataDome and Imperva |

The command then stops with `page_refused`, and the files are a partial result.
These come back as a normal page: a sign-in wall, a consent page, a block with no mark of a check, and an error page of the site.
A block that has such a mark, such as one of DataDome, gives `page_refused` too, and its next step is also the user.
A site can also have a check that the command does not know, so the agent reads the text or the screenshot.

| Code | Exit code | When |
| --- | --- | --- |
| `extra_missing` | 3 | Playwright is not installed. The next step gives the start line with the extra |
| `no_display` | 3 | Linux has no display. The next step is the user, and not a virtual display |
| `browser_not_installed` | 3 | The download of Chromium failed. The next step names the two hosts |
| `browser_not_started` | 3 | Chromium or Playwright does not start. The message has the useful lines of the error |
| `not_a_page` | 2 | The address is not `http` or `https`, it holds a user name or a password, or it gives a download, a PDF, a picture or another file |
| `not_writable` | 2 | A path of `--out` or the folder `files/` cannot be written, and the command makes no visit |
| `page_refused` | 4 | A check stays on the page. The next step is the user |
| `page_failed` | 4 | A time-out or a network error |

## How Chromium gets onto the computer

- The extra `browser` installs `playwright`, which carries its driver, a program of Node.js, and no browser.
  Its limits permit one minor version, because a new one can need a new Chromium.
- The first run downloads Chromium, with a line on stderr and no question: the extra in the start line is the choice.
  A lock in the state folder lets one process do it, and the download and the lock have a time limit of 20 minutes.
- The call is `python -I -m playwright install --no-shell chromium`.
  `-I` keeps the current folder out of the imports of Python, because an investigation folder can hold downloaded files.
  `--no-shell` leaves out the browser with no window.
- Each run makes this call.
  It takes less than half a second when Chromium is there, and it repairs a download that stopped before its end.
- Chromium goes into the folder `browser/` of the state folder, through `PLAYWRIGHT_BROWSERS_PATH`, so the browsers of other projects stay.
- Playwright deletes a browser there only when no installed package has a link to it.
  The cache of uv keeps old packages, so the command deletes the links before a new download.
- The address of the download is on `cdn.playwright.dev`, which sends the request on to `storage.googleapis.com`.
  A closed network must permit the two hosts.

| System | Download of Chromium 161 |
| --- | --- |
| Linux | 218 MB, and 431 MB on the disk |
| Windows | 332 MB |
| macOS with an Apple processor | 204 MB |

The packages of the extra need about 170 MB more on the disk of a Linux computer.

## Where Chromium starts

| Place | Does Chromium start with its sandbox? |
| --- | --- |
| Ubuntu 26.04 that permits user namespaces | Yes, with X11 and with only Wayland |
| Ubuntu 26.04 with its default, `kernel.apparmor_restrict_unprivileged_userns = 1` | No, until the user adds an AppArmor profile for this Chromium |
| Windows, in the workflow `Systems` | Yes |
| The sandbox of Codex CLI 0.177.3 on Linux | No: it stops the user namespaces that the sandbox of Chromium needs. The command must run outside it, and the user approves this |

`browser_not_started` gives the next step for the two places with the answer "No": the approval of the user, and a command that adds the profile.
The profile gives only `userns`, and its path is the Chromium of the state folder.
The workflow `Systems` runs this command on Ubuntu and adds the folder of its tests to the path, so it tests the command with the sandbox on.

## The proxy and the certificates

- Chromium gets the proxy that `client/network.py` gives for the address of the page, with its user name, its password and the hosts of `NO_PROXY`.
  Chromium can also use a SOCKS proxy, but not one with a password.
- With no such proxy, Chromium uses the settings of the system.
- The driver reads `HTTPS_PROXY` itself for the download.
- Chromium reads the certificates of the system, and not `SSL_CERT_FILE`.
  The driver reads `NODE_EXTRA_CA_CERTS` for the download, as the documentation of Playwright says.

## The tests

| Test | How to run it | What it proves |
| --- | --- | --- |
| `test_browser.py`, `test_browser_checks.py` | `uv run task test` | Each result and each error, with the false Playwright of `tests/toolkit/fake_browser.py` |
| `test_start_browser.py` | `uv run task start-browser`, with a display. The workflow `Systems` runs it on Linux with `xvfb-run`, and on Windows | The real Chromium opens a page of a server on 127.0.0.1: the text, the links, the PNG, the true client name, and no cookie of the first run in the second one |
| `test_live_browser.py` | A person starts it: `uv run --locked pytest tests/toolkit/commands/test_live_browser.py -m live --no-cov` | How many of 15 difficult pages open. It is a count and not a gate |

`lmt doctor` has the check `browser`: with the extra, a display and Chromium, it opens an empty page.
It downloads nothing.
