# 0004: Community sites, the search log and one form, technical specification of the community sites

Status: Complete

For [PRD 0004](prd.md).

This file gives the structure and the interfaces of `lmt forum` and `lmt wiki comments`.
The PRD holds the decisions, and this file does not change them.
The mark "Proposed:" shows a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
The facts of each site are from the record `records/2026-12-24-research-community-sites.md`, which this file calls "the record".
The rules for each new command are in [spec-forms.md](spec-forms.md).

## The modules

Proposed:

| Layer | Module | Content |
| --- | --- | --- |
| `commands` | `forum.py`, with `forum_text.py` | The options and the results of `lmt forum` |
| `commands` | `wiki_comments.py`, a part of `wiki.py` | The new subcommand `comments` |
| `commands` | `forum_search.py`, a part of `forum.py`, and `search_text.py` | The subcommand `search`, and the parts that it shares with `lmt search` |
| `services` | `community.py`, `community_checks.py` | The site of an address, the three subcommands for each site, and the checks of `lmt doctor` |
| `services` | `proboards.py` with `proboards_page.py`, `fandom_discussions.py`, `reddit_captures.py` with `reddit_page.py` | One reader for each site: the requests and the parser |
| `services` | `site_captures.py`, `post_html.py` | What the readers of the forum and of Reddit share |
| `services` | `fandom_api.py` | The call of `wikia.php` and the text of a post, for the Discussions and the comments of an article |
| `services` | `wiki_comments.py` | The comments of an article, for CommentStreams and for Fandom |
| `models` | `threads.py` | `Board`, `Thread`, `Post` and `Quote`, which each reader gives, and the errors that the readers share |

One reader knows one site, and no reader imports another reader.

## The sites

| Address | Reader | What works |
| --- | --- | --- |
| `forums.lostmediawiki.com` | `proboards` | `search`, `list`, `thread` |
| `<name>.fandom.com`, also with a language part | `fandom_discussions` | `search` for the Lost Media Archive, `list`, `thread` |
| `reddit.com`, `www.reddit.com`, `old.reddit.com`, `redd.it` | `reddit_captures` | `search`, and `thread` from a capture |
| Each other host | None | The code `unknown_site`, exit code 2. The next step names the three sites and `lmt browser` |

A subcommand that a site does not have gives the code `not_for_this_site`, exit code 2, and the next step names the other way.

## The model

| Thing | Fields |
| --- | --- |
| `Thread` | `site`, `id`, `url`, `title`, `author`, `created`, `last_post`, `reply_count`, `board`, `first_words`, `sticky` |
| `Post` | `number`, `id`, `url`, `author`, `created`, `edited`, `text`, `quotes`, `links`, `images`, `removed`, `reply_to` |
| A quote | `author`, `post_url`, `text`, `links`, `images` |
| `Board` | `site`, `id`, `url`, `name`, `thread_count` |

- A field that a site does not give is `null`.
- `text` is the new text of the post, with each quote taken out.
- A date is ISO 8601 in UTC.
- A reader fails loudly: a page with HTTP 200 and no post, or a post with no place for its author or its date, gives the code `form_changed`, exit code 4.
  It is not an empty result.
  The next step names the live test of the route, and the archive where the archive can have the page.
  For a capture of Reddit, it names the user.
- A thread, a board or a category that the site does not have gives `not_found`, exit code 2.

## lmt forum thread

`lmt forum thread <URL> [--page N] [--pages N] [--out PATH] [--no-archive]`

- The command reads each page of the thread and writes one text file.
  The file has the title, the address, and each post with its number, author, date, text, quotes and links.
- The result has `thread`, `pages` (for each page: `number`, `archive`, `timestamp`, `posts`), `missing_pages`, `page_count`, `more`, `post_count` and `path`.
  `archive` is `wayback` for a capture, and the two are null for a page from the site.
- Proposed: `--page` is the first page to read, and `--pages` is the most pages for one call, as in `lmt torrent search`.
  The default is 50 pages, which is also the most.
  With more pages, the result tells which pages it read, and `--page 51` reads the next ones.
- A rate limit (exit code 5) or `form_changed` (exit code 4) is the error of the command, with the pages so far as the partial result, and another failed page goes into `missing_pages` with exit code 0.
- `--no-archive` reads only the live site, and a page that does not open goes into `missing_pages`.

### The forum of the Lost Media Wiki

- The request is `https://forums.lostmediawiki.com/thread/<id>?page=<n>`, with the client name of the toolkit.
- A post is a row `tr` with the ID `post-<id>` and the class `post`, and a page has 15 of them.
- The record, section 2.2, gives the place of the author, the date, the text, the quotes, the links, the pictures and the edit.
- The date is in `data-timestamp` of the first `abbr.o-timestamp` of the post, in milliseconds.
  The timestamp of a quote is in seconds.
- A quote is a `div.quote` with the attributes `author` and `source`, and quotes can be nested.
- The page count is the largest `page=N` of `ul.ui-pagination`, and the current page has no such link.
- A page number that is too large gives the last page.
  So the reader compares the page that it asked for with the selected page.
- The address of a post is `/thread/<id>?page=<n>#post-<id>`.
- The parser is an HTML parser, because the order of the attributes changes from post to post.
- A thread that does not exist gives the status 200 with an error page, so a capture can also hold such a page.
- When a page does not open, the reader takes the newest good capture with status 200 from the Wayback Machine, through `services/wayback_machine.py`.
  The captures are at the address with the words of the title, `/thread/<id>/<words>?page=<n>`, so one prefix query gives the captures of all pages.
  A page with no capture goes into `missing_pages`.
- After a refusal or two failures in a row, the reader sends the forum no more requests in this call.
- A deleted account has the author "Deleted" with no link (thread 19317).
- An uploaded file is a thumbnail in the message with a link `/attachment/download/<n>`, which a guest cannot open.
- No test saw a post of a guest, in 4 pages of threads and 90 rows of boards.
  The author is the first text of `.mini-profile`, with a link or with none.

### The Discussions of Fandom

- The request is `https://<wiki>/wikia.php?controller=DiscussionThread&method=getThread&threadId=<id>&responseGroup=full&limit=100&sortDirection=ascending`.
- The address of a thread for a person is `https://<wiki>/f/p/<threadId>`, and the command takes this form.
- The reader takes the text from `jsonModel` first, because `rawContent` can be empty.
  The links are in the marks of the type `link`, and the pictures are in `_embedded.attachments`.
- The reader sorts the posts by `position`.
- For more replies, the reader sends `pivot` with the ID of the newest post that it has.
  The first answer has no `next` link, also for a thread of 524 replies (thread 2088482692399105275 of the wiki on The Elder Scrolls).
  The reader stops at the count of the wiki or at an empty answer, because the wiki leaves out a removed post.
- `edited` comes from `latestRevision`, because `modificationDate` also changes with no edit.
- An old post has no `jsonModel`, and then the text comes from `rawContent`.
- A thread of Fandom is a flat list with no quote, so `quotes` is empty.
- A post with `isDeleted` or `isContentSuppressed` is in the file with that mark and with no text.

### Reddit

- The command sends no request to Reddit.
- It lists the captures of the thread address in the Wayback Machine, for `www.reddit.com` and `old.reddit.com`, and takes the newest capture with status 200 that holds comments.
  It tries at most 5 captures, with larger steps to the older ones.
  With no such capture, it takes the newest one with the first post, and a warning says that the capture holds no comments.
- The address needs the subreddit and the ID.
  A short address such as `redd.it/<id>` gives `invalid_input`, because the archive had no capture of it.
  `--no-archive` and `--page` above 1 also give it, because they leave nothing to read.
- The reader parses three forms of a page into posts: `shreddit-comment` elements, `div.thing.comment` elements, and the form of about 2018 to 2023, whose facts are in the script `window.___r`.
  The record, section 4.3, does not name the last one: the build found it in captures from 2020 and 2021.
- The reader does not read the part at `/svc/shreddit/comments/`.
  For thread 1clnxrk, that part had 10 comments of 94, and an older capture of the page had 90.
- `Post` has `reply_to`, the number of the post that a comment answers.
  Without it, a reader of the file cannot see which answer the author confirmed.
- The page of the result has `archive: wayback` and the time of the capture as `timestamp`, and a warning says that later posts are missing.
- With no good capture, the code is `no_capture`, exit code 4, and the next step is the user and the blind spots.
- **Arctic Shift.**
  When the Reddit package starts, it sends the two requests of the record, section 4.2, and looks at the headers: an answer from a store (`cf-cache-status: STALE`) does not count.
  If the service answers, `thread` first asks `/api/comments/tree`, and `list` asks `/api/posts/search` for one subreddit.
  If it does not answer, the package builds none of this, and its report proposes an issue.
  It did not answer on 2026-12-24 at 23:39 UTC, so the package built none of this.

## lmt forum list

`lmt forum list <board URL> [--words WORDS] [--limit N] [--from DATE] [--to DATE] [--page N] [--pages N]`

- The result has `board`, `threads`, `boards`, `pages_read`, `more`, `since` and `until`.
- **The forum.**
  The request is `https://forums.lostmediawiki.com/board/<id>/<name>?page=<n>`, with 30 threads for each page and the last activity first.
  A thread is a row `tr` with the ID `thread-<id>`, and the record, section 2.3, gives its cells.
  `first_words` comes from the attribute `title` of `td.main`.
  `--page` gives the first page, and `--pages` the most pages for one call, from 1 to 5.
  Proposed: the default is 1 page, and 5 pages with `--words`.
  With no board, the command gives the four boards that the skill names.
- **Fandom.**
  The request is `controller=DiscussionThread&method=getThreads&limit=100&sortKey=creation_date`, or `controller=DiscussionForum&method=getForum&forumId=<id>` for one category.
  The answer of `getThreads` also has the categories, and the command gives them in `boards` when the address names no category.
- **Reddit.**
  `not_for_this_site`, unless Arctic Shift answers.
- `--words` keeps a thread when its title or its first words hold each word, with no difference between capital and small letters.
  It sends no request.
- `--from` and `--to` use the date of the last post for the forum, and the date of the thread for Fandom.
  The help says so.

## lmt forum search

`lmt forum search WORDS [--site NAME] [--from DATE] [--to DATE]`

- The command runs the search of `lmt search` one time for each site, with these limits: `forums.lostmediawiki.com`, `lostmediaarchive.fandom.com/f` and `reddit.com/r/lostmedia`.
- `--site` takes `forum`, `fandom` or `reddit`, or a part of a site such as `reddit.com/r/tipofmytongue` or `spongebob.fandom.com/f`.
  It takes one value or more, and each one is one paid request.
- It is a paid command: it needs the Kagi key and an investigation folder, each request goes into the ledger, and the cost limit applies before the first request.
- The result has `groups`, one for each site, and each row has the fields of a result of `lmt search`.
  Proposed: a row whose address is a thread also has `thread_url`, the address for `lmt forum thread`.
- The help and the summary of the result say: "This is `lmt search` with the three community sites."
- With no key, the code is `no_key`, and the next step names the web search of the harness with `site:`, and `lmt forum list --words`.
- When one request fails, the other groups stay as the partial result of the error, and `not_read` names the sites with no result.
  After a refusal, a rate limit or a query that the service cannot use, the command sends no more requests.

## lmt wiki comments

`lmt wiki comments <wiki> TITLE... [--out PATH]`

- **The Lost Media Wiki** runs CommentStreams 9.1.0, and a comment is a page in the namespace 844.
  - Step 0: one request of `lmt wiki page` with no text finds the redirects and the titles that do not exist, because the queries give no error for them.
  - Step 1: `action=ask` with the query `[[Comment on::<title>]]` gives the comment pages of one article, and `[[Reply to.Comment on::<title>]]` gives the replies.
    The two forms work, also in one request with `OR` between them.
  - Step 2: `action=query&prop=revisions` gives the text and the author of each page.
    For an edited comment, one more request gives its first author.
  - The reader removes `{{DISPLAYTITLE:...}}` from the end of the text.
- **Fandom.**
  The request is `wikia.php?controller=ArticleCommentsController&method=getComments&title=<title>&namespace=0&hideDeleted=true`.
  A page has 20 comments with their replies, and `page` starts at 0.
  The reader goes on while the answer has `links.next`, for at most 50 pages.
  It takes the text from `jsonModel`, and from `renderedContent` for an old comment.
- Each other wiki gives `no_comments_interface`, exit code 2.
- The result has, for each title, `missing`, `total`, `more` and `comments`, with `author`, `created`, `edited`, `title`, `text`, `links`, `images` and `replies`.
  A title with no comments gives an empty list, and a title that fails goes into `not_read`, with `title` and `code`.
  `code` is the code of the error, or null for a page that is no article.

## The pace and the limits

| Host | Interval | Other limit |
| --- | --- | --- |
| `forums.lostmediawiki.com` | 10 s | 5 pages of a board for one call, 50 pages of a thread for one call |
| Each wiki of Fandom, `wikia.php` | 5 s, from the policy of the wikis | None |
| `lostmediawiki.com`, `/w/api.php` | The interval that `lmt wiki` has now | None |
| `web.archive.org` | The interval that `lmt archive` has now | None |

`client/policies.py` gets the interval of the forum, for its exact host.
The requests to Fandom use `POLICY` of `services/wiki_api.py`, which has 5 s now, because `client/policies.py` finds only an exact host.
`/api.php` of `lostmediawiki.com` gives a check, and `/w/api.php` works, as `lmt wiki` already knows.

## The tests

- **Saved pages.**
  `tests/toolkit/recordings/` gets saved pages of each route: two thread pages and one board page of the forum, a thread and a list of Fandom, the comments of one article of each wiki, and one capture of each Reddit form.
  The recorder of `docs/recordings.md` makes them.
  Proposed: the saved pages of the forum keep only the rows that a test reads, so that the repo holds little text of other people.
- **Cases.**
  A quote and a nested quote, an edit, a page number that is too large, a missing page that comes from a capture, a page with no post, a deleted post, and a thread with more than 100 replies.
- **Live tests.**
  The record, section 7.1, gives the smallest request for each route and what the test checks.
  Each test uses an old thread, and its message tells "the thread is gone" apart from "the form changed".
- **lmt doctor.**
  It gets three checks: `LMW forum`, `Fandom Discussions` and `Reddit captures`.
  Each one sends the smallest request of its route.
- **The weekly run.**
  A new workflow, `Live readers`, runs the live tests of the readers on an Ubuntu runner, one time each week and when a person starts it.
  The present workflow `Live on Windows` does not change.
  GitHub runs a schedule only from the default branch, so the package tests the routes from a runner one time with a temporary job in its pull request, and removes the job before the merge.
  If that is not possible, the first runs after the release show which sites refuse the address of a runner, and the list for the maintainer says so.
  Such a test gets a mark that keeps it out of the schedule, and `CONTRIBUTING.md` tells a person to run it before each release.

## The docs, the skill and the README

- `docs/community.md` is the new home for the readers, and `AGENTS.md` lists it.
  `docs/wiki.md` gets the comments, and `docs/doctor.md` the three checks.
- `docs/principles.md`, principle 3, gets the exception of the PRD.
- `sources/lost-media-community.md` of the skill tells how to use the commands, and it loses the sentence that the forum refuses a script.
- `sources/blind-spots.md` says that Reddit reads only through the Wayback Machine.
  Its row "Forums with a block for scripts" no longer gives the forum of the Lost Media Wiki as an example.
- `README.md`:
  - "What the agent cannot read": the forum goes out of the list, and the line on Reddit says "only old captures of a thread".
  - "Responsibility": the terms of the three sites forbid automated access, and the risk is the risk of the user.
- The help of `lmt forum` has the same two facts: the terms, and Reddit through the Wayback Machine.

## Open points

- The cause of the HTTP 406 that the skill recorded for the forum: not settled.
  No test of 2026-12-24 gave it, and the build of the readers did not meet it, so the skill no longer has it.
- Which routes a GitHub runner can reach: all of them.
  On 2026-12-25, each live test of the forum, of Fandom and of the captures of Reddit passed on an Ubuntu runner, so no test has a mark that keeps it out of the schedule.
