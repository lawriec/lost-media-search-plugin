# Libraries and records

This file tells how to use newspapers, trade papers, books, library catalogues, and trademark, patent, copyright and film licence records.

- Which record gives which fact
- Search old newspapers
- Newspaper archives
- Programme guides and trade papers
- Books
- Library catalogues and archives
- The catalogue of the Library of Congress
- Microfilm and interlibrary loan
- Trademark records
- Patents
- Copyright records
- Copyright deposits
- Film licence files

Start `ia` as `uvx --from internetarchive ia`.

## Which record gives which fact

| Fact that you need | Record |
| --- | --- |
| The date, the time and the station of a broadcast | A newspaper listing, or a regional programme guide |
| The distributor, and proof that the media was public | A review or an advertisement in a newspaper or a trade paper |
| A production that never came out | A trade paper, a copyright registration, or a copyright deposit |
| The titles of the episodes, also of ones that never aired | Copyright registrations |
| The owner and the staff of a station in one year | A broadcasting yearbook |
| The legal name of a writer or a composer | A copyright registration |
| The next owner of the rights | A copyright transfer |
| The owner of a name, and its first use | A trademark record |
| The maker and the look of a toy, a game or a device | A patent |
| The text of a lost film | A copyright description, or a film licence file |
| The place of a copy, a screenplay or a tape | A library catalogue, or a finding aid |

## Search old newspapers

Old scans have OCR text with errors, so allow for these errors and for the errors of memory.

- **The dates.**
  Use a wide range: for "the 80s", search 1978 to 1992.
- **The place.**
  Search first the papers of the place where the media was made or aired.
  Then search the region, and then the places where it was popular.
  A regional programme or a local commercial is in the papers of its market, and not in the national papers.
- **The names.**
  Search the title, the characters, the people, the company, the station and the venue, each in its own search.
  Trap: a paper of that time often used words that are different from the words of fans today.
- **Events near the media.**
  Search the premiere, the studio, the channel, or a local event that it was part of.
- **OCR variants.**
  - `rn` read as `m`, so "Barney" can be "Bamey".
  - `l` read as `I` or `1`, and `O` read as `0`.
  - A word cut at the end of a line, so search each part of a long title.
  - Letters lost in a heavy or light scan, so use the wildcard `*` when the site has it, for example `educat*`.
- **A broadcast.**
  Read the full listing page of each likely date.
  The OCR of a listing grid is often too poor for a search.
  Trap: a listing shows only a plan, so confirm it with the listing of the next day or a review.

## Newspaper archives

For a country that this table does not have, use the lists of newspapers by country in the directories.

| Archive | What it holds | Access (checked 2026-12) |
| --- | --- | --- |
| Chronicling America, `loc.gov/collections/chronicling-america` | Free papers of the United States, 1756 to 1963 | Gives a script and a browser a check for a person: search with `site:loc.gov`, or give the user the link |
| The Google News Archive, `news.google.com/newspapers` | Free scans of about 2,400 papers of many countries | The list answers a script. Find the paper in the list, then open the issue by its date. See below |
| Fulton History, `fultonhistory.com` | Free scans of more than 1,000 papers of New York State, and some of other states and Canada | The front page answers. Search in a browser |
| The California Digital Newspaper Collection, `cdnc.ucr.edu` | Free papers of California | Gives a script and a browser a check for a person: give the user the link |
| Elephind, `elephind.com` | One search over many free collections, most of them of the United States | Gives a script and a browser a check for a person: give the user the link |
| Newspapers.com | Paid papers of the United States and other English-language countries | Refuses a script (HTTP 403). See below |
| The British Newspaper Archive, `britishnewspaperarchive.com` | Paid papers of the UK, 1700s to 2000s | Gives a script and a browser a check for a person: give the user the link |
| The Global Press Archive, `https://gpa.eastview.com/crl/sean/` | Free papers of Southeast Asia, 1839 to 1976 | The page answers. Search in a browser, with limits for title, date and language, or open `https://gpa.eastview.com/crl/sean/?a=q&hs=1&r=1&results=1&txq=<words>&e=-------en-25--1--img-txIN----------` there. A window with a reCAPTCHA error can cover the results, but the text has them |
| The Global Press Archive, `https://gpa.eastview.com/crl/mena/` | Free papers of the Middle East and North Africa, 1870 to 2021, most of them in Arabic | The same, with `mena` in place of `sean` in the address |

- **An issue in the Google News Archive.**
  The link of a paper in the list holds its code, and `https://news.google.com/newspapers?nid=<code>` opens the paper.
  This line lists the dates near a date that have an issue, and `b_mode=2` in place of `b_mode=1` shows a year (checked 2026-12):

  ```bash
  curl -sL -A "lost-media-toolkit" "https://news.google.com/newspapers?nid=8cBNEdFwSQkC&dat=19880801&b_mode=1&hl=en" | grep -oE 'dat=[0-9]{8}' | sort -u
  ```

  Then open `https://news.google.com/newspapers?nid=<code>&dat=<YYYYMMDD>&printsec=frontpage&hl=en`.
  The pages are pictures with no text search.
  So read the TV page in a browser.
  Trap: a date with no issue gives HTTP 404, and some papers have no issues for full years.

- **The Google News Archive for other regions.**
  It also has papers of Asia, but its list did not show the large Arab and African papers.

- **Newspapers.com with no subscription.**
  Search engines index many of its page records with their OCR text.
  Search with `site:newspapers.com` and the title to get the paper, the date and the page number.
  A person with no subscription can open up to five clippings that other users made (checked 2026-12).

- **Newspapers.com through another service.**
  An Ancestry All Access membership includes the Basic level, which has fewer recent papers than Publisher Extra (checked 2026-12).
  The Wikipedia Library gives Publisher Extra free to an active editor (checked 2026-12).
  The editor needs an account of at least 6 months, more than 500 edits, and no block.
  At least 10 of the edits must be from the last 30 days.

- **The newspaper project of a US state.**
  Search for "<state> digital newspaper project" for the state where the media was made or aired.

- **The student newspaper of a university.**
  Use it for a student film, a campus broadcast, or the early work of a maker who studied there.
  Search the site of the university for its student newspaper archive.
  Search also its research repository, which can hold the work itself.

## Programme guides and trade papers

- **Regional issues of TV Guide.**
  The Internet Archive has scans with the listings of one region and week.
  The edition is usually in the title, so add the city or the region to the query:

  ```bash
  uvx --from internetarchive ia search 'title:"tv guide" AND title:"new england" AND mediatype:texts' -f title
  ```

  Trap: there are only about 520 items for all regions and years, so look for the region and the week first.

- **Film and broadcast trade papers in Lantern.**
  `https://lantern.mediahist.org/` searches the text of *Variety*, *Sponsor*, *Television Digest*, *Motion Picture Herald*, fan magazines, yearbooks and pressbooks.
  Use it for productions that never came out, sales of pilots, distributors and advertisements.
  This line gives the volume, the scanned page and the text near the words.
  Trap: the site answers some requests of a script, and then gives HTTP 403 (checked 2026-12).
  So send few, and then use a browser.

```bash
curl -sG -A "lost-media-toolkit" https://lantern.mediahist.org/catalog --data-urlencode 'q="unsold pilot"' --data-urlencode "range[year][begin]=1955" --data-urlencode "range[year][end]=1965" --data-urlencode per_page=50 | sed 's#</*em>##g' | grep -oE 'itemprop="name" href="[^"]*">[^<]*|http://[^"]*/stream/[^"]*#page/n[0-9]+/"|blacklight-body">[^<]*'
```

- **The same scans at the Internet Archive.**
  Use its full-text search with `collection:mediahistory` and an exact phrase.
  A search of the titles with `collection:mediahistory` finds the volumes of one paper.

- **World Radio History**, `https://www.worldradiohistory.com/`.
  It holds scans of the papers of radio, TV, music and advertising, as PDF files with OCR text:
  - *Billboard*, *Radio & Records* and *Record World*: charts, playlists, releases and advertisements;
  - *Broadcasting Yearbook*, at `https://www.worldradiohistory.com/Broadcasting-Yearbook.htm`: the owner, the address and the staff of each station, by year;
  - the *Television Index* from 1948, at `https://www.worldradiohistory.com/TV_Index.htm`: network schedules, sponsors and film packages;
  - *Sponsor*, *Media Decisions*, *Mediaweek* and *Television Digest*: commercials, agencies, and pilots for sale;
  - *Scan Lines*, at `https://www.worldradiohistory.com/Scan-Lines.htm`: the journal of the Broadcast Designers Association, which can name the maker of an ident;
  - ratings books, station papers and station albums.

  The pages and the PDF files answer a script (checked 2026-12).
  So open the page of the paper, get the issue, and read it with `pdftotext`.
  To search in the text of all issues, use `site:worldradiohistory.com` with the words.
  Trap: its own text search gave a script no answer in 60 s (checked 2026-12), so open `https://www.worldradiohistory.com/IDX2/search.cgi?zoom_query=<words>&zoom_per_page=10&zoom_and=1` in a browser.
  With `lmt browser`, use `--wait 60`.
  Its other search form reads only the web pages, and not the issues.

## Books

A guide to programmes, a memoir of a crew member or a trade directory can name the media in one line.
Find that line with a full-text search, then identify the book, then get the page.

- **Open Library.**
  Use it to find a book, its scans and its numbers.
  Its search API needs no key (checked 2026-12):

  ```bash
  curl -s -A "lost-media-toolkit" "https://openlibrary.org/search.json?q=total+television&fields=key,title,first_publish_year,ebook_access,ia,oclc,lccn,isbn&limit=10"
  ```

  - `ebook_access` is `public` (free to read), `borrowable` (a loan with a free account of the user), `printdisabled` (only for users with a print disability) or `no_ebook` (only the record).
  - `ia` gives the identifiers of the scans at the Internet Archive, and its full-text search reads them.
  - `oclc`, `lccn` and `isbn` are the numbers for the other catalogues.

- **HathiTrust.**
  It holds the scans of many research libraries.
  Its API needs no key, but it finds a book only by `oclc`, `lccn`, `isbn` or `htid` (checked 2026-12).
  So get the number from Open Library first:

  ```bash
  curl -s -A "lost-media-toolkit" "https://catalog.hathitrust.org/api/volumes/brief/oclc/7174938.json"
  ```

  - In `usRightsString`, "Full view" means that anyone can read the scan, and "Limited (search-only)" means that nobody can read it online.
  - A search inside a search-only book gives the page numbers of a term, with no text.
    Do it in a browser, and the user then asks for those pages through interlibrary loan.
  - Trap: the full-text search refuses a script (HTTP 403, checked 2026-12), so open this address in a browser: `https://babel.hathitrust.org/cgi/ls?a=srchls&anyall1=phrase&q1=<words>&lmt=all`.

- **Google Books.**
  A search inside a book in copyright gives up to three short passages.
  The site sends a script to a captcha (checked 2026-12).
  So search with `site:books.google.com` and an exact phrase, or give the link to the user.
  Trap: a passage is too short to be a source.
  Use it to identify the title, the edition and the page, and then get the page from a library.

## Library catalogues and archives

| Catalogue | What it finds | Access (checked 2026-12) |
| --- | --- | --- |
| WorldCat, `search.worldcat.org` | The libraries of the world that hold an item, also screenplays, production papers, tapes and films | Sends a script to a log-in page, and asks a person for a free account after some searches |
| ArchiveGrid, `researchworks.oclc.org/archivegrid` | Descriptions of archival collections, most of them in the United States. A finding aid can list a screenplay or a tape in the papers of a person or a company | Refuses a script (HTTP 403) |
| KVK, `https://kvk.bibliothek.kit.edu/` | One search over many library catalogues, most of them in Europe | Gives a script only a challenge page |
| Library Hub Discover, `https://discover.libraryhub.jisc.ac.uk/` | The research libraries of the UK | Refuses a script (HTTP 403) |

- **The search.**
  Use a browser for all but WorldCat, whose log-in makes it a step for the user.
  Use the advanced search with each known fact: the title, the year, the company and the people.
  Add the format, such as "Archival material" or "Video" in WorldCat.
- **After a hit.**
  Many items are for use only in the reading room.
  Before a visit, the user asks the library if it has a scan, or if it can copy the pages.

## The catalogue of the Library of Congress

Use it for a film, a pilot, an episode or a commercial that a maker registered in the United States.
The catalogue at `catalog.loc.gov` and the collections of `www.loc.gov` refuse a script (HTTP 403, checked 2026-12).
But the search service for programs (SRU) answers with no key.
Its guide is `https://www.loc.gov/standards/z3950/lcserver.html`.

This line gives only the moving images, with the title, the year, the carrier, the notes and the shelf number:

```bash
curl -sG -A "lost-media-toolkit" "https://lx2.loc.gov/sru/lcdb" --data-urlencode "version=1.1" --data-urlencode "operation=searchRetrieve" --data-urlencode 'query=dc.title="sailor moon"' --data-urlencode "maximumRecords=50" --data-urlencode "recordSchema=mods" | tr '\n' ' ' | sed 's#</mods>#\n#g' | grep '>moving image<' | grep -oE '<(title|partName|dateIssued|extent|note[^>]*|classification[^>]*)>[^<]*'
```

- **What a record gives.**
  - `extent` is the carrier, for example "1/2 in. viewing copy".
  - `classification` is the shelf number, for example "VAD 6708".
  - A `note` gives the claimant, the registration number and the date.
  - "copyright deposit" in a `note` means that the maker sent this copy.
- **Only the copyright deposits.**
  Use the query `dc.creator="copyright collection" and dc.title="pilot" and dc.date="1988"`.
  Change the word of the title and the year, for example to read all the pilots of one year.
- **The indexes.**
  `dc.title`, `dc.creator` and `dc.date` work, and `and` joins them (checked 2026-12).
  Trap: `dc.type` gives an error, and `cql.anywhere` gives 0 results.
- **Many results.**
  Put `| grep -oE 'numberOfRecords>[0-9]+'` in place of the filters to see the count.
  Get the next 50 with `--data-urlencode "startRecord=51"`.
- **No results.**
  Trap: 0 results is not proof, because the Library has items that this search does not show.
  Search for the working title and for the title of the episode.
  Then the user asks the Moving Image Research Center at `https://ask.loc.gov/film-tv-video/`.

## Microfilm and interlibrary loan

- **Interlibrary loan.**
  The user borrows an item of another library through their own library, with a library card.
  Books, microfilm and copies of articles can usually come by loan.
  Trap: original newspapers, items of high value and special collections usually cannot, so ask for a microfilm copy.
- **Local newspapers on microfilm.**
  Ask a university library or the state historical society of the region.
  Some libraries scan pages for a fee.
- **Tapes and films of a library.**
  A school tape or a training tape can also come by loan, so ask for it with the record number of the catalogue.

## Trademark records

A record gives the owner of a name, the filing date, and often the date of the first use.
Its specimens can be the only copy of an early logo, a package or an advertisement.

1. Search the name at `https://tmsearch.uspto.gov/`.
2. Find the earliest application by its filing date.
   Trap: a lower serial number is older only in one series, because series 78 is from 2000 to 2006 and series 77 starts in 2006.
3. Open the serial number at `https://tsdr.uspto.gov/`, and then its documents.
4. Look at each document with the label "specimen", and at the drawing of the mark.
   Trap: the date of a document can be the date of its scan, so use the filing date and the dates of first use.

- Both sites give a script no results, and the API of TSDR needs a key (checked 2026-12).
  So use a browser.
- **Other countries.**
  The Global Brand Database, `https://branddb.wipo.int/`, searches more than 80 national and regional offices (checked 2026-12).
  It gives a script a challenge, so use a browser.

## Patents

A patent uses a formal description, such as "Squeezable pop-out action toy", and not the name on the box.
Its drawings can show the screens, the parts or the packaging.

- **You do not know the number.**
  Search by the company, the inventor and the years, and look at the drawings of each patent.
  Open an address of this form in a browser: `https://patents.google.com/?assignee=Kenner&before=priority:19900101&after=priority:19800101`.
  Trap: the page gives a script no results, but a web search with `site:patents.google.com` and the company name finds some.
- **You know the number.**
  This line gives the title, the filing date, the issue date, the inventor, the assignee and the PDF (checked 2026-12):

```bash
curl -s -A "lost-media-toolkit" "https://patents.google.com/patent/US2668394A/en" | grep -oE '<title>[^<]*|<meta name="DC\.(date|contributor)"[^>]*>|<meta name="citation_pdf_url"[^>]*>'
```

## Copyright records

These are the records of the United States.
A registration gives the title, the claimant, the date and often the authors.
Trap: registration is voluntary, so no record proves nothing.

- **From 1978 to now.**
  `https://publicrecords.copyright.gov/` also has some records from 1898 to 1945 (checked 2026-12).
  The page gives a script no records, but its public interface does (checked 2026-12-24):

  ```bash
  curl -sG -A "lost-media-toolkit" "https://api.publicrecords.copyright.gov/search_service_external/simple_search_dsl" --data-urlencode "query=sesame street" -d "field_type=title" -d "type_of_work=motion_picture" -d "records_per_page=100" -d "page_number=1" -d "sort_order=asc"
  ```

  `field_type` is `title`, `name` (a claimant or an author) or `keyword`, and `type_of_work` is optional.
  In the JSON, `hit_count` gives the number of records, and `hit` in each item of `data` holds one record, with `title_concatenated`.
  Trap: a record must have each word of the search, so also search with fewer words.

- **Films and TV films, 1912 to 1978, as plain text.**
  Project Gutenberg has the film volumes of the Catalog of Copyright Entries, with the claimant, the length, the date and the registration number.
  Get the volume of the years one time, and search in the file:

  ```bash
  curl -sL -A "lost-media-toolkit" "https://www.gutenberg.org/ebooks/59656.txt.utf-8" -o files/copyright-films-1950-1959.txt
  grep -i -B2 -A6 "pilot film" files/copyright-films-1950-1959.txt
  ```

  The volumes of many years are 51836 (1912 to 1939), 58237 (1940 to 1949), 59656 (1950 to 1959) and 44621 (1960 to 1969).
  The volumes of one year are 63357 (1970), 63066 (1971), 65190 (1972), 66625 (1973), 72054 (1974), 74885 (1975), 76915 (1976), 77697 (1977) and 78638 (1978).

- **Renewals, 1950 to 1977, as plain text.**
  Use them to find if somebody renewed the copyright of a work from about 1922 to 1949.
  They have books, magazines, plays and pictures.
  An entry gives the title, the author, the first date and number, the renewal date and number, and the claimant.
  The file has 33 MB (checked 2026-12):

  ```bash
  curl -sL -A "lost-media-toolkit" "https://www.gutenberg.org/ebooks/11800.txt.utf-8" -o files/copyright-renewals-1950-1977.txt
  grep -i -A5 "gone with the wind" files/copyright-renewals-1950-1977.txt
  ```

  For a renewal from 1978 on, use the public records above.
  Trap: the accented letters of the file are damaged, and a long title goes over two lines.
  So search for a few words of the title that have no accent.
  Trap: the file has very few films and almost no music.
  The film volumes of 1970 to 1977 have a part with the renewals of films, and the older ones do not.
  For music and for older film renewals, use the scanned volume of the year of the renewal.
  The line below finds it, with `title:music` or `title:motion`.

- **Music, books, drama, art and all other works, 1891 to 1978.**
  The Internet Archive has the scanned volumes in `collection:copyrightrecords`.
  Use its full-text search, or find the volume by its part and year:

```bash
uvx --from internetarchive ia search 'collection:copyrightrecords AND title:music AND title:1968' -f title
```

- **Episodes that never aired.**
  A company can register each episode before the broadcast.
  Search for the title of the series and for the claimant, and list all the titles and dates.
- **The writer of a song.**
  A registration gives the legal name of the writer, who is a contact and can have the recording.
  Search for the title and for the name of the performer.
- **The next owner.**
  A record of a transfer names the company that got the rights, and that company can hold the media.

## Copyright deposits

A maker often registers a pilot before a sale, so a copy of a pilot that never aired can be at the Library of Congress.

- **Find a deposit.**
  Search the copyright records for the claimant and the working title.
  Then search the catalogue of the Library for the same words.

- **See the copy.**
  Anyone can see an item of the Library on site, in the Moving Image Research Center in Washington.
  The user sends the title and the shelf number, and asks for an appointment before the visit.

- **Get a copy of a deposit.**
  For an item in the Library, the user asks the Moving Image Research Center, and not the Copyright Office.
  For a deposit that the Office still has, only these persons can get a copy:
  - the claimant or an agent;
  - a lawyer in a lawsuit about it;
  - a person with a court order.

  `https://www.copyright.gov/rrc/litigation.html` gives the rules.
  Another person can only inspect it in Washington.
  So the user first asks the owner for a written permission.

- **A search by the staff of the Office.**
  It costs 200 USD for each hour, with a minimum of 2 hours (`https://www.copyright.gov/about/fees.html`, checked 2026-12).

- **The text of a silent or an early sound film.**
  From 1912, the applicant sent a synopsis, a pressbook or a cutting continuity with the film.
  The Library returned many of the films, but it kept the paper, which describes the released version.
  Thousands of these descriptions are online, most of them for 1917 to 1925.
  Search with `site:loc.gov "copyright descriptions"` and the title.
  `loc.gov` itself gives a script and a browser a check for a person (checked 2026-12), so the user searches there.
  For another film or year, ask the Moving Image Research Center.

## Film licence files

- **New York, 1921 to 1965.**
  The State Archives hold about 73,000 files, one for each film that a distributor wanted to show in the state (series A1418).
  A file can have the screenplay, the report of the examiner, the cuts, letters and advertisements, also for foreign and exploitation films.
  The finding aid is `https://iarchives.nysed.gov/xtf/pdf/A1418.pdf`.
  The index of titles tells if a screenplay exists: search with `site:archives.nysed.gov "motion picture division index"` and the title.
  The user can also open `https://www.archives.nysed.gov/research/motion-picture-division-index`.
  The user asks for a copy with the button of the index, or at <archref@nysed.gov>, and pays for the copy before it comes.
  Most silent films have no screenplay in the file.
  Trap: the index fails for a script, because the site sends an incomplete TLS certificate chain (checked 2026-12).
