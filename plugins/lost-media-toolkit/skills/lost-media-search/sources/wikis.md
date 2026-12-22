# Wikis

This file tells how to search and read Wikipedia, the Lost Media Wiki, Fandom wikis and Wikidata through the MediaWiki API, with the edit history, deleted articles and dead wikis.

- The API of each wiki
- Search
- Page text
- Edit history and old revisions
- Deleted Wikipedia articles
- The Lost Media Wiki
- Fandom wikis
- Dead wikis
- Wikidata: authority IDs
- Traps

## The API of each wiki

These wikis use one API, so each line below works on each wiki: change only the address of `api.php`.
Use the API and not the HTML pages, because the API gives clean JSON, and some wikis refuse automated readers of their pages.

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

- Wikipedia accepts `intitle:` and `insource:` in `srsearch`.
  The Lost Media Wiki and Fandom do not accept them.
- On the Lost Media Wiki, this line searches only the titles, so add `srwhat=text` to search the text (checked 2026-12).
- The results include redirects, so on the Lost Media Wiki use `generator=search` with `redirects=1`, as in its title search below.

## Page text

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode "page=The Day the Clown Cried" --data-urlencode redirects=1 --data-urlencode "prop=wikitext|externallinks" --data-urlencode format=json --data-urlencode formatversion=2
```

- `externallinks` gives each source address of the page, and a dead address can have an archived copy.
- For plain text with no markup, use `action=query&prop=extracts&explaintext=1&titles=<title>`.
  Wikipedia and the Lost Media Wiki have it, and Fandom does not (checked 2026-12).
- Read a talk page with the title `Talk:<title>`, because editors link sources there that the article does not keep.

## Edit history and old revisions

Old revisions can hold names, claims and links that later edits removed.
For example, look at the first revision of the Wikipedia article on *The Day the Clown Cried*, from 2005.
It links to a fan page and a script file that the current article does not have (checked 2026-12).

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode prop=revisions --data-urlencode "titles=The Day the Clown Cried" --data-urlencode "rvprop=ids|timestamp|user|comment|size" --data-urlencode rvlimit=50 --data-urlencode rvdir=newer --data-urlencode format=json --data-urlencode formatversion=2
```

- `rvdir=newer` starts with the first revision, and a large change of `size` shows where an edit removed or added much text.
- Read one old revision with its `revid`:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode oldid=20954246 --data-urlencode "prop=wikitext|externallinks" --data-urlencode format=json --data-urlencode formatversion=2
```

## Deleted Wikipedia articles

A reader with no account cannot see the text or the history of a deleted article: `prop=deletedrevisions` gives `permissiondenied` (checked 2026-12).
But much remains:

1. If the article became a redirect, or editors merged it into another article, its history is still there.
   Run the history line on the old title without `redirects=1`, and read the last full revision with its `revid`.
   For example, the history of "Fuzz Academy" holds the full article before it became a redirect (checked 2026-12).
2. The logs give the date of the deletion, the reason, the link to the deletion discussion, and the date and the user of the creation:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode list=logevents --data-urlencode "letitle=Heat Melts Cube" --data-urlencode "leprop=type|title|timestamp|user|comment" --data-urlencode format=json --data-urlencode formatversion=2
```

3. Read the deletion discussion with the page text line and the title `Wikipedia:Articles for deletion/<title>`.
   It gives what the editors found, the sources that they named, and the people who knew the subject.
   The title of a later nomination ends with `(2nd nomination)`.
4. The talk page is usually deleted with the article, but check it with the page text line.
5. Look for an archived copy of `en.wikipedia.org/wiki/<title>` in the Wayback Machine.
   Some deleted articles have a copy.
6. EverybodyWiki copied some articles before their deletion (checked 2026-12), so run the search line on its API.
7. The user can ask at "Wikipedia:Requests for undeletion" for the text as a draft or by e-mail.
   This needs the user's account, so it is a step of the user.

## The Lost Media Wiki

The HTML pages of the Lost Media Wiki give a Cloudflare challenge, but its API works (checked 2026-12).
The title of an article has the form "Title (status and short description; year)", for example "The Day the Clown Cried (partially found unreleased Jerry Lewis drama film; 1972)".
So a search of the titles for a status word and a kind of media finds articles of one kind:

```bash
curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode generator=search --data-urlencode 'gsrsearch="existence unconfirmed" commercial' --data-urlencode gsrwhat=title --data-urlencode gsrlimit=50 --data-urlencode redirects=1 --data-urlencode format=json --data-urlencode formatversion=2
```

- When the status changes, editors rename the article, and the old title becomes a redirect.
  So some results have a new status: read the current title of each result.
- The default of this API is a search of the titles only (checked 2026-12).
  So an empty result does not prove that the wiki has nothing on a name.
  To search the text of the articles, set `gsrwhat` to `text`:

```bash
curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode generator=search --data-urlencode gsrsearch=obituary --data-urlencode gsrwhat=text --data-urlencode gsrlimit=50 --data-urlencode redirects=1 --data-urlencode format=json --data-urlencode formatversion=2
```

- The status categories give a full list: `Completely lost media`, `Partially found media`, `Partially lost media`, `Found media`, `Existence unconfirmed` and `Non-existence confirmed` (checked 2026-12).

```bash
curl -sG -A "lost-media-toolkit" https://lostmediawiki.com/w/api.php --data-urlencode action=query --data-urlencode list=categorymembers --data-urlencode "cmtitle=Category:Existence unconfirmed" --data-urlencode cmlimit=500 --data-urlencode format=json --data-urlencode formatversion=2
```

## Fandom wikis

The Lost Media Archive and the other Fandom wikis refuse automated readers of their pages with a challenge, but their API works (checked 2026-12).
Use `curl -sL`, because an old address of a Fandom wiki redirects to the new one:

```bash
curl -sGL -A "lost-media-toolkit" https://lostmediaarchive.fandom.com/api.php --data-urlencode action=query --data-urlencode prop=revisions --data-urlencode "titles=Chuckles The Clown (Found 80's Premium Rate Telephone Service Ad)" --data-urlencode "rvprop=ids|timestamp|user|comment|size" --data-urlencode rvlimit=50 --data-urlencode format=json --data-urlencode formatversion=2
```

- The search of Fandom is a different engine: it gives no snippets, it refuses `srwhat=title`, and its results are often weak.
  For a title that you know in part, use `list=allpages` with `apprefix=<start of the title>`.
- The search sometimes gives the error `FailedToCallUnifiedSearch`, so wait some seconds and send it again (checked 2026-12).

## Dead wikis

When a wiki is gone, find what it held:

1. Read the archived copy of its page `Special:AllPages` in the Wayback Machine.
   On a Fandom wiki the address is `https://<name>.fandom.com/wiki/Special:AllPages`, and the older address was `https://<name>.wikia.com/wiki/Special:AllPages`.
   It lists the titles of the pages, also of the pages that have no capture.
   On a large wiki, the page is an index of ranges, and each range is a different address with `from=`, with its own captures or none.
2. List all archived addresses under `/wiki/` of the dead wiki in the Wayback Machine, and read the captures of the titles that you need.
3. Look for a dump of the wiki on the Internet Archive, where WikiTeam saves many wikis with their history and images.
   Search the items with the query `collection:wikiteam AND subject:"<host of the wiki>"`, for example `subject:"dubdb.fandom.com"`.
   The file `<host>-<date>-history.xml.zst` of a dump holds the text of each revision.

## Wikidata: authority IDs

A Wikidata item links a person or a work to the records of libraries and databases, which a web search often does not show.
One line gets the item of a Wikipedia article and its main authority IDs.
These are the IDs of VIAF, the Library of Congress (LCNAF), MusicBrainz, GND, the National Diet Library, the Bibliothèque nationale de France, IMDb and Discogs.

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbgetentities --data-urlencode sites=enwiki --data-urlencode "titles=Jim Henson" --data-urlencode props=claims --data-urlencode format=json | jq -c '.entities[] | {id, ids: (.claims | {VIAF: .P214, LCNAF: .P244, MusicBrainz: .P434, GND: .P227, NDL: .P349, BnF: .P268, IMDb: .P345, Discogs: .P1953} | map_values([.[]?.mainsnak.datavalue.value]))}'
```

A work has other ID properties, so for a work, get all external IDs (the page `https://www.wikidata.org/wiki/Property:<number>` names each property):

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbgetentities --data-urlencode sites=enwiki --data-urlencode "titles=The Day the Clown Cried" --data-urlencode props=claims --data-urlencode format=json | jq -r '.entities[] | .id as $q | .claims[][] | select(.mainsnak.datatype == "external-id") | "\($q) \(.mainsnak.property) \(.mainsnak.datavalue.value)"'
```

- With no Wikipedia article, find the item with a search, then use `ids=<Q number>` in place of `sites` and `titles`:

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbsearchentities --data-urlencode "search=Jim Henson" --data-urlencode language=en --data-urlencode limit=5 --data-urlencode format=json
```

- Without `jq`, leave out the pipe and read `claims`, which is large: about 140 KB for a famous person.
- For a search that these lines cannot do, the query service at `https://query.wikidata.org/sparql` answers a simple query (checked 2026-12).
  A large query can get no answer in 60 s, so make the query small.
  This line finds the item with the IMDb ID `nm0001402`:

```bash
curl -sG -A "lost-media-toolkit" https://query.wikidata.org/sparql --data-urlencode format=json --data-urlencode 'query=SELECT ?item WHERE {?item wdt:P345 "nm0001402"}'
```

## Traps

- Keep the User-Agent of these lines, because Wikipedia refuses a request without one with HTTP 403 (checked 2026-12).
- Send one request at a time, with a pause, because the wikis limit automated readers.
  Follow a redirect with `curl -L`.
  On Wikipedia, add `maxlag=5` to a long series of requests, and when the error is `maxlag`, wait and send it again.
- `formatversion=2` gives simpler JSON: the pages come as a list, and the flags are `true`.
- The limits for a reader with no account: 500 revisions for each request without their text, 50 with their text, and 500 search results (checked 2026-12).
  The `continue` object gives the next part.
- A page with its wikitext can be tens of KB, so save a large result in `files/` and read the parts that you need.
- A wrong path of `api.php` gives HTTP 403 on the Lost Media Wiki, and a redirect to a page that refuses you on Fandom (checked 2026-12).
