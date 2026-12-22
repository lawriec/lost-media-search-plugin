# Web search

This file tells how to search the web with the built-in web search and with `lmt search`.
It gives the operators, the date filters, the region searches and the use of query suggestions.

- Select the search
- Search with lmt search
- Operators
- Dates
- Regions
- Query suggestions
- Searches that find lost media
- When a search gives nothing
- Traps

## Select the search

Use the built-in web search for the first quick look, because it is fast and it needs no install.
Then use `lmt search` as the main route, for these reasons:

- It asks more than one index, and no index has all pages.
- It gives the results that an engine has for one country or one language.
- It can search only for videos, files, images, news or music.
- It sends your operators to the engine.
  The built-in web search can ignore them and not tell you.
- It gives the suggestions of an engine, which are words that other people type.

`lmt search` runs the program SearXNG on this computer.
A plain search asks Google, Yahoo, DuckDuckGo, Qwant and Yandex, and smaller indexes, such as Wiby and Neocities for personal sites and BoardReader for forums.
The first run downloads about 150 MB and takes about one minute.
The engines `wikipedia`, `wikidata` and `openstreetmap` are off until the user sets `LMT_CONTACT` to an e-mail address or a web page.
SearXNG then asks Wikipedia and Wikidata in each plain search.
It sends the address to them, to Keenable, Mwmbl and Reader Funded in each plain search, and to some other engines when you name them, so let the user decide.
Wikipedia gives a result only when the query is the title of a page.
`sources/wikis.md` reads the wikis without it.

## Search with lmt search

```bash
lmt search '"About Dressy Sally" Pinwheel' --json
```

- Put the query in single quotation marks, because the double ones are a part of the query.
  Write an apostrophe in the query as `'\''`, because a plain one ends the query.
- `results` gives the `title`, the `url`, a short `content` and the `engines` of each result.
  Two engines that give the same page are one source, and not two.
- A long list goes to a file, and `results` then holds only the first results.
  Read all of the file that `files` names.
- `unresponsive_engines` gives each engine that did not answer, with its reason.
  Read it for each search, because a search with no answer from Google is a weaker search.
- `empty_engines` gives each engine that answered with no result.
  Some sites refuse in this way, for example Bandcamp and BTDigg, so this does not show that they have no page.
- `--page 2` gives the next page.
  For a rare title, read more pages until a page gives nothing new, because engines put popular pages first.
  Google gives at most 5 pages here, so change the query when you need more.

A category asks other engines:

```bash
lmt search 'Pinwheel Nickelodeon 1980' --category videos
```

- `videos` asks YouTube, Bing Videos, PeerTube sites and more.
- `files` asks torrent indexes and Wikimedia Commons, and `magnet` in a result is the link of the torrent.
- `images`, `news` and `music` are the other categories.

To ask only some engines, name them:

```bash
lmt search 'clockman pinwheel' --engines yahoo
```

- The name of the Google engine is `google cse`.
  Put a name with a space in quotation marks, and separate two names with a comma: `--engines 'google cse,yahoo'`.
- The named engines replace the usual ones.

## Operators

These are operators of Google.
Another engine can ignore one, or refuse the query (checked 2026-12).

| Operator | Use | Example |
| --- | --- | --- |
| `"..."` | The exact phrase. Use two or more phrases to make the search narrow. | `"Clockman" "Nickelodeon"` |
| `-word`, `-site:` | Remove a word or a site that fills the list. | `"About Dressy Sally" -site:youtube.com` |
| `OR`, `( )` | One of the words. Write `OR` in capitals. | `("lost episode" OR "missing episode") pinwheel` |
| `site:` | One site and its subdomains, or one country domain. | `site:lostmediawiki.com clockman` |
| `intitle:` | The word is in the title of the page. | `intitle:"clockman" pinwheel` |
| `filetype:` | One type of file, such as `pdf`, `doc` or `xls`. | `"Nickelodeon" filetype:pdf` |

- For `intitle:`, `filetype:`, `before:` and `after:`, ask Google with `--engines 'google cse'`.
  Google ends the search that this engine uses on 2027-01-01, so it can stop, and `lmt search` then gives a warning.
- The other engines obey fewer operators (checked 2026-12):

| Engine | Obeys | Does not obey |
| --- | --- | --- |
| `yandex` | `"..."`, `site:`, and its own forms `date:<20120101`, `date:>20260101` and `mime:pdf` | `intitle:`, `filetype:`, `before:`, `after:` |
| `yahoo` | `site:`, `-site:` | `"..."`, `intitle:`, `before:`; `filetype:` gives an error |
| `keenable` | `site:`, `-site:` | `"..."`, `intitle:`, `filetype:`, `before:`, `after:` |

- DuckDuckGo and Qwant refused the test, so it is not known which operators they obey.
- Yandex gave only pages of YouTube for `-site:youtube.com`, so `lmt search` does not send it a query with `-site:`.
- Yandex gave nothing for `site:lostmediawiki.com`, so its empty answer does not show that a site has no page.
- Name the engine when you use its own form: `lmt search 'doctor who missing episodes date:<20120101' --engines yandex`.
- Google removed the operators `cache:`, `link:`, `+word` and `~word`, but old guides give them.
  For an old copy of a page, use a web archive in place of `cache:`.

Engines change a query and do not tell you.
They correct the spelling, add synonyms and leave out words.
In a test with `lmt search`, Yahoo gave pages with no relation to a quoted word, and Google gave addresses without the word of `inurl:` (checked 2026-12).

- Put each word that must stay in quotation marks.
- Open the page and look for the word, before you use the page as evidence.

## Dates

`before:YYYY-MM-DD` and `after:YYYY-MM-DD` filter by the date that Google gives to a page (checked 2026-12).
This is about the date when the page came online or into the index, and not the date of the media.

- A scan of a newspaper from 1960 that came online in 2015 has a date of 2015.
  So `before:1970-01-01` does not find it.
- To find old media, put the year in the query as a word: `"Pinwheel" Nickelodeon 1980`.
- Use `before:` to remove new pages about media that became popular.
  For example, `before:` with the date of the find gives the forum posts from the time of the investigation.
- Use `after:` to look for news since the last entry in the search log.
- The date can be wrong, because a changed page can get a new date.
  So also search without the filter.
- Only `google cse` obeyed these operators in a test, and Yandex has its own form, as the section "Operators" tells.

For the last day, week, month or year, use the option of the command:

```bash
lmt search 'lost media found' --time-range month
```

## Regions

An English search often does not show pages of the country of origin.
Search in the language of the media, with its title in the original script, and give the region:

```bash
lmt search 'ルパン三世 CM ペプシ' --region jp
```

- This option is the language setting of the web search.
  `jp` is Japanese, `cn` and `tw` are Chinese, `kr` is Korean, `ru` is Russian, `br` is Brazilian Portuguese and `mx` is Mexican Spanish.
  `lmt search --help` gives all codes.
- It gives the language and the country to each engine that can use them, and it does not translate the query.
- It adds the engines of the region, with a different index.
  For example, `cz` adds Seznam, `kr` adds Naver, and `cn` adds Baidu and Sogou.
  With `--category videos`, `cn` adds Chinese video sites, and `fr` adds the archive INA:

```bash
lmt search 'O parádivé Sally' --region cz
```

- Naver gave some addresses that do not go with their titles (checked 2026-12), so open the page before you record it.
- Do not use the engine `bing`.
  With a region it gives nothing, and with no region its results do not go with the query (checked 2026-12).

Some engines give other results to an address in their country.
When the user has a proxy there, they can set a variable such as `LMT_PROXY_JP` to `socks5h://user:password@host:port`, and `--region jp` then uses it.

- Do not ask for the address in the conversation, because it can hold a password.
- Do not look for a free public proxy, because its owner can read the traffic.
- The proxy is only for the search, and it does not open the pages of the results.

## Query suggestions

Yahoo makes suggestions from the searches of other people.
They can give a spelling, a nickname or a term of a community that you do not know, also in the language of the media.

1. Run the search with no `--engines`, because the suggestions come only from Yahoo (checked 2026-12).
2. Read `suggestions` as well as `results`.
3. Select the two or three that hold a new name, a new term or a new spelling.
   Many are only the query with a general word, such as "game" or "for sale", and they find nothing.
4. Search for each of them.
5. Stop when a round gives no new word, or when the suggestions are about other subjects.

Also read the titles of the results for new words.
The pages about the nickname "Clockman" give the title *O parádivé Sally*, and a search for that title gives the Czech film databases.

## Searches that find lost media

Old personal sites hold episode lists, scans and trade lists:

```bash
lmt search '"Clockman" (site:angelfire.com OR site:tripod.com)'
```

Open folders on servers have the words "index of" in their title.
Add a file name or a file type that you expect:

```bash
lmt search 'intitle:"index of" "nickelodeon" mp4' --engines 'google cse'
```

- A common title: add a second fact in quotation marks, such as the creator, a character or the channel, and remove a remake with `-word`.
- Company reports, school newspapers and press kits: the title with `filetype:pdf` for Google, or with `mime:pdf` for Yandex.
- People who worked on the media: the name in quotation marks with `resume`, `credits` or `"worked on"`.
- Discussions outside the large sites: the title with `-site:reddit.com -site:youtube.com -site:fandom.com`.

## When a search gives nothing

1. Look at `unresponsive_engines`.
   When Google did not answer, write this in the search log, and search again later before you record a dead end.
   When a warning says that `google cse` can stop for good, do not wait for it: use Yandex, Yahoo and the built-in web search, and write that `google cse` did not answer.
2. Remove one operator at a time.
3. Change the words: another title, the creator, a character, a line of the dialogue, or a description.
4. Search in the language of the media, with its region.
5. Ask another engine, or the built-in web search.

Engines show few posts of social sites and closed forums, so no result there does not mean that no post exists.

## Traps

- Google refuses after many queries in a short time.
  In a test, it gave `too many requests` after about 30 searches in some minutes, and again ten minutes later (checked 2026-12).
  Think about each query first, and use `--engines yahoo` for the broad ones.
- A reason that starts with `Suspended:` means that SearXNG did not ask the engine, because it waits after a refusal.
  Do not start SearXNG again to go around this wait, because more requests can make the refusal longer.
- DuckDuckGo, Google Videos and Vimeo often refuse `lmt search` (checked 2026-12).
  The other engines still answer.
- When each engine failed, or in a plain search each large index, the command stops with exit code 4.
  This is not a dead end: wait, or use the built-in web search.
- SearXNG reads a word that starts with an exclamation mark or a colon, or a word such as `<3`, as a command, and `lmt search` then stops.
  Put quotation marks directly around that word.
- SearXNG runs on after each search, so that the next search is fast.
  Run `lmt search --stop` at the end of the session, when no parallel worker searches.
