# Wikis

This file tells how to search and read Wikipedia, the Lost Media Wiki, Fandom wikis and Wikidata with `lmt wiki`.
It covers also the edit history, deleted articles and dead wikis.

- The wikis
- Search
- Page text
- Edit history and old revisions
- Deleted Wikipedia articles
- The Lost Media Wiki
- Fandom wikis
- Dead wikis
- Wikidata: authority IDs

## The wikis

`lmt wiki` reads each wiki that runs on MediaWiki, through its API.
Use it, and not the HTML pages.
Some wikis refuse a script on their pages and answer it on the API.

| Wiki | Name for the command |
| --- | --- |
| Wikipedia | `en.wikipedia.org` (change `en` for another language) |
| Wikimedia Commons, for pictures, sound and video | `commons.wikimedia.org`, with `--namespace 6` for its files |
| Lost Media Wiki | `lostmediawiki.com` |
| Lost Media Archive | `lostmediaarchive.fandom.com`, to which `lostmedia.fandom.com` redirects |
| Other Fandom wikis | `<name>.fandom.com`, or `<name>.fandom.com/<language>` |
| EverybodyWiki | `en.everybodywiki.com` |

## Search

```bash
lmt wiki search en.wikipedia.org '"unfinished film" "Jerry Lewis"'
```

- **The text or the titles.**
  The command searches the text of the articles, and `--titles` searches only the titles.
  Wikipedia and Fandom refuse `--titles`, so use `--prefix` there with the start of the title.
- **Operators.**
  Wikipedia accepts `intitle:` and `insource:`.
  Trap: the Lost Media Wiki and Fandom do not accept them, and give an empty list (checked 2026-12).
- **A busy search.**
  The search of Wikimedia Commons often gives the error `cirrussearch-too-busy-error` (checked 2026-12).
  The command tries it again, and after its last try, repeat the search some minutes later.

## Page text

```bash
lmt wiki page en.wikipedia.org "The Day the Clown Cried"
```

- **The sources of a page.**
  `external_links` gives each source address, and a dead address can have an archived copy.
- **The talk page.**
  Read the title `Talk:<title>`, because editors link sources there that the article does not keep.
- **The titles in other languages.**
  `languages` gives them, for a search in the language of the media.
  A long list is only in full in the file that the output names.
- **Text with no markup.**
  Add `--plain` for one page of Wikipedia or the Lost Media Wiki, because Fandom does not have it.
- **Many pages.**
  Give all the titles in one command, because one request reads 50 of them.
  For a long list, write one title on each line of a file, and use `--titles-file`.

## Edit history and old revisions

Old revisions can hold names, claims and links that later edits removed.

```bash
lmt wiki history en.wikipedia.org "The Day the Clown Cried" --limit 500
lmt wiki history en.wikipedia.org "The Day the Clown Cried" --from 2005 --to 2006-06 --limit 500
lmt wiki page en.wikipedia.org "The Day the Clown Cried" --revision 20954246
```

- **The revisions to read.**
  Read the first ones.
  Then read each one before or after a large `change`, where an edit removed or added much text.
- **One period.**
  When a source gives the date of a change, read only that period of a long history with `--from` and `--to`.
  `lmt wiki log` takes them too.

## Deleted Wikipedia articles

A reader with no account cannot get the text or the history of a deleted article (checked 2026-12).
Use these routes in this order:

1. **A redirect or a merge.**
   If the old title is now a redirect, its history is still there.
   Run `lmt wiki history` on the old title, and read the last full revision with `--revision`.
   The size falls to some tens of bytes at the redirect.
2. **The logs.**
   They give the date and the reason of the deletion, the link to its discussion, and sometimes the user who made the article:

```bash
lmt wiki log en.wikipedia.org "Heat Melts Cube"
```

3. **The deletion discussion.**
   Read the page `Wikipedia:Articles for deletion/<title>`.
   It gives what the editors found, the sources that they named, and the people who knew the subject.
   The title of a later nomination ends with `(2nd nomination)`.
4. **The talk page.**
   Try it, because some stay after the deletion.
5. **An archived copy** of `en.wikipedia.org/wiki/<title>` in the Wayback Machine.
6. **EverybodyWiki.**
   It copied some articles before their deletion (checked 2026-12), so search it.
7. **A request for the text.**
   The user can ask at "Wikipedia:Requests for undeletion" for the text as a draft or by e-mail, with an account.

## The Lost Media Wiki

The HTML pages give a Cloudflare challenge, but `lmt wiki` reads them (checked 2026-12).
The title of an article has the form "Title (status and short description; year)".
An example is "The Day the Clown Cried (partially found unreleased Jerry Lewis drama film; 1972)".

- **Articles of one kind.**
  Search the titles for a status word and a kind of media:

  ```bash
  lmt wiki search lostmediawiki.com '"existence unconfirmed" commercial' --titles
  ```

  Trap: when the status changes, editors rename the article, and the search also finds the old title.
  So read `title`, which has the present status, and not `found_as`.

- **Articles of one country.**
  Search the titles for the nationality word, such as "Filipino" and not "Philippines", because the short descriptions use it.
  Then search also for the name of the country, for its channels.

- **A name or a word in the text.**
  Search the text for a person, a company or a channel, because the title seldom names them.

- **All articles with one status.**
  The categories are `Completely lost media`, `Partially found media`, `Partially lost media`, `Found media`, `Existence unconfirmed` and `Non-existence confirmed` (checked 2026-12):

```bash
lmt wiki category lostmediawiki.com "Existence unconfirmed"
```

- **How other people found media of the same kind.**
  Read the found articles in bulk, and look for the route of each find.
  The first line gets the text of 50 found articles, and the second one gets found articles of one kind of media:

  ```bash
  lmt wiki category lostmediawiki.com "Found media" --text
  lmt wiki search lostmediawiki.com '"found" commercial' --titles --text
  ```

  Use `--resume` for the next 50.
  For only some pages of a category, the help of `lmt wiki page` has an example with `--titles-file`.

## Fandom wikis

The pages of the Lost Media Archive and the other Fandom wikis refuse a script with a challenge, but `lmt wiki` reads them (checked 2026-12).

- **A title that you know in part.**
  Use `lmt wiki search <wiki> "<start of the title>" --prefix`.
- **The search of Fandom.**
  Its results are often weak, and it gives no snippets.
  So search with several different words, and read each page to see why it matches.
- **A wiki in another language.**
  Give the language part too, such as `doblaje.fandom.com/es`.

## Dead wikis

When a wiki is gone, find what it held:

1. **The list of its pages.**
   Read the archived copy of `Special:AllPages` in the Wayback Machine.
   On a Fandom wiki the address is `https://<name>.fandom.com/wiki/Special:AllPages`, and the older address was `https://<name>.wikia.com/wiki/Special:AllPages`.
   It gives also the titles of the pages that have no capture.
   Trap: on a large wiki, the page is an index of ranges.
   Each range is a different address with `from=`, with its own captures or none.
2. **The archived pages.**
   List all archived addresses under `/wiki/` of the dead wiki in the Wayback Machine.
   Read the captures of the titles that you need.
3. **The feeds of the changes.**
   A feed can hold the full text of a page that has no capture, also of a deleted page.
   It gives the full text of each new page, and the changed lines of each edit.
   List the captures under `Special:RecentChanges` and `Special:NewPages`, and read the addresses with `feed=rss` or `feed=atom`.
   On a wiki that is not on Fandom, the address is often `index.php?title=Special:RecentChanges&feed=rss`.
   Read each capture, because one feed holds only the last changes before its date:

```bash
lmt archive list "lostmedia.wikia.com/wiki/Special:RecentChanges" --match prefix
```

4. **A dump of the wiki on the Internet Archive.**
   WikiTeam saves many wikis there, with their history and images.
   Search the items with the query `collection:wikiteam AND subject:"<host of the wiki>"`, for example `subject:"dubdb.fandom.com"`.
   The file `<host>-<date>-history.xml.zst` of a dump holds the text of each revision.

## Wikidata: authority IDs

A Wikidata item links a person or a work to the records of libraries and databases, which a web search often does not show.

```bash
lmt wiki item "Jim Henson"
```

- **The databases.**
  `external_ids` gives the IDs of a person at VIAF, MusicBrainz, GND, IMDb and Discogs.
  It also gives the records of national libraries, such as the Library of Congress, the National Diet Library and the BnF.
  A work has other databases.
  The output shows 25 of the IDs, and the file that it names has all of them.

- **The address of a record.**
  The page `https://www.wikidata.org/wiki/Property:<number>` gives the form of the address for each ID.

- **A person or a work with no Wikipedia article.**
  `matches` gives the items with that name, and the command also takes a Q number.

- **A search that the command cannot do.**
  The query service at `https://query.wikidata.org/sparql` answers a simple query (checked 2026-12).
  This line finds the item with the IMDb ID `nm0001402`:

  ```bash
  curl -sG -A "lost-media-toolkit" https://query.wikidata.org/sparql --data-urlencode format=json --data-urlencode 'query=SELECT ?item WHERE {?item wdt:P345 "nm0001402"}'
  ```

  Trap: a large query can get no answer in 60 s, so make the query small.
