# Web archives

This file tells how to find and read old copies of a page, how to find media inside an archived site, and how to find pages that no link shows.

- List the captures
- Read a capture
- Media inside an archived site
- Common Crawl
- Pages that no link shows
- Other web archives
- Traps

Start with the Wayback Machine, because it has the most captures (copies of a page at one time).
Then use Common Crawl, because it can hold pages that the Wayback Machine does not have or does not show.

## List the captures

Start with the list of captures, and not with one copy.
The list tells which addresses the archive has, at which dates, and when the content changed.

```bash
lmt wayback "simonhilton.tv/Directing/Pages/dRADIOHEAD_LD.html" --json
```

- Each capture has a `timestamp` (`YYYYMMDDhhmmss`), the `original` address, a `mimetype`, a `statuscode` and a `digest` of its content.
- Give the address without `http://` and `www.`, because the archive then matches each form of it.
- `--from` and `--to` take a timestamp, or a part of one such as `1999` or `200306`.

To list all archived addresses under a folder, with one line for each address:

```bash
lmt wayback "simonhilton.tv/Directing/Pages/" --match prefix --collapse urlkey
```

- `--match host` gives the full host, and `--match domain` adds each subdomain.
- `--collapse urlkey` gives each address one time, with its first capture.
  Without it, one busy page fills the list.
- A long list goes to a file in `files/`: read all of it, because the useful address is often far down the list.
- A large site can have more than 100,000 addresses: when the output gives a resume key, run the same line again with `--resume <key>`.
- A prefix list can take a minute, so make the prefix as narrow as you can.

## Read a capture

Get the capture nearest to a date, and also write the text of the page:

```bash
lmt wayback "simonhilton.tv/Directing/Pages/dRADIOHEAD_LD.html" --get 2016 --text --json
```

- `--get latest` gets the newest capture.
- The result gives the `timestamp` of the capture that came back.
  Compare it with the date that you asked for, because the nearest capture can be years away.
- The file in `path` holds the original HTML, without the toolbar of the archive.
  Read the HTML and not only the text, because the addresses of images, sounds, videos and players are only in the HTML.
- A capture is often incomplete, because the archive saved each image and each player at its own time, or not at all.
  An incomplete capture can still be the best copy that exists, so record what it holds.
- A capture with the `mimetype` `warc/revisit` has no body of its own: the page did not change.
  Get the earlier capture with the same `digest`.

### Compare several captures

The owner, the design and the content of a page change over time.
An old capture can hold a link, a credit or a video that a later capture does not have.

```bash
lmt wayback "simonhilton.tv/Directing/Pages/dRADIOHEAD_LD.html" --collapse digest
```

- `--collapse digest` gives one capture for each change of the content, so get each of them and compare them.
- A domain can have a new owner after the old site died.
  Find the date of the change, because the captures after it are of a different site.

### Redirect captures

A capture with status 301 or 302 is a redirect, and its target can be the page that you want.
`lmt wayback --get` does not give a redirect capture: it gives the nearest capture with status 200.
So read the target from the header `location` of the redirect capture, with `id_` after its timestamp:

```bash
curl -sI -A "generic-research-client/1.0" "https://web.archive.org/web/20090108185234id_/http://www.geocities.com/"
```

This capture goes to `geocities.yahoo.com`, so list the captures of that address next.

### A link with no capture

A link on an archived page can have no capture of its own, but the file can still be on the live site.
This is frequent for a file, such as an `exe`, `mp3` or `zip`, that no new page links to.
So test the original address on the live site:

```bash
curl -sIL -A "generic-research-client/1.0" "http://www.simonhilton.tv/Directing/Experimental/RHEAD_LD.mov"
```

- Status 200 with a correct `content-type` and `content-length` means that the file is there.
- A 404 is a dead end for the live site only, so look for the same file name in the archives.

## Media inside an archived site

Studios, production companies, post-production houses and directors put demo clips, pilots and show reels on their own sites, and often not on public video sites.
When the company site went offline, the archive often kept the page with the player, or the video file itself.

1. Find the company that made the media, from the credits, a trade article or a crew show reel.
2. List the archived addresses of its site with `--match host --collapse urlkey`.
3. Read the pages "work", "portfolio", "projects", "reel" or "clients", and the page of the title.
4. Search the HTML for the addresses of media files (`.mov`, `.mp4`, `.flv`, `.wmv`, `.rm`, `.mp3`, `.wav`, `.swf`, `.dcr`, `.dir`) and of embedded players.
5. List the captures of each of these addresses.
   When one has no capture, test the live address.

To list the archived files of one type under a folder:

```bash
lmt wayback "simonhilton.tv/Directing/Experimental/" --match prefix --mime video/quicktime --collapse urlkey
```

- Other MIME types: `video/mp4`, `audio/mpeg` and `application/x-shockwave-flash`.
- The `length` of a capture is about the size of the file, so a capture of some hundred bytes is not the file.

### Embedded Vimeo players

A searcher found the Vimeo player of the 2003 *Higglytown Heroes* mini-show on the archived portfolio page of the production company Halo Pictures.
Studios put private clips on Vimeo for their clients, and the player address can still work when the video page is not public.

- Look in the HTML for `player.vimeo.com/video/<id>`, or for the old Flash form `vimeo.com/moogaloop.swf?clip_id=<id>`.
  The archive often keeps the address of the player when the player itself does not play.
- The player address refuses automated readers (HTTP 401, checked 2026-12).
  Open it in the browser of the harness, when it has one, or give the link to the user.
- The oEmbed API of Vimeo gives the title and the owner of a video that is public or that its owner lets other sites embed (checked 2026-12):

```bash
curl -s -A "generic-research-client/1.0" "https://vimeo.com/api/oembed.json?url=https://vimeo.com/39843506"
```

## Common Crawl

Common Crawl is an independent crawl of the web from 2008, with one index for each crawl.
Use it in these cases:

- The Wayback Machine has no capture of the address, or only broken captures.
- The Wayback Machine excludes the site.
  A site owner can ask the Internet Archive to hide all captures, and then each request for the site gives HTTP 403.
  The crawler of Common Crawl obeys `robots.txt`, so it has captures only if the site let it in at the time.
  For example, the Wayback Machine excludes `dramafever.com`, but Common Crawl has captures of it from 2017 (checked 2026-12).

The best route is exact addresses: list them with `lmt wayback` first, then check each one in Common Crawl.
An exact query is fast, but a prefix query over many crawls is slow and often fails.

```bash
lmt commoncrawl "www.simonhilton.tv/" --from 2016 --to 2016 --json
```

- Give only the years when the site was online, because each crawl is one more query.
  A year has up to 12 crawls, and one crawl can take a minute when the index is slow (checked 2026-12).
- Limit a prefix, host or domain match to one crawl with `--crawl <id>`.
- `crawls_failed` and `crawls_not_searched` name the crawls that gave no answer.
  Run the line again later with one `--crawl` for each of them, before you record a dead end.

Get the record of one capture, with its `timestamp` and `crawl` from the list:

```bash
lmt commoncrawl "www.simonhilton.tv/" --get 20161207200906 --crawl CC-MAIN-2016-50 --text --json
```

- `truncated` is true when the crawler kept only the first part of a large file.
  Then the record is only a part of the file, so record it as a part.

## Pages that no link shows

A crawler finds a page only through a link to it.
A page with no link to it is not in a search engine, and often not in an archive, but it can still be on the server.
So learn the pattern of the addresses on a site, and type the address of the page that you expect.

The director Simon Hilton put an unreleased cut of the Radiohead video "Let Down" on his site with no link to it, and a searcher found it at a guessed address.
His archived pages show the pattern `d<ARTIST>_<initials of the title>.html`: `dRADIOHEAD_LD.html` is "Let Down", and `dBEATLES_WYWY.html` is another video.
Common Crawl has captures of the home page of that site, but none of that page in the crawls of 2016 to 2019 (checked 2026-12).
Flashpoint, which preserves web games, found many games in the same way.

1. Find the addresses of known content of the same kind on the site, for example with a prefix list of the archive.
2. Find the pattern: a number in sequence, a date, a code of the title, or a name in a fixed form.
3. Make the address of the content that you want.
   Try the forms with other capitals, and with `_` or `-`.
4. Test each address on the live site with `curl -sIL`, then in the Wayback Machine and in Common Crawl.

- Send few requests, with a pause between them, because many fast requests to a small site look like an attack.
- Record each address that you tried, also each 404, so that a later searcher does not try it again.

## Other web archives

These archives hold captures that the Wayback Machine does not have.

| Archive | What it holds | Access (checked 2026-12) |
| --- | --- | --- |
| archive.today (`archive.ph`) | Captures of single pages that people made, often of social posts and news | A CAPTCHA for automated readers: open `archive.ph/newest/<url>` in the browser of the harness, or give the link to the user. |
| oocities (`www.oocities.org`) | A copy of GeoCities from 2009, with directory lists | No key. Change `geocities.com` to `www.oocities.org` in the old address. The copy is not complete, and a page can take 10 seconds. |
| The Geocities Gallery (`geocities.restorativland.org`) | GeoCities sites sorted by neighbourhood, with their sounds | No key. |
| WebCite (`webcitation.org`) | Captures of pages that scholarly articles cited | No new captures, and a CAPTCHA for each old capture: give the link to the user. |
| Arquivo.pt | The Portuguese web archive, with pages from many countries | No key, with a full-text search. |

The Wayback Machine has no full-text search, but Arquivo.pt has one:

```bash
curl -sG -A "generic-research-client/1.0" "https://arquivo.pt/textsearch" --data-urlencode 'q="homestar runner"' --data-urlencode "to=2005" --data-urlencode "maxItems=20"
```

Each item in `response_items` gives the `tstamp`, the `originalURL` and the `linkToArchive` of a capture.
`from` and `to` take a timestamp, or a part of one such as a year.

## Traps

- HTTP 403 from the Wayback Machine for a full site usually means that the site is excluded.
  `lmt wayback` reports it as a service failure with "try again later", but a retry does not help, so go to Common Crawl.
- The Wayback Machine permits about 24 list requests a minute (checked 2026-12).
  `lmt wayback` waits between its requests, but do not run many copies of it at the same time.
- Both archives often give 503 or 504, and the Common Crawl index gave 504 to each query for more than 10 minutes (checked 2026-12).
  Do not record a dead end from a request that failed.
- An empty list is a fact about one exact address and one match type.
  Before a dead end, try the prefix match and the address without its parameters.
- Some sites give an error page with status 200, so read the content before you report a find.
- A page can load its content with a script from another address, so find that address in the HTML and list its captures.
