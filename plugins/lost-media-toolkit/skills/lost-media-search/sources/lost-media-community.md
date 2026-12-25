# The lost media community

This file tells how to find what other people found and tried, on the wikis, the forum, Reddit and the servers of the community.

- Where to check first
- What to record
- The leads inside an article
- What the communities do not call lost
- A search of the three sites
- The forum of the Lost Media Wiki
- The Discussions and the comments of the wikis
- A thread of Reddit
- Reddit through Arctic Shift
- Traps of Arctic Shift
- When Arctic Shift is down
- Other communities

## Where to check first

Do these searches before the plan, in this order.
Search with the title, and also with two or three words of the description.
Many threads do not have the title of the media.

1. **The Lost Media Wiki** (`lostmediawiki.com`).
   Search its titles and its text with `lmt wiki search`, or search `site:lostmediawiki.com "<title>"`.
2. **The Lost Media Archive** (`lostmediaarchive.fandom.com`).
   It is a different community with separate articles, so check it also when the first wiki has an article.
   Read it with `lmt wiki`.
3. **The wiki of the country of origin.**
   The community of a country can have its own lost media wiki, with local media that the English wikis do not have.
   The file for the region gives its address.
4. **The forum of the Lost Media Wiki**, with the routes in the section about the forum.
5. **r/lostmedia**, with a title search in Arctic Shift, or with `lmt forum search` when that service is down.
6. **r/tipofmytongue, for unidentified media.**
   Search it for a solved thread, with two words of the memory in a title search.
   The answer is in the comments, so look for the reply that the person who asked confirmed.
7. **The fan communities of the franchise or the genre**, such as the subreddit, the wiki and the forum of the series.
   Long-time fans often know more about one franchise than r/lostmedia does.

## What to record

Read a thread to its end, because later posts often correct the first post.
From each article or thread, write these facts in `INVESTIGATION.md`:

- the status, and the date of the last update;
- the leads, with their sources;
- the dead ends, with the method of each one, so that you do not do the same search again;
- related media that someone found, such as other work of the same studio;
- the people who search now, because they are possible contacts.

## The leads inside an article

- **The server or the subreddit of the investigation.**
  An active investigation often has its own Discord server or subreddit, and the newest facts are there.
  Search the wikitext of the article for "discord" and "reddit.com/r/", also in the references.
  Read the subreddit through Arctic Shift, and give the link of the server to the user.
  Trap: the invitation link of an old article can be dead.
  Then look for a newer one in the forum thread.
- **The references.**
  Open each one, because they point to threads, videos and scans that a search does not show.

## What the communities do not call lost

The Lost Media Archive refuses some subjects, and its list is the page `Lost Media Archive:Blacklisted Subjects` (revision 2026-12, checked 2026-12).
Use these as a test before the plan:

- **Media that is only closed in some countries** is not lost, so look for it in the other countries.
- **Media made with AI, or by a fan, that someone shows as real** is a hoax.
  This includes a false pilot of a real programme.

## A search of the three sites

`lmt forum search 'claymation commercial'` finds threads of the forum, of the Lost Media Archive and of r/lostmedia.
It is `lmt search` with the limits to these three sites, and it makes one paid search for each one.

- For unidentified media, search r/tipofmytongue with `--site reddit.com/r/tipofmytongue`.
- For a franchise, search the Discussions of its wiki, such as `--site spongebob.fandom.com/f`.
- It finds only a part of the threads, so also search with other words.

The terms of the three sites forbid automated access, and the risk is the risk of the user.
`lmt forum` keeps a slow pace for this reason, so read their threads with it and not with your own code.

## The forum of the Lost Media Wiki

The forum is at `https://forums.lostmediawiki.com/`.
`lmt forum` reads its boards and its threads.
A browser can fail: `lmt browser` got no page in 30 seconds (checked 2026-12-24).

- `lmt forum list` with the address of a board gives the threads with the newest posts.
  `--words 'claymation commercial'` keeps the threads with these words in the title or the start, from the first 5 pages.
- `lmt forum thread` with the address of a thread writes all of its posts to one file.
  Search the file for a name, a year or a link, and read the last posts for the newest facts.
  It reads 6 pages in one minute, so read a long thread in parts with `--page` and `--pages`.
- A page of a thread that does not open comes from the web archive, and the result tells which pages are missing.

| Board | Address |
| --- | --- |
| Lost media | `https://forums.lostmediawiki.com/board/2/lost-media` |
| Found media | `https://forums.lostmediawiki.com/board/7/media` |
| Lesser known media, for subjects with no article | `https://forums.lostmediawiki.com/board/10/lesser-media` |
| Unidentified media | `https://forums.lostmediawiki.com/board/6/unidentified-media` |

The search page of the forum asks for a captcha (checked 2026-12), so find a thread with these routes:

1. `lmt forum list` with `--words`, on the board that fits the media, for a thread with new posts.
   An empty list tells only about the pages that it read.
2. A search engine: `lmt forum search 'claymation commercial' --site forum`.
3. The web archives, for the older text of a thread that changed: `lmt archive list 'https://forums.lostmediawiki.com/thread/<number>/' --match prefix`.
   Each page of a long thread has its own copy, at its `?page=` address.
   For a thread that is gone, `lmt forum thread` reads these copies itself.
4. The user: give the link of the board and the words for its search page.
   Ask for the text of the results.

## The Discussions and the comments of the wikis

- **The Discussions of a wiki of Fandom.**
  `lmt forum list lostmediaarchive.fandom.com/f` gives the newest threads and the categories, and `lmt forum thread` reads one thread.
  The two commands also read the wiki of a franchise.
- **The comments below an article.**
  `lmt wiki comments lostmediawiki.com '<title>'` gives them, and the command also reads the wikis of Fandom.
  A comment often tells of a find, a copy or a dead link before somebody corrects the article.

## A thread of Reddit

Reddit refuses a script (HTTP 403, checked 2026-12), so an agent reads only old captures of a thread in the Wayback Machine.
`lmt forum thread` with the address of the thread finds the newest capture that has comments, and it writes all posts to one file:

```bash
lmt forum thread https://www.reddit.com/r/lostmedia/comments/1bq1m72/
```

- The result has the date of the capture, and later comments are not in it.
  A warning tells when Reddit counts more comments than the capture holds.
- Many threads have no capture, and the command then stops with `no_capture`.
  Give the link to the user, and ask for the text with its comments.
- An address with no subreddit, such as `redd.it/<ID>`, has no capture.
  Find the full address with a search for the title.
- `lmt archive list <address> --match prefix` also lists captures of single comments, which can hold a part that the full capture does not have.

## Reddit through Arctic Shift

Arctic Shift (`arctic-shift.photon-reddit.com`) is a free archive of Reddit with a public API, and it needs no key.
**The service can be down for days: it was down on 2026-12-24, with no posts after 2026-12-17.**
Send one of the lines below one time.
When it fails, use the routes of the section "When Arctic Shift is down".
Two of them are `lmt forum thread` and the data files.
The ID of a post is the part after `/comments/` in its address: `reddit.com/r/lostmedia/comments/102vn86/` has the ID `102vn86`.

**Search the titles of one subreddit**, with a date range of one year or less.
Do the search again for each year:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/posts/search" --data-urlencode "subreddit=tipofmytongue" --data-urlencode "title=claymation commercial" --data-urlencode "after=2023-01-01" --data-urlencode "before=2024-01-01" --data-urlencode "limit=25" --data-urlencode "fields=id,title,created_utc,link_flair_text"
```

- It finds the titles that hold all the words, in any order.
- `link_flair_text` tells if a thread is solved or found.

**Search the comments of one post** for a name or a year:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/comments/search" --data-urlencode "link_id=102vn86" --data-urlencode "body=Slamfest" --data-urlencode "limit=10" --data-urlencode "fields=id,author,body,created_utc"
```

**Search the comments of a subreddit**, with a date range of 6 months or less:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/comments/search" --data-urlencode "subreddit=lostmedia" --data-urlencode "body=Slamfest" --data-urlencode "after=2023-01-01" --data-urlencode "before=2023-07-01" --data-urlencode "limit=10" --data-urlencode "fields=id,link_id,author,body,created_utc"
```

- Use it for a title that no post has in its own title.
  `link_id` gives the post of each comment.

**Read one post**, and then all of its comments, which are often more useful than the post:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/posts/ids" --data-urlencode "ids=102vn86" --data-urlencode "fields=id,title,subreddit,created_utc,num_comments,selftext,url"
```

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/comments/tree" --data-urlencode "link_id=102vn86" --data-urlencode "limit=9999"
```

- The tree gives each reply in the `replies` field of its parent.

**Read a page of the wiki of a subreddit**:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/subreddits/wikis" --data "paths=/r/lostmedia/wiki/resourcehub"
```

- Keep `--data` in this line, because the service gives HTTP 404 for a path with encoded slashes (checked 2026-12).
- `/api/subreddits/wikis/list` with `subreddit=lostmedia` lists the pages of a wiki.
  Trap: it gave HTTP 404 in each test, also when the line above worked (checked 2026-12).
  Then try the usual names of a page: `index`, `faq`, `rules` and `resourcehub`.

**Find the subreddit of a franchise** by the start of its name:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/subreddits/search" --data-urlencode "subreddit_prefix=lupin" --data-urlencode "limit=5" --data-urlencode "fields=display_name,subscribers,public_description"
```

- Try more than one start, because the name is often not the obvious one.
  For example, the subreddit of *Lupin III* is r/lupinthe3rd.

**Find the date of the newest post in the archive**:

```bash
curl -sG -A "lost-media-toolkit" "https://arctic-shift.photon-reddit.com/api/posts/search" --data-urlencode "subreddit=lostmedia" --data-urlencode "sort=desc" --data-urlencode "limit=1" --data-urlencode "fields=id,title,created_utc"
```

- The archive can be some days behind Reddit (3 days on 2026-12-20).
  So do this check before you call a recent thread missing.
  Give the link of a newer thread to the user.

The field `created_utc` is a time in seconds from 1970-01-01, in UTC.

## Traps of Arctic Shift

- **HTTP 422 with a time-out message.**
  A title search in a large subreddit, a range that is too long, and a request with several post IDs give it.
  Make the date range shorter, ask for one ID in each request, wait one minute, and try again.
- **HTTP 429.**
  Wait for the count of seconds in the header `X-RateLimit-Reset`, and keep a pause between requests.
- **The text of a post.**
  A search with `selftext` or `query` gives HTTP 422 (checked 2026-12), so search the titles and the comments.
- **`permalink`.**
  The field list does not accept it, so make the link yourself: `https://www.reddit.com/r/<subreddit>/comments/<id>/`.
- **Deleted text.**
  The archive keeps each post and comment as it was at the capture, so a post that the author deleted later is often still there.
  A comment that was removed before the capture shows only `[removed]` or `[deleted]`.
- **The score and the count of comments.**
  They are 0 or 1 for the first 36 hours after a post (checked 2026-12), so do not judge a new post by them.

## When Arctic Shift is down

Its owner writes the state of the service at `https://github.com/ArthurHeitmann/arctic_shift/issues`.
When it is down, it gives HTTP 530, HTTP 404 for a correct address, or HTTP 500 with `"data": null` and the error "Technical difficulties".
It can also give HTTP 301 to the same address (checked 2026-12-24).

- **Do not record a dead end**, because such an answer does not mean that the archive has no results.
- **A line that works does not show that the service is up.**
  It can give a stored answer to a request that somebody sent before, while a new query fails.
  Send `-D -` with the request: `cf-cache-status: STALE` and a large `age` show a stored answer.
- **The routes that stay:**
  1. Search the web with a limit to the subreddit, which gives the title and the link of threads: `lmt forum search 'claymation commercial' --site reddit`.
  2. Read the thread from its captures: `lmt forum thread`, as the section "A thread of Reddit" tells.
  3. For a thread whose address you know, get the title, the author and the subreddit from its oEmbed address.
     It is `https://www.reddit.com/oembed?url=<address of the thread>` (checked 2026-12).
     Trap: it gives no text and no comments.
  4. Give the link to the user, and ask for the text.
     Reddit also gives a browser a check for a person (checked 2026-12), so write this into the line `Tried`.
  5. For a large search, use the data files, which are torrents.
     The file about file hosts and torrents gives them, by subreddit and by month.
- **Later**, do the search again, and write in `INVESTIGATION.md` that it waits.

## Other communities

- **The communities for one kind of media.**
  Read the resource hub of r/lostmedia with the wiki line above.
  It lists subreddits, sites and channels for each kind of media.
  Its newest revision in the archive is from 2024-05 (checked 2026-12).
  These are its subreddits for lost media:

| Kind of media | Subreddits |
| --- | --- |
| Music | r/lostmusic, r/Lostwave, r/LostSongsTeam |
| Film and TV | r/Lost_Films, r/lost_film, r/LostTVshows |
| Commercials | r/LostCommercials |
| Books and comics | r/lostbooks, r/lostcomics |
| Games | r/lostgames, r/lostgame |
| Web video and websites | r/lostyoutubevideos, r/lostyoutube, r/deletedvideos, r/forgottenwebsites, r/oldinternet |
| Preservation, where collectors answer | r/Archivists, r/datahoarder, r/FilmPreservation, r/GamePreservationists |

- **A Discord server.**
  The Lost Media Wiki has one, and many subjects have their own.
  Give the user the name of the server and the exact question, because a server needs a log-in.
- **A server or a subreddit that you do not know.**
  The directories have a search for public servers and a map of related subreddits.
