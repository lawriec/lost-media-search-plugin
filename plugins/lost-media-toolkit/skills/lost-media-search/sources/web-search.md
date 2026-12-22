# Web search

This file tells how to search the web with the built-in web search and with `lmt search`.
It gives the operators that each engine obeys, the date filters, the region searches and the use of query suggestions.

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

- **The built-in web search.**
  Use it for the first quick look, because it is fast and needs no install.
  Trap: it can ignore an operator and not tell you.
  In three tests it ignored `site:` and gave pages of other sites, but it obeyed its own setting for a site (checked 2026-12).
  So limit it to a site with that setting, when it has one.
- **`lmt search`.**
  Use it as the main route, because it asks many indexes at the same time, and no index has all pages.
  It also sends your operators to the engines, searches in one country or language, and gives query suggestions.
  A plain search asks Google, Yahoo, DuckDuckGo, Qwant and Yandex, and smaller indexes, such as Wiby and Neocities for personal sites and BoardReader for forums.
  Trap: the first run takes about one minute.
- **Wiby.**
  It has only small, hand-made pages in the style of the 1990s web, such as old programme lists and fan pages, which large engines put last.
  Use it with one or two words, with `lmt search 'Pinwheel Nickelodeon' --engines wiby`.
  Its own search also needs no key: `https://wiby.me/json/?q=<words>` (checked 2026-12).
  Trap: it has few pages, so an empty answer proves nothing.
- **Wikipedia and Wikidata in the search.**
  They are off until the user sets `LMT_CONTACT` to an e-mail address or a web page.
  Trap: each plain search then sends that address to Wikipedia and Wikidata, and to Keenable, Mwmbl and Reader Funded, so let the user decide.
  Trap: Wikipedia gives a result only when the query is the title of a page.
  You can read the wikis without this setting, with their own interface.

## Search with lmt search

`lmt search --help` gives each option and each field of the result.

```bash
lmt search '"About Dressy Sally" Pinwheel' --json
```

- **An apostrophe in the query.**
  Write it as `'\''`, because a plain one ends the query.
- **The engines of a result.**
  Two engines that give the same page are one source, and not two.
- **The engines that did not answer.**
  Read `unresponsive_engines` for each search, because a search with no answer from Google is a weaker search.
- **The engines with an empty answer.**
  `empty_engines` names them.
  Trap: some sites refuse in this way, for example Bandcamp and BTDigg, so an empty answer does not show that they have no page.
- **A long list.**
  Read all of the file that `files` names, because `results` then holds only the first results.
- **More pages.**
  For a rare title, add `--page 2` and the next numbers until a page gives nothing new, because engines put popular pages first.
  Trap: Google gives at most 5 pages here, so change the query when you need more.
- **One kind of media.**
  Use `--category videos` for a clip or a broadcast, because it asks YouTube, Bing Videos, PeerTube sites and more.
  Use `--category files` for torrent indexes and Wikimedia Commons.
  Use `images` for a frame, a cover or an advertisement, `news` for a report of a find, and `music` for a song.

```bash
lmt search 'Pinwheel Nickelodeon 1980' --category videos
```

- **One engine.**
  Use `--engines` when an operator works only there, or when a broad query must not use up the limit of Google.
  The name of the Google engine is `google cse`: `lmt search '"Clockman" "Nickelodeon"' --engines 'google cse,yahoo'`.

## Operators

| Operator | Use | Example |
| --- | --- | --- |
| `"..."` | The exact phrase. Use two or more phrases to make the search narrow. | `"Clockman" "Nickelodeon"` |
| `-word`, `-site:` | Remove a word or a site that fills the list. | `"About Dressy Sally" -site:youtube.com` |
| `OR`, `( )` | One of the words. Write `OR` in capitals. | `("lost episode" OR "missing episode") pinwheel` |
| `site:` | One site and its subdomains, or one country domain. | `site:lostmediawiki.com clockman` |
| `intitle:` | The word is in the title of the page. | `intitle:"clockman" pinwheel` |
| `filetype:` | One type of file, such as `pdf`, `doc` or `xls`. | `"Nickelodeon" filetype:pdf` |

These are operators of Google, and another engine can ignore one or refuse the query.
The table gives the engines that had a test (checked 2026-12):

| Engine | Obeys | Does not obey |
| --- | --- | --- |
| `google cse` | `"..."`, `site:`, `-site:`, `intitle:`, `filetype:`, `before:`, `after:` | `inurl:` |
| `yandex` | `"..."`, `site:`, and its own forms `date:<20120101`, `date:>20260101` and `mime:pdf` | `-site:`, `intitle:`, `filetype:`, `before:`, `after:` |
| `yahoo` | `site:`, `-site:` | `"..."`, `intitle:`, `before:`; `filetype:` gives an error |
| `keenable` | `site:`, `-site:` | `"..."`, `intitle:`, `filetype:`, `before:`, `after:` |

- **Operators of one engine only.**
  Ask Google alone for `intitle:`, `filetype:`, `before:` and `after:`, with `--engines 'google cse'`.
  Ask Yandex alone for its own forms: `lmt search 'doctor who missing episodes date:<20120101' --engines yandex`.
  Trap: Google ends the service that `google cse` uses on 2027-01-01, so this engine can stop, and `lmt search` then gives a warning.
- **DuckDuckGo and Qwant.**
  They refused the test, so it is not known which operators they obey.
- **Yandex and `site:`.**
  `lmt search` does not send it a query with `-site:`, because it gave only pages of the site that the query removed.
  Trap: it gave nothing for `site:lostmediawiki.com`, so its empty answer does not show that a site has no page.
- **Operators that Google removed**: `cache:`, `link:`, `+word` and `~word`, which old guides still give.
  For an old copy of a page, use a web archive in place of `cache:`.
- **Words that an engine changes.**
  Engines correct the spelling, add synonyms and leave out words, and do not tell you.
  Put each word that must stay in quotation marks.
  Trap: Yahoo gives pages with no relation to a quoted word, so open the page and look for the word before you use the page as evidence.

## Dates

`before:YYYY-MM-DD` and `after:YYYY-MM-DD` filter by the date that Google gives to a page, and only `google cse` obeyed them (checked 2026-12).
This is the date when the page came online or into the index, and not the date of the media.

- **Old media.**
  Put the year in the query as a word: `"Pinwheel" Nickelodeon 1980`.
  Trap: a scan of a newspaper from 1960 that came online in 2015 has a date of 2015, so `before:1970-01-01` does not find it.
- **Media that became popular.**
  Use `before:` with the date of the find or of the first article, to get the forum posts from before it.
  On Yandex, use `date:<YYYYMMDD`.
- **News since the last entry in the search log.**
  Use `after:` with the date of the entry, or `--time-range` for the last day, week, month or year:

```bash
lmt search 'lost media found' --time-range month
```

Trap: the date can be wrong, because a changed page can get a new date.
So also search without the filter.

## Regions

- **The country of origin.**
  Search in the language of the media, with its title in the original script, and give the region.
  An English search often does not show these pages.

```bash
lmt search 'ルパン三世 CM ペプシ' --region jp
```

- **The indexes of a country.**
  `--region` also adds the engines of the region: `cz` adds Seznam, `kr` adds Naver, `no` adds ABC Nyheter, and `cn`, `hk` and `tw` add Baidu, Sogou, Quark and 360 Search.
  With `--category videos`, `cn` adds Chinese video sites, and `fr` adds the archive INA.
  Trap: Naver gave some addresses that do not go with their titles (checked 2026-12), so open the page before you record it.
  Trap: Baidu and Sogou gave an error in each search (checked 2026-12).

```bash
lmt search 'O parádivé Sally' --region cz
```

- **An address in the country.**
  Some engines give other results to an address in their country.
  When the user has a proxy there, they can set a variable such as `LMT_PROXY_JP`, and `--region jp` then uses it.
  Do not ask for the proxy address in the conversation, because it can hold a password.
  Do not look for a free public proxy, because its owner can read the traffic.
  Trap: the proxy is only for the search, and it does not open the pages of the results.
- **The engine `bing`.**
  Do not use it: with a region it gives nothing, and with no region its results do not go with the query (checked 2026-12).

## Query suggestions

Suggestions come from the searches of other people.
They can give a spelling, a nickname or a term of a community that you do not know, also in the language of the media.

1. Run the search with no `--engines`, because the suggestions come only from Yahoo (checked 2026-12).
2. Read `suggestions` as well as `results`, and read the titles of the results for new words.
3. Select the two or three that hold a new name, a new term or a new spelling.
   Many are only the query with a general word, such as "game" or "for sale", and they find nothing.
4. Search for each of them.
   When a title in another language shows, search for it in that language.
5. Stop when a round gives no new word, or when the suggestions are about other subjects.

## Searches that find lost media

- **Old personal sites.**
  They hold episode lists, scans and trade lists.

```bash
lmt search '"Clockman" (site:angelfire.com OR site:tripod.com)'
```

- **Open folders on servers.**
  They have the words "index of" in their title, so add a file name or a file type that you expect.

```bash
lmt search 'intitle:"index of" "nickelodeon" mp4' --engines 'google cse'
```

- **A common title.**
  Add a second fact in quotation marks, such as the creator, a character or the channel, and remove a remake with `-word`.
- **Company reports, school newspapers and press kits**: the title with `filetype:pdf` for Google, or with `mime:pdf` for Yandex.
- **People who worked on the media**: the name in quotation marks with `resume`, `credits` or `"worked on"`.
- **Discussions outside the large sites**: the title with `-site:reddit.com -site:youtube.com -site:fandom.com`.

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

- **Google refuses after many queries in a short time.**
  It gave `too many requests` after about 30 searches in some minutes, and again ten minutes later (checked 2026-12).
  Think about each query first, and use `--engines yahoo` for the broad ones.
- **A reason that starts with `Suspended:`** means that `lmt search` did not ask the engine, because it waits after a refusal.
  Do not run `lmt search --stop` to go around this wait, because more requests can make the refusal longer.
- **Engines that often refuse**: DuckDuckGo, Google Videos and Vimeo (checked 2026-12).
  The other engines still answer.
- **Exit code 4** means that each engine failed, or in a plain search each large index.
  This is not a dead end: wait, or use the built-in web search.
- **A word that is a command.**
  A word that starts with an exclamation mark or a colon, or a word such as `<3`, stops the search.
  Put quotation marks directly around that word.
- **A result with the title "xPrivo"** and the address of its front page is not a page about your query.
- **The search program runs on after each search.**
  Run `lmt search --stop` at the end of the session, when no parallel worker searches.
