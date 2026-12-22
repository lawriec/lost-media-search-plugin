# Video sites

This file tells how to search and read YouTube and other video sites with yt-dlp.
It also tells how to recover a video that is deleted or private.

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

## Start yt-dlp

yt-dlp reads the data of a video, its comments and its captions, and downloads it.
It needs no install, no account and no cookies.

```bash
uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --config-locations "<skill folder>/toolkit/yt-dlp.conf" --skip-download --print "%(id)s | %(title)s | %(channel)s | %(channel_id)s | %(upload_date)s | %(duration_string)s" "https://www.youtube.com/watch?v=<id>"
```

- Keep the three extras.
  Without `deno`, some YouTube formats are missing, and without `curl-cffi`, some sites refuse the request.
- The lines below start with `yt-dlp`, which stands for the full start `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --config-locations "<skill folder>/toolkit/yt-dlp.conf"`.
- The file `toolkit/yt-dlp.conf` holds the options for lost media, each with its reason: the names in `files/`, the data file, the description and the picture next to each download, the waits, and no overwrite.
  A value in the command line replaces the value of the file, but a new `-o` does not move the captions.
- Do not save the output of `-J` or `-j`, because it can hold the cookies of the user.
  Use the data file `.info.json`, or `--print` with the names of fields.
  Before the user publishes a data file, remove its field `url`, which can hold the network address of the user.
- yt-dlp has many more options than this file shows, so look for one before you write a script.
  `yt-dlp --help` lists them, for example with `| grep -i -A 3 "thumbnail"`.
- When a site worked before and now fails, run the line one time with `uvx --refresh` in place of `uvx`.
  An old version stops to work within weeks, because the sites change.
- yt-dlp often also reads news sites, broadcasters and pages with an embedded player, so try it on such a page before you use a browser.
- Do not give yt-dlp `--cookies` or `--cookies-from-browser`, also when a message names them.
  A site can ban the account, and the second option reads all cookies of the browser of the user.

## Search YouTube

```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(channel)s | %(duration_string)s" "ytsearch20:lost media commercial 1998"
```

- Search the title, then the names of the creators, the characters and an exact line of speech, each in the original language.
- The results of a search have no date.
  Read one video to get its date.
- To limit the date, add `before:2010` or `after:2008` to the search words, which YouTube reads.
  yt-dlp has no search by date of its own (checked 2026-12).

To list a channel, a playlist, or the search inside a channel, give its address:

```bash
yt-dlp --flat-playlist -I 1:50 --print "%(id)s | %(title)s" "https://www.youtube.com/@NASA/search?query=apollo"
```

- `/videos`, `/shorts`, `/streams` and `/playlists` after the channel give its other lists.
- `-I 1:50` gives the first 50 entries, because a large channel takes a long time.

## Read one video

The first command of this file gives the date, the channel and its ID.
Record the `channel_id` (`UC...`), because the name of a channel can change and the ID does not.

- The upload date is not the date of the media.
  It is the latest date at which the media can come from.
- The description often names the source, for example the tape, the channel and the date of the recording.
  Add `%(description)s` to `--print` to read it.

## Comments

Comments hold names, dates and places that no page gives.

```bash
yt-dlp --skip-download --write-comments --extractor-args "youtube:max_comments=200,all,50,10;comment_sort=top" --print-to-file "%(comments.:.{id,parent,author,author_id,text})+j" "files/%(epoch>%Y%m%d)s-youtube-%(id)s-comments.json" "https://www.youtube.com/watch?v=<id>"
```

- Read the comments on the media, on each re-upload, and on each video about it.
- Several people who name the same city, channel or year, and who do not answer each other, are strong evidence.
  The word of one person is only a lead, and a reply can repeat the error of the comment before it.
  A reply has a `parent` that is not `root`.
- Look for "I worked on this", "I have this on tape" and "my father made this", and record the name of the account.
- The time of a comment is approximate, so do not use it as a date.

## Captions

Read the captions of a video before you pay for an analysis, because they are free and you can search them.

```bash
yt-dlp --skip-download --write-auto-subs --sub-langs "en-orig" --sub-format json3 "https://www.youtube.com/watch?v=<id>"
```

Then change the file to clean text with times:

```bash
lmt captions "files/<date>-youtube-<id>.en-orig.json3"
```

- `<language>-orig` is the automatic captions in the language of the speaker.
  Another automatic language is a translation, which YouTube refuses with 429 (checked 2026-12).
- When there is no such file, ask for the captions that a person made: `--write-subs --sub-langs "en"` in place of the two options.
  The file then ends with `.en.json3`.
- Use `json3`, because the `vtt` file of automatic captions has each line two times.
- Automatic captions spell names incorrectly, so search also for words that sound the same.
- A video with no captions can get a transcript from `lmt transcribe`, which costs money.

## Download a video

Download a video that matters on the day that you find it, because it can go away.
To examine a video, a copy with 480 lines is sufficient:

```bash
yt-dlp -S "res:480" -f "b[ext=mp4]/b" "https://www.dailymotion.com/video/x8vqf5a"
```

- Keep the best copy of a video that can be the lost media, because this copy can become the only one.
  Remove `-S` and `-f`, and add `--ffmpeg-location` with the path of ffmpeg, which joins the picture and the sound.
  The Python package `imageio-ffmpeg` gives this path.
- For a part of a long recording, add `--download-sections "*1:10:00-1:15:00"`, which also needs ffmpeg.
  The cut starts and ends at key pictures, so take some seconds more on each side.
- yt-dlp waits 10 to 20 seconds before each file, because a wait prevents a block.
  The picture and the sound can be two files, so run a list of videos in the background.
- "has already been downloaded" means that yt-dlp saved nothing new.
  For the address of a media file, such as `video.mp4`, give your own name with `-o`, because two sites can use one name.
- An address with `&list=` gives the full playlist, and `--no-playlist` gives only its one video.
- An error about a fragment can mean that a part of the video is missing on the server.
  Try again later first.
  To keep the other parts of a video that has no other copy, add `--skip-unavailable-fragments`, and record that the copy is not complete.

## When YouTube asks for a sign-in

YouTube can answer "Sign in to confirm you're not a bot" (checked 2026-12).
The cause is the network address or many requests in a short time, and not the video.
So this message does not tell that the video is gone.

1. Stop the requests for single videos, and continue with the search and the lists of channels, because they can still work.

2. Tell the user that YouTube probably does not trust the network address, which is typical for a VPN or a hosting address.
   The user can try with no VPN.

3. Give a public video directly to `lmt ask` or `lmt transcribe`, because the model service reads YouTube with no account.
   With billing on the key, a question about a video costs some cents.
   The list of a search gives the length, which a transcript needs.

4. Try one video again after some hours, and send only one at a time from then on.
   If it fails, open the page in a browser, when the harness has one, or give the user the link, and ask for the date, the description or a download.

5. Only for a download, comments or data that need yt-dlp itself, tell the user about the cookies file of yt-dlp, which only the user sets:
   - Use a second Google account and never the main one, because YouTube can close the Google account when a program uses it.
     With no cookies, no account is in danger.
   - Export only the cookies of `youtube.com`, because an export can also hold the sign-ins of all sites.
     The steps are at `https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies`.
   - Put the line `--cookies "<file>"` in `~/.config/yt-dlp/config` on Linux and macOS, or in `%APPDATA%\yt-dlp\config` on Windows.
     Keep the quotation marks, because a Windows path loses its `\` without them.
   - When the message comes back, export the cookies again, because they become invalid.
   - Remove the line when a yt-dlp command with `--no-cookies` reads a video again.

   Do not ask for the cookies in the conversation, and do not read or print the cookies file, because it is a sign-in of the user.
   While the file is set, read only the videos that you need, because many requests put the account in danger, also with the waits of the options file.

## Deleted or private: find out first

The page of the video tells what happened (checked 2026-12).
When you have the ID, look also in the archives in each case, because they can hold a private or removed video.

| Message | What it means | Next step |
| --- | --- | --- |
| "Private video" | The file still exists, and its owner hid it. | Find the owner in an archived page, and ask for access. |
| "This video is unavailable" or "removed by the uploader" | The file is gone from YouTube, or the ID is wrong. | Recover it from an archive. |
| "Account terminated" | The full channel is gone. | Recover it from an archive, and search for re-uploads of the channel. |
| "Confirm your age" or "members-only" | The video exists, and needs an account. | Give the user the link. |
| "Not available in your country" | The video exists. | Ask a person in another country, or look for another upload. |

A private video is a better lead than a deleted one, because its owner can still give the file.
Write the message as a draft, and let the user send it.

## Recover a video when you have its ID

The ID is the 11 characters after `v=`.

1. Ask the finder, which searches about ten archives with one request (checked 2026-12):

   ```bash
   curl -s -A "lost-media-toolkit" "https://findyoutubevideo.thetechrobo.ca/api/v5/<id>"
   ```

   - In `keys`, each archive has `archived`, `metaonly` (only the title and the like), `available`, with the addresses, and `note`.
     Read the `note`: some archives only take requests from a person, so give that address to the user.
   - An archive with an `error` did not answer, so that is not a "no".
     Ask again later, or look at that archive yourself.

2. List the copies of the video file in the Wayback Machine:

   ```bash
   lmt wayback "http://wayback-fakeurl.archive.org/yt/<id>"
   ```

   - A result with the type `video/...` is the file itself.
     Get it with the year of the capture: `lmt wayback "http://wayback-fakeurl.archive.org/yt/<id>" --get 2011`.

3. List the copies of the page: `lmt wayback "youtube.com/watch?v=<id>" --match prefix --status 200`.
   Old links have more after the ID, such as `&feature=related`, and `--match prefix` also finds their copies.
   The page gives the title, the channel, the date and the description, also when no file exists.

4. Search the ID with quotation marks in the built-in web search.
   Forum posts and blogs often hold the ID with a comment about the content.

5. Search the exact title on YouTube and on the sites in "Other video sites", because people upload a deleted video again.

## Find the ID of a lost video

- **The channel.**
  Give the user the link `https://filmot.com/channel/<channel_id>`.
  Filmot lists videos of a channel with their titles, dates and IDs, also private and deleted ones.
  The site shows a captcha to a script, so the user opens it (checked 2026-12).
  An archived page of the channel or of one of its videos holds the ID, which starts with `UC`.
  The search of Filmot also finds words in captions.

- **Archived pages of the channel.**
  List them with `lmt wayback "youtube.com/user/<name>" --match prefix`, and also under `/channel/<channel_id>` and `/@<handle>`.

- **The favourites of other people.**
  Old pages of friends, fans and commenters can show the lost video in their favourites, with its title and its ID.

  ```bash
  lmt wayback "youtube.com/profile_favorites?user=<name>" --get latest
  ```

  Search the saved HTML for `watch?v=`.
  Such pages are mostly from 2007 and the years after it.

- **Archived search pages of YouTube.**
  The Wayback Machine holds some result pages, with the titles and IDs of that day.

  ```bash
  lmt wayback "youtube.com/results?search_query=commercial" --match prefix --status 200 --collapse urlkey
  ```

  Try one or two words, and write a space as `+` and also as `%20`, because the archive holds only the searches that somebody saved.

- **Playlists of fans.**
  When a known channel goes away, its fans often upload its videos again in one playlist or channel.
  Search for `"<channel>" reupload` and `"<channel>" archive`, and read the description, which can list the videos that are still missing.

- **Datasets of YouTube metadata.**
  Researchers and archivists published large lists of titles and IDs.
  Search for "YouTube metadata dataset" together with the year, then look for the title in the list.

- **A playlist with deleted videos.**
  Give the user the link `https://quiteaplaylist.com` or `https://www.recovermy.video`.
  These sites look for the titles of the deleted videos in a playlist.

## Videos that hold a part of the media

- **Recordings by visitors.**
  For a ride, a shop, a show or an exhibition, families filmed the place and did not know what they recorded.
  Their titles do not use the words of a collector, so search for the place and the year with "trip", "visit" or "vacation".
- **Other videos of the same creator.**
  A lost song or clip can be the intro, the background or a sample in another video.
- **Videos about the media.**
  A documentary or a list video often shows the media and names its sources.
  Read its captions, its description and its comments.

## Other video sites

A video that YouTube removed can still be on another site.
Search the title in the original language with `lmt search "<title>" --category videos`, then read each result with yt-dlp.

| Site | Use | With yt-dlp (checked 2026-12) |
| --- | --- | --- |
| Internet Archive | Films, television recordings and copies of YouTube videos | Works |
| Dailymotion | French and other television, and videos that YouTube removed | A video works, and its search does not |
| VK Video, Rutube | Russian television and films, and dubbed copies | A public video works |
| Niconico | Japanese videos, with comments on the picture | A video works, and its search does not |
| Bilibili | Chinese and Japanese videos, and copies of deleted ones | Can refuse with 412 |
| Vimeo | Reels, short films and music videos | Can refuse with 403 |
| TikTok | Parts of old tapes | Some posts refuse the network address |
| Odysee | Copies of YouTube channels | Works |

- Vimeo, Bilibili and TikTok refuse many VPN and hosting addresses.
  Tell a user with a VPN this fact when a site refuses them.
  A refusal of this kind tells nothing about the video, so open it in a browser, when the harness has one, or give the link to the user.
- Dailymotion and Niconico have an official search API that needs no key, for example: `curl -sG -A "lost-media-toolkit" "https://api.dailymotion.com/videos" --data-urlencode "search=lost commercial" --data-urlencode "fields=id,title,created_time,url" --data-urlencode "limit=20"`
- On another site that yt-dlp cannot search, use the built-in web search with `site:` and the title.
