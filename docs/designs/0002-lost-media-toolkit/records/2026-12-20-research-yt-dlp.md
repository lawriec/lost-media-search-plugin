# 2026-12-20: research on yt-dlp

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## yt-dlp research report (tests ran 2026-12-20, yt-dlp 2026.12.12 from PyPI)

**Test conditions.**
I hid Node, Deno, ffmpeg and the system yt-dlp from PATH with a clean env wrapper (`/tmp/claude-1000/s/061605493989/scratchpad/ytdlp/run.sh`).
Only uv and coreutils stayed visible, plus system `python3`, which only my parsing one-liners used.
No cookies were used.
**Important:** this machine's public IP is on a VPN and hosting network.
Some non-YouTube blocks below can come from this IP and not from the site in general.

`yt` = `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --no-update`

### Tests

| # | Command (shortened) | Result |
|---|---|---|
| 1 | `uvx --from "yt-dlp[default]" yt-dlp -v --simulate URL` (no JS runtime) | Works, but it gives this warning: "No supported JavaScript runtime… YouTube extraction without a JS runtime has been deprecated, some formats may be missing" |
| 2 | Same with `yt-dlp[default,deno]` | `JS runtimes: deno-2.9.9`. EJS 0.9.0 loads from the Python package. The challenges are solved. No Node is needed. |
| 3 | `yt -J https://www.youtube.com/watch?v=jNQXAC9IVRw` | OK: 25 formats, subs en/de, comment_count |
| 4 | `yt --skip-download --write-subs --write-auto-subs --sub-langs "en.*,en" --sub-format vtt` | en OK. **`en-de` (translated auto-caption) gave HTTP 429**, and the command failed with an ERROR |
| 5 | `yt --skip-download --write-auto-subs --sub-langs "en-orig,en" …qwEXDscY_aI` (auto-only video, 177 auto langs) | `en-orig` OK. **`en` (a translation) gave 429** |
| 6 | Same with `--sub-langs en-orig --sub-format json3` | OK. My prototype converter gives clean `[hh:mm:ss] text` (654 lines). The VTT of the same captions has rolling duplicate lines and inline word tags, so a naive conversion doubles the lines (1306). |
| 7 | `yt --flat-playlist -J "ytsearch10:lost media commercial 1998"` | OK, 10 results in about 4 s. Flat entries have **no date**. |
| 8 | `yt … "ytsearchdate5:lost media"` | **Removed** ("Unsupported url scheme"). yt-dlp PR #15959 (Feb 2026) says YouTube removed sort-by-date. |
| 9 | `yt --flat-playlist "https://www.youtube.com/results?search_query=…&sp=EgIIAw%253D%253D"` (upload-date filter) | Returns results that differ from the plain search. I did not confirm that the filter is correct. |
| 10 | `yt --flat-playlist --print "%(id)s %(title)s" https://www.youtube.com/@jawed/videos` | OK (1 s). Channel flat entries have an approximate timestamp. |
| 11 | `yt --flat-playlist -J "https://www.youtube.com/playlist?list=PLQy6F-yzGBQ8"` | OK, 32/32 entries |
| 12 | `yt -S "+res,+size" -f "b[ext=mp4]/b" -o "dl1_%(id)s.%(ext)s" URL` (no ffmpeg) | OK, 614 KiB progressive format 18 |
| 13 | `yt --ffmpeg-location "$IMAGEIO_FFMPEG" -f 160+139 URL` | Merge OK with imageio-ffmpeg n9.0.2. That package has no ffprobe, and this did not cause a problem here. |
| 14 | `yt --ffmpeg-location … --download-sections "*00:05-00:10"` | OK, but the clip is **10.02 s**, not 5 s. The cut is at keyframes; add `--force-keyframes-at-cuts` for an exact cut (it re-encodes). |
| 15 | `--convert-subs srt` with the imageio ffmpeg | OK |
| 16 | `uv run --script ytdlp_run.py` (PEP 723: yt-dlp[default,deno,curl-cffi] + imageio-ffmpeg) | OK: ffmpeg and deno were both found automatically |
| 17 | 30 × `yt -J` on different videos with 4 s sleep, about 7 min, plus about 15 other YouTube calls | **30/30 OK, no bot check, no 429 on metadata.** Each call took 5–25 s. |
| 18 | `yt --write-comments --extractor-args "youtube:max_comments=30,all,10,0;comment_sort=top" -J` | OK, 30 comments in 5 s. Comment timestamps are approximate. |
| 19 | `--sub-langs live_chat` on a NASA past stream | No live_chat track was offered. This was inconclusive; I did not test another video. |
| 20 | `uvx --from static-ffmpeg static_ffmpeg_paths` | Works, but it downloads ffmpeg/ffprobe from a single person's GitHub repo at first run, so it is really install level 3 |
| 21 | `yt -J ytarchive:aYAGB11YrSs` (Wayback YouTube) | Formats found, but the Wayback page fetches got **429/503**. The CDX API and the `wayback-fakeurl.archive.org/yt/ID` redirect work with plain curl. |

**Other sites (`yt -J`, no cookies)**

| Site | URL tested | Result |
|---|---|---|
| archive.org | /details/Popeye_forPresident | OK |
| Dailymotion | /video/x8vqf5a, xa2dg0e, xbzojla | OK. One ID gave "Not found". **Search via a search URL returned 0 items.** The no-key API `api.dailymotion.com/videos?search=…` works. |
| NicoNico | sm9, sm8628149 | OK (the "comments" track is offered). `nicosearch` returned 0 items. |
| VK | video-77521_162222515 | OK |
| Rutube | test video | OK |
| Odysee | BrodieRobertson video | OK |
| X/Twitter | x.com/captainamerica/status/719944021058060289 | OK. The starwars test URL failed: its Amplify host is gone. |
| TikTok | @scout2015/video/6718335390845095173 | OK. Another post gave "Your IP address is blocked from accessing this post". |
| Vimeo | 56015672, 76979871 | **403.** Plain curl also gets 403, so this is probably the VPN IP. |
| Bilibili | BV1GJ411x7h7, BV13x41117TL, bilisearch | **412 Precondition Failed** (risk control). Issue #17605 says a different IP or cookies are needed. |

### Recommended install (uv only, level 1, all PyPI)

- Normal use: `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp …`
  - `deno` is a real yt-dlp extra now (`deno>=2.9.8`).
    PyPI has wheels for Linux x64/arm64, macOS x64/arm64 and Windows x64, about 40 MB each.
    There is no Windows arm64 wheel.
  - Add `curl-cffi`, because some extractors (Vimeo, and YouTube subtitles) ask for impersonation and warn without it.
- When ffmpeg is needed: add `--with imageio-ffmpeg` and pass `--ffmpeg-location` with its binary path.
  A PEP 723 script does this in one step (tested: `/tmp/claude-1000/s/061605493989/scratchpad/ytdlp/proto/ytdlp_run.py`). imageio-ffmpeg has wheels for all platforms (20–68 MB) and gives ffmpeg only.
- ffmpeg is **not** needed for metadata, search, listing, VTT/json3 captions, comments, or progressive downloads.
  It **is** needed for merging separate video and audio (YouTube above 360p), `--download-sections`, `--convert-subs`, and audio extraction.
- QuickJS: the `quickjs-ng` package on PyPI is a Python binding, not the `qjs` binary that yt-dlp needs.
  It is not necessary now that the `deno` extra exists.

### Cookies needed?

**No, for public YouTube content, if a JS runtime (deno) is present.**
The default clients (`tv_samsung,visionos`) need no PO token.
Facts from the maintainers:

- The wiki says cookies are "only necessary for content that requires an account": private playlists, age-restricted videos and members-only content.
- The guest rate limit is about 300 videos/hour (about 1000 requests/hour).
  The fix is a 5–10 s delay (`-t sleep`), not cookies.
- For PO tokens they recommend a provider plugin (bgutil-ytdlp-pot-provider), only when the default clients fail.

The bot-check ("confirm you're not a bot") is driven mostly by IP reputation and request rate.
I did not see it in about 45 calls, even from a VPN IP.
For Bilibili, and possibly Vimeo and TikTok from flagged IPs, cookies or a different IP can be necessary.

### Optional cookie route (research only; I did not use cookies)

- The lowest friction is `--cookies-from-browser firefox` (also brave, chrome, chromium, edge, opera, safari, vivaldi, whale), with no file.
- Chrome on Windows: app-bound encryption breaks decryption.
  Issue #10927 is still open; Firefox is the safer choice.
- For YouTube the wiki says: use a private/incognito window, open `youtube.com/robots.txt`, export with an extension, then close the window.
  The reason is that YouTube rotates cookies in open tabs.
- Risks, from the wiki:
  - "you run the risk of it being banned (temporarily or permanently)"; use a throwaway account.
  - `--cookies-from-browser X --cookies file` exports ALL site cookies.
  - The "Get cookies.txt" extension (not the LOCALLY one) was malware.
- OAuth login no longer works.
- Recommendation: an opt-in environment variable for a browser name, never on by default.

### Prose or script?

**Mostly prose, plus one small script for captions.**
These are the traps that an agent would hit:

1. **Translated auto-captions give 429 and fail the command.**
   Request only `<lang>-orig` or the exact original language.
   Never use `en.*` or `all`.
2. **Auto-caption VTT has rolling duplicates and inline tags.**
   Use `--sub-format json3` and convert it.
   This is the strongest reason for a script.
3. **`ytsearchdate` is gone.**
   Search entries have no date, so a follow-up `-J` is needed for dates.
4. **No JS runtime means silent missing formats.**
   Always use the `deno` extra.
5. **Downloads:** `--download-sections` cuts at keyframes.
   Merging needs `--ffmpeg-location`.
   Use `-o "downloads/%(extractor)s/%(id)s.%(ext)s"`, `--restrict-filenames` and low-quality `-S "+res"`.
6. **Long playlists and channels:** use `--flat-playlist -I 1:50` (`--playlist-items`) and `--print`, not full `-J`.
7. **Comments:** limit them with `youtube:max_comments=N,all,…`.
   Comment timestamps are approximate.
8. **Wayback:** `ytarchive:` hits 429 quickly.
   Space the requests apart.
9. **Rate:** add `-t sleep` or `--sleep-requests 1 --sleep-subtitles 5` for batches.
10. **Versions:** use `--no-update` with uvx, and refresh with `uvx --refresh`, because YouTube breaks old versions within weeks.

Prototype converter: `/tmp/claude-1000/s/061605493989/scratchpad/ytdlp/proto/captext.py`

### Related tools

- **Filmot** has a documented API v1 (`apiv1.filmot.com/api/v1`, OpenAPI at filmot.com/openapi.json) with subtitle search, metadata search and "title restorer" data.
  - It needs an `X-API-Key` from a filmot.com account and uses credits.
    Without a key it gives 401.
  - The website search redirects curl to a captcha; patrons do not get captchas.
- **findyoutubevideo.thetechrobo.ca** `/api/v5/<id>` works **with no key** (tested).
  It checks Wayback, archive.org, GhostArchive, PreserveTube, Filmot, Hobune and others in one call.
  This is a strong lead for recovering deleted videos.
- **Wayback CDX** works with no key. yt-dlp `ytarchive:ID` also works, subject to the 429s above.
- **YouTube Data API** needs a key.
  Without one it returns 403 PERMISSION_DENIED.

### Not tested

- Live chat replay with a working sample.
- Age-restricted, members-only and private videos.
- Long-run limits (more than 300 videos/hour).
- macOS and Windows wheels.
- Vimeo and Bilibili from a residential IP.
- PO-token plugins.
- Downloads from most non-YouTube sites (I ran metadata only).

### Confidence

- High for YouTube on the uv route and for the doc facts.
- Medium for the site table, because of the VPN IP.
- Low for whether the YouTube upload-date search filter is correct.

Files are in `/tmp/claude-1000/s/061605493989/scratchpad/ytdlp/`.
The yt-dlp wiki clone is in `docs/wiki/`, and the logs and downloads are in `out/` (the 30-call log is `out/ratetest.log`).
