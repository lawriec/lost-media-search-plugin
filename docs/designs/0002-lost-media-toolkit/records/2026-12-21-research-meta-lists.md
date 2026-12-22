# 2026-12-21: research on avenues, meta lists and directories

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, the section list of each reference file, and the site tables of the files for libraries, web archives, wikis, communities, file hosts, marketplaces, video, film and TV, music, games, commercials, dubbing and Europe.
- Nine web searches, until the common limit of 200 searches was used up.
  After that, I used only direct pages, wiki APIs and raw files.
- The wikitext of about 40 Wikipedia pages and 20 Archive Team wiki pages, through their APIs.
- The raw files of 15 GitHub repositories, and the commit date of the important ones.
- The member pages of FIAF, FIAT/IFTA, IIPC and Film Archives UK, and guides of five university libraries and the Library of Congress.
- The resource pages of r/lostmedia and r/LostCommercials, through Arctic Shift.

How to read the table:

- "Alive" means that a plain request with a generic client name gave HTTP 200 on 2026-12-21.
  A bot check also counts as alive, because it shows that the server exists.
- A Wikipedia list is at `<language>.wikipedia.org/wiki/<title of the row>`.
- "Refuses" means a bot check or HTTP 403.
  Such an entry is not confirmed, because I did not see its content.
- The samples are small (3 to 6 entries), so they show the kind of defect and not an exact rate.
- "WP API" is the Wikipedia API that `sources/wikis.md` gives.
  "Raw" is a file on `raw.githubusercontent.com`.

## Candidates

| ID | List and URL | Who maintains it | Last change | What it covers, and how many entries | How an agent reads it | Quality | Value and skill file | Old skill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML1 | Archive Team, "Warrior projects", `wiki.archiveteam.org/index.php/Warrior_projects` | Archive Team | Revision of 2026-05-21 | Which dead or dying sites the team saved, with the dates, the result and the archive item. 324 rows, for example Vidme, Justin.tv, Blip.tv, V Live, Skyblog, Plays.tv. | Its API works (`/api.php`), 58 KB | I read 12 random rows: all have a status and dates. I did not open the items. Many are private, but the captures can be in the Wayback Machine. | High: `sources/web-archives.md` | no |
| ML2 | Archive Team, "List of websites excluded from the Wayback Machine", with pages for partial, time and former exclusions | Archive Team | 2026-12-18 | 2,225 sites that the Wayback Machine hides, for example `thetvroom.com` and `toonopedia.com` | Its API works, 98 KB: save it and use grep | 5 of 5 sites gave `site_excluded` in `lmt wayback` | High: `sources/web-archives.md` | no |
| ML3 | MemGator archive list, `github.com/oduwsdl/MemGator`, file `docs/archives.json` | Old Dominion University | Commit of 2026-04-09 | 20 web archives with the address of the capture list ("timemap") of each; 7 have the mark "ignore" | Raw, one small JSON file | 11 tested: 4 gave captures (UK Web Archive, Archive-It, Arquivo.pt, Canada), 7 gave none or refused. See "too thin". | High: `sources/web-archives.md` | no |
| ML4 | Wikipedia, "List of online newspaper archives", in the namespace `Wikipedia:` | Wikipedia editors | 2026-12-20 | 138 top sections, most of them countries, and about 4,600 links, with years and "Free" or "Pay" | WP API. The page is 664 KB, so read one section: Mexico is 2.6 KB. | 12 opened: 3 pages opened, 9 did not show their content (most refuse). 1,587 links go to `newspapers.com`. | High: `sources/libraries-and-records.md` | no |
| ML5 | FIAF members, `fiafnet.org/pages/Community/Members.html` | International Federation of Film Archives | "As of May 2026" | 99 film archives by city, with a link to each | Page, 12 KB of text, no refusal | 3 of 3 alive and correct | High: `media/film-and-tv.md`, `techniques/contacts.md` | no |
| ML6 | FIAT/IFTA members, `fiatifta.org/membership/members/` | International Federation of Television Archives | No date on the page | About 89 members with a website: broadcasters and TV archives, such as DR, ERT, Canal 22, Česká televize | Page, no refusal | 5 opened: 3 alive, 1 refuses, 1 no answer | High: `media/film-and-tv.md`, `techniques/contacts.md` | no |
| ML7 | r/LostCommercials, "Search resources + tools", `reddit.com/comments/1anprhf` | One Reddit user, who also edited the r/lostmedia hub | 2024-02-10 | About 25 advertisement archives, wikis and tools, with a remark on each | Arctic Shift, `posts/ids`; it gave HTTP 500 at first | 7 opened: 4 alive, 2 refuse, 1 no answer | High: `media/commercials-and-bumpers.md` | no |
| ML8 | MusicBrainz, "Other Databases Relationship Type/Whitelist", `wiki.musicbrainz.org` | MusicBrainz editors | 2026-01-13 | Music databases by country (26 headings) and genre (13), such as Rockit, SMDB, Metal Archives | Its API works (`/api.php`), 17 KB | 11 opened: 6 alive (1 shows only "site maintenance"), 3 refuse, 2 no answer | High: `media/music-and-audio.md` | no |
| ML9 | yt-dlp, `supportedsites.md` | The yt-dlp project | 2026-12-12 | About 1,740 extractors for video and audio sites; about 240 names hold a TV word; 134 have the mark "Currently broken" | Raw, or `yt-dlp --list-extractors` with no network | The mark for broken entries is a check of its own. I did not test sites. | High: `sources/video-sites.md` | no |
| ML10 | Wikipedia, "WikiProject Video games/Reference library" | Wikipedia editors | 2026-02-28 | About 25 sites with scans of game magazines, by platform and language, and a sub-page with archived copies of dead game sites | WP API, 8 KB | 10 opened: 6 alive, 3 with a bot check, 1 no answer | High: `media/games-and-web.md`, `media/print.md` | no |
| ML11 | Wikipedia, "List of web archiving initiatives" | Wikipedia editors | 2026-12-08, with the tags "outdated" and "cleanup" | About 110 archives in the first of three tables; the last table tells which have a public full-text search | WP API, 129 KB | 6 opened: 2 alive, 1 empty answer, 1 404, 2 no answer | Medium: `sources/web-archives.md` | no |
| ML12 | Newsjunkie, "Guide to Public Archives II", `newsjunkie.net/memory-institutions` | A site for journalists | Guide text of 2026-09-01 | More than 1,500 archives and libraries, with filters for media (film, video, audio) and access | The filter page needs scripts, and `robots.txt` disallows `/api/`. Each `/entity/` page and the sitemap are readable. | 3 of 3 entry pages alive; the 1 that I read has a real text about holdings and access | Medium: `techniques/contacts.md` | no |
| ML13 | Library of Congress, "Foreign newspapers: digital resources", `guides.loc.gov/foreign-newspapers/digital-resources` | Library of Congress | 2026-11-25 | About 57 newspaper sites by country | Page, no refusal (the guides host does not refuse, but `loc.gov` does) | 5 opened: 3 alive, 2 with a check. It still links to the closed ICON. | Medium: `sources/libraries-and-records.md` | no |
| ML14 | Wikipedia lists of lost films: "List of lost films", "List of incomplete or partially lost films", "List of rediscovered films" | Wikipedia editors | 2026-12-09, 2026-12-01, 2026-12-17 | 258, 295 and 345 rows, with sources; the third list tells where each print was found | WP API, 90 to 190 KB each | 4 films checked: 3 articles say "lost", 1 says nothing | Medium: `media/film-and-tv.md` | no |
| ML15 | Wikipedia, "Lost television broadcast" and "List of lost television broadcasts in the United Kingdom" | Wikipedia editors | 2026-12-09, 2026-12-10 | What survives of each programme, by country. `Category:Lost television shows` has at least 200 pages. | WP API, 79 KB and 146 KB | Not sampled | Medium: `media/film-and-tv.md` | no |
| ML16 | Lists of lost films in other languages: French "Liste de films perdus", Spanish "Anexo:Películas perdidas", Japanese 失われた映画 | Wikipedia editors | 2026-10-18, 2026-09-11, 2026-10-25 | Local films that the English list can miss; the Japanese Wikipedia also has 失われたメディア | WP API of the language | Not sampled | Medium: `techniques/foreign-language.md`, `regions/japan.md` | no |
| ML17 | Film Archives UK members, `filmarchives.org.uk/join/members/` | Film Archives UK | No date on the page | The national and regional film archives, with the counties that each one covers | Page, no refusal | 4 opened: 2 alive, 1 refuses, 1 404 (Wales, address changed) | Medium: `regions/europe.md` | no |
| ML18 | cipher387, "OSINT stuff tool collection", GitHub | One person | Commit of 2026-12-20 | About 2,080 links. Useful parts: deleted YouTube videos (8), open directories (4), file sharing search (20), archives (20). | Raw, 392 KB: read one section only | 11 file and video tools opened: 8 alive, 3 not | Medium: `sources/file-hosts-and-torrents.md`, `sources/video-sites.md` | no |
| ML19 | OSINT Framework, file `public/arf.json` in `github.com/lockfale/OSINT-Framework` | One person and contributors | 2026-10-23 | About 1,170 tools as JSON, with `status` (live, degraded, down) for most | Raw, 1.1 MB: filter it with `jq` | The status is not safe: `globalfilesearch.com` has "live", but it goes to a parked address (HTTP 401) | Low: `sources/web-search.md` | no |
| ML20 | jivoi, "awesome-osint", GitHub | Community | 2026-12-20 | About 1,420 links. Useful parts: national search engines (17), file search (6), video search (24). | Raw, 156 KB | National search engines: 16 of 17 alive, 1 refuses, but some are now only news portals. File search: 4 of 6 alive. | Medium: `sources/web-search.md` | no |
| ML21 | Wikidata as a directory: film archives (class Q726929) and sound archives (class Q2230431) | Wikidata editors | Live data | 106 film archives in about 40 countries, 91 with a website; 101 sound archives, 87 with a website | `query.wikidata.org` answered simple queries, and gave no answer to a query over several classes | 5 of 5 websites alive and correct | Medium: `sources/wikis.md` | no |
| ML22 | UCLA Library, "Media Archival Studies: institutions", `guides.library.ucla.edu/mas/institutions` | UCLA Library | 2026-12-18 | About 37 links: film and sound archives, most in the United States, with a description | Page, no refusal | 5 opened: 3 alive, 2 refuse | Medium: `media/film-and-tv.md` | no |
| ML23 | Internet Archive collections as a directory: a search with `mediatype:collection` | Internet Archive | Live data | 2,490 collections match television or commercials, for example `vhscommercials`, `classic_tv_commercials`, `miscellaneous-japanese-tv` | `advancedsearch.php`, JSON, sorted by downloads | The first 30 are correct, but local public channels are mixed in | Medium: `sources/internet-archive.md` | no |
| ML24 | Archive Team, "Deathwatch" | Archive Team | 2026-12-21 | Sites that close soon or closed, by month, with the notice of each: about 900 items | Its API works, 222 KB | The entries of 2027-01 have dates and sources. Not opened. | Medium: `sources/web-archives.md` | no |
| ML25 | IIPC, "awesome-web-archiving", GitHub | International Internet Preservation Consortium | 2026-12-18 | About 240 links, most of them tools to make archives; "Public Data" lists 7 open indexes | Raw, 34 KB | 5 opened: 4 alive, 1 refuses | Low: `sources/web-archives.md` | no |

The commands that read the best lists (all tested on 2026-12-21):

```bash
curl -sG -A "generic-research-client/1.0" https://wiki.archiveteam.org/api.php --data-urlencode action=query --data-urlencode "titles=Warrior projects" --data-urlencode prop=revisions --data-urlencode rvprop=content --data-urlencode rvslots=main --data-urlencode format=json --data-urlencode formatversion=2
```

```bash
curl -sG -A "generic-research-client/1.0" https://en.wikipedia.org/w/api.php --data-urlencode action=parse --data-urlencode "page=Wikipedia:List of online newspaper archives" --data-urlencode prop=sections --data-urlencode format=json --data-urlencode formatversion=2 | jq -r '.parse.sections[] | "\(.index) \(.line)"'
```

Then the same request with `section=<index>` and `prop=wikitext` gives one country.

## Point or curate?

These are facts for the decision, and not the decision.

| Topic | Is there a good living list? | Evidence |
| --- | --- | --- |
| Newspapers by country | Yes | ML4 (changed on 2026-12-20), ML13 as the short form |
| Film archives by country | Yes | ML5, ML21 |
| TV archives and broadcasters | Yes | ML6 |
| Dead sites that someone saved | Yes | ML1, ML2, ML24 |
| Web archives with an address that a script can read | Partly | ML3 is small and correct in form, but 7 of 11 tested archives gave nothing. ML11 is wide and has the tag "outdated". |
| Lost films | Yes | ML14, ML16 |
| Lost TV | Partly | ML15 is strong for the United Kingdom and thin for other countries |
| Music databases | Yes | ML8, by country and genre |
| Video sites | Yes, for sites that yt-dlp reads | ML9. The Wikipedia list has only about 97 rows of large sites. |
| Game magazines | Yes | ML10 |
| Advertisement archives | Partly | ML7 is good, but it is one post from 2024 and nobody has to update it |
| Sound archives and radio | Weak | The Wikipedia list has about 60 names and the tag "incomplete". IASA shows no member list on the pages that I opened. ML21 is the best. |
| Search engines by country | Weak | ML20 has 17. Search Engine Colossus has more countries, but it has the date 2023. |
| File search engines and FTP indexes | None that is good | In ML18, ML19 and ML20, about one entry in three was dead, parked or refused |
| Lost video games | None found | Wikipedia has no such list. The Lost Media Wiki categories are the best route, and the skill has them. |
| Unidentified songs | None found | Wikipedia has only the article "Lostwave", with some examples |
| Dub databases | None found | The table in `regions/dubbing.md` is better than each list that I saw |
| Auction sites by country | None found | Wikipedia has no list. `Category:Online auction websites` has 24 pages, with no country. |
| TV listings and TV history sites | None found | Only `Category:Television websites` (59 pages of all kinds) |
| Forum directories | None that is good | The Archive Team "Forum list" is a work list. The Wikipedia list has about 160 large forums. |
| Preservation groups and Discord servers | None that is good | The hub of r/lostmedia lists 2 Discord servers, and its revision is from 2024-05 |

The cost of each way:

- **To point.**
  One line for each list costs the skill about 40 words, and the maintainers of the list do the updates.
  The agent pays one or two reads for each use.
  The size of a read is the risk: ML4 is 664 KB and ML19 is 1.1 MB, so the line must say how to read a part.
  A second risk is the quality: a list tells that a site exists, and not that it refuses automated readers.
  Most of the newspaper sites that I opened from ML4 did not show their content to a script.
- **To curate.**
  An own table can say what each site refuses and how to read it, which no list of other people does.
  It becomes old: of about 180 entries that I opened in all lists, about 21 were dead, parked or without an answer.
  For file search tools the part was larger: 5 of 18.
  I have no data on how fast that happens to a table in this skill.
  A table of 20 rows costs about 1 to 2 KB of context for each read, and a script can check 20 addresses in one or two minutes.
- **To query.**
  Wikidata (ML21), the Internet Archive (ML23) and `yt-dlp --list-extractors` (ML9) give a list from live data, so the skill holds only the query.
  Their gaps are not visible to the agent.

The topics where the skill would need its own list, because I found no good one: file and FTP search, dub databases, auction sites by country, TV listings and TV history, search engines by country, radio archives, and Discord servers.
The skill already has small tables for dub databases, file search and some regions.

## What the skill has too thin or wrong

1. **The line that reads a subreddit wiki does not work.**
   `sources/lost-media-community.md` uses `--data-urlencode "paths=/r/lostmedia/wiki/resourcehub"`.
   curl 8.18 sends the slashes as `%2f`, and Arctic Shift gives HTTP 404 (2 of 2 tries on 2026-12-21, and in all earlier tries).
   The same address with plain slashes gives HTTP 200 (2 of 2): `curl -s -A "generic-research-client/1.0" "https://arctic-shift.photon-reddit.com/api/subreddits/wikis?paths=/r/lostmedia/wiki/resourcehub"`.
   So an agent cannot read the resource hub that the skill recommends.

2. **The line that lists the wiki pages of a subreddit failed.**
   `api/subreddits/wikis/list` gave HTTP 404 for r/lostmedia, r/tipofmytongue and r/DataHoarder, also some minutes later.
   I do not know if this is a change or a short fault.

3. **Other web archives are too thin.**
   `lmt wayback` says "search other web archives" for an excluded site, but the skill names no archive with a capture list except Arquivo.pt.
   Two archives of ML3 give one with a plain request and no refusal: the UK Web Archive (`https://www.webarchive.org.uk/wayback/archive/timemap/link/<url>`) and Archive-It (`https://wayback.archive-it.org/all/timemap/link/<url>`).
   Four sites on the exclusion list, tested in both:

   | Site | UK Web Archive | Archive-It |
   | --- | --- | --- |
   | `thetvroom.com` (its name suggests TV presentation; not opened) | 20 captures | 0 |
   | `thetvroomplus.com` | 5 | 0 |
   | `toonopedia.com` | 0 (HTTP 404) | 4, from 2006 |
   | `tvseriesfinale.com` | 1 | 3,677, from 2008 |

   I read only the lists, and I opened no capture.
   A decision for the maintainer: an exclusion can be the wish of the site owner, so the skill must say if a search in another archive is correct after `site_excluded`.

4. **The statement on Wikidata is too strict.**
   `sources/wikis.md` says that `query.wikidata.org` often gives 429 or 500.
   Three simple queries worked on 2026-12-21, and one query over six classes gave no answer in 60 s.

5. **Wikipedia limits the rate sooner than the skill says.**
   With one request each second, the API stopped to give JSON after 10 requests.
   After a pause of one minute, one request with about 40 titles in `titles=` worked.
   The skill does not say that one request can hold up to 50 titles.

6. The skill names no member list of FIAF or FIAT/IFTA, and no Wikipedia list of lost films or lost broadcasts.

## Checked and not proposed

- ICON (International Coalition on Newspapers): the CRL says that it no longer supports the project (from a search result only), and `icon.crl.edu` gave no answer.
  Library guides still link to it.
- The Memento archive list (`labs.mementoweb.org`) and `timetravel.mementoweb.org`: no answer.
  ML3 is the living one.
- `webrecorder/public-web-archives`, GitHub: 30 archives in YAML, last commit 2017-07-18.
- `simon987/awesome-datahoarding`, GitHub: 130 links to tools, last commit 2023-08-23.
- `anshumanv/awesome-anime-sources`, GitHub: last push 2024-07-05, and most links are for piracy.
- `radical7dreamer/awesome-game-databases`, GitHub: 2026-10-13, 0 stars, about 95 sites.
  It has a good section on preservation, but about 10 entries look like one group of small "-pedia" sites, so it can be promotion.
- `digipres/awesome-digital-preservation` (2026-08-13) and `ruarxive/awesome-digital-preservation` (2026-10-22): alive (5 of 5 in the first), but for people who run an archive.
- `Astrosp/Awesome-OSINT-List` (2026-12-17): 1,716 links with much security content, and it repeats ML18 and ML20.
- Bellingcat toolkit (commit 2026-12-15): well kept, with Markdown and CSV, but its archiving part has only about 6 tools, and the skill has the important ones.
- FMHY, `fmhy.net` (commit 2026-12-21): a large living list of streaming, download and torrent sites, also by language.
  Most entries are piracy, with a legal risk and a risk of harmful files.
  Recorded as a fact only.
- Search Engine Colossus, `searchenginecolossus.com`: the page has the date 2023-02-06.
  Its pages for Finland, Hungary and Brazil hold 9 outside links together, and most are web directories.
- Moving Image Source research guide, `movingimagesource.us`: about 1,000 resources on film and TV by type.
  I found no date, and I did not sample it.
- Monoskop "Media archives": last edit 2017-09-11.
- Penn State "Television and radio advertisements" (2026-08-18): of 5 links, 3 alive, 1 dead (Retro Junk) and 1 redirect with no answer.
  ML7 is better.
- Guides of Princeton (2026-12-14) and Minnesota (2026-10-27): kept well, but many links need a log-in of the university.
- The Archive Team "FTP/List" (2025-03-29, 1,067 servers): a work list for a scan that is on hiatus.
- The Archive Team "Category:Video hosting": 81 pages on video sites, useful as history, and ML1 has the facts that matter.
- Wikipedia "List of film archives" (2026-10-04) and "List of sound archives" (2026-12-02): names with few links.
  ML5 and ML21 are better.
- Wikipedia "List of search engines" (2026-11-18): by topic and not by country.
  One of 4 opened links now shows a gambling page.
- Wikipedia "List of online music databases" (2026-11-09): 32 rows, and ML8 has more.
- `COPTR`, the tool register for digital preservation: "Temporarily Unavailable".

## Not found, and refusals

- Not found: a "lost media" list on GitHub (the GitHub search for "awesome lost media" gave 0 results), and a resource page in the Lost Media Wiki (I looked in its project and help pages).
- Not checked, because the search budget was used up: start.me pages, lists of regional video sites, lists of auction sites, radio airchecks, Discogs groups, the Data Horde beyond its home page (HTTP 200).
- Refused, and not tried again by another route:
  - `theancestorhunt.com/newspapers/`: HTTP 403.
  - `loc.gov/film/arch.html`, a worldwide list of moving image archives (from a search result): HTTP 403.
  - `crl.edu`: HTTP 403.
  - `ifla.org/g/news-media/`: HTTP 403.
  - The NPR guide to archive audio: HTTP 403.
  - `vefsafn.is` and `perma.cc` timemaps: HTTP 403.
- IASA: two guessed addresses of a member list gave 404, and the page "Membership" shows no list.
- A fault of mine: I asked six archives of ML3 one time each for a timemap while their `robots.txt` disallows it: Arquivo.pt, Iceland, Québec, Australia, Canada and the UK Parliament.
  My script read `robots.txt` and sent the request in the same step.
  So do not propose these addresses for automated use.
- A second fact on my method: four sites in the table of "too thin" are on the exclusion list of the Wayback Machine, and I asked two other archives for them.
  This is what `lmt` advises, but it is near the rule on refusals, so the maintainer must judge it.
