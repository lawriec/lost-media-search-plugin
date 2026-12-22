# Wikis

This file tells how to search and read Wikipedia, the Lost Media Wiki, Fandom wikis and Wikidata through the MediaWiki API.
It covers also the edit history, deleted articles and dead wikis.

- The API of each wiki
- Search
- Page text
- Edit history and old revisions
- Deleted Wikipedia articles
- The Lost Media Wiki
- Fandom wikis
- Dead wikis
- Wikidata: authority IDs
- VIAF: the forms of a name
- Pace, limits and traps

## The API of each wiki

These wikis use one API, so each line below works on each wiki: change only the address of `api.php`.
Use the API and not the HTML pages, because some wikis refuse a script on their pages and answer it on the API.

| Wiki | API address |
| --- | --- |
| Wikipedia | `https://en.wikipedia.org/w/api.php` (change `en` for another language) |
| Lost Media Wiki | `https://lostmediawiki.com/w/api.php` |
| Lost Media Archive | `https://lostmediaarchive.fandom.com/api.php` (`lostmedia.fandom.com` redirects to it) |
| Other Fandom wikis | `https://<name>.fandom.com/api.php`, or `https://<name>.fandom.com/<language>/api.php` |
| EverybodyWiki | `https://en.everybodywiki.com/api.php` |
| Wikidata | `https://www.wikidata.org/w/api.php` |

For another wiki, try `/w/api.php` and then `/api.php`, and the correct address gives JSON:

```bash
curl -sL -A "lost-media-toolkit" "https://lostmediawiki.com/w/api.php?action=query&meta=siteinfo&format=json&formatversion=2"
```

## Search

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode list=search --data-urlencode 'srsearch="unfinished film" "Jerry Lewis"' --data-urlencode srlimit=20 --data-urlencode format=json --data-urlencode formatversion=2
```

- **Operators.**
  Wikipedia accepts `intitle:` and `insource:` in `srsearch`.
  Trap: the Lost Media Wiki and Fandom do not accept them.
- **The text of the articles on the Lost Media Wiki.**
  Add `srwhat=text`.
  Trap: with no `srwhat`, this wiki searches only the titles (checked 2026-12).
  So an empty result does not prove that it has nothing on a name.

## Page text

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode "page=The Day the Clown Cried" --data-urlencode redirects=1 --data-urlencode "prop=wikitext|externallinks" --data-urlencode format=json --data-urlencode formatversion=2
```

- **The sources of a page.**
  `externallinks` gives each source address, and a dead address can have an archived copy.
- **The talk page.**
  Read the title `Talk:<title>`, because editors link sources there that the article does not keep.
- **Plain text with no markup.**
  Use `action=query&prop=extracts&explaintext=1&titles=<title>`.
  Wikipedia and the Lost Media Wiki have it, and Fandom does not (checked 2026-12).
  Trap: it gives the full text of only one page for each request.
- **Many pages in one request.**
  Put up to 50 titles in `titles=`, with `|` between them:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode prop=revisions --data-urlencode rvprop=content --data-urlencode rvslots=main --data-urlencode redirects=1 --data-urlencode "titles=The Day the Clown Cried|Jim Henson" --data-urlencode format=json --data-urlencode formatversion=2 | jq -r '.query.pages[] | "== \(.title)\n\(.revisions[0].slots.main.content)"' > files/wiki-pages.txt
```

## Edit history and old revisions

Old revisions can hold names, claims and links that later edits removed.

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode prop=revisions --data-urlencode "titles=The Day the Clown Cried" --data-urlencode "rvprop=ids|timestamp|user|comment|size" --data-urlencode rvlimit=50 --data-urlencode rvdir=newer --data-urlencode format=json --data-urlencode formatversion=2
```

- **The revisions to read.**
  `rvdir=newer` starts with the first revision, and a large change of `size` shows where an edit removed or added much text.
- **One old revision.**
  Read it with its `revid`:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode oldid=20954246 --data-urlencode "prop=wikitext|externallinks" --data-urlencode format=json --data-urlencode formatversion=2
```

## Deleted Wikipedia articles

A reader with no account cannot get the text or the history of a deleted article (checked 2026-12).
Use these routes in this order:

1. **A redirect or a merge.**
   If the old title is now a redirect, its history is still there.
   Run the history line on the old title without `redirects=1`, and read the last full revision with its `revid`.
   Its `size` falls to some tens of bytes at the redirect.
2. **The logs.**
   They give the date and the reason of the deletion, the link to its discussion, and sometimes the user who made the article:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode list=logevents --data-urlencode "letitle=Heat Melts Cube" --data-urlencode "leprop=type|title|timestamp|user|comment" --data-urlencode format=json --data-urlencode formatversion=2
```

3. **The deletion discussion.**
   Read it with the page text line and the title `Wikipedia:Articles for deletion/<title>`.
   It gives what the editors found, the sources that they named, and the people who knew the subject.
   The title of a later nomination ends with `(2nd nomination)`.
4. **The talk page.**
   Try it with the page text line, because some stay after the deletion.
5. **An archived copy** of `en.wikipedia.org/wiki/<title>` in the Wayback Machine.
6. **EverybodyWiki.**
   It copied some articles before their deletion (checked 2026-12), so run the search line on its API.
7. **A request for the text.**
   The user can ask at "Wikipedia:Requests for undeletion" for the text as a draft or by e-mail, with an account.

## The Lost Media Wiki

The HTML pages give a Cloudflare challenge, but the API works (checked 2026-12).
The title of an article has the form "Title (status and short description; year)".
An example is "The Day the Clown Cried (partially found unreleased Jerry Lewis drama film; 1972)".

- **Articles of one kind.**
  Search the titles for a status word and a kind of media:

  ```bash
  curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode generator=search --data-urlencode 'gsrsearch="existence unconfirmed" commercial' --data-urlencode gsrwhat=title --data-urlencode gsrlimit=50 --data-urlencode redirects=1 --data-urlencode format=json --data-urlencode formatversion=2
  ```

  Trap: when the status changes, editors rename the article and the old title becomes a redirect.
  So some results have a new status: read the current title of each result.

- **Articles of one country.**
  Search the titles for the nationality word, such as "Filipino" and not "Philippines", because the short descriptions use it.
  Then search also for the name of the country, for its channels.

- **A name or a word in the text.**
  Set `gsrwhat` to `text`:

```bash
curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode generator=search --data-urlencode gsrsearch=obituary --data-urlencode gsrwhat=text --data-urlencode gsrlimit=50 --data-urlencode redirects=1 --data-urlencode format=json --data-urlencode formatversion=2
```

- **All articles with one status.**
  The categories are `Completely lost media`, `Partially found media`, `Partially lost media`, `Found media`, `Existence unconfirmed` and `Non-existence confirmed` (checked 2026-12):

```bash
curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode list=categorymembers --data-urlencode "cmtitle=Category:Existence unconfirmed" --data-urlencode cmlimit=500 --data-urlencode format=json --data-urlencode formatversion=2
```

- **How other people found media of the same kind.**
  Read the found articles in bulk, 50 full articles in each request, and look for the route of each find.
  Save them to a file, because 50 articles are about 700 KB:

  ```bash
  curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode generator=categorymembers --data-urlencode "gcmtitle=Category:Found media" --data-urlencode gcmtype=page --data-urlencode gcmlimit=50 --data-urlencode prop=revisions --data-urlencode rvprop=content --data-urlencode rvslots=main --data-urlencode format=json --data-urlencode formatversion=2 > files/found-articles-1.json
  jq -r '.query.pages[] | "== \(.title)\n\(.revisions[0].slots.main.content)"' files/found-articles-1.json > files/found-articles-1.txt
  jq -r .continue.gcmcontinue files/found-articles-1.json
  ```

  For the next 50, add `gcmcontinue=<the value of the last line>`.
  For one kind of media, use the search of the titles as the generator.
  Put `generator=search`, `gsrsearch="found" commercial`, `gsrwhat=title`, `gsrlimit=50` and `redirects=1` in place of `generator=categorymembers` and the `gcm` parameters.
  Then the next part is `gsroffset`.

## Fandom wikis

The pages of the Lost Media Archive and the other Fandom wikis refuse a script with a challenge, but their API works (checked 2026-12).
Use `curl -sL`, because an old address of a Fandom wiki redirects to the new one:

```bash
curl -sGL -A "lost-media-toolkit" https://lostmediaarchive.fandom.com/api.php --data-urlencode action=query --data-urlencode prop=revisions --data-urlencode "titles=Chuckles The Clown (Found 80's Premium Rate Telephone Service Ad)" --data-urlencode "rvprop=ids|timestamp|user|comment|size" --data-urlencode rvlimit=50 --data-urlencode format=json --data-urlencode formatversion=2
```

- **A title that you know in part.**
  Use `list=allpages` with `apprefix=<start of the title>`.
- **The search of Fandom.**
  It is a different engine: it gives no snippets, it refuses `srwhat=title`, and its results are often weak.
  Trap: it sometimes gives the error `FailedToCallUnifiedSearch`, so wait some seconds and send it again (checked 2026-12).

## Dead wikis

When a wiki is gone, find what it held:

1. **The list of its pages.**
   Read the archived copy of `Special:AllPages` in the Wayback Machine.
   On a Fandom wiki the address is `https://<name>.fandom.com/wiki/Special:AllPages`, and the older address was `https://<name>.wikia.com/wiki/Special:AllPages`.
   It gives also the titles of the pages that have no capture.
   Trap: on a large wiki, the page is an index of ranges.
   Each range is a different address with `from=`, with its own captures or none.
2. **The archived pages.**
   List all archived addresses under `/wiki/` of the dead wiki in the Wayback Machine, and read the captures of the titles that you need.
3. **The feeds of the changes.**
   A feed can hold the full text of a page that has no capture, also of a deleted page.
   It gives the full text of each new page, and the changed lines of each edit.
   List the captures under `Special:RecentChanges` and `Special:NewPages`, and read the addresses with `feed=rss` or `feed=atom`.
   On a wiki that is not on Fandom, the address is often `index.php?title=Special:RecentChanges&feed=rss`.
   Read each capture, because one feed holds only the last changes before its date:

```bash
lmt wayback "lostmedia.wikia.com/wiki/Special:RecentChanges" --match prefix
```

4. **A dump of the wiki on the Internet Archive.**
   WikiTeam saves many wikis there, with their history and images.
   Search the items with the query `collection:wikiteam AND subject:"<host of the wiki>"`, for example `subject:"dubdb.fandom.com"`.
   The file `<host>-<date>-history.xml.zst` of a dump holds the text of each revision.

## Wikidata: authority IDs

A Wikidata item links a person or a work to the records of libraries and databases, which a web search often does not show.

- **The main IDs of a person.**
  This line gets them from the title of the Wikipedia article.
  They are the IDs of VIAF, the Library of Congress (LCNAF), MusicBrainz, GND, the National Diet Library (NDL), the Bibliothèque nationale de France (BnF), IMDb and Discogs:

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbgetentities --data-urlencode sites=enwiki --data-urlencode "titles=Jim Henson" --data-urlencode props=claims --data-urlencode format=json | jq -c '.entities[] | {id, ids: (.claims | {VIAF: .P214, LCNAF: .P244, MusicBrainz: .P434, GND: .P227, NDL: .P349, BnF: .P268, IMDb: .P345, Discogs: .P1953} | map_values([.[]?.mainsnak.datavalue.value]))}'
```

- **All external IDs, for a work.**
  A work has other ID properties, and the page `https://www.wikidata.org/wiki/Property:<number>` names each property:

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbgetentities --data-urlencode sites=enwiki --data-urlencode "titles=The Day the Clown Cried" --data-urlencode props=claims --data-urlencode format=json | jq -r '.entities[] | .id as $q | .claims[][] | select(.mainsnak.datatype == "external-id") | "\($q) \(.mainsnak.property) \(.mainsnak.datavalue.value)"'
```

- **A person or a work with no Wikipedia article.**
  Find the item with a search, then use `ids=<Q number>` in place of `sites` and `titles`:

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbsearchentities --data-urlencode "search=Jim Henson" --data-urlencode language=en --data-urlencode limit=5 --data-urlencode format=json
```

- **A search that these lines cannot do.**
  The query service at `https://query.wikidata.org/sparql` answers a simple query (checked 2026-12).
  This line finds the item with the IMDb ID `nm0001402`:

  ```bash
  curl -sG -A "lost-media-toolkit" https://query.wikidata.org/sparql --data-urlencode format=json --data-urlencode 'query=SELECT ?item WHERE {?item wdt:P345 "nm0001402"}'
  ```

  Trap: a large query can get no answer in 60 s, so make the query small.

Without `jq`, leave out the pipe and read `claims`, which is large: about 140 KB for a famous person.

## VIAF: the forms of a name

VIAF joins the name records of many national libraries, so it gives the forms of a name in other languages and scripts, and pen names.
Use it before you search in the catalogue or the language of another country, also for a person with no Wikidata item.

Find the number of the person, then list the forms of the name (checked 2026-12):

```bash
curl -sGL -A "lost-media-toolkit" -H "Accept: application/json" https://viaf.org/viaf/AutoSuggest --data-urlencode "query=Jim Henson" | jq -r '.result[] | "\(.viafid) \(.nametype) \(.displayForm)"'
curl -sL -A "lost-media-toolkit" -H "Accept: application/json" https://viaf.org/viaf/46762408 | jq -r '[.[] | to_entries[] | select(.key | test("mainHeadings|x400s")) | .value | .. | objects | select(.code? == "a") | .content] | unique[]'
```

Trap: without the `Accept` header, the two addresses give an HTML page.

## Pace, limits and traps

- **The pace.**
  Send one request at a time, and wait 5 s between requests.
  Trap: after about 10 fast requests, Wikipedia gives HTTP 429 and no JSON (checked 2026-12), so put many titles in one request.
- **A long series of requests to Wikipedia.**
  Add `maxlag=5`, and when the error is `maxlag`, wait and send the request again.
- **The User-Agent.**
  Keep the one of these lines, because Wikipedia refuses a request without one with HTTP 403 (checked 2026-12).
- **The limits for a reader with no account.**
  One request gives 500 revisions without their text, 50 with their text, and 500 search results (checked 2026-12).
  The `continue` object gives the next part.
- **A large page.**
  Its wikitext can be tens of KB, so save the result in `files/` and read the parts that you need.
- **A wrong path of `api.php`.**
  It gives HTTP 403 on the Lost Media Wiki, and a redirect to a page that refuses you on Fandom (checked 2026-12).
