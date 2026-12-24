# 2026-12-24: research and live tests of the three community sites

The report of a research task for PRD 0004 and the issues #217, #191 and #157.
An agent that the design session started wrote it.
The text below is its report, word for word apart from the format, and from the paths of temporary folders and of the home folder.
The saved pages and the scripts were in a temporary folder, and they are not in the repo.
[PRD 0004](../prd.md) holds the decisions that are in force.

## Research for issue #217: how `lmt` can read the three lost media sites

All live tests are from 2026-12-24, 18:54 to 19:13 GMT, from a home address with no VPN.
"Toolkit name" means the User-Agent `lost-media-toolkit/3.1.0`, sent with curl 8.18.0.
Each request is in `<temporary folder>/forums/log.tsv` (time, count, client, file, address, status, bytes).
The saved pages are in `<temporary folder>/forums/pages/`, and the scripts are in `.../forums/scripts/`.
The requests of `lmt archive` and `lmt browser` are not all in the log.

## 1. The result

| Site | Search | List of threads | One thread | Comments of an article | Verdict |
| --- | --- | --- | --- | --- | --- |
| Lost Media Wiki forum | No: the form has a captcha | Yes | Yes | Not applicable | **Reads with the true client name** |
| Lost Media Wiki, the articles | `lmt wiki search` has it | Not applicable | `lmt wiki page` has it | Yes, through `/w/api.php` | **Reads with the true client name** |
| Lost Media Archive (Fandom) | Yes, for first posts. Replies were not found in one test | Yes | Yes | Yes | **Reads with the true client name** |
| Reddit | No live route | No live route | Only a capture, when one exists | Only a capture, when one exists | **Reads only through an archive** |

- No site needs a false client name.
  **The rule about the client name needs no exception.**
- **The terms are the open decision.**
  The terms of ProBoards, Fandom and Reddit each forbid automated collection without permission (sections 2.5, 3.5 and 4.4).
  A request that works is not a permission.
- Two facts in the skill are wrong now: "It refuses a script (HTTP 406)" and "it gave a browser no answer".
  I did not test the second one with a browser.

## 2. The Lost Media Wiki forum (ProBoards)

### 2.1 Tests

| Method | Request | Result | Evidence |
| --- | --- | --- | --- |
| curl, toolkit name | `https://forums.lostmediawiki.com/thread/9440?page=1` | Reads | 200, 94,888 bytes, 15 posts |
| Same | `...?page=2` | Reads | 200, 117,087 bytes, 15 posts |
| Same | `...?page=3` | Reads | 200, 96,268 bytes, 15 posts |
| curl, `lost-media-toolkit` with no version | `...?page=4` | Reads | 200, 109,795 bytes, 15 posts |
| curl, toolkit name | `...?page=99` | Gives the last page (15) and no error | 200, 55,221 bytes, 2 posts |
| Real httpx, default name `python-httpx/0.29.0` | `/thread/7678/rules-regarding-nsfl-searches-conduct` | Reads | 200, 94,273 bytes, 15 posts, 2 pages |
| curl, toolkit name | `/board/2/lost-media` | Reads | 200, 127,060 bytes, 30 threads |
| Same | `/board/7/media`, `/board/10/lesser-media`, `/board/6/unidentified-media` | Reads | 200, 30 threads each |
| Same | `/search` | The form comes, with a captcha | 200, 62,500 bytes |

**The HTTP 406.**
No request gave it.
The orchestrator tested the default name of curl, and I tested three more names.
So I cannot tell what caused it.

### 2.2 The structure of a thread page

| Item | Where it is |
| --- | --- |
| Post | `<tr id="post-73903" class="item post ...">`, 15 for each page |
| Author | In `div.mini-profile`: `a.user-link`, with the account in `title="@massattack"` and the shown name as the text |
| Date | First `abbr.o-timestamp` of the post: `data-timestamp` in **milliseconds** from 1970, and `title="Jun 4, 2023 19:53:39 GMT"`. The zone for a guest is GMT |
| Text | `<div class="message">` |
| Quote | `<div class="quote" author="@crumbelivable" source="/post/73892/thread" timestamp="1686433146">`, with the timestamp in **seconds**. Quotes can be nested. Remove each `div.quote` to get the new text |
| Links | `<a href="..." target="_blank" rel="nofollow">` in the message |
| Pictures | `<img src="...">` in the message. An avatar in a quote is also an `img`: ignore `div.quote_avatar_container` |
| Edit | After the message: `<div class="edited_by">Last Edit: <abbr data-timestamp=...> by <a ...>` |
| Thread title | `<title>`, and `a.js-thread__link` |
| Page count | `ul.ui-pagination`: the largest `page=N`. The current page has no `page=` link, so on the last page the largest link is one too small |

- The order of the attributes in a tag changes from post to post.
  Use an HTML parser, not a regular expression.
- **The permanent link of a post.**
  The site uses `/post/<id>/thread`, but robots.txt forbids `/post/`.
  `/thread/<id>?page=<n>#post-<id>` also names the post, because the row has this `id`.
- A page number that is too large gives the last page.
  The reader must compare the page that it asked for with the selected page (`li.state-selected`).
- I saw no uploaded attachment, no post of a guest and no post of a deleted account.
  The structure of these is **not known**.

### 2.3 The structure of a board page

- Each thread is `<tr id="thread-11497" class="item thread ...">`.
  The class `sticky` marks a fixed thread.
- The cells are: title and link (`a.js-thread__link`), `td.created-by`, `td.replies`, `td.views`, `td.latest` (last author and `abbr` with `data-timestamp`).
- `td.main` has the first words of the first post in its `title` attribute.
- `div.ui-micro-pagination` gives the page links of a long thread.
- Three of the first 13 titles that I read on board 2 were spam for sports streams.

### 2.4 Search, and the list of all titles (part E1)

- The form at `/search` sends a GET to `/search/results`.
  Its fields include `what_at_least_one`, `what_all`, `what_exact_phrase`, `what_without`, `where_thread_title`, `where_board_subboard`, `when_between_start` and `who_only_made_by`.
  A word needs at least 3 characters.
  The form has a field for one board.
- **The form has a reCAPTCHA**: `<input type="hidden" name="captcha_id" value="captcha_search">` and `<div id="captcha-container">`.
- **I sent no search.**
  A request to `/search/results` without the answer of the captcha would try to go around it, and the rules forbid that.
  So I do not know the result page, its paging, or if it needs a cookie.
- robots.txt also forbids `/search/`.

| Board | Pages | Threads (home page) |
| --- | --- | --- |
| 2, Lost media | 309 | 9,244 |
| 7, Found media | 53 | 1,573 |
| 10, Lesser known media | 95 | 2,829 |
| 6, Unidentified media | 132 | 3,951 |
| Total | **589** | 17,597 |

A full list of titles needs 589 requests: about 49 minutes with 5 s between requests, and about 4.9 hours with 30 s.
This is not practical for one call.
The newest pages of one board are practical.
`lmt search ... --site forums.lostmediawiki.com` stays the search route.

### 2.5 The terms (read 2026-12-24)

ProBoards, `https://www.proboards.com/tos`, "Effective Date: September 23, 2026".
The footer of the forum links to it.
Section 19, "You represent and warrant that you will not":

> (g) use or attempt to use any engine, software, tool, agent, or other device or mechanism (including without limitation browsers, spiders, robots, avatars, or intelligent agents) to harvest or otherwise collect information from the Website for any use
>
> (n) access, search, or collect data from the Website by any means (automated or otherwise, including web scraping in violation of our robots.txt file) except as permitted in this Agreement or through a separate, written agreement with ProBoards.

- Section 16 says that a "Public Forum" is "any area, site or feature offered as part of the Website".
  So the forum is probably in the scope.
- robots.txt permits `/thread/` and `/board/` for `User-agent: *`.
  It forbids `/search/`, `/post/`, `/user/`, `/members` and `/threads/recent`.
- robots.txt forbids everything for a list "Block AI Bots", which names `ClaudeBot`, `Claude-Web`, `anthropic-ai`, `ChatGPT-User` and `GPTBot`.
  It does not name `lost-media-toolkit`.
- Archive Team (`https://wiki.archiveteam.org/index.php/ProBoards`, last edit 2022-04-15): "Some people claim that ProBoards deletes forums that are accessed by scrapers."
  This is a claim with no proof, but the harm would fall on the community.
- I read page 1 of the sticky thread "Rules Regarding NSFL Searches & Conduct".
  It has no sentence about bots or scraping.
  I found no other rule page of the forum.

### 2.6 The Wayback Machine as a fallback

| Thread | Pages now | Pages with a good capture | Missing |
| --- | --- | --- | --- |
| 9440 | 15 | 1, 2, 3, 4, 7, 11, 12, 13, 14 with status 200 | 5 and 6 show a 302 in this list, and 8, 9, 10, 15 have nothing |
| 7678 | 2 | 1 and 2 | None |

- Command: `lmt archive list "https://forums.lostmediawiki.com/thread/9440" --in wayback --match prefix --collapse urlkey`.
- This list shows only the **first** capture of each address, so pages 5 and 6 can have a good one later.
  The issue says that pages 5 and 6 were read.
- A capture shows the page on its day.
  Page 2 of thread 9440 has 11 captures, from 2023-06-05 to 2026-09-27: use the newest.
- It is a good second route, but it is not complete for a long thread.

## 3. The Lost Media Archive (Fandom)

### 3.1 The endpoints

Base address: `https://lostmediaarchive.fandom.com/wikia.php?controller=<C>&method=<M>`.
All tests used the toolkit name.

| Need | Controller and method | Parameters that worked | Result |
| --- | --- | --- | --- |
| Threads | `DiscussionThread`, `getThreads` | `limit=100`, `page`, `sortKey=creation_date` or `trending` | 200, 100 threads in one answer |
| Threads of one forum | `DiscussionForum`, `getForum` | `forumId`, `limit`, `page` | 200, with links to the next and the last page |
| Forums | `DiscussionForum`, `getForums` | None | 200, 5 forums |
| One thread | `DiscussionThread`, `getThread` | `threadId`, `limit=100`, `responseGroup=full`, `sortDirection=ascending` | 200, all 10 replies |
| One post by its ID | `DiscussionPermalink`, `getThreadByPostId` | `postId`, `limit` | 200, with `next` and `previous` links |
| Posts of one user | `DiscussionContribution`, `getPosts` | `userId`, `limit`, `page` | 200 |
| Newest posts of the wiki | `DiscussionPost`, `getPosts` | `limit`, `containerType` | 200. With no `containerType` it mixes `FORUM`, `WALL` and `ARTICLE_COMMENT` |
| Search of threads | `https://services.fandom.com/unified-search/discussions-search` | `query`, `wikiId=646325`, `lang=en`, `limit`, `page` | 200, see 3.3 |

**Paging of a thread.**

- `responseGroup=small` gives only the first post.
  `full` gives the replies in `_embedded["doc:posts"]`.
- `page` had no effect on `getThread`: `page=1&limit=20` still gave all 14 replies of a thread on the SpongeBob wiki.
- The service pages with `pivot=<post ID>`.
  Its own `next` and `previous` links have it: follow those links.
  I did not open such a link.
- `sortDirection=ascending&limit=4` gave the 4 oldest replies, but with the newest of them first.
  Sort by `position`.
- **Not tested: a thread with more than 100 replies.**
  I found none.
  The wiki has 4,734 threads and 8,578 posts, so most threads are short.
  The most replies in the newest 100 threads was 10.

### 3.2 The fields

| Field | Fact |
| --- | --- |
| `createdBy.name`, `createdBy.id` | The author |
| `creationDate.epochSecond` | Seconds from 1970 in UTC. `modificationDate` is `null` with no edit |
| `position` | The place in the thread. The first post is 1 |
| `rawContent` | Plain text. **It can be empty**: 12 of the newest 100 threads, and article comments |
| `jsonModel` | A text that holds JSON, with nodes such as `paragraph`, `text`, `image`, `openGraph`, `mention` and `bulletList`. Links are in `marks` of the type `link`. **Read this field first** |
| `renderedContent` | `null` in each answer that I looked at |
| `_embedded.attachments[0]` | `contentImages` (with `url`), `openGraphs` (link previews), `polls`, `quizzes`, `atMentions` |
| `isDeleted`, `isReported`, `isLocked`, `isContentSuppressed` | Flags |
| `postCount` | The count of replies, without the first post |
| A quote of another post | I saw no quote node and no "reply to" field. A thread is a flat list, and people use `mention` |

The address of a thread for a person is `https://lostmediaarchive.fandom.com/f/p/<threadId>`.

### 3.3 The search (part E2)

| Request | Result |
| --- | --- |
| `...discussions-search?query=spongebob&lang=en&limit=5&page=0&wikiId=646325` | 200, `totalResultsFound: 99`, each result from wiki 646325 |
| The same with no `wikiId` | 200, 11,200 results from all of Fandom |
| `query="Passion of Joan of Arc"` with `wikiId`: words that are only in a reply that I knew | 200, 0 results |
| `/wiki/Special:Search?query=spongebob&scope=internal&contentType=posts` | 403, a Cloudflare check |

- A result has `threadId`, `title`, `createdAt`, `modifiedAt`, `content` (a cut text with `<b>`), `articleTags` and `url`.
- The third test suggests that the search covers first posts and not replies.
  It is one test only.
- I could not see what the search box of `/f` uses, because `/f` gives a Cloudflare check.
- The community notes do not name `wikiId` for this address.
  It works, but nobody documents it there.

### 3.4 Is it documented?

**Not documented by Fandom for the public.**
Only notes of users exist:

- `https://dev.fandom.com/wiki/User:KockaAdmiralac/Service_API`: "Discussions API, documentation available but internal."
  It also describes `/unified-search/discussions-search`.
- `https://dev.fandom.com/wiki/Nirvana`: describes `wikia.php` in general, not these controllers.
- `https://community.fandom.com/wiki/User:Thundercraft5/Wikia.php` (2021).
- `https://github.com/YTFGolf/fandom-discussions-viewer/blob/HEAD/doc/fandom_api.md`: the best notes, with `pivot` and `sortDirection`.

`https://community.fandom.com/wiki/Help:Discussions` does not tell of an API.
Principle 3 of this repo says that an option sends only what the service documents, so **the maintainer must decide this too**.

**Another wiki.**
`spongebob.fandom.com` answered `getThreads` and `getThread` in the same form (2 requests, both 200).

### 3.5 The terms (read 2026-12-24)

`https://www.fandom.com/terms-of-use` gave curl a Cloudflare check (403).
I read the capture `https://web.archive.org/web/20261220040602/https://www.fandom.com/terms-of-use`.
It is from 2026-12-20.
The user agrees:

> not use any robot, spider, scraper or other automated means to access the Services for any purpose without our express written permission;

The list of forbidden acts has:

> Use any robot, spider, site search and/or retrieval application, or other device to scrape, extract, retrieve or index any portion of the content;
>
> bypass any measures we may use to prevent or restrict access to the Services, including robot exclusion headers.

- The first sentence also covers `lmt wiki`, which already reads Fandom through `api.php`.
  So a Discussions command adds no new kind of conflict.
- `https://lostmediaarchive.fandom.com/robots.txt` gave a Cloudflare check, so I did not read it.
- `https://services.fandom.com/robots.txt` forbids only `/kratos-public/` and `/oauth-public/`.

## 4. Reddit

### 4.1 Live tests (5 requests: 3 with the toolkit name, 2 with `lmt browser`)

| Method | Request | Result | Evidence |
| --- | --- | --- | --- |
| Toolkit name | `https://www.reddit.com/r/lostmedia/comments/102vn86.json` | Does not open | 403, 189,908 bytes: "You've been blocked by network security." |
| Toolkit name | `https://old.reddit.com/r/lostmedia/comments/102vn86/` | Sign-in wall | 302 to `old.reddit.com/login/?reason=lor2` |
| Toolkit name | `https://www.reddit.com/oembed?url=https://www.reddit.com/r/lostmedia/comments/102vn86/` | Title, author, subreddit. No text | 200, 444 bytes |
| `lmt browser` | `https://www.reddit.com/r/lostmedia/comments/102vn86/` | Does not open: reCAPTCHA | Title "Reddit - Prove your humanity" |
| `lmt browser` | `https://old.reddit.com/r/lostmedia/comments/102vn86/` | Sign-in wall | "To keep Reddit safe, accounts are required to access old Reddit." |

- I stopped live tests on Reddit after the captcha.
  I read its terms from the Wayback Machine.
- **A side result.**
  `lmt browser` gave `ok: true` and `check_seen: false` for the captcha page of Reddit.
  The words "Prove your humanity" are not in its list of checks.
  This is a possible defect.

### 4.2 The archives

| Archive | Who | State on 2026-12-24 | Coverage | Comments by thread ID | Search in a subreddit |
| --- | --- | --- | --- | --- | --- |
| Arctic Shift API | Arthur Heitmann, one person | **Down** | To 2026-12-17 | Yes, when up | Yes, when up |
| Arctic Shift dumps | The same | A release page exists | Month files to **2026-11**, as torrents | After a download | After a download |
| PullPush | Not checked | **No answer** in 60 s. `pullpush.io` gives a Cloudflare check (403) | Not checked | Not tested | Not tested |
| `open-index/arctic` on Hugging Face | A third party that copies Arctic Shift | The page answers (200) | 2005-12 to **2026-02** | By a query on Parquet files | By a query on Parquet files |
| Wayback Machine | Internet Archive | Up, with two HTTP 503 in my tests | See 4.3 | Only if a capture exists | No |

Arctic Shift in detail:

- `/api/posts/ids?ids=102vn86` gave 404 from a stored answer (`cf-cache-status: STALE`, `age: 245875`).
- `/api/posts/search?subreddit=lostmedia&sort=desc&limit=1` gave a 301 to the same address.
- `/api/comments/tree?link_id=102vn86&limit=9999` gave 200 with 48 comments, but also from a **stored** answer (`STALE`, `age: 268342`, about 3 days).
  It does not show that the service is up.
- The owner in issue #99, 2026-12-18: "Reddit started blocking something."
  On 2026-12-21: "I'm currently travelling and don't have access to the server." and "It probably will, but I don't know when right now".
- The owner in issue #104, 2026-12-24: "Nope.
  We just have to wait".
- The owner in issue #96, 2026-12-08: "Currently no new nsfw content is fetched."
- Addresses: `https://github.com/ArthurHeitmann/arctic_shift/issues/99`, `/104` and `/96`.
- The skill says that the data set by subreddit ends at 2025-12.
  The monthly files go to 2026-11, but each holds all of Reddit.
  I did not open one.

**Search by words in one subreddit (part E3).**
Today no free live archive gives it.
`lmt search ... --site reddit.com` gives titles and links.
The other way is to download the dumps.

Web searches also show front ends for Reddit, such as `redlib.hackliberty.org`.
They are not archives.
I did not test them, because they are a way around the block of Reddit.

### 4.3 Captures of five threads

I took one address from the skill and four from a web search, not from captures.
Each check used `lmt archive list ... --match prefix`.

| Thread | Good capture | Does it hold the comments? |
| --- | --- | --- |
| `1cm3yf6` | Yes, 2025-03-10 | Yes: 25 comment elements in the HTML |
| `1bq1m72` | Yes, on `www` (2024-12-13) and `old` (2025-04-03) | Yes: 24 on `www` and 25 on `old` |
| `1clnxrk` | Yes, 2024-05-28 | **Not in the page.** They come from `/svc/shreddit/comments/r/lostmedia/t3_1clnxrk?...`, which has 2 captures (2024-05-07 and 2025-09-15). I did not open them |
| `102vn86` | Only links of single comments in the first 30 rows | Only some. There are more rows, which I did not read |
| `1dw0qad` | No: its captures on `www` have the status 403 or 302 | No |

- So 4 of 5 have a capture, and 2 of 5 give the comments with one request.
- Five threads are a small sample.
- The Archive Team wiki says that since 2025-08-12 Reddit does not let "Save Page Now" save its pages.
  My query for captures from 2026 failed with HTTP 503, so I do not know how many new captures exist.
- A parser needs three forms: `shreddit-comment` (new), `div.thing.comment` (old) and the `/svc/shreddit/comments/` part.

### 4.4 The terms (captures read 2026-12-24)

User Agreement, `https://redditinc.com/policies/user-agreement`, capture of 2026-12-23, "Effective December 15, 2026".
You may not:

> Access, search, or collect data from the Services [...] by any means (automated or otherwise) [...] except as permitted in these Terms or in a separate written agreement signed by Reddit (we conditionally grant permission to crawl the Services in accordance with the parameters set forth in our robots.txt file, but scraping the Services without Reddit's prior written consent is prohibited)

robots.txt has `User-agent: *` and `Disallow: /`, so it grants nothing.

Data API Terms, `https://redditinc.com/policies/data-api-terms`, capture of 2026-12-20, "Last Revised July 20, 2026":

> you will not misrepresent or mask either the user agent or OAuth identity when using the Data APIs.

Public Content Policy, `https://support.reddithelp.com/hc/en-us/articles/26410290525844-Public-Content-Policy`, capture of 2026-10-24, "Updated October 06, 2026":

> you can use Reddit content for non-commercial uses, such as learning and community, but talk to us if you have commercial purposes in mind.

Responsible Builder Policy, `https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy`, capture of 2026-12-12, "Updated October 05, 2026":

> You must request access and get explicit approval before accessing any Reddit data through our API
>
> Any research that uses Reddit data collected outside of the RFR Program is in violation of this policy.

### 4.5 Can a new user get access today?

- **Data API: no, as the press reports it.**
  Decrypt: "New requests for public API access end October 31."
  The rest closes in March 2027.
  Sources: `https://decrypt.co/379892/reddit-killing-rss-feeds-public-api-access-ai-scrapers` and `https://ppc.land/reddit-to-halt-public-data-api-access-in-march-2027-as-14-000-apps-register/`.
  I found no page of Reddit itself with this date.
- **RSS: ended** on 2026-11-13, from the same sources.
  I did not test it.
- **Reddit for Researchers: open in the documents**, by a ticket.
  A 2024 post that a web search quoted aimed it at principal investigators of universities.
  So a normal user of the plugin probably does not qualify.
- **Devvit** is for apps that run on Reddit.
  It does not fit this need.

### 4.6 What a false name or a sign-in would probably change (from documents, not tested)

- **A signed-in browser.**
  The page of old Reddit says "accounts are required to access old Reddit.
  Log in, or continue without an account on reddit.com."
  So a signed-in browser can probably read old Reddit.
  The rule against automated collection still applies, and issue #142 holds this test.
- **A false client name.**
  No document tells if it opens a page.
  The real Chromium got a captcha, so a copied browser name alone would probably not be enough.
  The terms of the Data API forbid it.

## 5. Other routes of issue #157

| Route | Request | Result | In the skill? |
| --- | --- | --- | --- |
| X, oEmbed | `https://publish.twitter.com/oembed?url=https://twitter.com/jack/status/20` | 301 to `publish.x.com`, which gives 200 with the text, the author and the date | Yes: `sources/forums-and-old-web.md`, line 246, with the new host |
| Telegram | `https://t.me/s/lmwru?q=2026` | 200, 3 posts with `data-post` and `time` | Yes: the same file, line 274 |
| Mastodon | `https://mastodon.social/api/v1/timelines/tag/lostmedia?limit=5` | 200, 5 posts from 2026-12-12 to 2026-12-22. Limit: 300 requests, from the header | Yes: the same file, line 249 |

The skill has all three, so issue #157 needs no new line for them.
The Telegram channel `lmwru` is in `regions/russia-and-cis.md`, line 88.

## 6. The comments of a wiki article (part F)

### 6.1 Lost Media Wiki: CommentStreams 9.1.0

- Comments and replies are pages in the namespace 844, with names such as `CommentStreams:52f5009430e349ada3d7b606121ec38c`.
- The API modules that read are `csquerycomment` and `csqueryreply`.
  Each takes `entityid` and gives **one** item.
  The source code shows no module that lists the comments of an article.
  I did not call these two modules.
- **Semantic MediaWiki gives the list**, through `action=ask`.
  Two requests read a full discussion:

1. Find the pages.
   This request worked (200, 100 rows, with `query-continue-offset: 100`): `https://lostmediawiki.com/w/api.php?action=ask&format=json&formatversion=2&api_version=3&query=[[Comment on::+]] OR [[Reply to::+]]|?Comment on|?Reply to|?Comment title of|?Modification date|sort=Modification date|order=desc|limit=100` (encode the query).
   `Comment on` gives the article.
   `Reply to` gives the parent comment.
   `Comment title of` gives the title.
   `Comment text of` was empty in each row.
2. Read the text, the author and the date (200): `...?action=query&prop=revisions|info&rvslots=main&rvprop=ids|user|timestamp|content&titles=<page>|<page>|...`

The example is the comment "heads up" on "Magical Suite Prism Nana (partially found anime OVA series; 2015-2016)", with 4 replies:

| Author | Date | Text |
| --- | --- | --- |
| BamBampowpow | 2026-11-15T19:43:35Z | "Btw, this wiki was outdated so i gave it some edits" |
| YoshiKiller2S | 2026-11-15T19:53:51Z | "You completely broke it." |

- For one article, use `[[Comment on::<title>]]`.
  For its replies, `[[Reply to.Comment on::<title>]]` should work.
  **I did not test these two forms**, because the limit of 6 requests was used.
- The wikitext of a comment ends with `{{DISPLAYTITLE:<title>}}`: remove it.
- After an edit, `user` is the last editor.
  `parentid: 0` shows that there was no edit.
- The newest comment in the answer is from 2026-11-22, one month before the test.
  I do not know if nobody wrote since then, or if the index is late.
- These comments are useful: many tell of a find or of a dead link.

### 6.2 Lost Media Archive: ArticleCommentsController

| Request | Result |
| --- | --- |
| `DiscussionPost`, `getPosts&containerType=ARTICLE_COMMENT&limit=50` | 200, the newest comments of the whole wiki. `postCount` is 74,340 |
| `FeedsAndPosts`, `getArticleNamesAndUsernames&stablePageIds=53755` | 200, the title for a `containerId` |
| `ArticleCommentsController`, `getComments&title=Mickey Mouse Clubhouse: Mickeys Great Clubhouse Hunt Dubs&namespace=0&hideDeleted=true` | 200, 5 comment threads, and one has 7 replies |
| The same with `limit=2&page=2` | 200, 0 threads and a `prev` link to `page=1` |

- The answer has `threads`, `totalCount`, `links` and `readOnlyMode`.
- A thread has `id`, `creationDate`, `firstPost` and `posts` (the replies).
  A post has `createdBy.name`, `creationDate.epochSecond`, `jsonModel` and `attachments`.
  It has **no `rawContent`**.
- Paging is by `page`.
  The `limit` had no effect: page 2 was empty with 5 threads.
  I do not know the page size.
  Follow `links.next`.
- I did not test if a comment with many replies gives all of them.

## 7. Tests that show a break (part G)

### 7.1 The smallest live request for each route

| Route | Request | The test must check |
| --- | --- | --- |
| Forum, thread | `/thread/9440?page=1` | 15 posts. Post 60359 is the first, its author is `nostalgiaguy`, its time is 1659484191000, its text is not empty, and the page count is at least 15 |
| Forum, quote | The same page | Post 73373 has 1 quote with an author, and the new text does not hold the quoted text |
| Forum, page too large | `/thread/9440?page=99` | The reader tells that this is not page 99 |
| Forum, board | `/board/2/lost-media` | At least 25 threads, each with an ID, a title, a count of replies and a last date |
| Fandom, list | `getThreads&limit=2` | 2 threads with an ID, a title, an author and `epochSecond` |
| Fandom, thread | `getThread&threadId=4400000000000090693&responseGroup=full&limit=100` | At least 5 replies. Position 3 is by `PF2023isback` and names "The Passion of Joan of Arc" |
| Fandom, search | `discussions-search?query=spongebob&wikiId=646325&limit=5` | At least 1 result, and each result has `wikiId` 646325 |
| Fandom, comments | `getComments` for the article in 6.2 | At least 1 thread with text from `jsonModel` |
| Wiki, comments | `action=ask` for "Magical Suite Prism Nana ...", then `prop=revisions` | The comment "heads up" by `BamBampowpow`, with 4 or more replies |
| Reddit, capture | `web/20250403010931id_/https://old.reddit.com/r/lostmedia/comments/1bq1m72/...` | At least 20 comments with an author and text |

- A person can delete a thread.
  Give each test an old thread, and let the message tell "the thread is gone" apart from "the form changed".
- **The reader must fail loudly.**
  HTTP 200 with 0 posts, or a post with no author or date, is an error and not an empty result.
- Use the saved pages for the normal tests.
  CI does not run the tests with the mark `live`, so a person must start them, or a scheduled workflow must.

### 7.2 Which routes probably fail from a data centre (not tested)

| Route | Estimate | Sign |
| --- | --- | --- |
| Reddit, live | Fails | It fails from a home address already |
| `lostmediaarchive.fandom.com/wikia.php` | At risk | Cloudflare stops `/f`, `/robots.txt` and `Special:Search` of the same host |
| `lostmediawiki.com/w/api.php` | At risk | Cloudflare stops `/api.php` of the same host |
| `services.fandom.com` | Not known | No check in 4 requests |
| Forum of the Lost Media Wiki | Not known | No sign of Cloudflare in the headers (`istio-envoy`, `varnish`). The old HTTP 406 can be a rule for some addresses |
| Wayback Machine | Probably works | It gave two HTTP 503 at a slow pace |

A failed live test on a runner thus does not prove that the site changed.
Run it from a home address before you change the code.

## 8. The decisions for the maintainer

1. **The terms.**
   Does `lmt` read the forum and the Fandom Discussions, when the terms forbid automated collection?
   This is the main decision.
   A message to the staff of the Lost Media Wiki is one way to get a permission, but the terms are those of ProBoards.
2. **The interface that nobody documents.**
   Is the Fandom interface permitted under principle 3?
3. **Reddit.**
   My proposal is no live reader.
   A reader for captures works for some threads, and Arctic Shift can come back.
4. **The search of the forum.**
   It stays with `lmt search` and the user, because of the captcha.

If the answer to 1 is yes, the forum, the Fandom Discussions and the two kinds of article comments can all be built with plain HTTP and no browser.

## 9. Limits of these tests

- All tests are from one home address, on one evening.
- **I sent more requests to `web.archive.org` than your limit.**
  22 came from my script and at least 13 from `lmt archive`, thus about 35.
  `lmt` also keeps 2.5 s between requests there, and not 5 s, and some of its requests ran at the same time as those of my script.
- `lmt browser` ran 2 times of the permitted 6.
- Two result files of `lmt archive` went into `files/`.
  I deleted these two files.
  The folder is empty now, and I did not remove it.
- Not tested: a thread with more than 100 replies, a post with an uploaded file, a post of a guest or a deleted account, a forum search, `csquerycomment`, the filter for one article in `action=ask`, and each route from a data centre.
