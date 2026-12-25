# Video sites

This file tells how to search and read YouTube and other video sites with yt-dlp.
It also tells how to recover a video that is deleted, private or on a dead site.

- Start yt-dlp
- Search YouTube
- Read one video
- Comments
- Captions
- Download a video
- When YouTube asks for a sign-in
- Deleted or private: find out first
- Recover a video when you have its ID
- Find the ID of a lost video
- Videos that hold a part of the media
- Other video sites
- Dead video sites

## Start yt-dlp

yt-dlp reads the data of a video, its comments and its captions, and downloads it.
It needs no install, no account and no cookies.

```bash
uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --config-locations "<skill folder>/toolkit/yt-dlp.conf" --skip-download --print "%(id)s | %(title)s | %(channel)s | %(channel_id)s | %(upload_date)s | %(duration_string)s" "https://www.youtube.com/watch?v=<id>"
```

- Keep the three extras.
  Without `deno`, some YouTube formats are missing, and without `curl-cffi`, some sites refuse the request.
- The lines below start with `yt-dlp`, which stands for the full start `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --config-locations "<skill folder>/toolkit/yt-dlp.conf"`.
- The file `toolkit/yt-dlp.conf` holds the options for lost media, each with its reason.
  They set the names in `files/` and the waits, and they prevent an overwrite.
  They also save the data file, the description and the picture next to each download.
  A value in the command line replaces the value of the file, but a new `-o` does not move the captions.
- Send the yt-dlp requests to YouTube one after the other, with this start line.
  The waits of the options file work only inside one command.
  Trap: requests in parallel can bring the question for a sign-in, and YouTube then closes the data of each video.
- Do not run yt-dlp with `-J`, `-j`, `--dump-json` or `--dump-single-json`.
  The user can have a cookies file in the configuration of yt-dlp, and these options then print the cookies into the conversation.
  Read the data of a video with `--print` and the names of fields.
  You can also read the data file `.info.json` that the options file writes, which holds no cookies.
  Before the user publishes a data file, remove its field `url`, which can hold the network address of the user.
- When a site worked before and now fails, run the line one time with `uvx --refresh` in place of `uvx`.
  An old version stops to work within weeks, because the sites change.
- yt-dlp often also reads news sites, broadcasters and pages with an embedded player, so try it on such a page before you use a browser.
  `yt-dlp --list-extractors | grep -i "<name>"` tells if it knows a site, with no request to that site.
- Do not give yt-dlp `--cookies` or `--cookies-from-browser`, also when a message names them.
  A site can ban the account, and the second option reads all cookies of the browser of the user.

## Search YouTube

```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(channel)s | %(duration_string)s" "ytsearch20:lost media commercial 1998"
```

- **The words.**
  Search the title, then the names of the creators, the characters and an exact line of speech.
  Write each one in the original language.
- **The date.**
  Add `before:2010` or `after:2008` to the search words, which YouTube reads.
  yt-dlp has no search by date of its own (checked 2026-12).
  Trap: the results have no date, so read one video to get its date.
- **A channel, a playlist, or the search inside a channel.**
  Give its address:

```bash
yt-dlp --flat-playlist -I 1:50 --print "%(id)s | %(title)s" "https://www.youtube.com/@NASA/search?query=apollo"
```

- `/videos`, `/shorts`, `/streams` and `/playlists` after the channel give its other lists.
- `-I 1:50` gives the first 50 entries, because a large channel takes a long time.

## Read one video

The first command of this file gives the date, the channel and its ID.

- **The channel ID.**
  Record the `channel_id` (`UC...`), because the name of a channel can change and the ID does not.
- **The upload date.**
  It is not the date of the media, but the latest date at which the media can come from.
- **The description.**
  Add `%(description)s` to `--print`.
  It often names the source, for example the tape, the channel and the date of the recording.

## Comments

Comments hold names, dates and places that no page gives.
Read them on the media, on each re-upload, and on each video about it.

```bash
yt-dlp --skip-download --write-comments --extractor-args "youtube:max_comments=200,all,50,10;comment_sort=top" --print-to-file "%(comments.:.{id,parent,author,author_id,text})+j" "files/%(epoch>%Y%m%d)s-youtube-%(id)s-comments.json" "https://www.youtube.com/watch?v=<id>"
```

- **People who had a part.**
  Look for "I worked on this", "I have this on tape" and "my father made this".
  Record the name of the account.
- **Comments that agree.**
  Several people who name the same city, channel or year, and who do not answer each other, are strong evidence.
  Trap: the word of one person is only a lead, and a reply (its `parent` is not `root`) can repeat the error of the comment before it.
- **The time of a comment** is approximate, so do not use it as a date.

## Captions

Read the captions of a video first, because they give the words with their times, and you can search them.

```bash
yt-dlp --skip-download --write-auto-subs --sub-langs "en-orig" --sub-format json3 "https://www.youtube.com/watch?v=<id>"
lmt captions "files/<date>-youtube-<id>.en-orig.json3"
```

- **Automatic captions.**
  `<language>-orig` is the captions in the language of the speaker.
  Another automatic language is a translation, which YouTube refuses with 429 (checked 2026-12).
  Trap: they spell names incorrectly, so search also for words that sound the same.
- **Captions that a person made.**
  When there is no `-orig` file, use `--write-subs --sub-langs "en"` in place of the two options.
  The file then ends with `.en.json3`.
- **The format.**
  Use `json3`, because the `vtt` file of automatic captions has each line two times.
- **No captions.**
  Get a transcript from `lmt transcribe` with the address of the video and `--end`.
  It needs no YouTube account.

## Download a video

Download a video that matters on the day that you find it, because it can go away.
To examine a video, a copy with 480 lines is sufficient:

```bash
yt-dlp -S "res:480" -f "b[ext=mp4]/b" "https://www.dailymotion.com/video/x8vqf5a"
```

- **Only the sound**, for a transcript or for samples.
  This line gets the smallest file with only the sound, or the smallest copy of the video when the site has no such file (checked 2026-12):

  ```bash
  yt-dlp -f "ba/b" -S "+size,+br" "https://www.youtube.com/watch?v=<id>"
  ```

  It also reads an item of the Internet Archive, with the address `https://archive.org/details/<identifier>`.

- **The best copy.**
  Keep it for a video that can be the lost media, because this copy can become the only one.
  Remove `-S` and `-f`, and add `--ffmpeg-location` with the path of ffmpeg, which joins the picture and the sound.
  The Python package `imageio-ffmpeg` gives this path.

- **A part of a long recording.**
  Add `--download-sections "*1:10:00-1:15:00"`, which also needs ffmpeg.
  Trap: the cut starts and ends at key pictures, so take some seconds more on each side.

- **A list of videos.**
  yt-dlp waits 10 to 20 seconds before each file to prevent a block.
  The picture and the sound can be two files.

- **"Has already been downloaded"** means that yt-dlp saved nothing new.
  Trap: two sites can use one name for a media file, such as `video.mp4`.
  So give your own name with `-o` for the address of a media file.

- **An address with `&list=`** gives the full playlist, and `--no-playlist` gives only its one video.

- **An error about a fragment** can mean that a part of the video is missing on the server.
  Try again later first.
  When the video has no other copy, add `--skip-unavailable-fragments` to keep the other parts.
  Record that the copy is not complete.

## When YouTube asks for a sign-in

YouTube can answer "Sign in to confirm you're not a bot" (checked 2026-12).
The cause is the network address or many requests in a short time, and not the video.
So this message does not tell that the video is gone.

1. Stop the requests for single videos.
   Continue with the search and the lists of channels, because they can still work.

2. Tell the user that YouTube probably does not trust the network address.
   This is typical for a VPN or a hosting address.
   The user can try with no VPN.

3. Give a public video directly to `lmt ask` or `lmt transcribe`, because the model service reads YouTube with no account.
   The list of a search gives the length, which a transcript needs.

4. Do the other steps of the work first, because the block can last some hours.
   Then try one video again.
   If it fails, open the page in the harness browser, or with `lmt browser` when the harness has none.
   If this fails too, give the user the link, and ask for the date, the description or a download.

5. Tell the user about the cookies file of yt-dlp only for a download, comments or data that need yt-dlp itself.
   Only the user sets this file:
   - Use a second Google account and never the main one.
     YouTube can close the Google account when a program uses it.
     With no cookies, no account is in danger.
   - Export only the cookies of `youtube.com`, because an export can also hold the sign-ins of all sites.
     The steps are at `https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies`.
   - Put the line `--cookies "<file>"` in `~/.config/yt-dlp/config` on Linux and macOS, or in `%APPDATA%\yt-dlp\config` on Windows.
     Keep the quotation marks, because a Windows path loses its `\` without them.
   - When the message comes back, export the cookies again, because they become invalid.
   - Remove the line when a yt-dlp command with `--no-cookies` reads a video again.

   Do not ask for the cookies in the conversation.
   Do not read or print the cookies file, because it is a sign-in of the user.
   While the file is set, read only the videos that you need.
   Many requests put the account in danger, also with the waits of the options file.

## Deleted or private: find out first

The page of the video tells what happened (checked 2026-12).
When you have the ID, look also in the archives in each case.
They can hold a private or removed video.

| Message | What it means | Next step |
| --- | --- | --- |
| "Private video" | The file still exists, and its owner hid it. | Find the owner in an archived page, and ask for access. This is a better lead than a deleted video. |
| "This video is unavailable" or "removed by the uploader" | The file is gone from YouTube, or the ID is wrong. | Recover it from an archive. |
| "Account terminated" | The full channel is gone. | Recover it from an archive, and search for re-uploads of the channel. |
| "Confirm your age" or "members-only" | The video exists, and needs an account. | Give the user the link. |
| "Not available in your country" | The video exists. | Ask a person in another country, or look for another upload. |

## Recover a video when you have its ID

The ID is the 11 characters after `v=`.

1. **The finder** searches about ten archives with one request (checked 2026-12):

   ```bash
   curl -s -A "lost-media-toolkit" "https://findyoutubevideo.thetechrobo.ca/api/v5/<id>"
   ```

   - In `keys`, each archive has `archived`, `metaonly` (only the title and the like), `available`, with the addresses, and `note`.
     Read the `note`: some archives only take requests from a person, so give that address to the user.
   - Trap: an archive with an `error` did not answer, so that is not a "no".
     Ask again later, or look at that archive yourself.

2. **The video file in the Wayback Machine**: a result with the type `video/...` is the file itself.
   Get it with the year of its capture:

   ```bash
   lmt archive list "http://wayback-fakeurl.archive.org/yt/<id>" --in wayback
   lmt archive get "http://wayback-fakeurl.archive.org/yt/<id>" --in wayback --at 2011
   ```

3. **The page in a web archive**: `lmt archive list "youtube.com/watch?v=<id>" --match prefix --status 200`.
   Old links have more after the ID, such as `&feature=related`, and `--match prefix` also finds their copies.
   The page gives the title, the channel, the date and the description, also when no file exists.

4. **The ID in the web search**: search it with quotation marks.
   Forum posts and blogs often hold the ID with a comment about the content.

5. **The annotations**: the collection `https://archive.org/details/youtubeannotations` holds the notes and links that a creator put on a video before 2019.
   Use it for an interactive video, or for the links between the videos of a deleted series.
   The number of the item is the place of the first character of the ID in the row `A-Z`, `a-z`, `0-9`, `-`, `_`.
   The row starts at 00, so `A` is 00, `a` is 26, `0` is 52 and `_` is 63.
   For the ID `dQAAVT53KcA`, the item is 29:

   ```bash
   curl -sL -A "lost-media-toolkit" "https://archive.org/download/youtubeannotations_29/dQ.tar/dQA%2FdQAAVT53KcA.xml" | grep -oE '<TEXT>[^<]*|value="[^"]*'
   ```

   - The tar file has the first two characters of the ID as its name, and the folder has the first three.
   - For an ID that starts with `-`, use the item `youtubeannotations_64`.
     Write `A` in place of that `-` in the three names.
   - Trap: the answer has the status 503 also when it holds the notes (checked 2026-12), so read the text.
     An answer with "failed with exit status" and no `<annotation` means that the collection has no notes for the ID.

6. **A copy on the Internet Archive**: open `https://archive.org/details/youtube-<id>`.
   When you have only a title, search the identifiers that start with `youtube-`:

   ```bash
   uvx --from internetarchive ia search 'identifier:youtube-* AND mediatype:movies AND title:(<words>)' -f title -p rows:100 -p page:1
   ```

7. **Re-uploads**: search the exact title on YouTube and on the sites in "Other video sites".

The directories have lists of tools for deleted videos, which name more finders.

## Find the ID of a lost video

- **The channel in Filmot.**
  Give the user the link `https://filmot.com/channel/<channel_id>`.
  It lists videos of a channel with their titles, dates and IDs, also private and deleted ones, and its search also finds words in captions.
  An archived page of the channel or of one of its videos holds the `channel_id`.
  Trap: the site shows a captcha to a script, so the user opens it (checked 2026-12).

- **Archived pages of the channel.**
  List them with `lmt archive list "youtube.com/user/<name>" --match prefix`, and also under `/channel/<channel_id>` and `/@<handle>`.

- **The favourites of other people.**
  Old pages of friends, fans and commenters can show the lost video in their favourites, with its title and its ID.
  Search for `watch?v=` in the links that `lmt text <HTML file>` gives.
  Such pages are mostly from 2007 and the years after it.

  ```bash
  lmt archive get "youtube.com/profile_favorites?user=<name>"
  ```

- **Archived search pages of YouTube.**
  The Wayback Machine holds some result pages, with the titles and IDs of that day.
  Try one or two words, and write a space as `+` and also as `%20`.
  The archive holds only the searches that somebody saved.

  ```bash
  lmt archive list "youtube.com/results?search_query=commercial" --match prefix --status 200 --collapse urlkey
  ```

- **Playlists of fans.**
  When a known channel goes away, its fans often upload its videos again in one playlist or channel.
  Search for `"<channel>" reupload` and `"<channel>" archive`, and read the description, which can list the videos that are still missing.

- **Datasets of YouTube metadata.**
  Researchers and archivists published large lists of titles and IDs.
  Search for "YouTube metadata dataset" together with the year, then look for the title in the list.

- **A playlist with deleted videos.**
  Open `https://quiteaplaylist.com` in a browser.
  The site looks for the titles of the deleted videos in a playlist.
  For the playlists of the user's own account, `https://www.recovermy.video` does the same for YouTube and Dailymotion.
  Trap: the second site needs a free account and access to the channel of the user (checked 2026-12).

## Videos that hold a part of the media

- **Recordings by visitors.**
  For a ride, a shop, a show or an exhibition, families filmed the place and did not know what they recorded.
  Their titles do not use the words of a collector, so search for the place and the year with "trip", "visit" or "vacation".
- **Recordings of trade shows.**
  Use them as evidence of a cancelled game or product.
  A booth can show it for some seconds in a long recording of the show floor.
  Search by show and year, for example "CES 1994", "E3 1996" or "ECTS".
  Search on YouTube and on the Internet Archive, and look at the frames.
  For the items of the Internet Archive, use `lmt sheet`.
  Trap: the title of the recording does not name the game or the product.

```bash
uvx --from internetarchive ia search 'mediatype:movies AND title:(CES AND 1994)' -f title -p rows:50 -p page:1
```

- **Other videos of the same creator.**
  A lost song or clip can be the intro, the background or a sample in another video.
- **Videos about the media.**
  A documentary or a list video often shows the media and names its sources.
  Read its captions, its description and its comments.

## Other video sites

A video that YouTube removed can still be on another site.
Search the title in the original language with `lmt search '"<title>"' --not-site youtube.com --kind videos`.
Without `--not-site youtube.com`, almost all of the results are from YouTube.

Select the indexes of this table that fit the media.
In a web address, write the words in URL form.
Read each result with yt-dlp.

| Index | Address | Answer | Trap | Checked |
| --- | --- | --- | --- | --- |
| YouTube | `ytsearch20:<words>`, for yt-dlp | IDs with the title, the channel and the length | The list has no dates. | 2026-12-23 |
| Dailymotion: French and other television, and videos that YouTube removed | `https://api.dailymotion.com/videos?search=<words>&fields=id,title,created_time,duration,owner.screenname,url&limit=20` | JSON, with the address of each video. `&sort=old` gives the oldest uploads first. | A `created_time` from before 2005 is older than the site, so it is not the date of the upload. | 2026-12-23 |
| Odysee: copies of YouTube channels, and tapes | `https://lighthouse.odysee.tv/search?s=<words>&size=20&from=0&include=channel,title,duration,release_time&mediaType=video` | JSON. The page of a video is `https://odysee.com/<name>:<claimId>`. | Later results have no relation to the words. | 2026-12-23 |
| Sepia Search: all PeerTube servers, with uploads of tapes on small independent sites | `https://sepiasearch.org/api/v1/search/videos?search=<words>&count=5` | JSON, with the total. `&start=5` gives the next results. | The entries are long, so a larger `count` can cut the answer in a fetch tool. | 2026-12-23 |
| Bilibili, China: also Japanese and other media that YouTube or Niconico deleted | `https://search.bilibili.com/all?keyword=<words>` | HTML, with about 40 videos and their IDs (`BV...`) | It redirects a script to `/zh-Hans/all`. Its API can refuse with 412. | 2026-12-23 |
| Niconico, Japan: old clips, commercials and anime openings from 2007 on | `https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search?q=<words>&targets=title,description,tags&fields=contentId,title,startTime&_sort=%2BstartTime&_limit=20&_context=lost-media-search` | JSON, with the total and the oldest uploads first. The page of a video is `https://www.nicovideo.jp/watch/<contentId>`. | The prefix `nicosearch` of yt-dlp gives 0 results and no error. | 2026-12-23 |
| AcFun, China | `https://www.acfun.cn/search?keyword=<words>` | HTML, with links in the form `/v/ac<number>` | The results are in a script, so read the source of the page. A fetch tool that gives only the text shows none. | 2026-12-23 |
| iQIYI, China: films and series, and short videos | `https://mesh.if.iqiyi.com/portal/lw/search/homePageV3?key=<words>&pageNum=1&pageSize=25` | JSON, with titles and addresses | Some addresses lead to another site. | 2026-12-23 |
| MediathekViewWeb, Germany, Austria and Switzerland: the public broadcasters | `https://mediathekviewweb.de/feed?query=<words>` | RSS, with the address of each video file | It has only programmes that are online now. | 2026-12-23 |
| INA, France: television and radio | `https://www.ina.fr/recherche?q=<words>` | HTML, with a count and the first articles | The page shows only some of the results, so search also with `site:ina.fr`. | 2026-12-23 |

These sites are not in the table.
Search Vimeo and TikTok with `site:`, and read each page with yt-dlp:

| Site | Use | With yt-dlp (checked 2026-12) |
| --- | --- | --- |
| Internet Archive | Films, television recordings and copies of YouTube videos. The `ia` command searches it. | Works |
| Vimeo | Reels, short films and music videos | Can refuse with 403 |
| TikTok | Parts of old tapes: search `site:tiktok.com` with the title | Some posts refuse the network address |

The file for the region has more video sites of one country, such as Youku, VK Video, Rutube, OK.ru and Aparat.

- **Vimeo, Bilibili and TikTok** refuse many VPN and hosting addresses, so tell this fact to a user with a VPN.
  Trap: a refusal of this kind tells nothing about the video.
- **Another site** that yt-dlp cannot search: use the built-in web search with `site:` and the title.
- **A streaming service of another country.**
  A film or a series that is lost at home can be on a service in another country.
  Search each country that dubbed or showed it, for example `https://www.justwatch.com/uk/search?q=<title>` or `https://www.justwatch.com/fr/recherche?q=<title>` (checked 2026-12).
  Trap: a service shows its list by country, so tell the user that the title is possibly not visible at home.

## Dead video sites

A video of a closed site can still be in the Wayback Machine, because Archive Team saved many of these sites before they closed.

1. Find the old address of the video in a forum post, a blog with the embedded player, or a wiki.
2. List its captures with the address form of the table: `lmt archive list "<address>" --match prefix`.
3. Read the capture for the title, the uploader and the date, and for the address of the media file.
   List the captures of that address too, because the archive can have the page and not the file.

| Site | Old address of a video, a user or a show |
| --- | --- |
| Google Video | `video.google.com/videoplay?docid=<number>` |
| Vidme | `vid.me/<id>` |
| Vine | `vine.co/v/<id>`, and `archive.vine.co/posts/<id>.json`, where `videoUrl` is the address of the file |
| Viddler | `viddler.com/v/<id>` |
| Qwiki | `qwiki.com/v/<id>` |
| Ptch | `ptch.com/<user>` |
| Plays.tv (game recordings) | `plays.tv/video/<id>` and `plays.tv/u/<user>` |
| GameTrailers | `gametrailers.com/video/<name>/<number>` |
| LiveLeak | `liveleak.com/view?i=<id>` and `liveleak.com/view?t=<id>` |
| Yahoo Video | `video.yahoo.com/watch/<number>/<number>` |
| Stage6 | `stage6.divx.com/user/<user>/videos/` |
| Sina Video (Chinese, also the files of old AcFun and Bilibili videos) | `video.sina.com.cn/v/b/<number>-<number>.html` |

- **The titles of Stage6 and Yahoo Video.**
  The Internet Archive has a collection for each of the two sites, and you can search its titles.
- **A large host.**
  List the exact address, one user or one show, and not the full host.
- **Justin.tv, Periscope and V Live (Korean music stars, `vlive.tv/video/<number>`).**
  The Wayback Machine excludes these sites (checked 2026-12).
  So search for their pages in Common Crawl and for re-uploads.
  For the address of a Justin.tv video, `https://archive.fart.website/archiveteam/justintv-index/html/` tells if Archive Team saved the file, which proves that the video existed.

### Blip.tv

An index of the saved files gives the file names of a show.
The file of the index has the first letter of the show as its name, or `0` for a digit:

```bash
curl -s -A "lost-media-toolkit" https://thazman.github.io/bliptv-index/jsdata/channel/s.json | jq -r 'to_entries[] | select(.key | test("smosh")) | "\(.key)-\(.value[])"'
```

- Write the show in lower case and with no spaces.
- Put each result after `blip.tv/file/get/`, for example `lmt archive list "blip.tv/file/get/smosh-smoshaprilfools391.flv"`.
  List also the pages of the show: `lmt archive list "blip.tv/<show>/" --match prefix --collapse urlkey`.
- Trap: a result of the index is not proof that the file survives, because the capture can have the status 410.
  A capture with the status 302 leads to the file at `<host>.blip.tv/<number>/<file name>`, so list that address.

### Veoh

The archived page of a video has no content, but its data file does:

```bash
lmt archive get "veoh.com/watch/getVideo/<id>"
```

- The ID starts with `v`, and it is the last part of the address `veoh.com/watch/<id>`.
- The data file gives the title, the description, the uploader, the length and the address of the file.
  Trap: the capture of the file address can be only a redirect.
- `lmt archive list "veoh.com/users/<name>" --match prefix` lists the pages of an uploader.
