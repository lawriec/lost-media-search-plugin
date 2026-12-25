# The wiki command

`lmt wiki` is a command group of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the command reads a wiki.

It reads each site that runs on MediaWiki, through its API: Wikipedia, Wikimedia Commons, the Lost Media Wiki, the wikis of Fandom and others.
The HTML pages of many wikis give a challenge to a program, and their API answers.
The command costs nothing and needs no key.

| Command | What it reads |
| --- | --- |
| `lmt wiki search WIKI WORDS` | A search in the text of the articles, in the titles, or for the start of a title |
| `lmt wiki page WIKI [TITLE...]` | The text of one page, with its sections, its external links and its titles in other languages, or the texts of many pages. `--titles-file` gives titles from a file |
| `lmt wiki comments WIKI TITLE...` | The comments below the articles of the Lost Media Wiki or of a wiki of Fandom |
| `lmt wiki history WIKI TITLE` | The revisions of a page, also of one period |
| `lmt wiki log WIKI TITLE` | The logs of a title, for example its deletion, also of one period |
| `lmt wiki category WIKI NAME` | The pages of a category |
| `lmt wiki item NAME` | The Wikidata item of a person or a work: its names and its IDs in other databases |

| Module | Role |
| --- | --- |
| `commands/wiki.py` | The commands, with their JSON result |
| `commands/wiki_comments.py` | The command `comments`, with its text file |
| `commands/wiki_options.py`, `commands/wiki_text.py` | Parts of `wiki.py`: the options with the titles of `page`, and the results with their lines of plain text |
| `services/wiki.py` | The search, the category, the history, the logs, and the checks of `lmt doctor` |
| `services/wikidata.py` | The item |
| `services/wiki_pages.py` | The text of pages, for `page` and for the option `--text` of a list |
| `services/wiki_comments.py` | The comments, for each of the two kinds of wiki |
| `services/wiki_api.py` | The address of the API, the pace, the errors, and the lists that come in parts |

## The address of a wiki

`WIKI` is a host, with a language part when the wiki has one, such as `lostmedia.fandom.com/es`, or the full address of an `api.php`.

- The command asks `/w/api.php` and then `/api.php` for the facts of the site.
  For a host of Fandom, the order is the opposite one.
- A wrong path gives an error page, a refusal or an empty page, so only a failure of the two paths stops the command.
  A refusal of one path gives `http_status` when the other path has no API.
  An error of the server after the retries stops the command at once.
- `cache/wikis.json` in the state folder keeps the address for 30 days, with the form of the address of an article, the language, the word for a category and the Wikidata ID of the site.
  When a kept address has no API, the command removes it, and the next run looks for the API again.
- `wiki` in the result is the host that answered.
  For example, `lostmedia.fandom.com` redirects to `lostmediaarchive.fandom.com`.

## The requests

- One policy, `wiki_api.POLICY`, is for each wiki and for Wikidata: 5 s between two requests to one host, 10 s for a connection and 45 s for data.
  Wikipedia gives 429 after about 10 fast requests.
- Each wiki of Fandom has its own pace.
  A test sent 30 requests to one wiki of Fandom in 6 s and then one to a second wiki, and met no limit (checked 2026-12-23).
- A request to a site of Wikimedia has `maxlag=5`, so the servers can refuse it when they are busy.
- An error of the API has the status 200, with the field `error` in the body.
  The errors `FailedToCallUnifiedSearch`, `cirrussearch-too-busy-error` and `maxlag` are temporary, and the client sends the request again, as `docs/http.md` tells.
  It reads the field and not the text, because an article can hold the same words.

## The lists

`search`, `history`, `log` and `category` give a list.

- One request gives at most 500 rows, or 50 with their text or with their current titles.
  The command sends more requests up to `--limit`.
- `resume_key` continues a list.
  The file `wiki/<key>.json` in the state folder holds the place of the next part and the question, for 30 days.
  So a key of another question stops with `resume_not_found`.
- When an error stops the list after the first part, the partial result has the rows, the texts and a `resume_key`.
  An error in the first part gives no partial result, so the same command starts again.
- `--text` writes the text of each page into one file, each one below a line with its title and its address.
  `path` in the result names the file.

## A period

`history` and `log` take `--from` and `--to`.

- The two options are the ones of `lmt archive`, and `docs/archives.md` gives the forms of a time.
  The period includes the full year, month or day, and the times are in UTC.
- The API takes the start and the end in the order of the list.
  So `log`, and `history` with `--newest`, send the end of the period as the start.
- For a period with no revision, the API gives the page and leaves out its list of revisions.
  Only a page with no `pageid` is missing, so an empty period gives no warning.
- `since` and `until` in the result are the two times in the form of ISO 8601, and the summary names them.
  A `resume_key` continues only the list of the same period.
- `change` of the oldest revision in a period is null, unless it is the first one of the page.
- `--from` after `--to` stops with `bad_range`, and the command sends no request.

## The search

- The command names the kind of its search in each request, because with no kind the Lost Media Wiki searches only the titles.
- `--titles` finds also an old title, which is now a redirect.
  The command asks for the page of each result, so `title` is the current title and `found_as` is the old one.
- The search in the text of the Lost Media Wiki also finds the page of an old title, which holds only `#REDIRECT` and the new title.
  The command asks for each result whose snippet starts with `#`, so that an old status is never a `title`.
- Fandom and Wikipedia refuse `--titles` with the error `search-title-disabled`.
  The command then stops with `title_search_off` and names `--prefix`, and for a site of Wikimedia also `intitle:`.
- `--prefix` in the namespace 14 reads the list of all categories, because a category can have members and no page.
  For the same reason, it does not go with `--text`.
- A wiki of Wikimedia takes `intitle:` and `insource:` in the words of a search.
  The Lost Media Wiki and Fandom give an empty list for them, and the help of the command tells it.
  When such a search on a wiki that is not of Wikimedia gives an empty list, the summary names the operator as the probable cause.
  The word "probably" is there because another wiki can have the search engine of Wikimedia.
- Fandom has a different search engine, which gives no snippets and no total.

## A page

- `page` with one title follows a redirect, and it also gives the lists of the page.
  stdout shows at most 25 rows of each list, and a file has the full ones.
- `page` with several titles sends 50 of them in one request, or fewer when the address becomes too long, and it gives only the texts.
  Each title has its row, in the same order, also when two titles redirect to one page.
  One file has all the texts, each one below a line with its title and its address.
- `--plain` asks for the text with no markup.
  Fandom does not have it, and some pages of other wikis have none, so the file then has wikitext, with a warning.
- With `--section`, the wiki numbers the sections again from 1, and the command gives the numbers of the full page.
- `--revision` gets its text from the number alone, and a warning tells when it is a text of another page.
- A page that does not exist has `missing: true` with exit code 0, and a warning names `lmt wiki log`.
  A title of another wiki, such as `fr:Paris`, is also missing.
- `history` does not follow a redirect, because the old text of a merged article is in the history of the old title.
  `change` is null when the revision before is not in the list.
- `moved_to` in an entry of `log` is the new title after a move.
- `category` takes a name with the word `Category:`, or with that word in the language of the wiki, or with no word.

## The titles of many pages

`page` takes titles as arguments, from the file of `--titles-file`, or from the two.

- The file has one title on each line, and `-` reads the standard input.
  A byte order mark, a CR LF, the spaces at the ends of a line and an empty line do not count.
- The titles of the arguments come first, and a repeated title counts one time.
- The number of titles decides the form of the result, and not their source.
  So one title from a file gives the lists of the page, and it goes with `--section`, `--revision` and `--plain`.
- These inputs stop with `invalid_input` before a request: no title, a file that is not UTF-8, and a title with the character `|`.
  The API reads `|` as the end of a title, and a line of a list of `lmt` has it between the title and the address.
- Another character that no title can have, such as `[`, does not stop the request, and the page of that title is missing (checked 2026-12-24).

`not_read` is a list of the titles that got no answer, each one with `title` and `code`, the code of its error.

- After an error of one request, such as `wiki_error`, `no_answer` or a status 500, the command continues with the next 50 titles.
- After an error that each later request also gets, or that asks the program to stop, it sends no more requests.
  These are `rate_limited`, a refusal with the status 401 or 403 or with a challenge, and an error of the proxy or of a certificate.
- It also stops after three requests in a row that fail, because the client already sent each one up to 5 times.
- The titles after a stop are in `not_read` with the code of that stop.
- The command gives the partial result with the last error, which is the error of the stop when there was one.
  Its exit code is the one of that error, and `next` tells to give only the titles in `not_read`.
- When no request got an answer, there is no partial result, and the same command starts again.
- With more than 25 titles in `not_read`, stdout shows 25 rows of each list, and a file has the full ones.
- The command writes the texts at the end of its work, so a command that the user or the harness stops keeps none.

## The comments

`comments` reads the articles that the titles name, and follows a redirect.
Only an article has comments, so another page goes into `not_read` with a warning, and its `code` is null.
A title that does not exist has `missing: true`, as in `page`, because the wiki gives the same empty answer for it and for an article with no comments.
The text file has all comments, and `total` counts the comments with no replies.

**The Lost Media Wiki** uses the extension CommentStreams (checked 2026-12-24).

- Each comment and each reply is a page in the namespace 844.
  The semantic data of the wiki tells the article of a comment, and the comment of a reply.
- One request with `action=ask` gives the comments and the replies of an article: `[[Comment on::<title>]] OR [[Reply to.Comment on::<title>]]`.
  `query-continue-offset` starts the next part.
- The texts come with `prop=revisions`, and the command removes the hidden title at the end of a text.
- The newest revision has the name of the last editor.
  So an edited comment needs one more request for its first author.
- The oldest comment is first, and a reply has no replies.
- The semantic data can name a comment that somebody deleted, and a warning gives the count of these and of their replies.
  A comment that has a page and no text gives `form_changed`.

**Fandom** gives the comments through `wikia.php`, as `docs/community.md` tells.

- A page has 20 comments with their replies, the newest comment first, and the numbers of the pages start at 0.
  The command reads at most 50 pages of an article.
- `more` is true when the article has comments that the command did not read.
  An error after the first page keeps the comments so far, and the title is also in `not_read`.
- The answer has no fact about an edit, so `edited` is null.
- An old comment has only `renderedContent`, which is HTML.
- A count with no comment gives `form_changed`.

Each other wiki gives `no_comments_interface`, and the talk page has its discussion.

## The item

- `item` finds the item from the title of an article on a wiki of Wikimedia, or from a Q number.
- With no item for the title, it searches Wikidata for the name, and `matches` has at most 5 items.
- `names` starts with the original title, the native label or the name in the own language, when the item has one.
- `external_ids` starts with the property that has the lowest number, because the large databases have the oldest properties.
- `cache/wikidata-properties.json` in the state folder keeps the name of each property.
  When Wikidata does not give the names, the IDs stay, with a warning.

## The errors

| Code | Exit code | When |
| --- | --- | --- |
| `no_wiki_api` | 2 | The text is not an address, or the paths give no API |
| `title_search_off` | 2 | The wiki refuses `--titles` |
| `no_comments_interface` | 2 | `comments` with a wiki that is not the Lost Media Wiki and not of Fandom |
| `form_changed` | 4 | `comments` got an answer with an unknown form |
| `resume_not_found` | 2 | The key is not from this list, or it is too old |
| `invalid_input` | 2 | `--text` with a list of categories, options of `page` that do not go together, titles that it cannot use, or an `item` from a wiki that is not of Wikimedia |
| `no_file` | 2 | The file of `--titles-file` does not exist, or it is locked |
| `wiki_error` | 4 | Another error of the API, or a temporary one after the retries. The message has the code and the text of the wiki |
| `http_status` | 4 | The wiki refuses the program |
| `rate_limited` | 5 | The limit of the wiki, with the partial result when a part was complete |
