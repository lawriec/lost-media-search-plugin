# The lost media community

This file tells how to find what other people found and tried, and how to read the Lost Media Wiki forum and Reddit.

- Where to check first
- The Lost Media Wiki and the Lost Media Archive
- The forum of the Lost Media Wiki
- Reddit through Arctic Shift
- Traps of Arctic Shift
- Other communities

## Where to check first

Do these searches before the plan, in this order.
Search with the title, and also with two or three words of the description, because many threads have no title of the media.

1. The Lost Media Wiki (`lostmediawiki.com`).
   The Lost Media Wiki asks each user to search the wiki before a new article, so an article often exists already.
   Find the article with the built-in web search, `site:lostmediawiki.com "<title>"`, and read it through the wiki API.
2. The Lost Media Archive (`lostmediaarchive.fandom.com`).
   It is a different community, so it can have an article that the Lost Media Wiki does not have.
   Read it through its wiki API too.
3. The forum of the Lost Media Wiki, with the routes in the section about the forum.
4. r/lostmedia, with a title search in Arctic Shift.
5. For unidentified media, r/tipofmytongue.
   Search it for a solved thread first, with two words of the memory in a title search.
   A person can have asked the same question already.
   The answer is in the comments, so look for the reply that the person who asked confirmed.
6. The fan subreddit of the franchise or the genre, such as the subreddit of the series.
   Long-time fans often know more about one franchise than r/lostmedia does.
7. The references of each article that you found.
   They point to forum threads, videos and Discord discussions that a search does not show.

From each find, record these facts in the brief:

- the status, and the date of the last update;
- the leads, with their sources;
- the dead ends, with the method of each one, so that you do not do the same search again;
- related media that someone found, such as other work of the same studio;
- the people who search now, because they are possible contacts.

If you find nothing, tell the user that the investigation starts at the beginning.

## The Lost Media Wiki and the Lost Media Archive

- The Lost Media Wiki started on Wikia (now Fandom) in 2012, and moved to its own site in late 2014.
- Fandom kept the old wiki, and it became the Lost Media Archive, with other administrators.
  The two wikis are separate communities with separate articles, so check both.
- The Lost Media Wiki has a wiki, a forum and a Discord server.
- The HTML pages of both wikis give a Cloudflare challenge to automated readers (checked 2026-12).
  So use the wiki API, or an archived copy of the page.

## The forum of the Lost Media Wiki

The forum is at `forums.lostmediawiki.com`, on ProBoards.
It has a board for lost media with a known name, and a board for unidentified media.
A thread address has the form `forums.lostmediawiki.com/thread/<number>/<words>`, and `?page=2` gives the second page.

The `robots.txt` of the forum disallows the crawlers and the agents of AI companies (checked 2026-12).
So do not read the forum pages yourself.
Use these routes:

1. The built-in web search, with `site:forums.lostmediawiki.com` and the words of the media.
   It finds part of the threads only, so also search with other words.
2. An archived copy of the thread in the Wayback Machine.
   A long thread can have an archived copy of each page, so look for each `?page=` address.
3. The user: give the link of the thread, and ask the user to read it or give you the text.

The `robots.txt` also disallows the search pages of the forum for all readers.

## Reddit through Arctic Shift

Reddit refuses automated readers (HTTP 403, checked 2026-12).
Arctic Shift (`arctic-shift.photon-reddit.com`) is a free archive of Reddit with a public API, and it needs no key.
Read Reddit through Arctic Shift.
When Arctic Shift does not have a thread, give the link to the user.

The ID of a post is the part after `/comments/` in its address.
For example, `reddit.com/r/lostmedia/comments/102vn86/` has the ID `102vn86`.

Search the titles of one subreddit, with a date range of one year or less:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/posts/search" --data-urlencode "subreddit=tipofmytongue" --data-urlencode "title=claymation commercial" --data-urlencode "after=2023-01-01" --data-urlencode "before=2024-01-01" --data-urlencode "limit=25" --data-urlencode "fields=id,title,created_utc,link_flair_text"
```

- The title search finds the titles that hold all the words, in any order.
- Do the search again for each year of the range that you need.

Search the comments of one post for a word, for example a name or a year:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/comments/search" --data-urlencode "link_id=102vn86" --data-urlencode "body=Slamfest" --data-urlencode "limit=10" --data-urlencode "fields=id,author,body,created_utc"
```

Search the comments of a whole subreddit, with a date range of 6 months or less:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/comments/search" --data-urlencode "subreddit=lostmedia" --data-urlencode "body=Slamfest" --data-urlencode "after=2023-01-01" --data-urlencode "before=2023-07-01" --data-urlencode "limit=10" --data-urlencode "fields=id,link_id,author,body,created_utc"
```

- With a longer date range, this search gives HTTP 422 (checked 2026-12).
  So do it again for each part of the range.

Read one post, and then all of its comments:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/posts/ids" --data-urlencode "ids=102vn86" --data-urlencode "fields=id,title,subreddit,created_utc,num_comments,selftext,url"
```

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/comments/tree" --data-urlencode "link_id=102vn86" --data-urlencode "limit=9999"
```

- The comment tree gives each reply in the `replies` field of its parent, as Reddit does.
  The comments are often more useful than the post, so read all of them.

Read a page of the wiki of a subreddit:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/subreddits/wikis" --data "paths=/r/lostmedia/wiki/resourcehub"
```

- Do not change `--data` to `--data-urlencode` in this line, because the service gives HTTP 404 for a path with encoded slashes (checked 2026-12).

List the pages of that wiki:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/subreddits/wikis/list" --data-urlencode "subreddit=lostmedia"
```

- This list can give HTTP 404 while the line for one page works (checked 2026-12).
  Then read a page that you know, such as `resourcehub`.

Find the fan subreddit of a franchise by the start of its name:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/subreddits/search" --data-urlencode "subreddit_prefix=lupin" --data-urlencode "limit=5" --data-urlencode "fields=display_name,subscribers,public_description"
```

- The name of a fan subreddit is often not the obvious name.
  For example, the subreddit of *Lupin III* is r/lupinthe3rd (checked 2026-12).

Find the date of the newest post in the archive of a subreddit:

```bash
curl -sG -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/posts/search" --data-urlencode "subreddit=lostmedia" --data-urlencode "sort=desc" --data-urlencode "limit=1" --data-urlencode "fields=id,title,created_utc"
```

The field `created_utc` is a time in seconds from 1970-01-01, in UTC.

## Traps of Arctic Shift

- A title search in a large subreddit often gives HTTP 422 with a time-out message that asks you to slow down.
  Make the date range shorter, wait one minute, and try again.
  The same request can work on a later try, because the database can need time to warm up.
- A request with several post IDs can give HTTP 422 too.
  Then ask for one ID in each request.
- On HTTP 429, wait for the count of seconds in the header `X-RateLimit-Reset`.
  The service is free, so send few requests and keep a pause between them.
- The newest post in the archive is from 2026-12-17 (checked 2026-12).
  So check the date of the newest post before you call a recent thread missing.
  Give the link of a newer thread to the user.
- The service is sometimes down, in full or in part (checked 2026-12).
  Then it gives HTTP 530, HTTP 404 for a correct address, or HTTP 500 with `"data": null` and the error "Technical difficulties".
  Such an answer does not mean that the archive has no results.
  Wait, and try again later.
- The archive keeps each post and comment as it was at the time of capture.
  A post that the author deleted after the capture is often still in the archive.
  A comment that was removed before the capture shows only `[removed]` or `[deleted]`.
- For the first 36 hours after a post, the score and the count of comments are 0 or 1 (checked 2026-12).
  Do not use them to judge a new post.
- The search of the text of a post (`selftext` and `query`) gives HTTP 422 (checked 2026-12).
  So search the titles.
- The field list does not accept `permalink`.
  Make the link yourself: `https://www.reddit.com/r/<subreddit>/comments/<id>/`.

## Other communities

- r/lostmedia keeps a resource hub on its wiki, at `/r/lostmedia/wiki/resourcehub`.
  It lists other subreddits, YouTube channels and Discord servers for each kind of media: music, film and TV, commercials, literature, games, photographs and internet media.
  Read it with the wiki command above, and select the communities of the medium of the target.
  Its newest revision in the archive is from 2024-05 (checked 2026-12).
- For a Discord server, give the user its name and the question.
  The user joins and asks, because a server needs a login.
