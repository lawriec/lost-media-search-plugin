# Directories

This file gives lists that name more sources, for when the named sources are used up.
Use it to find an archive, a newspaper, a database, a market or a community for a country or a medium.

- How to use a directory
- Newspapers
- Film, TV and sound archives
- Lost films and lost TV
- Music, games and commercials
- Video sites
- Dead sites and web archives
- Search tools
- Collections of the Internet Archive
- Markets by country
- Search over many markets
- Discord servers, Telegram channels and subreddits
- Other sites by kind

## How to use a directory

1. Select the list for the kind of source.
2. Read only the part for the country or the medium, because some lists are very large.
3. Open each source that fits, and add it to the plan.
   Trap: a list does not tell which site refuses a script.

To read a part of a list on Wikipedia, first get the numbers of its sections:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode "page=Wikipedia:List of online newspaper archives" --data-urlencode prop=sections --data-urlencode format=json --data-urlencode formatversion=2 | jq -r '.parse.sections[] | "\(.index) \(.line)"'
```

Then get one section by its number, here 130 for Mexico:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode "page=Wikipedia:List of online newspaper archives" --data-urlencode section=130 --data-urlencode prop=wikitext --data-urlencode format=json --data-urlencode formatversion=2 | jq -r .parse.wikitext
```

- Get the numbers again for each search, because an edit of the page changes them.
- Wikipedia limits fast requests, so wait some seconds between them.

To read a full page of the Archive Team wiki, save it to a file and search in the file:

```bash
curl -sG -A "lost-media-toolkit" https://wiki.archiveteam.org/api.php --data-urlencode action=query --data-urlencode "titles=Warrior projects" --data-urlencode prop=revisions --data-urlencode rvprop=content --data-urlencode rvslots=main --data-urlencode format=json --data-urlencode formatversion=2 | jq -r '.query.pages[0].revisions[0].slots.main.content' > files/archiveteam-projects.txt
```

Each address below answered a script on 2026-12-22, if its entry does not say something else.

## Newspapers

- **Newspapers by country**: `Wikipedia:List of online newspaper archives` on Wikipedia gives the years and "Free" or "Pay" for each paper.
  Trap: the full page has 664 KB, and many of its sites refuse a script.
- **Newspapers in English, by country and subject**: `Wikipedia:Free English newspaper sources` on Wikipedia.
- **Foreign newspapers, a short list**: `https://guides.loc.gov/foreign-newspapers/digital-resources`, a guide of the Library of Congress.
- **Newspapers of one US state or town, also on microfilm and on paper**: the form at `https://newspapers.ushmm.org/organization`, by state.
- **Paid databases**: ProQuest and NewsBank hold newspapers and trade papers, also of the last decades.
  Ask the user to look for them on the site of a local or a university library, because many libraries give free access.
  `proquest.com` sends a script into a loop of redirects (checked 2026-12-22).

## Film, TV and sound archives

- **Film archives by city**: the members of FIAF, at `https://www.fiafnet.org/pages/Community/Members.html`.
- **TV archives and broadcasters**: the members of FIAT/IFTA, at `https://fiatifta.org/membership/members/`.
- **Regional film archives of the UK**: `https://www.filmarchives.org.uk/join/members/` gives the counties that each archive covers.
- **Film and sound archives, most of them in the United States**: `https://guides.library.ucla.edu/mas/institutions`, with a description of each.
- **Film archives of the world with their sites**: this query on Wikidata.
  For sound archives, change `Q726929` to `Q2230431`.

```bash
curl -sG -m 60 -A "lost-media-toolkit" -H "Accept: text/csv" https://query.wikidata.org/sparql --data-urlencode 'query=SELECT ?aLabel ?cLabel ?site WHERE { ?a wdt:P31 wd:Q726929; wdt:P856 ?site. OPTIONAL { ?a wdt:P17 ?c. } SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul". } } ORDER BY ?cLabel'
```

- **Any archive or library, with filters for film, video and audio**: `https://www.newsjunkie.net/memory-institutions`.
  The filters need scripts, so use the browser of the harness, or give the link to the user.
- **Radio archives**: there is no good list.
  Use the query for sound archives, `List of sound archives` on Wikipedia, and the archive of the broadcaster.

## Lost films and lost TV

These pages are on Wikipedia, and each row has its sources.

- **Which films are lost**: `List of lost films`, and `List of incomplete or partially lost films`.
- **Where lost films came back**: `List of rediscovered films` tells which archive, country or collector had each print.
  Use it to select the places to ask for a film of the same studio or era.
- **Which TV programmes are lost, by country**: `Lost television broadcast`, `List of lost television broadcasts in the United Kingdom` and `Category:Lost television shows`.
- **Local films that the English list does not have**: the list of the Wikipedia in that language, such as `Liste de films perdus` (French), `Anexo:Películas perdidas` (Spanish) and `失われた映画` (Japanese).
  For another language, follow the language links of the English page.
- **TV listings and TV history of a country**: there is no good list.
  Use the newspapers of the country, the archive of the broadcaster, and `Category:Television websites` on Wikipedia.

## Music, games and commercials

- **Music databases by country and genre**: the page `Other Databases Relationship Type/Whitelist` at `https://wiki.musicbrainz.org/api.php`, with the same request as for the Archive Team wiki.
- **Scans of game magazines, by platform and language**: `Wikipedia:WikiProject Video games/Reference library` on Wikipedia.
  A sub-page has archived copies of dead game sites.
- **Archives of commercials**: the post "Search resources + tools" of r/LostCommercials, at `reddit.com/comments/1anprhf`, from 2024-02.
  Read it through Arctic Shift, which gave HTTP 500 on 2026-12-22, or give the link to the user.

## Video sites

- **Video and audio sites of a country or a broadcaster**: search the list of `yt-dlp` for the name of the country, the channel or the word "tv":

```bash
curl -s -A "lost-media-toolkit" https://raw.githubusercontent.com/yt-dlp/yt-dlp/master/supportedsites.md | grep -i "rtve" | cut -c1-200
```

  Trap: "Currently broken" in a line means that `yt-dlp` cannot read the site now, and not that the site is gone.

## Dead sites and web archives

- **Did someone save a dead site?**
  The page `Warrior projects` of the Archive Team wiki gives the dates, the result and the archive item of each project.
  Trap: an item with the mark `private` is closed, but its captures can be in the Wayback Machine.
- **A site that closes soon, or closed in a known month**: the page `Deathwatch` of the same wiki.
  Save the pages that you need before the date.
- **A site that the Wayback Machine hides**: the page `List of websites excluded from the Wayback Machine` of the same wiki.
  Its sub-pages `/Partial exclusions`, `/Time exclusions` and `/Former exclusions` give hidden folders, hidden years and sites that came back.
- **Web archives with a list of captures**: `https://raw.githubusercontent.com/oduwsdl/MemGator/master/docs/archives.json` gives the address `timemap` of each.
  Put the address of the lost page after it.
  Four that answer a script (checked 2026-12-22) are the UK Web Archive, Archive-It, Arquivo.pt and Library and Archives Canada.
  Trap: the front page of a large site can give a list of 90 MB, so ask for the exact page.

```bash
curl -sL -A "lost-media-toolkit" "https://www.webarchive.org.uk/wayback/archive/timemap/link/http://www.thetvroom.com/"
curl -sL -A "lost-media-toolkit" "https://wayback.archive-it.org/all/timemap/link/http://tvseriesfinale.com/"
curl -sL -A "lost-media-toolkit" "https://arquivo.pt/wayback/timemap/link/http://www.rtp.pt/"
curl -sL -A "lost-media-toolkit" "https://webarchiveweb.wayback.bac-lac.canada.ca/web/timemap/link/<address of the page>"
```

- **Web archives by country**: `List of web archiving initiatives` on Wikipedia.
  Its last table tells which archives have a full-text search.
  Trap: the page is partly out of date.
- **Copies of single pages and of YouTube videos**: `https://ghostarchive.org/`.
  It gave HTTP 522 on 2026-12-22, so try again later.

## Search tools

These lists hold many dead entries, so test each tool with a file or a word that you know.

- **Search engines by country, file search and video search**: the headings "Main National Search Engines", "File Search" and "Video Search and Other Video Tools" of `https://raw.githubusercontent.com/jivoi/awesome-osint/master/README.md`.
- **Tools for deleted videos, open folders, Telegram and Discord**: the headings "Search deleted and unlisted videos", "Open directories search engines", "Telegram" and "Discord" of `https://raw.githubusercontent.com/cipher387/osint_stuff_tool_collection/main/README.md`.
  Do not use its tools that need a log-in token or that go around a block.
- **A general search engine with its own index**: `https://www.mojeek.com/`.
  Its search gives a script a captcha (checked 2026-12-22), so give the user the link `https://www.mojeek.com/search?q=<words>`.

## Collections of the Internet Archive

To find a collection for a country, a channel or a format, search for collections and not for items:

```bash
curl -sG -A "lost-media-toolkit" https://archive.org/advancedsearch.php --data-urlencode 'q=mediatype:collection AND title:(television OR commercials)' --data-urlencode "fl[]=identifier" --data-urlencode "fl[]=title" --data-urlencode "sort[]=downloads desc" --data-urlencode rows=50 --data-urlencode output=json
```

- Change the words of the title to the country, the channel or the format.
- Then search in one collection with `collection:<identifier>`.

## Markets by country

There is no good list of markets, so this table gives the second-hand and auction sites that answered a script on 2026-12-22.
Change `vhs` to the title or to the local words.

| Country | Search address |
| --- | --- |
| Bulgaria | `https://bazar.bg/obiavi?q=vhs` |
| Czechia | `https://aukro.cz/vysledky-vyhledavani?text=vhs%20pohádky`, `https://www.bazos.cz/search.php?hledat=vhs` |
| Denmark | `https://www.dba.dk/recommerce/forsale/search?q=vhs` |
| Finland | `https://www.tori.fi/recommerce/forsale/search?q=vhs`, `https://www.huuto.net/haku?words=vhs` |
| Netherlands | `https://www.marktplaats.nl/q/vhs/` |
| Norway | `https://www.finn.no/recommerce/forsale/search?q=vhs` |
| Poland | `https://www.olx.pl/oferty/q-vhs/` |
| Portugal | `https://www.olx.pt/ads/q-vhs/`, `https://www.custojusto.pt/portugal/q/vhs` |
| Romania | `https://www.okazii.ro/cautare/vhs.html` |
| Spain | `https://www.todocoleccion.net/buscador?bu=vhs` |
| Sweden | `https://www.tradera.com/search?q=vhs` |

These refuse a script (HTTP 403, checked 2026-12-22), so give the link to the user:

- `https://www.auction.co.kr/`, an open market of South Korea.
- `https://www.catawiki.com/`, European auctions of collector items.
- `https://www.cdandlp.com/`, records from sellers in France and other European countries.

## Search over many markets

- **All eBay sites in one search**: `https://ekkiy.com/`, and as a second choice `https://eworldsearch.com/` for 13 countries.
  Their pages answer a script, but the search runs in a browser (checked 2026-12-22), so give the link to the user.
- **Small auction houses, and their past results**: `https://www.barnebys.com/realized-prices/search?q=vhs`, strong for Scandinavia.
  Its results load with scripts (checked 2026-12-22), so give the link to the user.

## Discord servers, Telegram channels and subreddits

There is no good list, so search by a word of the subject.

- **A Discord server**: `https://disboard.org/search?keyword=lost+media` answers a script (checked 2026-12-22).
  The user joins the server and asks.
- **A Telegram channel**: `https://tgstat.com/` refuses a script (HTTP 403, checked 2026-12-22), so give the link to the user.
- **Small subreddits near a known one**: `https://anvaka.github.io/map-of-reddit/`, a map for a person with a browser (checked 2026-12-22).

## Other sites by kind

Each of these is a second choice for its kind.

| Kind | Site | Access (checked 2026-12-22) |
| --- | --- | --- |
| Print, books and listings of Russia | The Russian State Library, `https://search.rsl.ru/` | It answered on 2026-12-21, and gave no answer in two tries on 2026-12-22 |
| Copies of pictures whose first page is gone | `https://www.pinterest.com/` | The front page answers; search with `site:pinterest.com` |
| Drawn art and anime pictures, by image | `https://iqdb.org/` | A bot check: the user uploads the picture. Some of its boards hold adult pictures |
| Lyrics, also of unreleased songs | `https://genius.com/` | Refuses a script (HTTP 403): search with `site:genius.com` |
| The name of a full music file with no tags | `https://acoustid.org/` | The pages answer; the API needs a key, so it is a step of the user |
| Torrents by name | `https://bitsearch.eu/search?q=<words>` | Answers. Warn the user before you give the link, because its advertisements can be harmful |
| Small old forums, also those of Yuku | `https://www.tapatalk.com/groups/` | Refuses a script (HTTP 403): search with `site:tapatalk.com` |
| *Pokémon* in all media | `https://bulbapedia.bulbagarden.net/w/api.php` | The wiki API answers |
| *Mario* in all media | `https://www.mariowiki.com/api.php` | The wiki API answers |
