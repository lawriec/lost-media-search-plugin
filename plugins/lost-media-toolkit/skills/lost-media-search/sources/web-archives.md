# Web archives

This file tells how to find and read old copies of a page.
It also tells how to find media in an archived site, pages that no link shows, and dead sites that somebody saved.

- The Wayback Machine and Common Crawl
- Media inside an archived site
- A site that the Wayback Machine excludes
- Archives that list their captures
- National web archives
- Other web archives
- Dead sites that somebody saved
- Pages that no link shows
- Files from an archive
- Traps

Start with `lmt archive`, which asks the Wayback Machine and Common Crawl together.
Then use the other archives, because each one can hold pages that the others do not have.

## The Wayback Machine and Common Crawl

The Wayback Machine has the most captures (copies of a page at one time).
Common Crawl is a second archive, with crawls from 2008 on.
It has many sites that the Wayback Machine excludes, but only sites that let its crawler in.

### List the captures

Start with the list of captures, and not with one copy.

- **One page.**
  `lmt archive list "<address>"` gives the date, the status and the archive of each capture.
- **All archived addresses of a folder or a site.**
  Use `--match`, and add `--collapse urlkey`, because without it one busy page fills the list.
  Read all of the file that the command writes, because the useful address is often far down the list.
  Trap: a list of a large folder, or a filter for a full site, can take two minutes.
  Make the prefix as narrow as you can.
  Give the command a time limit of some minutes.

```bash
lmt archive list "simonhilton.tv/Directing/Pages/" --match prefix --collapse urlkey
```

- **What each archive covered.**
  Read the state of each archive and the crawls that the command did not read, before you record a dead end.
  When there is more, the result gives the command with `--resume` for the next part.
  With no period, the command reads only one crawl of each year.
  Give `--from` and `--to` for the years when the site was online, and it reads the crawls of these years.
- **A list that starts with error pages.**
  Add `--status 200`, for example for a web directory with many broken links.
- **Files of one type.**
  Add `--ext`, for example `mov,mp4,flv`, because the type of a capture can be wrong.
  For addresses with no extension, use `--mime`, for example `video/quicktime`, `audio/mpeg` or `application/x-shockwave-flash`.
  Trap: on a very large host, such as a video site, this can give no answer.
  Use the exact address of the file, or a narrow folder.
- **A word in the address.**
  `--word "<text>"` finds a title or a name in the addresses of a folder or a site.
- **Pages in one language.**
  Add `--in commoncrawl --language jpn` with the code of the language, which only crawls from 2018-34 on have.
- **The feed of a site or a blog.**
  A feed can hold the full text of a page that is deleted and that has no capture.
  List `<site>/feed/`, `<site>/?feed=rss2` and `<site>/rss.xml` with `--collapse digest`, and read each capture.
- **An old web directory.**
  People sorted links to fan sites by subject, so its categories give addresses of dead sites that no search shows.
  List a narrow category of DMOZ, then read its captures of different years.
  `dir.yahoo.com` is a second directory of this kind.

```bash
lmt archive list "dmoz.org/Arts/Television/Commercials/" --match prefix --collapse urlkey --status 200
```

### Learn what a site had

Use this for a site that you do not know, before you read its pages.

1. Count its captures with `lmt archive summary "<host>"`.
   The folders, the file extensions and the years show where the media can be.
   Trap: with no period, the years of Common Crawl are a sample, because the command reads one crawl of each year.
   When the result gives a command with `--resume`, run it, and it adds the counts of the next part.
2. Give a folder as the address to see its next level, such as `lmt archive summary "<host>/video/"`.
   Do the same when Common Crawl gives the reason `too_large` for the site.
3. List the addresses of the best folder with `--match prefix --collapse urlkey`.
4. For a site that is online, read `<site>/sitemap.xml`, and search the web with `site:<host>`.
   Trap: these show only what the site has now.

### Read a capture

`lmt archive get "<address>" --at 2016 --text` gets the capture nearest to that date, and also writes the text of the page.

- **The HTML.**
  Read the HTML, and not only the text.
  The addresses of images, sounds, videos and players are only in the HTML.
  `lmt text <HTML file>` lists each link of the page, with its text and its address.
- **A page with frames.**
  Many pages of about 1996 to 2005 have no text of their own, but only the addresses of their frames.
  `lmt text <HTML file>` gives these addresses, and `lmt archive get` gets each one.
- **The date.**
  The nearest capture can be years away, so read the `warnings`.
- **An incomplete capture.**
  The archive saved each image and each player at its own time, or not at all.
  It can still be the best copy that exists, so record what it holds.
  Record a capture with `truncated` as a part of the file.
- **Each changed version of a page.**
  An old capture can hold a link, a credit or a video that a later capture does not have.
  `lmt archive changes "<address>"` compares versions of the page, and gives the links and the text that came and went.
  It compares 12 versions, so give the period of the longest gap for the versions between them.
  Do this also for each index page or link page of a dead site.
- **A new owner.**
  A domain can have a new owner after the old site died.
  Find the date of the change, because the captures after it are of a different site.
- **A redirect.**
  A redirect capture can lead to the page that you want at a different address, so list the captures of that address next.
  Trap: when the target has no capture, the result is empty, and a warning names the target.
  Search for that address before you record a dead end.
- **A link with no capture.**
  A file such as an `exe`, `mp3` or `zip` often has no capture, but it can still be on the live site.
  Test its original address with the line below.
  Status 200 with a correct `content-type` and `content-length` means that the file is there.
  Trap: a 404 is a dead end for the live site only, so look for the same file name in the archives.

```bash
curl -sIL -A "lost-media-toolkit" "<address of the file>"
```

## Media inside an archived site

Studios, production companies and directors put demo clips, pilots and show reels on their own sites.
These clips are often not on public video sites.

1. Find the company that made the media, from the credits, a trade article or a crew show reel.
2. List all addresses of its site with `--match host --collapse urlkey`.
3. List its media files by extension, because the MIME type of a capture can be wrong (an `.m4v` as `text/plain`):

```bash
lmt archive list "<host>" --match host --collapse urlkey --ext mov,mp4,m4v,flv,f4v,wmv,asf,avi,mpg,rm,ram,mp3,wav,swf,dcr,dir
```

4. Read the pages "work", "portfolio", "projects", "reel" or "clients", and the page of the title.
   Search their HTML for the same extensions, and for `<iframe`, `<embed`, `<object` and `<param`.
5. List the captures of each media address, also when it is on a different host.
   When one has no capture, test the live address.

- **A small file.**
  The `record_size` of a capture is about the size of the file, so a capture of some hundred bytes is usually not the file.
  Trap: a capture of the type `warc/revisit` is also that small, but `lmt archive get` writes the full file.
- **A playlist file.**
  A small `.ram`, `.asx`, `.m3u` or `.smil` file is text that holds the address of the real stream.
- **An embedded Vimeo player.**
  Studios put private clips on Vimeo for their clients, and the player can still work when the page of the video is not public.
  Look in the HTML for `player.vimeo.com/video/<id>`, or for the old form `vimeo.com/moogaloop.swf?clip_id=<id>`.
  The player refuses a script (HTTP 401, checked 2026-12), so use a browser.
  `https://vimeo.com/api/oembed.json?url=<video address>` gives the title and the owner of a video that other sites can embed.
  Trap: `vimeo.com` gives a script a captcha (checked 2026-12), so give the page of the video to the user.

## A site that the Wayback Machine excludes

A site owner can ask the Internet Archive to hide all captures.
Then `lmt archive` gives the state `excluded` for the Wayback Machine, and still asks Common Crawl.
Use these routes in this order:

1. Collect exact addresses of the site from search results, wikis, forum posts and pages that link to it.
2. Search each address with `lmt archive list "<address>" --in commoncrawl`, for the years when the site was online.
   To find more addresses, use `lmt archive summary "<host>" --in commoncrawl`, and then list its folders.
3. Ask each archive of the next section for its captures of the address.
4. For single pages, look also in `https://ghostarchive.org/`.
   It gave HTTP 522 in 2026-12, so try it later.

The page `List of websites excluded from the Wayback Machine` of the Archive Team wiki names the known sites.
Its sub-pages `/Partial exclusions`, `/Time exclusions` and `/Former exclusions` give hidden folders, hidden years and sites that came back.

## Archives that list their captures

Put the full address of the lost page after the address of the list.

| Archive | Address of the list | How to open a capture (checked 2026-12) |
| --- | --- | --- |
| Archive-It: sites that libraries, universities and stations selected | `https://wayback.archive-it.org/all/timemap/link/<address>` | Open the address in the list. |
| UK Web Archive: sites captured before 2022-12 | `https://www.webarchive.org.uk/wayback/archive/timemap/link/<address>` | Most captures give HTTP 451: the user reads them in a reading room of a legal deposit library. |
| UK Government Web Archive | `https://webarchive.nationalarchives.gov.uk/ukgwa/timemap/link/<address>` | Open the address in the list. |
| Arquivo.pt: Portugal, and pages from many countries | `https://arquivo.pt/wayback/timemap/link/<address>` | Open `https://arquivo.pt/noFrame/replay/<timestamp>id_/<address>`. |
| Library and Archives Canada | `https://webarchiveweb.wayback.bac-lac.canada.ca/web/timemap/link/<address>` | Open the address in the list. |
| BAnQ: Québec | `https://waext.banq.qc.ca/wayback/timemap/link/<address>` | It can give a script a challenge page with status 200: then try later, or give the user the address, which downloads the list. |
| archive.today: single pages that people saved, often social posts and news | `http://archive.today/timemap/<address>` | A captcha for a script: give the user `https://archive.ph/newest/<address>`, which opens the newest copy. |

```bash
curl -sL -m 120 -A "lost-media-toolkit" "https://wayback.archive-it.org/all/timemap/link/http://tvseriesfinale.com/" | grep 'rel="[a-z ]*memento"'
```

- Each line gives the address and the date of one capture.
- For the original HTML, put `id_` after the timestamp in the address of the capture.
  When the address has `mp_` there, put `id_` in its place.
  Save it to a file, and read it with `lmt text <HTML file>`.
- Trap: an answer that is an HTML page is a refusal, and not an empty list.
- Trap: the front page of a large site can give a list of 50 MB or more, so ask for the exact page.
- **More archives with such a list**: `https://raw.githubusercontent.com/oduwsdl/MemGator/master/docs/archives.json` gives the address `timemap` of each.
  Trap: many refuse a script, such as those of Iceland, Australia, Scotland, Israel and the Library of Congress (checked 2026-12).
  Those five also gave a browser a check for a person, so give the user the address.

**A full-text search** finds a page when you do not know its address.
The Wayback Machine has none, but Arquivo.pt has one, also for pages that are not Portuguese:

```bash
curl -sG -A "lost-media-toolkit" "https://arquivo.pt/textsearch" --data-urlencode 'q="homestar runner"' --data-urlencode "to=2005" --data-urlencode "maxItems=20"
```

- Each item in `response_items` gives the `tstamp` and the `originalURL` of a capture.
- Open its `linkToNoFrame` for the page, or its `linkToExtractedText` for the text only.
  Give its `linkToArchive` to the user.
- `from` and `to` take a timestamp, or a part of one such as a year.
- Wait 5 s between requests.

## National web archives

Use the archive of the country of the site.
Each address answers a script, if its row does not say something else (checked 2026-12).

| Country | Archive | Access |
| --- | --- | --- |
| Catalonia | `https://padicat.cat/` | Open copies, with a search by address or word |
| Slovenia | `https://arhiv.nuk.uni-lj.si/` | Open copies, with a search by domain, by subject and in the text |
| Estonia | `https://veebiarhiiv.digar.ee/` | Open copies only for public bodies and for sites that gave permission |
| Iceland | `https://vefsafn.is/` | Open copies, but its list of captures gives a script and a browser a check for a person: give the user the link |
| Austria | `https://webarchiv.onb.ac.at/` | A search by address and in the text; the copies are in the reading rooms |
| Switzerland | `https://www.e-helvetica.nb.admin.ch/` | A search that needs a browser; the copies are in the reading rooms |
| Norway | `https://www.nb.no/samlingen/nettarkivet/` | Sites under `.no`; ask the library for access |
| United States, federal | `https://eotarchive.org/` | Government sites at the end of each presidency |

- **Another country**: `List of web archiving initiatives` on Wikipedia.
  Its table "Access methods" tells which archives have a full-text search and which are open.
  Trap: the page is partly out of date.
- **A copy that opens only in a reading room** still proves that the page existed.
  Give the user the address, the date and the library.

## Other web archives

| Archive | What it holds | Access (checked 2026-12) |
| --- | --- | --- |
| oocities (`https://www.oocities.org/`) | A copy of GeoCities from 2009, with directory lists | Answers a script. Change `geocities.com` to `www.oocities.org` in the old address. The copy is not complete. |
| The Geocities Gallery (`https://geocities.restorativland.org/`) | GeoCities sites sorted by neighbourhood, with their sounds | Answers a script. |
| Ghostarchive (`https://ghostarchive.org/`) | Copies of single pages and of YouTube videos, with playback | HTTP 522 on 2026-12-21 and 2026-12-22: try again later. |
| WebCite (`https://www.webcitation.org/`) | Captures of pages that scholarly articles cited | No new captures, and a captcha for each old capture: give the link to the user. |

- **Perma.cc**: pages that courts, law journals and scholars cited.
  Its captures are items of the Internet Archive, and the description of each item holds the original address.
  Search them by a word of the title, or by the host of the page.
  Each item has a public `.warc.gz` file.

```bash
uvx --from internetarchive ia search 'identifier:perma_cc_* AND description:(torrentfreak.com)' -f title -f description
```

- **Collections of Archive-It**: sites that a library, a university or a station selected on one subject.
  Find a collection by its title.
  The number in the identifier is the number of the collection.
  Open `https://archive-it.org/collections/<number>`, which has a search in the text of the captures.

```bash
uvx --from internetarchive ia search 'identifier:ArchiveIt-Collection-* AND title:(television OR radio OR film)' -f title
```

## Dead sites that somebody saved

The volunteers of Archive Team save sites before they close, and their wiki tells what they saved.
This line gets a full page of the wiki:

```bash
lmt wiki page wiki.archiveteam.org "Warrior projects"
```

- **Did they save the site?**
  The page `Warrior projects` gives the dates, the result and the archive item of each project.
- **The address patterns of a dead site.**
  Read the page of the site itself, such as `TestFlight`.
  Its section "Site structure" gives the form of the addresses of pages, files and the API, so you can build an exact address for `lmt archive`.
- **A site that closes soon, or closed in a known month**: the page `Deathwatch`.
  Save the pages that you need before the date, as the file about preservation and copyright tells.
- **All collections of Archive Team**: search the Internet Archive for a word of the site, as below.
  Then list the old address of the page with `lmt archive list`.

```bash
uvx --from internetarchive ia search 'collection:archiveteam AND mediatype:collection AND title:(mochimedia)' -f title
```

- **More open indexes of web captures**: the heading "Public Data" of `https://raw.githubusercontent.com/iipc/awesome-web-archiving/main/README.md`.

## Pages that no link shows

A search engine does not show a page with no link to it, but the page can still be on the server.
So learn the pattern of the addresses on a site, and type the address of the page that you expect.

1. Find the addresses of known content of the same kind on the site, with a prefix list of the archive.
2. Find the pattern.
   It can be a number in sequence, a date, a code of the title, or a name in a fixed form.
   For example, `dRADIOHEAD_LD.html` and `dBEATLES_WYWY.html` show the pattern `d<ARTIST>_<initials of the title>.html`.
3. Make the address of the content that you want.
   Try the forms with other capitals, and with `_` or `-`.
4. Test each address on the live site with the `curl -sIL` line above.
   Then test it with `lmt archive list`.

- Send few requests, with a pause between them, because many fast requests to a small site look like an attack.
- Record each address that you tried, also each 404, so that a later searcher does not try it again.

## Files from an archive

- **A file with a wrong type or no extension.**
  `ffmpeg -i` names the format of a video, a sound or a picture from its content.
  The file about audio and video gives the line.
  Trap: ffmpeg can believe a wrong extension, and an error page with the name `.jpg` or `.mp3` then looks like media.
  Use a copy with no extension: for a web page, ffmpeg then says "Invalid data found".
  An incomplete MP4 file gives the same message, so read the first bytes before you reject a file.
  With the message "low score", the format is only a guess.
- **A WARC or WACZ file.**
  It holds a saved site.
  The user opens it in the browser with `https://replayweb.page/`, and looks through the site.

## Traps

- **An archive that does not answer.**
  The Wayback Machine often gives 503 or 504, or closes the connection, for ten minutes or more (checked 2026-12).
  Do not record a dead end from a request that failed.
- **An empty list** is a fact about one exact address and one match type.
  Before a dead end, try the prefix match and the address without its parameters.
- **An error page with status 200.**
  Read the content before you report a find.
- **A page that loads its content with a script.**
  Find the address of that content in the HTML, and list its captures.
