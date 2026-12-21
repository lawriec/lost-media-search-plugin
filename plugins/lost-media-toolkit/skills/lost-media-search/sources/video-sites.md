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
uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --no-update --skip-download --print "%(id)s | %(title)s | %(channel)s | %(channel_id)s | %(upload_date)s | %(duration_string)s" "https://www.youtube.com/watch?v=<id>"
```

- Keep the three extras.
  Without `deno`, some YouTube formats are missing, and without `curl-cffi`, some sites refuse the request.
- The lines below start with `yt-dlp`, which stands for the full start `uvx --from "yt-dlp[default,deno,curl-cffi]" yt-dlp --no-update`.
- When a site worked before and now fails, run the line one time with `uvx --refresh` in place of `uvx`.
  An old version stops to work within weeks, because the sites change.
- yt-dlp also reads most news sites, broadcasters and pages with an embedded player, so try it on such a page before you use a browser.
- Do not give yt-dlp the cookies of the user.
  A site can ban the account, and the export can hold the sign-ins of all sites.

## Search YouTube

```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(channel)s | %(duration_string)s" "ytsearch20:lost media commercial 1998"
```

- Search the title, then the names of the creators, the characters and an exact line of speech, each in the original language.
- The results of a search have no date.
  Read one video to get its date.
- A search by date does not exist in yt-dlp (checked 2026-12).
  To limit the date, use the built-in web search with `site:youtube.com` and the year.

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
yt-dlp --skip-download --write-comments --extractor-args "youtube:max_comments=200,all,50,10;comment_sort=top" --print-to-file "%(comments.:.text)j" "comments-%(id)s.json" "https://www.youtube.com/watch?v=<id>"
```

- Read the comments on the media, on each re-upload, and on each video about it.
- Several people who do not answer each other and who name the same city, channel or year are strong evidence.
  One person who names it is a lead only, and a reply can repeat the error of the comment before it.
- Look for "I worked on this", "I have this on tape" and "my father made this", and record the name of the account.
- The time of a comment is approximate, so do not use it as a date.

## Captions

Read the captions of a video before you pay for an analysis, because they are free and you can search them.

```bash
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en-orig,en" --sub-format json3 -o "%(id)s.%(ext)s" "https://www.youtube.com/watch?v=<id>"
```

Then change the file to clean text with times:

```bash
lmt captions "<id>.en-orig.json3"
```

- Ask only for the language of the speaker.
  `<language>-orig` is the automatic captions in that language, and another automatic language is a translation, which YouTube refuses with 429 (checked 2026-12).
- Use `json3`, because the `vtt` file of automatic captions has each line two times.
- Automatic captions spell names incorrectly, so search also for words that sound the same.
- A video with no captions can get a transcript from `lmt transcribe`, which costs money.

## Download a video

Download a video that matters on the day that you find it, because it can go away.

```bash
yt-dlp -S "+res,+size" -f "b[ext=mp4]/b" --restrict-filenames --write-info-json -P files -o "%(extractor)s/%(id)s.%(ext)s" "https://www.dailymotion.com/video/x8vqf5a"
```

- This gives a small file, which is sufficient to examine the video.
- For the best copy, remove `-S` and `-f`.
  yt-dlp then needs ffmpeg, to join the picture and the sound.
  Give the program with `--ffmpeg-location`.
- `--write-info-json` keeps the title, the date and the description next to the file.
- In a list of many videos, add `-t sleep`, because a wait between the videos prevents a block.

## When YouTube asks for a sign-in

YouTube can answer "Sign in to confirm you're not a bot" (checked 2026-12).
The cause is the network address or many requests in a short time, and not the video.
So this message does not tell that the video is gone.

1. Stop the requests for single videos, and send only one at a time from then on.
   Do not go around the check with cookies or another address.
2. Continue with the search and the lists of channels, because they can still work.
3. Give a public video directly to `lmt ask` or `lmt transcribe`, because the model service reads YouTube without yt-dlp.
4. Try one video again after some hours.
   If it fails, give the user the link, and ask for the date, the description or a download.

## Deleted or private: find out first

The page of the video tells what happened, and each case has its own next step.

| Message | What it means | Next step |
| --- | --- | --- |
| "Private video" | The file still exists, and its owner hid it. | Find the owner in an archived page, and ask for access. |
| "This video is unavailable" or "removed by the uploader" | The file is gone from YouTube, or the ID is wrong. | Recover it from an archive. |
| "Account terminated" | The full channel is gone. | Search for re-uploads of the channel. |
| "Not available in your country" | The video exists. | Ask a person in another country, or look for another upload. |

A private video is a better lead than a deleted one, because a message to its owner can solve the case.

## Recover a video when you have its ID

The ID is the 11 characters after `v=`.
Work in this order.

1. Ask the finder, which searches about ten archives with one request:

   ```bash
   curl -s "https://findyoutubevideo.thetechrobo.ca/api/v5/<id>"
   ```

   - In `keys`, each archive has `archived`, `metaonly` (only the title and the like) and `available`, with the addresses.
   - An archive with an `error` did not answer, so that is not a "no".
     Ask again later, or look at that archive yourself.

2. List the copies of the video file in the Wayback Machine:

   ```bash
   lmt wayback "http://wayback-fakeurl.archive.org/yt/<id>"
   ```

   - A result with the type `video/...` is the file itself.
     Get it with the year of the capture: `lmt wayback "http://wayback-fakeurl.archive.org/yt/<id>" --get 2011 --out video.flv`.
   - "No captures" means only that this archive has no copy of the file.

3. List the copies of the page: `lmt wayback "youtube.com/watch?v=<id>" --status 200`.
   The page gives the title, the channel, the date and the description, also when no file exists.

4. Search the ID with quotation marks in the built-in web search.
   Forum posts and blogs often hold the ID with a comment about the content.

5. Search the exact title on YouTube and on the sites in "Other video sites", because people upload a deleted video again.

## Find the ID of a lost video

- **The channel.**
  Give the user the link `https://filmot.com/channel/<channel_id>`.
  Filmot lists videos of a channel with their titles, dates and IDs, also private and deleted ones.
  The site shows a captcha to a script, so the user opens it (checked 2026-12).
  The search of Filmot also finds words in captions.

- **Archived pages of the channel.**
  List them with `lmt wayback "youtube.com/user/<name>"`, and also under `/channel/<channel_id>` and `/@<handle>`.

- **The favourites of other people.**
  Old pages of friends, fans and commenters can show the lost video in their favourites, with its title and its ID.

  ```bash
  lmt wayback "youtube.com/profile_favorites?user=99sven" --get latest --out favourites.html
  ```

  Search the HTML for `watch?v=`.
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

- **The devices of the user.**
  The browser history and the watch history on an old phone or computer can hold the address.

## Videos that hold a part of the media

- **Show reels.**
  Actors, presenters and editors put parts of lost productions in their reels.
  Search for `"<name>" showreel` and `"<name>" demo reel`, on YouTube and on Vimeo.
- **Recordings by visitors.**
  For a ride, a shop, a show or an exhibition, families filmed the place and did not know what they recorded.
  Their titles do not use the words of a collector, so search for the place and the year with "trip", "visit" or "vacation".
- **Other videos of the same creator.**
  A lost song or clip can be the intro, the background or a sample in another video.
- **Channels of a company in other countries.**
  A studio can have one channel for each country, and a trailer can stay on one of them.
- **Videos about the media.**
  A documentary or a list video often shows the media and names its sources.
  Read its captions, its description and its comments.

## Other video sites

A video that YouTube removed can still be on another site.
Search the title in the original language with `lmt search "<title>" --category videos`, then read each result with yt-dlp.

| Site | Use | With yt-dlp (checked 2026-12) |
| --- | --- | --- |
| Internet Archive | Films, television recordings and copies of YouTube videos | Works |
| Dailymotion | French and other television, and videos that YouTube removed | A video works, and its search gives nothing |
| VK Video, Rutube | Russian television and films, and dubbed copies | A public video works |
| Niconico | Japanese videos, with comments on the picture | A video works, and its search gives nothing |
| Bilibili | Chinese and Japanese videos, and copies of deleted ones | Can refuse with 412 |
| Vimeo | Reels, short films and music videos | Can refuse with 403 |
| TikTok | Parts of old tapes | Some posts refuse the network address |
| Odysee | Copies of YouTube channels | Works |

- Vimeo, Bilibili and TikTok refuse many VPN and hosting addresses.
  A refusal of this kind tells nothing about the video, so give the link to the user.
- A production company often shows its private Vimeo videos on its own site.
  Look in the archived pages of the company for `player.vimeo.com/video/<number>`, and ask the company for access when the video is private.
- On a site that yt-dlp cannot search, use the built-in web search with `site:` and the title.
