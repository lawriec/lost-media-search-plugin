# The community commands

`lmt forum` is a command group of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the group reads the community sites, and what each site gives.

The group reads the threads of the forum of the Lost Media Wiki and of the Discussions of Fandom.
`docs/wiki.md` has the comments below an article, which `lmt wiki comments` reads.
The commands cost nothing and need no key.

| Command | What it reads |
| --- | --- |
| `lmt forum list [BOARD]` | The threads of a board, with a filter for words and for a period, or the main boards of the forum |
| `lmt forum thread URL` | All posts of a thread, in one text file |

| Module | Role |
| --- | --- |
| `commands/forum.py`, `commands/forum_text.py` | The two commands, and their plain text |
| `services/community.py` | The site of an address, and the filter of a list |
| `services/proboards.py`, `services/proboards_page.py` | The forum: its requests with the captures, and the parser of its pages |
| `services/fandom_discussions.py` | The Discussions of a wiki of Fandom |
| `services/fandom_api.py` | The interface `wikia.php` of Fandom and the text of a post, for the Discussions and for the comments |
| `models/threads.py` | The data that each reader gives, and the errors that the readers share |

## A site and its reader

- One reader reads one site, and no reader imports another one.
- `SITES` in `community.py` has one entry for each site: the hosts, the function for a thread, the function for a page of a board, and the date that sorts its boards.
  A new site needs one reader module and one entry.
- An entry with no function for a command gives `not_for_this_site`, and its field `instead` tells the user the other way.
  Reddit has such an entry, and the command sends it no request.
- An address with no entry gives `unknown_site`.
- Each reader gives the same data: `Thread`, `Post`, `Quote` and `Board`.
  A field that a site does not give is null.
- The toolkit sends its true client name, and it does not sign in and does not try a captcha.
  The terms of the two sites do not permit a program, so the pace is slow and the number of pages has a limit.

## A changed page

A page that opens and holds no post must not look like an empty thread.

- `known_form` in `models/threads.py` is around each parser.
  It changes a missing part of a page or of an answer into the error `form_changed`.
- A page with no post, a post with no place for its author or its date, and a list with a count and no thread also give `form_changed`.
- An account that is gone can have no name, and then `author` is null.
- The archive does not hide this error, because the reader then needs a correction.
- The message names `tests/toolkit/commands/test_live_forum.py`, which has a live test of each route.
  These tests share one state folder, so the pace of a site also holds from one test to the next one.
  Run them in one process, because another process has another folder.

## A thread

- `--page` is the first page, and `--pages` is the most pages, from 1 to 50.
  A page number in the typed address has no effect.
- The file has a heading for each page with its source, and then each post with its number, author, date, edit, text, links and pictures.
  `text` has the new words of a post, and each quote is apart from it with its author, its links and the address of its post.
- `pages` has the number, the source, the time of the capture and the count of the posts of each page.
  `missing_pages` has the number and the reason of each page that no source gave.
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
- With no board, the filters stop with `invalid_input`, because the command then sends no request.
- A new thread moves the other ones to the next page, so the command leaves out a thread that it already has.

## The forum of the Lost Media Wiki

The forum runs on ProBoards, and it has no interface for a program (checked 2026-12-24).

- The addresses are `/thread/<id>?page=<n>` and `/board/<id>?page=<n>`, and the words of the title are not necessary.
  A page has 15 posts, or 30 threads and the fixed ones.
- The interval is 10 s, in `client/policies.py`.
- A page number after the end gives the last page, so the reader compares the number with the selected page of the page list.
- A thread or a board that does not exist gives the status 200 and a page with an error message.
  The reader gives `not_found` for it, and `bad_answer` for another message, such as one for a board with a sign-in.
- The post of a deleted account has the author "Deleted" and no link to a person.
- An uploaded file is a thumbnail in `images`, and its address is in `links`.
  The forum gives the file only to a person who signed in.
- The reader takes the first text of the profile as the author, so it also reads a name with no link.
  No test saw a post of a guest.
- A search page of the forum asks for a captcha, so the commands do not use it.

When a page of a thread does not open, the reader takes its newest good capture from the Wayback Machine.

- Almost all captures are at the address with the words of the title.
  So one request with `matchType=prefix` for `/thread/<id>/` gives the captures of all pages.
- A capture can hold the error page of the forum.
  So the reader tries at most 5 captures of a page, with larger steps to the older ones.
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
- The Wayback Machine has no posts of the Discussions, so a page that fails is missing.

## The errors

| Code | Exit code | When |
| --- | --- | --- |
| `unknown_site` | 2 | No reader reads the host of the address |
| `not_for_this_site` | 2 | The site has no such command, and the next step names another way |
| `not_found` | 2 | The site does not have the thread, the board or the category |
| `invalid_input` | 2 | The address is not the one of a thread or of a board, or `--page` is after the end |
| `form_changed` | 4 | A page opened, and the reader does not know its form |
| `bad_answer` | 4 | The forum gave another message in place of the page |
