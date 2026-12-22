# Commercials and bumpers

This file tells where commercials, promos, bumpers and idents survive, how witnesses mix them up, and which archives hold them.

- What witnesses mix up
- Where they survive
- The people and companies that made it
- Codes on a slate or a label
- Archives of commercials
- Archives of promos, bumpers and idents
- Regulators, national archives and public information films

The addresses answered a script in 2026-12, if the entry does not say something else.

## What witnesses mix up

- **The format of a promo.**
  A witness often remembers the wrong one, so look at recordings of the end credits and of the breaks.
  The Saturday-morning blocks for children in the United States, such as Kids' WB and Fox Kids, had three formats:
  - a split-screen promo during the end credits, usually for another show of the block;
  - a promo in the commercial break, for one show, often a teaser for a later episode;
  - a line-up bumper, a general card that told which programmes came next.
- **The version.**
  A campaign often ran for years, in several versions.
  A witness can merge two versions, or put the commercial some years from its real date.
- **The region.**
  A regional version can differ from the national version in the voice, the price, the phone number or the end card.
- **A parody.**
  A parody in a comedy programme can stay in a memory as the real commercial.

## Where they survive

- **Home recordings that kept the breaks.**
  A release on tape, disc or streaming cuts the breaks, so most commercials and promos survive only there.
  Search for recordings of a full broadcast by channel, date and programme.
  Search also for compilations of the breaks of a year.
  Record the programme around the break with each find, because it gives the date.
- **Broadcasts that an archive recorded from the air.**
  In some countries, the national archive recorded full days of TV, with the breaks.
  Ask it for the channel, the date and the time.
  The file for the region can name the archive.
- **Regional official channels.**
  Studios and broadcasters have a separate channel on a video site for each country or region.
  A promo that is gone from the main channel can still be on a small regional channel.
  Search there in the language of the region.
- **Posts on X.**
  People post a memory of a commercial there.
  Search for the brand and one detail, as the file about forums and social posts tells.
  The commercial aired before the date of the post.
- **The trade press of advertising.**
  An article about a campaign gives the agency, the director and the date.
  Search for the brand in the trade papers of the file about libraries and records.

## The people and companies that made it

- **The personal reel of an animator, an editor or a director.**
  It can hold a clip, or a version that never aired.
  Find the studio and the crew.
  Then search for the show reel of each person, as the file about contacts tells.
  Trap: the title is often only the name of the person, so a search for the brand does not find it.
- **The creative team.**
  The art director and the copywriter can have better copies than an archive, also of a public information film.
  Their names are in the trade press and in the lists of advertising awards.
- **The film library of the advertiser.**
  Some companies have an open video library on their own site.
  Search for the name of the company with "video library", "film archive" or "heritage".
  For example, `https://www.bpvideolibrary.com/` holds films and commercials of BP and its old brands.
  It has a guest entry and needs JavaScript.
  So use the browser of the harness, or give the link to the user.
- **The papers of the sponsor in a museum or a library.**
  An advertiser often gave its films and tapes with its company records.
  Search the finding aids for the name of the advertiser and of its agency.
  Do not search them for the title of the commercial.
  For the Smithsonian, search the web with `site:sova.si.edu` and the name, because `https://sova.si.edu/` refuses a script (HTTP 403, checked 2026-12).

## Codes on a slate or a label

- **An ISCI code** is on the slate before a US commercial or on its tape label, from 1970 on.
  It has four letters and four digits, such as `ABCD1234`.
  The letters usually stand for the advertiser, and a near number is often another length, language or version of the same commercial.
  Use the code to group tapes and to find the other versions.
  Trap: no public list of the letters is known (checked 2026-12), so the code alone does not name the brand.
- **An Ad-ID code** replaced it in 2003, so it shows a later tape.
  It has 11 characters, or 12 when the last one marks HD or 3D.

## Archives of commercials

No archive is complete, so search several of them.
Many hold the national version only, and a regional version needs a home recording or a regional archive.

| Archive | What it holds | How to search it |
| --- | --- | --- |
| Clio Awards Collection of Indiana University | US commercials from 1959 to 1991, and entries from other countries from 1975. Some records have a stream | The first command below |
| AdViews of Duke University | US commercials of the agency Benton & Bowles and its successor, 1950s to 1980s | The Internet Archive collection `adviews`, with the second command below. The site of Duke gave a script no answer |
| Mobius Awards records at Duke University | The records of an international advertising award, with a finding aid | `https://archives.lib.duke.edu/` gave a script no answer, so give the link to the user |
| Retro Junk, `https://www.retrojunk.com/commercials` | Commercials, promos, bumpers and public service announcements, by decade and category | The filters need a browser. A script can use `site:retrojunk.com` in a web search |
| iSpot, `ispot.tv` | North American TV commercials, mainly from the late 2000s on | An ad page can give its last airing date |
| CulturePub, `culturepub.fr` | French and international commercials | Pages for each brand and each year |
| History of Advertising Trust, `hatads.org.uk` | UK advertisements for TV, print and radio, with the British Arrows awards | An online catalogue |
| TellyAds, `tellyads.com` | UK TV commercials, mainly from the 2000s | By brand and decade. Trap: the search often fails, so browse by brand |
| Radiocentre, `database.radiocentre.org` | UK radio commercials, mainly from the 2000s on | A database |
| Propagandas Históricas, `propagandashistoricas.com.br` | Old Brazilian advertisements, mainly print and stills, with a video channel | By decade |

```bash
curl -sG -A "lost-media-toolkit" https://media.dlib.indiana.edu/catalog.json --data-urlencode 'q="clio awards" AND cereal' | jq -r '.meta.pages.total_count, (.data[] | [.attributes.title, .attributes.date_issued_ssi.attributes.value, .links.self] | @tsv)'
uvx --from internetarchive ia search 'collection:adviews AND title:cereal' -f title
```

- In the search of Indiana University, write `AND` between the words.
  Trap: without it, the search joins the words with "or" and gives about 2,000 records.
- It gives 10 records on a page, so add `--data-urlencode page=2` for the next page.
- These archives are gone, and their addresses open other sites: `advertolog.com`, `coloribus.com` and `politicaladarchive.org`.

## Archives of promos, bumpers and idents

- **The AVID wiki**, `avid.wiki`: logos, idents, bumpers and sound logos, by company, region and year.
  It also shows prototypes and versions that nobody used.
  Its MediaWiki API is at `https://www.avid.wiki/w/api.php`.
- **Bumpworthy**, `bumpworthy.com`: the bumps of Adult Swim and Toonami, with the music of each bump.

## Regulators, national archives and public information films

- **The complaint reports of an advertising regulator.**
  Use them for a disturbing or banned commercial.
  A report describes what the commercial showed, with the brand and the decision.
- **The reports of the Independent Television Commission (UK)**, from October 1997 to December 2003.
  The first command at the end of this section gives a list of all the complaints, with the brand and the date of each report.
  In the saved HTML file, the link of the brand has a number, and the second command reads the complaint with that number.
  The page often names the agency too.
  Trap: the text file has no links, so take the number from the HTML file.
  For the numbers 951 to 955, remove `.html` from the address.
- **The later rulings of the Advertising Standards Authority (UK).**
  The address of a ruling starts with the name of the advertiser, with hyphens, so list the archived rulings by that name: `lmt wayback "asa.org.uk/rulings/<name>" --match prefix --collapse urlkey --status 200`.
  Trap: the search of the live site gave no ruling from before 2022 (checked 2026-12).
- **National film and sound archives.**
  They also log commercials, and some hold copies.
  An entry gives the title, the date and often the agency, also when the film is not online.
  The user can ask for access.
- **Public information films of the UK.**
  The National Archives list the films of the Central Office of Information in the series `INF 32`, and the BFI keeps the films.
  The online exhibition of these films is gone (HTTP 410, checked 2026-12), so read the archived list of its films: `lmt wayback "nationalarchives.gov.uk/films/view_all_films.htm" --get latest --text`.
- **Public service announcements of the United States.**
  The Advertising Council Archives of the University of Illinois hold the print, radio and TV campaigns of the council from 1942 on.
  The page `https://archives.library.illinois.edu/about-us/program-areas/association-archives/advertising-council-archives/` links the finding aids (checked 2026-12).
  Trap: the user can see the material only in the reading room, and must request recordings long before the visit.

```bash
lmt wayback "http://www.ofcom.org.uk/static/archive/itc/itc_publications/complaints_reports/advertising_complaints/complaints_report.asp-type=complete.html" --get latest --text
lmt wayback "http://www.ofcom.org.uk/static/archive/itc/itc_publications/complaints_reports/advertising_complaints/show_complaint.asp-ad_complaint_id=747.html" --get latest --text
```
