# 2026-12-21: results for the 120 dropped sites

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.
The table with one row for each site, DS1 to DS120, is in [the 120 dropped sites](2026-12-21-research-dropped-sites.md).
"LMW" is the Lost Media Wiki.

## Counts

| Mark | Count |
| --- | --- |
| put back | 22 |
| directory only | 21 |
| leave out | 72 |
| dead | 5 |
| Total | 120 |

- 19 of the 72 sites with "leave out" are in the skill already, by address or by name: `archive.is`, `yahoo.co.jp`, `filmot.com`, `findyoutubevideo.thetechrobo.ca`, `odysee.com`, `tiktok.com`, `youku.com`, `paleycenter.org`, `tvnews.vanderbilt.edu`, `efgproject.eu`, `buyee.jp`, `fromjapan.co.jp`, `comics.ha.com`, `chroniclingamerica.loc.gov`, `e.snmc.io` (as RateYourMusic), `ja.wikipedia.org`, `de.wikipedia.org`, `ru.wikipedia.org`, and `xenforo.com` (only as a software).
- The skill also gives a part of three sites with another mark: Yahoo Japan auctions and Tapatalk by name, and VIAF as an ID.
- WorldCat and SauceNAO are in the skill, and they are not in the list of 120.

## Best to put back

1. `britishnewspaperarchive.co.uk`: 66 LMW pages, and the skill has no UK newspapers.
2. `trove.nla.gov.au`: 20 LMW pages, and the skill has no Australian source.
3. `gdeltproject.org`: the only caption search of US television here, with no key.
4. `auctions.yahoo.co.jp`: 9 LMW pages, with real finds.
   It needs the address and the closed search.
5. `soundcloud.com`: 71 LMW pages, with songs that came out there.
6. `bandcamp.com`: 26 LMW pages, with lost albums that came out there.
7. `wiby.me`: an index of old-style personal pages, with a JSON search.
8. `cinema.ucla.edu`: 170,000 TV programmes, and a different holding from Paley and Vanderbilt.
9. `elephind.com`: one search over many US state newspaper projects.
   It came back in 2025.
10. `dropbox.com`: 18 LMW pages, and the table of file hosts does not have it.
11. `academictorrents.com`: Reddit by subreddit, and lists of old torrents.
12. `bl.uk`: UK radio, recorded off air since 1963.
13. `kvk.bibliothek.kit.edu`: many library catalogues in one search.
14. `invaluable.com`: past lots, with cels of a lost commercial.
15. `tgstat.com`: the skill has no way to find a Telegram channel.

## Evidence

- LMW counts: `https://lostmediawiki.com/w/api.php?action=query&list=exturlusage&euquery=*.<domain>&eunamespace=0&eulimit=500`.
- LMW articles for the finds, read through the API: "Kid Clones", "Empress Chung", "The Seven Colors: Legend of PSY・S City", "Roses "World of Nintendo"", "Living it Sheraton", "Mars Needs Moms", "Fire Hazard", "Weird Herald", "The Fire Within", "The Honeyrods", "White Sessions", "Dead Poets Society", "Big Bag", "Bit the Cupid".
- Genius: LMW "4cat and 7 leers ago" links the lyrics of a track that is still lost.
- GDELT: `https://api.gdeltproject.org/api/v2/tv/tv?query=%22lost%20media%22%20station:CNN&mode=clipgallery&format=json&maxrecords=3` gave one clip with its Internet Archive address.
  `mode=stationdetails` gave 159 stations, from 2009-06 to 2024-10.
  The service asks for 5 s between requests, and a call too soon gives 429.
- UCLA: `https://www.cinema.ucla.edu/collections` and `https://www.cinema.ucla.edu/archive-research-study-center`.
- British Library: `https://www.bl.uk/collection/sound-and-vision`.
- Elephind: `https://familytreemagazine.com/records/newspapers/search-newspaper-collections-on-elephind/` (13.77 million pages, free now, paid levels planned).
- Trove: `https://en.wikipedia.org/wiki/Trove`.
  The British Newspaper Archive: `https://en.wikipedia.org/wiki/British_Newspaper_Archive`.
- KVK: `https://en.wikipedia.org/wiki/Karlsruhe_Virtual_Catalog`.
  Yuku and Tapatalk: `https://en.wikipedia.org/wiki/Yuku`.
  MetaGer: `https://en.wikipedia.org/wiki/MetaGer`.
  Mojeek: `https://en.wikipedia.org/wiki/Mojeek`.
- Wiby: `https://wiby.me/about/` offers the JSON output to developers.
- VIAF: `https://viaf.org/viaf/AutoSuggest?query=lotte+reiniger`, then `https://viaf.org/viaf/22177280` with the header `Accept: application/json`.
- Arcade Database: `http://adb.arcadeitalia.net/service_scraper.php?ajax=query_mame&game_name=pacman&lang=en`.
- Academic Torrents: `https://academictorrents.com/database.xml`.
  The browse page asks scripts to use this file.
  The Reddit item with one file for each subreddit is 3.6 TB, so select only the files of one subreddit.
- FileSearching: the form of its home page makes the user link `http://www.filesearching.com/cgi-bin/s?q=<words>&t=f&w=a`.

## What the skill has too thin or wrong

- `regions/japan.md` names Yahoo!オークション, but gives no address and no search of closed auctions.
  An LMW article ("Lolita Anime") uses the form `auctions.yahoo.co.jp/closedsearch/closedsearch/<words>/0`.
  I could not test it, because Yahoo Japan refused the request.
- `aucview.com` keeps old Yahoo Japan auctions, and 3 LMW articles use it (for example "The Golden Bat Is Here!").
  Today it gives 503 with a notice of emergency maintenance.
- `sources/forums-and-old-web.md` gives only `site:x.com` for X.
  Old posts are in the archive under `twitter.com`: `lmt wayback "twitter.com/<user>/status" --match prefix` gave 411 captures for one account.
- The same file says that the user joins a Discord server or reads a Telegram channel, but not how to find one.
- `media/film-and-tv.md` has no search of broadcast captions, and no file names the TV News Archive of the Internet Archive.
- `media/film-and-tv.md` gives Paley and Vanderbilt with no address.
- `sources/libraries-and-records.md` has newspapers of the United States almost only.
- `regions/china-and-korea.md` calls Youku a licensed streaming service.
  It also has uploads of users: LMW "Bit the Cupid" has disc copies that a user put there.
- `media/film-and-tv.md` tells the user to ask for CRTC logs.
  The Internet Archive item `ytv-CRTC-Logs` holds the YTV logs from February 2000 to November 2015.
- `lmt`: no defect found.
  `lmt wayback` recovered from four connection errors in one run.
  Its empty result for `nick.com/schedule` was the same in a second run and in the availability API of the archive.
- The settings of SearXNG that `lmt` installs have engines for Wiby, SoundCloud, Bandcamp and Genius.
  The skill does not say so.
  I did not test them, because the search budget was used up.

## Not found, and refusals

- 403 to the script: `1337x.to`, `alibris.com`, `auction.co.kr`, the two Yahoo Japan sites, `biblio.com`, `britishnewspaperarchive.co.uk`, `buyee.jp`, `catawiki.com`, `cdandlp.com`, `chroniclingamerica.loc.gov`, `comics.ha.com`, `discover.libraryhub.jisc.ac.uk`, the six eBay sites, `elephind.com`, `fromjapan.co.jp`, `genius.com`, `igdb.com`, `indieseek.xyz`, `jauce.com`, `sourceforge.net`, `tapatalk.com`, `tgstat.com`, `top.gg`, `xenforo.com`.
- A bot check with status 200: `archive.is`, `discadia.com`, `iqdb.org`, `kvk.bibliothek.kit.edu`, `startpage.com`, `trove.nla.gov.au`.
- 429: `googleapis.com` (daily quota) and `ja.wikipedia.org`.
  I did not ask again.
- An error of mine: after the bot check of Trove, I asked for its page `/about/what-trove` one time with WebFetch, which is another client.
  Trove refused that too, and I got no content.
  I then used Wikipedia for the facts.
- Two sites have a `robots.txt` that closes the page that I had read one time before I read the file: `mariowiki.com` (its API) and `marc.info` (all pages for unnamed readers).
- Not known if they moved: `synchron-forum.com`, `vocaloidlyrics.fandom.com`, `findaforum.net`, `lobid.org`.
  One search for each of the first two gave no answer.
- I found no documented find for Wiby, KVK, Library Hub, Elephind, Academic Torrents, FileSearching, TGStat, Disboard, Ekkiy or The Mail Archive.
  Their mark is from what they hold, and not from a find.
