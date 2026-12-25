# The community commands

`lmt forum` is a command group of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the group reads the community sites, and what each site gives.

The group reads the threads of the forum of the Lost Media Wiki, of the Discussions of Fandom, and of Reddit from old captures.
`docs/wiki.md` has the comments below an article, which `lmt wiki comments` reads.
`lmt forum search` costs money and needs the Kagi key, and the two other commands cost nothing and need no key.

| Command | What it reads |
| --- | --- |
| `lmt forum list [BOARD]` | The threads of a board, with a filter for words and for a period, or the main boards of the forum |
| `lmt forum thread URL` | All posts of a thread, in one text file |
| `lmt forum search WORDS` | The threads that a paid web search finds on the three sites |

| Module | Role |
| --- | --- |
| `commands/forum.py`, `commands/forum_text.py` | `list` and `thread`, and their plain text |
| `commands/forum_search.py` | `search` |
| `services/community.py` | The site of an address, the filter of a list, and one paid search for each site |
| `services/community_checks.py` | The checks of the three sites for `lmt doctor` |
| `services/proboards.py`, `services/proboards_page.py` | The forum: its requests with the captures, and the parser of its pages |
| `services/fandom_discussions.py` | The Discussions of a wiki of Fandom |
| `services/reddit_captures.py`, `services/reddit_page.py` | Reddit: the captures of a thread, and the parser of the three forms of its page |
| `services/site_captures.py`, `services/post_html.py` | What the readers of the forum and of Reddit share: the choice of a capture, and the quotes, the links and the pictures of a post |
| `services/html_text.py` | The text of an HTML element, for each reader and for the archive commands |
| `services/fandom_api.py` | The interface `wikia.php` of Fandom and the text of a post, for the Discussions and for the comments |
| `models/threads.py` | The data that each reader gives, and the errors that the readers share |

## A site and its reader

- One reader reads one site, and no reader imports another one.
- `SITES` in `community.py` has one entry for each site: the hosts, the address of a thread, the function for a thread, the function for a page of a board, and the date that sorts its boards.
  A new site needs one reader module and one entry.
- An entry with no function for a board gives `not_for_this_site`, and its field `instead` tells the user the other way.
  Reddit has such an entry.
- An address with no entry gives `unknown_site`.
- Each reader gives the same data: `Thread`, `Post`, `Quote` and `Board`.
  A field that a site does not give is null.
- The toolkit sends its true client name, and it does not sign in and does not try a captcha.
  The terms of the three sites forbid automated access, so the pace is slow and the number of pages has a limit.
  The help and the README tell the user that the risk is theirs.

## A changed page

A page that opens and holds no post must not look like an empty thread.

- `known_form` in `models/threads.py` is around each parser.
  It changes a missing part of a page or of an answer into the error `form_changed`.
- A page with no post, a post with no place for its author or its date, and a list with a count and no thread also give `form_changed`.
- An account that is gone can have no name, and then `author` is null.
- The archive does not hide this error, because the reader then needs a correction.
- For a capture, the message names the address of the capture, because the reader cannot send the user to the site for it.
- For a page of a site, the message names `tests/toolkit/commands/test_live_forum.py`, which has a live test of each route.
  Run them in one process, because the pace of a site holds only in one run, as `docs/toolkit.md` tells.
  The workflow `Live readers` runs them each week, and `CONTRIBUTING.md` tells what to do after a failure.

## A thread

- `--page` is the first page, and `--pages` is the most pages, from 1 to 50.
  A page number in the typed address has no effect.
- The file has a heading for each page with its source, and then each post with its number, author, date, edit, text, links and pictures.
  `text` has the new words of a post, and each quote is apart from it with its author, its links and the address of its post.
  A comment of Reddit also has the number of the post that it answers, so a confirmation of an answer is clear.
- `pages` has the `number`, the `archive`, the `timestamp` and the `posts` of each page.
  `archive` is `wayback` for a capture, and the two are null for a page from the site.
  `missing_pages` has the number, the reason and the code of the error of each page that no source gave.
- `page_count` is the number of pages of the thread, and `more` tells that the thread has pages after the ones of this call.
- An error after the first page keeps the pages so far, and names the other pages in `missing_pages`.
  A rate limit and a changed form are also the error of the command, with the pages as its partial result.
  After another error, the exit code is 0.

## A list

- `--match` keeps a thread when its title or its first words hold each word, with no difference between capital and small letters.
  With `--match`, the command reads 5 pages by default, and 1 page without it.
- `--from` and `--to` use the date of the last post for the forum, and the date of the thread for Fandom, because these dates sort the boards.
  So the command stops at the first page that ends before the period.
  A fixed thread can have each date, and it does not stop the command.
- The filters send no request of their own.
  `pages_read` has the numbers of the pages, and `more` tells that the board has more pages that can agree with the period.
- A list can end before the page that the site named as the next one, because a person can delete a thread.
  Then the list is complete, and this is no error.
- With no board, the filters stop with `invalid_input`, because the command then sends no request.
- A new thread moves the other ones to the next page, so the command leaves out a thread that it already has.

## The forum of the Lost Media Wiki

The forum runs on ProBoards, and it has no interface for a program (checked 2026-12-24).

- The addresses are `/thread/<id>?page=<n>` and `/board/<id>?page=<n>`, and the words of the title are not necessary.
  A page has 15 posts, or 30 threads and the fixed ones.
- The interval is 10 s, in `client/policies.py`.
- The reader knows `reply_count` and `last_post` only from the last page, so without it they are null.
- A page number after the end gives the last page, so the reader compares the number with the selected page of the page list.
- A thread or a board that does not exist gives the status 200 and a page with an error message.
  The reader gives `not_found` for it, and `bad_answer` for another message, such as one for a board with a sign-in.
- The post of a deleted account has the author "Deleted" and no link to a person.
- An uploaded file is a thumbnail in `images`, and its address is in `links`.
  The forum gives the file only to a person who signed in.
- The reader takes the first text of the profile as the author, so it also reads a name with no link.
  No test saw a post of a guest.
- A search page of the forum asks for a captcha, so the commands do not use it.
- The forum gives `lmt browser` no page in 30 s (checked 2026-12-25), so no next step names it.

When a page of a thread does not open, the reader takes its newest good capture from the Wayback Machine.

- Almost all captures are at the address with the words of the title.
  So one request with `matchType=prefix` for `/thread/<id>/` gives the captures of all pages.
- A capture can hold the error page of the forum.
  So the reader tries at most 5 captures of a page, with larger steps to the older ones.
- The reason in `missing_pages` tells if the archive has no capture, if its captures hold no post, or if it gave no list.
- The archive gives at most 5,000 captures in one list, and a warning tells when the list is cut.
- A capture can be older than the last pages of a thread.
  So its count of the pages ends the read only when the forum gives nothing more, and the captures of later pages add to the count.
  A warning tells when the count is not from the forum, and it names captures of much larger page numbers.
- After a refusal, a rate limit or a thread that is gone, the reader sends the forum no more requests in this call.
  Two failures in a row have the same effect.
  A refusal or a rate limit of the archive also ends its requests.
- With `--no-archive`, the page goes into `missing_pages`.

## The Discussions of Fandom

Each wiki of Fandom can have Discussions, at `<wiki>/f`, and the pages use the interface `/wikia.php` (checked 2026-12-24).
A wiki with no Discussions gives the status 404, and the command gives `not_found`.

- The requests use the policy of the wikis, with 5 s between two requests to one host.
- `getThread` gives the first post and at most 100 replies.
  The first answer has no link to the next part, also when the thread has more replies.
  So the reader sends the ID of the newest post as `pivot`, and the answer has the 100 replies after it.
- The reader reads the parts in order, so `--page 3` also needs the requests for the pages 1 and 2.
- The wiki leaves out a removed post, and the numbers of the posts then have a gap.
  The reader stops when it has as many replies as the wiki counts, or at an empty answer.
  A warning tells when the wiki counts more replies than it gave.
  No reply at all for a count of more than 100 gives `form_changed`.
- The text comes from `jsonModel`.
  An old post has it empty, and then the text comes from `rawContent`.
- `modificationDate` also changes at a vote, so the time of an edit comes from the newest revision.
- `getThreads` also gives the categories with their addresses, and `getForum` gives the threads of one category.
  A list has no date of the last post.
- The Wayback Machine has no posts of the Discussions, so a page that fails is missing, and no next step names the archive.
- A page of a list after the end gives `invalid_input`, as for a thread.

## Reddit

Reddit gives a program the status 403 or a sign-in, and a captcha to `lmt browser` (checked 2026-12-24).
So `lmt forum thread` reads a thread only from its captures in the Wayback Machine, and Reddit gets no request.
There is no list of threads, and `lmt forum search` finds them.

- The address must have the subreddit and the ID: `/r/<name>/comments/<id>`, with anything after it.
  A post on a profile has `/user/<name>/` in the place of the subreddit.
  The address of one comment gives the full thread.
  The archive had no capture at `redd.it/<id>` or at `/comments/<id>`, so such an address gives `invalid_input` with no request.
- The archive keeps `www.reddit.com` and `old.reddit.com` apart, so the reader asks for two lists of captures.
  When one list fails, the reader continues with the other one and gives a warning.
  It uses only the address of a full thread, and not the one of a comment or of the data of the page.
- The reader takes the newest capture that has comments, from at most 5 tries with larger steps to the older ones.
  A capture of the present form often has only the first post, because the page loads its comments later.
  When no tried capture has comments, the newest one with the first post is the result.
  When a rate limit of the archive stopped the tries, this result is the partial one of the error `rate_limited`.
- A thread is one page, with `archive` `wayback`, so no next step names `--page`.
  `reply_count` is the count of Reddit, and `last_post` is null when the capture does not have all of the comments.
  A warning then gives the two counts, and names `lmt archive list --match prefix` for the captures of single comments.
- With no capture that has the thread, the error is `no_capture`, and the next step is the user.
  When the archive itself failed, the error is the one of the archive.
- `--page` above 1 and `--no-archive` leave nothing to read, so they give `invalid_input`.

A capture has one of three forms:

| Form | Sign | Where the facts are |
| --- | --- | --- |
| The old one: `old.reddit.com`, and all pages before about 2018 | `div.thing.link` | In the visible elements, because an old capture has no attributes for the author and the date |
| About 2018 to 2023 | `[data-test-id=post-content]` | In the JSON of `window.___r`, and the text is in the elements |
| The present one | `shreddit-post` | In the attributes of `shreddit-post` and `shreddit-comment` |

- When a page has none of the signs, such as a page that asks for a sign-in, the reader tries an older capture.
- A removed comment has no author and no text.
  In a capture of 2015 it also has no ID, so its address is the one of the thread.

## A search of the three sites

`lmt forum search` is `lmt search` with the limits to the three sites: `forums.lostmediawiki.com`, `lostmediaarchive.fandom.com/f` and `reddit.com/r/lostmedia`.
It sends nothing to the search of a site.
`docs/search.md` tells how the search works, and `docs/costs.md` tells about the money.

- Each site is one paid request, so each site has its own full list of results.
  `--site` takes the names `forum`, `fandom` and `reddit`, or a part of a site that a reader reads.
  A place inside another one of the same call, also a subdomain, gets no request of its own.
- The command uses the options, the request, the rows, the ledger and the log of `lmt search`.
  `search_options.py` and `search_text.py` hold the parts that the two commands share.
- `groups` has the results of each site, and `thread_url` of a row is the address for `lmt forum thread`, or null for another page.
- The cost limit counts all requests before the first one.
- When the service fails for one site, the command continues with the next one, and `not_read` names the site.
  After a refusal, a rate limit, a query that the service cannot use or a ledger that fails, it sends no more, and this error is the one of the command.
  The groups so far are the partial result of the error.
  When the ledger fails after the service gave its answer, that answer is also a group, because it cost money.
- With no key, the next step names the web search of the harness with `site:`, and `lmt forum list --match`.

## The errors

| Code | Exit code | When |
| --- | --- | --- |
| `unknown_site` | 2 | No reader reads the host of the address |
| `not_for_this_site` | 2 | The site has no such command, and the next step names another way |
| `not_found` | 2 | The site does not have the thread, the board or the category |
| `invalid_input` | 2 | The address is not the one of a thread or of a board, or `--page` is after the end. For Reddit, also a short address or `--no-archive` |
| `form_changed` | 4 | A page opened, and the reader does not know its form |
| `no_capture` | 4 | The Wayback Machine has no capture that holds the thread of Reddit |
| `bad_answer` | 4 | The forum gave another message in place of the page |

`lmt forum search` also gives the errors of a paid search, which `docs/search.md` and `docs/costs.md` have.
