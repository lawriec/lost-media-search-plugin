# 2026-12-21: research on avenues, techniques

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, all files in `techniques/`, `sources/libraries-and-records.md`, `media/film-and-tv.md`, `media/commercials-and-bumpers.md`, `media/music-and-audio.md`, `media/print.md`, and parts of `sources/wikis.md` and `sources/lost-media-community.md`.
- The old skill: `references/video-image-techniques.md` and `references/making-contact.md`.
- A search of the whole skill folder for each topic below.
  It has nothing on public records requests, court records, edge codes, ISCI codes, teletext, line 21, timecode, C2PA, SynthID, SID codes, area codes, company registers, obituaries, estates, unions and oral history.
- Web searches on records requests, edge codes, teletext, line 21, ISCI codes, deposit copies, the cognitive interview, tip-of-the-tongue studies, censor files, the BBC exception, hoaxes made with AI, film identification, SID codes, estates and bankrupt film libraries.
- Searches of the Lost Media Wiki through its API, and full reads of articles that name a record request, a court document or a copyright record.
- Primary pages of the Library of Congress, the Copyright Office, the National Archives, PACER, Companies House, the ICO, Kodak and the National Film Preservation Foundation.
- The shared budget for WebSearch ended during the work, so the last topics have direct page reads only.

All live checks are from 2026-12-21.
"200" is the HTTP status for a plain client with the generic User-Agent.

## Candidates

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| TQ01 | The SRU interface of the Library of Congress catalogue, `lx2.loc.gov` (high) | A script can search the catalogue with no key. A record gives the carrier, the registration number, "copyright deposit" and the shelf number of a tape. The working query is below this table. | Official guide: `https://www.loc.gov/standards/z3950/lcserver.html` | 200. *Jake's Journey* (1988 pilot): "3/4 in. viewing copy", VBF 5556. *Sailor Moon* (1994): "1/2 in. viewing copy". | `sources/libraries-and-records.md` | no |
| TQ02 | Copyright deposits as copies, and not only as records (high) | A maker registers a pilot before a sale, so a tape of a never-aired pilot can be at the Library. Search by claimant and working title. Anyone can view a held item on site. | *Sailor Moon* pilot, found this way: `https://blogs.loc.gov/now-see-hear/2022/08/in-search-of-sailor-moon/` | 200. A second post lists more "lost" titles that the Library holds: `https://blogs.loc.gov/now-see-hear/2023/09/lost-and-found-at-the-library-of-congress/` | `sources/libraries-and-records.md`, `media/film-and-tv.md` | no |
| TQ03 | A public records request for a recording (high) | Police, courts, agencies and state bodies hold tapes, and a request can release one. State law applies to state bodies, and FOIA to federal agencies. | Audio tape of David Parker Ray, a recording from a criminal case with disturbing content: a New Mexico request gave an MP3 in 15 days. The Lost Media Wiki has the article. | Article read through the API | new file: `techniques/records-requests.md` | no |
| TQ04 | Motion Picture Division files of the New York State Archives, series A1418 (high) | About 73,000 case files, 1921 to 1965, one for each film sent for a licence. Each has the script, the report of the examiner and the cuts. So the text of a lost film can survive. | Finding aid: `https://iarchives.nysed.gov/xtf/pdf/A1418.pdf` | 200 for the finding aid. The title index `archives.nysed.gov/research/motion-picture-division-index` failed on its TLS certificate, so I saw it in search results only. | `media/film-and-tv.md` | no |
| TQ05 | Copyright descriptive material (high) | The Library returned many early prints, but it kept the paper: synopsis, pressbook or cutting continuity. This is evidence of the released version of a lost film. | The continuity of *London After Midnight*: `https://blogs.loc.gov/now-see-hear/2014/05/copyright-descriptive-records-london-after-midnight-edition/` | 200. Access is in the Moving Image Research Center. | `media/film-and-tv.md` | no |
| TQ06 | Film edge codes (high) | Marks on the edge of Kodak stock give the year of manufacture, with a repeat each 20 years until 1982. A dot in "SAFETY" gives the country. The first two digits of a Fuji code give the year. So a seller photo of the edge dates a print. | Chart: `https://www.filmpreservation.org/userfiles/image/PDFs/fpg_10.pdf`. Kodak: `https://www.kodak.com/content/products-brochures/Film/Guide-to-Identifying-Year-of-Manufacture-for-KODAK-Motion-Picture-Films.pdf` | 200 for both; I read the first | `techniques/media-forensics.md` | no |
| TQ07 | Rules for a copy of a deposit (high; a trap) | The Copyright Office copies a deposit only with written permission of the owner, for litigation, or by court order. Others can inspect it in Washington. For an item in the Library, ask the research centre and not the Office. | `https://www.copyright.gov/rrc/litigation.html`, 37 CFR 201.2 for the court order (its text was not opened again), and `https://www.copyright.gov/about/fees.html` | 200. A search report by staff costs 200 USD an hour, with a minimum of 2 hours. | `sources/libraries-and-records.md` | no |
| TQ08 | Line 21 and timecode in a tape capture (medium) | US tapes can hold captions, and sometimes programme data, in line 21. A normal 480-line file has lost this line, so ask the holder for a 486-line capture. FFmpeg reads the line with `readeia608` and VITC with `readvitc`. | `https://blogs.loc.gov/thesignal/2026/03/open-source-tools-captions-timecode/` and `https://github.com/amiaopensource/sccyou` | 200. The ffmpeg of the skill has both filters. Not tested on a real capture. | `techniques/media-forensics.md` | no |
| TQ09 | Memory in the right order: story first, then questions (medium) | The cognitive interview first restores the context (place, people, feelings), then asks for every detail, also partial ones, and then asks open questions. It avoids leading questions. | `https://www.ojp.gov/pdffiles1/Digitization/111516NCJRS.pdf` | 200. The study says to use the "change perspective" step only with adults. | `techniques/intake-and-records.md` | no |
| TQ10 | Landmark events to date a memory (medium) | People report old events as more recent than they were. A dated landmark reduces this error, and a personal landmark works too: a move, a school year, a birth. | Loftus and Marburger, 1983, five experiments, 1,694 subjects: `https://link.springer.com/article/10.3758/BF03213465` | 200, abstract read | `techniques/intake-and-records.md` | no |
| TQ11 | What to put in the first query from a memory (medium) | In a study of film requests, characters, objects and scenes carried the retrieval. The release date, the visual style and the viewing context did not help. In another study, 240 of 2,755 requests held a false fact. So drop each detail in turn. | `https://arxiv.org/abs/2101.07124`, Table 7 and section 2 | PDF read. The test used plot texts and one ranking method, so it is a guide only. | `techniques/identifying-media.md` | - |
| TQ12 | The first file name of a photo as a search term (medium) | A camera name such as `Dsc00161.jpg` is a weak word but an exact key. Find the oldest post, take the name, and search posts and archived folders for it. | The photo of The Backrooms: found on an archived shop page of 2003. `https://en.wikipedia.org/wiki/The_Backrooms` | Page read. The article gives two different file names. | `techniques/identifying-media.md` | - |
| TQ13 | Federal court files at the Internet Archive, collection `usfederalcourts` (medium) | Dockets and some documents from RECAP, with the `ia` command and no key. Suits give contracts, run times, titles and owners. Exhibits are often not there. | The court record gave the full length of an Eminem track: Lost Media Wiki, "So Many Styles" | 200; 9,216,232 items; one item opened, and it held the docket only | new file: `techniques/records-requests.md` | no |
| TQ14 | PACER and CourtListener (medium) | PACER costs 0.10 USD a page, at most 3 USD a document, and nothing under 30 USD a quarter. The CourtListener API needs a free token. Both are steps of the user. | `https://pacer.uscourts.gov/pacer-pricing-how-fees-work` and `https://wiki.free.law/c/courtlistener/help/api/rest/v4/rest-api-v47` | 200 for both. The API gave 401 with no token, and the site gave 403. | new file: `techniques/records-requests.md` | no |
| TQ15 | Ask for the catalogue first, and answer "we cannot play it" (medium) | The NSA first found nothing. Its own list of tapes, released earlier, proved the holding. The NSA could not play the format, and the National Archives copied it. | Grace Hopper lecture of 1982: `https://www.muckrock.com/news/archives/2024/jul/10/grace-hopper-lost-lecture-found-nsa/` | From search results only; `muckrock.com` and `nsa.gov` gave 403 | new file: `techniques/records-requests.md` | no |
| TQ16 | Finished requests of other people (medium) | FragDenStaat (Germany) has an open API. Canada publishes a CSV of completed requests, and a person can ask for the same release. New Zealand and the EU have FYI and AsktheEU. | `https://open.canada.ca/data/en/dataset/0797e893-751e-4695-8229-a5066e4fe43c` and `https://fragdenstaat.de/api/v1/request/?q=film` | 200 for both, and for `fyi.org.nz` and `asktheeu.org`. The API search is loose: 293,576 results for "film". | new file: `techniques/records-requests.md` | no |
| TQ17 | The UK exception for broadcasters (medium; a trap) | UK FOI covers the BBC, Channel 4 and S4C only for information not held for journalism, art or literature. So do not use FOI to ask the BBC about programme files. | Refusal upheld for *It's a Knockout* files: `https://ico.org.uk/action-weve-taken/decision-notices/2009/12/fs50282449/` | 200. The law, Schedule 1 of the 2000 Act: 200. | new file: `techniques/records-requests.md` | no |
| TQ18 | Teletext from a VHS tape (medium) | A PAL off-air tape can hold teletext pages of the day, which give the date and the listings. It needs the tape or a raw capture. Ask the holder before the holder discards the tape. | `https://github.com/ali1234/vhs-teletext` and `https://teletextarchaeologist.org/faq/` | 200 for both. The FAQ says that S-VHS works well and VHS is not reliable. | `techniques/media-forensics.md` | no |
| TQ19 | Oral history of crew members (medium) | Long interviews with technicians and producers name colleagues, companies and tapes. The British project holds more than 800, and the Television Academy more than 950. Search by occupation or title. | `https://historyproject.org.uk/` and `https://interviews.televisionacademy.com/` | 200 for both. I did not see if all recordings are free. | `techniques/contacts.md` | no |
| TQ20 | Estates of crew and collectors (medium) | A death can move a collection to a family that does not know its value. Read the obituary for the names of family, company and society, and write with care, some months later. | Two *Doctor Who* episodes in the estate of a collector, 2026; *Thunderbirds* film cans of an editor, 2024: `https://www.theregister.com/2024/10/09/missing_thunderbirds_footage/` | From search results only; the time to wait is my advice | `techniques/contacts.md` | no |
| TQ21 | Companies House, UK (medium) | Free search by company, old name or officer. The "People" page gives directors, who are contacts. The "Charges" page names lenders, who can hold rights. | `https://find-and-update.company-information.service.gov.uk/company/01936160/charges` | 200 for a plain client; the search matches previous names | `techniques/contacts.md`, "Trace a defunct studio" | no |
| TQ22 | Codes on a commercial slate or tape label (medium) | An ISCI code has four letters and four digits. The letters usually stand for the advertiser, and near numbers are other lengths of the same spot. Ad-ID replaced it. | `https://en.wikipedia.org/wiki/Industry_Standard_Coding_Identification` | From search results only. I found no public list of prefixes, so the code groups tapes and does not name the brand. | `media/commercials-and-bumpers.md` | no |
| TQ23 | Pictures of videotape formats (medium) | A guide with 15 formats, from 2-inch Quad to DVCAM, with labels and shells. It names a tape in a photo and tells if the holder can play it. | `https://www.arts.texas.gov/wp-content/uploads/2012/04/video.pdf` | 200, 12 MB, contents page read | `techniques/media-forensics.md` | no |
| TQ24 | SID codes on a CD (medium) | A disc made after 1994 has two "IFPI" codes. The one with "L" gives the mastering machine, and the mould code gives the plant. So a disc that says 1989 and has a SID code is a later pressing. | `https://wiki.musicbrainz.org/CD_Manufacturing_and_Matrix_Guide` | 200 for curl; a later read with WebFetch got a refusal page | `media/music-and-audio.md` | no |
| TQ25 | Area codes as a date (medium) | A phone number in a commercial gives a place, and an earliest or latest date from the start or the split of its area code. | Dates in time order: `https://www.lincmad.com/npa-dates-2.html` | 200 | `techniques/media-forensics.md`, "Dates in the picture" | idea only |
| TQ26 | A measure of telecine with `idet` (medium) | One ffmpeg line counts repeated fields. A film on NTSC video gives many, and a video source gives none. It replaces a look at single frames. The line is below this table. | My test: 144 of 360 frames for a 3:2 file, and 0 for interlaced and progressive files | Run with the ffmpeg of the skill. Made-up test pictures only, so test it on real files. | `techniques/audio-and-video.md` | no |
| TQ27 | Watermarks of AI video, and their limit (medium) | The user can ask the Gemini app about a SynthID mark, for a video under 90 seconds. Content Credentials show signed history. No mark proves nothing, because other models do not use it. | `https://support.google.com/gemini/answer/16722517` and `https://verify.contentauthenticity.org/` | First page read; second 200 | `techniques/hoaxes.md` | no |
| TQ28 | Unidentified film groups (medium) | The Nitrate Film Interest Group posts frames of unknown films, also the remainder of the Mostly Lost workshops. Search it for your target. Signs that work: cars, licence plates, bottles, clothes. | `https://blogs.loc.gov/now-see-hear/2014/06/mostly-lost-and-the-art-of-film-forensics/` and `https://www.flickr.com/photos/nfig/` | 200 for the Flickr page | `techniques/identifying-media.md` | no |
| TQ29 | Orphaned laboratory elements (medium) | When a laboratory closes, negatives with no owner go to archives. The Academy took nearly 800 titles from Deluxe. So ask which laboratory made the prints, and where its vault went. | `https://www.oscars.org/film-archive/collections/deluxe-laboratories-collection` | Page read; it gives three titles and no full list | `media/film-and-tv.md` | no |
| TQ30 | Limits of error level analysis (low; a trap) | A resave, a smaller size, sharp edges and text all change the result, and the method does not name a source. So do not use it as proof of a fake. | `https://fotoforensics.com/tutorial-ela.php` | 200, page read | `techniques/hoaxes.md` | method yes, limits no |
| TQ31 | Sun and shadow (low) | With a date, a time and a rough place, SunCalc gives the direction of the camera and removes false places. It does not give the place alone. | `https://www.bellingcat.com/resources/2020/12/03/using-the-sun-and-the-shadows-for-geolocation/` | 200 for the article and for `suncalc.org` | `techniques/media-forensics.md` | no |
| TQ32 | The directory of the Directors Guild of America (low) | A search by name for living members, with a contact route only when the member allows it. | `https://www.dga.org/The-Guild/Members` | 200. The locator of SAG-AFTRA gave 403, so the user opens it. | `techniques/contacts.md` | no |

The query of TQ01, which I ran:

```bash
curl -sG -A "generic-research-client/1.0" "https://lx2.loc.gov/sru/lcdb" --data-urlencode "version=1.1" --data-urlencode "operation=searchRetrieve" --data-urlencode 'query=dc.title="sailor moon"' --data-urlencode "maximumRecords=25" --data-urlencode "recordSchema=mods"
```

- I ran the same query with the address `http://lx2.loc.gov:210/LCDB`, and the `https` address with *Jake's Journey*.
- `dc.title` and `dc.creator` gave results.
  `dc.type` gives "Unsupported index", so filter for `moving image` in the records.
- My four queries with `cql.anywhere` all gave 0 results, although the guide lists this index.
- *The Waverly Wonders* gave 0 results, although the blog of the Library says that the Library has an episode.
  So 0 results is not proof, and the user must ask the Moving Image Research Center.
- A maximum of 50 records comes in one answer.

The line of TQ26, which I ran:

```bash
"$FFMPEG" -hide_banner -i "film.mp4" -vf idet -an -f null - 2>&1 | grep Repeated
```

- The last line of the output is the result, because the first line has zeros only.
- The 3:2 test file gave "Neither: 216 Top: 72 Bottom: 72".
- Do not use its count of progressive frames: a progressive test file gave a wrong answer there.

## What the skill has too thin or wrong

1. **The Lost Media Wiki search reads titles only (wrong, high effect).**
   `list=search` on `lostmediawiki.com` uses the titles by default, and `sources/wikis.md` does not say so.
   Its search line has no `srwhat`, and its wiki line uses `gsrwhat=title`.
   With `srwhat=text`, the same words gave: "obituary" 76 and not 0, "teletext" 6 and not 2, "FOIA" 2 and not 0.
   So an agent records a false dead end.
   Add `srwhat=text` (or `gsrwhat=text`) to a second search line.
2. **No file tells how to ask a public body.**
   A records request found real media (TQ03), and the skill does not name one.
3. **Copyright records are only "evidence".**
   `sources/libraries-and-records.md` says that a record gives title, claimant and date.
   It does not say that a deposit copy can exist, or that the description names its carrier.
   For *Murder Police*, the catalogue shows Betacam SP tapes of all episodes (Lost Media Wiki article).
4. **The Library of Congress looks closed to an agent.**
   The skill says that `loc.gov` gives a script a challenge.
   That is true for `www.loc.gov` and `catalog.loc.gov` (403), but the SRU service, `blogs.loc.gov` and `loc.gov/standards` answer.
5. **`techniques/hoaxes.md` has no word on hoaxes made with AI.**
   It names recreations by fans only.
6. **`techniques/media-forensics.md` has no facts on the physical carrier.**
   It has no edge codes, no tape formats and no disc codes, so a photo from a seller gives an agent little.
7. **`techniques/intake-and-records.md` asks for the date too directly.**
   It asks for the age and the country, but not for a landmark, and it does not tell the user to mark a guess.
8. **"Trace a defunct studio" is for the United States only.**
   It has EDGAR and the USPTO, and no company register of another country.
9. **Arctic Shift has a second kind of failure.**
   All my requests on this day gave `{"data": null, "error": "Technical difficulties"}`.
   The traps section names HTTP 422 only.
   A script that reads `data` can take this answer for zero results.

Defects of `lmt`: none found, because I did not run `lmt`.
After the WebSearch budget ended, its notice said not to query search engines from the shell, so I did not use `lmt search`.

## Checked and not proposed

- **Records requests that failed.**
  The FBI gave "no record" for the NBC footage of Jonestown, so a request is no sure route.
- **Mains hum matched to a grid log (ENF).**
  It needs a log of the grid for the date, and I found no source for old tapes.
- **OpenCorporates.**
  It gives a plain client a browser check (403).
- **ISRC, EIDR and Ad-ID searches.**
  The sites are live, but I found no case where one led to lost media.
- **"Ready 'n' Steady".**
  A copyright registration gave the names of the authors, but the published stories do not agree on how the recording came out.
- **The 15,734 Hz tone.**
  The skill already explains it as the sound of a television set or a video signal.
  The "Everyone Knows That" search shows the trap: people took the tone as proof of a broadcast.
- **`tapedeck.org` and `vhscollector.com`.**
  Both are live (200), but I did not check that they give dates.
- **Bankruptcy lists, lien filings and mortgages of films.**
  I found law articles and news of sales, and no find of lost media.
- **The FIAF book on the identification of early films.**
  The new edition is on Project MUSE and JSTOR, and I found no free official copy.
- **Font identification, clapperboards, countdown leaders, clothing and cassette shells.**
  I did not reach these topics, or I found no primary source for them.

## Not found, and refusals

Not found:

- a case where a request to a state university or a public station gave a lost programme;
- a case where a court exhibit was itself the lost film;
- a published method for the date of a home recording from listings, weather or sports results;
- a rule of a lost media community on hoaxes made with AI.

Refusals and failures:

| Host | Result |
| --- | --- |
| `muckrock.com`, `whatdotheyknow.com`, `righttoknow.org.au`, `nfsa.gov.au`, `gijn.org`, `support.discogs.com` | 403, challenge |
| `www.loc.gov` (reading room pages), `catalog.loc.gov` | 403, challenge |
| `courtlistener.com` (web pages), `fcc.gov`, `nsa.gov`, `sagaftra.org`, `opencorporates.com`, `obsoletemedia.org` | 403 |
| `wiki.musicbrainz.org` | 200 for curl, then a refusal page for WebFetch |
| `theregister.com` | WebFetch got a redirect to a pay service for robots; I did not follow it |
| `archives.nysed.gov` | TLS certificate not complete; I did not switch the check off |
| `open.canada.ca/en/search/ati`, `nationalnanpa.com`, `classification.gov.au` | no answer (status 000); the data page of Canada works |
| Arctic Shift | "Technical difficulties" for each request |
| WebSearch | the shared budget of the session ended |

Two facts for the maintainer about my own requests:

- I sent the `gijn.org` page to curl and to WebFetch at almost the same time, and both got 403.
  So this address got a second client after a refusal, and that is against the rule on refusals.
  I used nothing from it.
- The SRU service is on a different host from the pages that refused, and the Library documents it for programs.
  I took it as the official interface, and not as a way around the block.
  Confirm that you agree before it goes into the skill.
