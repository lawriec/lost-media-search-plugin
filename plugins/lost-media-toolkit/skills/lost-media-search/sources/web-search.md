# Web search

This file tells how to search the web with the web search of the harness and with `lmt search`.
It gives the operators, the filters for sites and dates, the region searches, the sets of sites and the kinds of results.

- Select the search
- Search with lmt search
- Operators and filters
- Dates
- Languages and regions, with a table of country engines
- The small web
- Sets of sites
- Kinds of results
- Searches that find lost media
- When a search gives nothing
- Traps

## Select the search

- **The web search of the harness.**
  Use it for the first quick look, and as one more index, because no index has all pages.
  Use it also in place of `lmt search` when `KAGI_API_KEY` is not set.
  Trap: it can ignore an operator and not tell you.
  It ignored `site:` in three tests, but it obeyed its own setting for a site (checked 2026-12).
  So limit it to a site with that setting, when it has one.
- **`lmt search`.**
  Use it as the main route when its key is set.
  It has options for sites, a period, a type of file and a region, and it gives the full list of addresses.
  It searches the web, images, videos, podcasts or news, and it also finds threads of Reddit.
- **The indexes of the tables below.**
  The country engines and the small web have pages that the two searches above do not show.

## Search with lmt search

```bash
lmt search '"About Dressy Sally" Pinwheel'
```

- **The full list.**
  The file that the command names has each result with its full snippet.
  Read it for an obscure title, because the page that you need can be near its end.
- **More pages.**
  Add `--page 2` and the next numbers until a page gives nothing new.
- **Videos and archived pages.**
  A web search can also give a short list of each, at the end of the file.
  Read them too, because they can have an address that the main list does not have.
- **Reddit.**
  Limit the search to one subreddit: `lmt search 'clockman' --site reddit.com/r/lostmedia`.
  `lmt forum search` makes this search together with two other community sites, and `lmt forum thread` reads a thread that it found.

## Operators and filters

An operator is a part of the query.

| Operator | Use | Example |
| --- | --- | --- |
| `"..."` | The exact phrase. Use two or more phrases to make the search narrow. | `"Clockman" "Nickelodeon"` |
| `-word` | Remove a word that fills the list. | `"About Dressy Sally" -doll` |
| `intitle:` | The word is in the title of the page. | `intitle:"clockman" pinwheel` |
| `site:`, `-site:` | One site, or all sites but one. | `site:avid.wiki pinwheel` |
| `filetype:` | One type of file, such as `pdf`, `doc` or `xls`. | `"Nickelodeon" filetype:pdf` |

`lmt search` obeyed each operator of this table (checked 2026-12).
For a site, a type of file and a period, `lmt search` has options, which are the safe way:

| Option | Use | Example |
| --- | --- | --- |
| `--site` | One site with its subdomains, one part of a site, or a set of sites. Give it again for one more site. | `--site reddit.com/r/lostmedia` |
| `--not-site` | Remove a site that fills the list. | `--not-site youtube.com` |
| `--filetype` | One type of file, such as `pdf`, `doc` or `xls`. | `--filetype pdf` |
| `--from`, `--to` | Pages with a date in a period. | `--from 2005 --to 2010` |

```bash
lmt search '"Nickelodeon" schedule' --filetype pdf --from 2005 --to 2010
lmt search 'pinwheel' --site lostmediawiki.com --site avid.wiki
```

An option and its operator in one query stop the command, so use one of the two.
`site:` in the query also does not go with `--not-site` or `--filetype`.

- **`OR` between words.**
  Trap: it lets general pages in.
  Do one search for each form of the title in place of it.
- **`inurl:`.**
  Trap: it gives a very short list, so an empty answer does not show that there is no page.
- **Old guides.**
  They give operators that search engines do not have now, such as `cache:` and `link:`.
  For an old copy of a page, use a web archive.
- **Words that must stay.**
  Put each of them in quotation marks.
  Open the page and look for the word before you use the page as evidence.

## Dates

`--from` and `--to` of `lmt search` filter by the date of the page, and not by the date of the media.
Each one takes a year, a month or a day, such as `2005`, `2005-06` or `2005-06-01`, and the period includes it.

- **Search also without the filter.**
  The filter can remove a page with no known date.
  The date can also be the last change, so an old page that changed can be missing.
- **Old media.**
  Put the year in the query as a word: `"Pinwheel" Nickelodeon 1980`.
  Trap: a scan of a newspaper from 1960 that came online in 2015 has a date of 2015, so `--to 1969` does not find it.
- **Media that became popular.**
  To get the older forum posts, use `--to` with the day before the find or the first article.
- **News since the last entry in the search log.**
  Use `--from` with the date of the entry, which `lmt log` gives.

```bash
lmt search 'lost media found' --from 2026-11-01
```

## Languages and regions

1. Search with the title in its original script first, and with no region.
   This gives most of the pages in that language, and an English search often does not show them.
2. Then do the same search with `--region` and the country.
   It prefers the pages of the country, so it adds some new addresses.

```bash
lmt search 'ルパン三世 CM ペプシ'
lmt search 'ルパン三世 CM ペプシ' --region jp
```

- `--region` takes the ISO code of each country with two letters, such as `jp`, `br` or `gb`.
- Trap: a region is not a filter, so many of the results come from other countries.
  For pages of one country domain only, write `site:` in the query, for example `site:cz`.
- Trap: a region does not translate the query.
  An English title with `--region jp` stays an English search.

### Country engines

These engines have their own index of one country.
Select the ones that fit the media.
Write the words in the language of the country, and in URL form.

| Index | Address | Answer | Trap | Checked |
| --- | --- | --- | --- | --- |
| Naver cafes, Korea: forums, with most Korean talk about old media | `https://search.naver.com/search.naver?ssc=tab.cafe.all&query=<words>` | HTML, with about 30 posts | A fetch tool can refuse the site: use `site:cafe.naver.com` or a browser. Some cafes show a post only to members. | 2026-12-23 |
| Naver blogs, Korea | `https://search.naver.com/search.naver?ssc=tab.blog.all&query=<words>` | HTML, with about 30 posts | As for the cafes, with `site:blog.naver.com` | 2026-12-23 |
| 360 Search, China | `https://www.so.com/s?q=<words>` | HTML, with few pages, and their addresses in `data-mdurl` | It redirects a client with no cookies again and again, so a fetch tool can fail. | 2026-12-23 |
| Seznam, the Czech Republic: also Slovak pages | `https://search.seznam.cz/?q=<words>&noredirect=1` | HTML, with about 10 pages | A page of a film site can come two times. | 2026-12-23 |
| Baidu, China: forum posts that other engines miss | `https://www.baidu.com/s?wd=<words>`, as a link for the user | None for you | It gives a script a check page. | 2026-12-23 |

## The small web

These indexes have small and personal sites, which large engines put last.
Examples are old programme lists and fan pages.
Use these indexes for an old personal page.
Write the words in URL form.

| Index | Address | Answer | Trap | Checked |
| --- | --- | --- | --- | --- |
| Wiby: hand-made pages in the style of the 1990s web | `https://wiby.me/json/?q=<words>` | JSON, with the title, the address and a part of the text | It has few pages, so use one or two words. | 2026-12-23 |
| Neocities: personal sites of today, also about old channels | `https://neocities.org/search?q=<words>` | HTML, with about 10 pages | It searches only sites on Neocities. | 2026-12-23 |
| RawWeb: blogs and other sites with a feed | `https://api.rawweb.org/api/search?keyword=<words>&page=1&lang=*` | JSON, with the total and 10 pages | Some results have only a part of the words. | 2026-12-23 |
| Marginalia: small sites with much text, most of them in English | `https://marginalia-search.com/search?query=<words>`, in a browser | HTML, but often only a waiting page | The waiting page looks like an answer with no results. | 2026-12-23 |

## Sets of sites

`--site` also takes the name of a set of sites that hold much about lost media.
The help of the command lists the sites of each set.

| Set | When it helps |
| --- | --- |
| `wikis` | You ask if other people know the media, look for it or found it: lost media wikis, and wikis of logos, tropes and unreleased games. |
| `forums` | You need the memory of a fan or a collector, or the name of a person who has tapes. |
| `old-hosts` | You need an old personal site: episode lists, scans, fan pages and trade lists. |

```bash
lmt search '"Clockman"' --site old-hosts
```

- Trap: `angelfire.com` and `tripod.com` are gone, but the index still gives their addresses.
  Read these pages in a web archive.
- `--not-site` removes one site of a set.

## Kinds of results

| `--kind` | Use |
| --- | --- |
| `web` | The default |
| `images` | A frame, a cover, an advertisement or a scan. |
| `videos` | A clip, a broadcast or a re-upload. Trap: almost all results are from YouTube, so search also with `--not-site youtube.com`. |
| `podcasts` | An episode about the media, or an interview with a person who made it. |
| `news` | A report of a find. Trap: it often gives few results or none, so search also the web. |

```bash
lmt search 'Pinwheel Nickelodeon 1980' --kind videos
```

## Searches that find lost media

- **Old personal sites**: the title in quotation marks with `--site old-hosts`.
- **A common title.**
  Add a second fact in quotation marks, such as the creator, a character or the channel.
  Remove a remake with `-word`.
- **Company reports, school newspapers and press kits**: the title with `--filetype pdf`.
- **People who worked on the media**: the name in quotation marks with `resume`, `credits` or `"worked on"`.
- **Discussions outside the large sites**: the title with `--not-site` for `reddit.com`, `youtube.com` and `fandom.com`.
- **New words.**
  Read the titles of the results for a nickname, another spelling, or a title in another language.
  Search for each one, and stop when a round gives no new word.

## When a search gives nothing

An empty list does not prove that no page exists.
The command names the usual causes for your query.
These steps can still find a page, so do the ones that fit:

1. Remove one filter at a time: first the period, then `inurl:` or `intitle:`, then the quotation marks.
2. Change the words: another title, the creator, a character, a line of the dialogue, or a description.
3. Search in the language of the media, and then with its region.
4. When you limited the search to one site, look for the site in the web archives, because it can be gone.
5. Ask the web search of the harness, and the search page of a site that fits the media.
6. Ask the indexes that fit the media, from the tables of this file and of other files.
   The files about video sites, music, and forums have the tables for videos, recordings and pictures.

Search engines show few posts of social sites and closed forums, so no result there does not mean that no post exists.

## Traps

- **`no_key` and `bad_key`** mean that the key is missing or wrong.
  Use the web search of the harness for the query, and continue.
- **Each other error** is not a dead end, because you have no result.
  Do the `next:` step of its message.
- **A site that never shows.**
  The Kagi account of the user can block a site, and the result does not show this.
  When a large site is missing from each search, ask the user to look in the settings of the account.
