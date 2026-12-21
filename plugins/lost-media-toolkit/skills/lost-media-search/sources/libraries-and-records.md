# Libraries and records

This file tells how to use newspapers, books, library catalogues, and trademark, patent and copyright records as evidence about media.

- What these records prove
- Newspapers
- Search old newspapers
- Books
- Library catalogues and archives
- Microfilm and interlibrary loan
- Trademark records
- Patents
- Copyright records

## What these records prove

When you cannot find a copy, these records can prove that the media existed, and they can give its exact title, date, maker and owner.
Each of these facts is a new search term, and it can lead to a contact or a copy.

- A newspaper TV listing proves that a station planned a broadcast at a date and time.
- A review or an advertisement proves that the media was public, and it often names the distributor.
- A catalogue record proves that a library holds a copy or a document, such as a script.
- A trademark or a patent gives the owner of a name or a product, with dates.
- Write each record as a finding, with its source and the page or record number, so that another person can find it again.

## Newspapers

The TV and radio listings of a newspaper are often the only record of what a station aired on a day.
A listing can give the channel, the time, the episode title and a short description.
Local papers covered local programmes, events and stations that national papers did not.

- **Chronicling America** (`loc.gov/collections/chronicling-america`) holds free scans of United States newspapers from 1756 to 1963 (checked 2026-12).
  So it ends before most of the TV era.
  Its old JSON search now goes to `loc.gov`, and `loc.gov` gives a script a Cloudflare challenge (HTTP 403, checked 2026-12).
  Find its pages with the built-in web search and `site:loc.gov`, or give the link to the user.
- **Newspapers.com** is a paid service with United States and other English-language papers.
  - It refuses a script with a captcha (HTTP 403, checked 2026-12).
  - Search engines index many of its page records with their OCR text.
    So a web search with `site:newspapers.com` and the title can find the paper, the date and the page number with no subscription.
  - A person with no subscription can open up to five clippings that other users made (checked 2026-12).
  - An Ancestry All Access membership includes Newspapers.com Basic (checked 2026-12).
    Basic has fewer recent papers than Publisher Extra.
  - The Wikipedia Library gives Newspapers.com Publisher Extra free to an active editor: at least 6 months of edits, more than 500 edits, at least 10 edits in the last 30 days, and no block (checked 2026-12).
  - A subscription is the user's decision, so give the user these routes as facts.
- **The Google News Archive** (`news.google.com/newspapers`) holds free scans of about 2,400 newspapers from many countries (checked 2026-12).
  Find the paper in the list on that page, and then open the issue by its date.
- **Fulton History** (`fultonhistory.com`) holds free scans of more than 1,000 New York State newspapers, and some papers of other states and Canada (checked 2026-12).
- **The California Digital Newspaper Collection** (`cdnc.ucr.edu`) holds free scans of California papers.
  It gives a script a Cloudflare challenge (HTTP 403, checked 2026-12), so give the link to the user.
- Many states of the United States have their own free newspaper project.
  Search for "<state> digital newspaper project" for the state where the media was made or aired.

Search the papers of the region where the media was made, and of the regions where it was popular.
A regional programme or a local commercial is in the papers of its market, and not in the national papers.

## Search old newspapers

Old newspaper scans have OCR text, and OCR makes errors.
A good search allows for these errors and for the errors of memory.

1. Use a wide date range.
   For "the 80s", search 1978 to 1992, because memory often moves a date by some years.
2. Search the papers of the place first, and then the wider region.
3. Search each name that the media had: the title, the characters, the people, the company, the station and the venue.
   A paper of that time often used words that are different from the words of fans today.
4. Search the events near the media: the premiere, the studio, the channel, or a local event that it was part of.
5. Search the variants that OCR makes:
   - `rn` read as `m`, so "Barney" can be "Bamey";
   - `l` read as `I` or `1`, and `O` read as `0`;
   - a word cut at the end of a line, so search each part of a long title;
   - a heavy or light scan that loses letters, so use the wildcard `*` when the site has it, for example `educat*`.
6. For a broadcast, read the full listing page of each likely date, and not only the search hits.
   The OCR of a listing grid is often too poor for a search to find the title.

- A listing shows a plan, and a station could change its programmes on the day.
  So when you can, confirm a listing with a second source, such as the listing of the next day or a review.

## Books

A book can mention the media in one line: a guide to programmes, a memoir of a crew member, or a trade directory.
Use full-text search to find that line, then identify the book, then get the page.

### Open Library

Open Library, at the Internet Archive, holds book records and scanned books.
Its search API needs no key (checked 2026-12):

```bash
curl -s -A "generic-research-client/1.0" "https://openlibrary.org/search.json?q=total+television&fields=key,title,first_publish_year,ebook_access,ia,oclc,lccn,isbn&limit=10"
```

- The field `ebook_access` tells what a person can read (checked 2026-12):
  - `public`: free to read and download;
  - `borrowable`: a loan, which needs a free account of the user;
  - `printdisabled`: only for users with a print disability;
  - `no_ebook`: only the record.
- The field `ia` gives the Internet Archive identifiers of the scans.
- The fields `oclc`, `lccn` and `isbn` give the numbers that other catalogues use.
- The full-text search of the Internet Archive also reads the scanned books of Open Library.

### HathiTrust

HathiTrust holds the scans of many research libraries.
Its bibliographic API needs no key, but it finds a book only by a number: `oclc`, `lccn`, `isbn` or `htid` (checked 2026-12).
Get the number from Open Library first:

```bash
curl -s -A "generic-research-client/1.0" "https://catalog.hathitrust.org/api/volumes/brief/oclc/7174938.json"
```

- Each item has a `usRightsString`.
  "Full view" means that anyone can read the scan.
  "Limited (search-only)" means that the book is in copyright, so nobody can read it online.
- A search-only book is still useful.
  The search inside it gives the page numbers where a term occurs, and how many times, with no text (checked 2026-12).
  Then ask for those pages through interlibrary loan.
- The full-text search of HathiTrust (`babel.hathitrust.org`) gives a script a Cloudflare challenge (HTTP 403, checked 2026-12).
  Give the link of the search to the user.

### Google Books

Google Books shows a snippet view for many books in copyright.
A search inside such a book gives up to three short passages with the search term.

- Google Books refuses a script, and sends it to a captcha page (checked 2026-12).
  Use the built-in web search with `site:books.google.com` and an exact phrase, or give the link to the user.
- Use the snippet only to identify the book: the title, the edition and the page.
  Then find a full copy through a library, because a snippet is too short to be a source by itself.

## Library catalogues and archives

- **WorldCat** (`search.worldcat.org`) gives the libraries that hold a record.
  - Its records include scripts, production papers, tapes and films, and not only books.
    So use the advanced search with each known fact: the title, the year, the company, the people, and the format "Archival material" or "Video".
  - WorldCat sends a script to a login page (HTTP 302, checked 2026-12).
    A person needs a free account after some searches, and to see more of the holding libraries (checked 2026-12).
    So the user does this search, or you use the browser of the harness when the user is signed in there.
- **ArchiveGrid** (`researchworks.oclc.org/archivegrid`) searches more than seven million descriptions of archival collections, most of them in the United States (checked 2026-12).
  A finding aid can list a script or a tape inside the papers of a person or a company.
  It gives a script a Cloudflare challenge (HTTP 403, checked 2026-12), so give the link to the user.
- A catalogue record is the easy part.
  The item is often for use only in the reading room of the library, so the hard part is the visit.
  Before the user plans a visit, ask the library if it has a scan, or if it can make a copy of the pages.
  Write that request as a draft for the user.

## Microfilm and interlibrary loan

Much of the old print is not online, but a library has it on paper or on microfilm.

- Interlibrary loan lets a person borrow an item from another library through their own library.
  It is a step of the user, because it needs a library card.
- Books, microfilm and copies of articles can usually come by loan.
  Original newspapers, items of high value and special collections usually cannot, but a microfilm copy of them often can.
- A university library or a state historical society often keeps the local newspapers of its region on microfilm.
- Some libraries scan pages of microfilm for a fee.
  A fee is the user's decision.

## Trademark records

A trademark record gives the owner of a name, the date of the application, and often the date of the first use of the name.
Its specimens show how the owner used the name, and they can be the only copy of an early logo, a package or an advertisement.

1. Search the name in the trademark search of the USPTO (`tmsearch.uspto.gov`).
2. Find the earliest application for the name.
   Compare the filing dates, and not only the serial numbers.
   In one series a lower number is older, but the series codes are not in date order: series 78 is from 2000 to 2006, and series 77 starts in 2006 (checked 2026-12).
3. Open the application in TSDR (`tsdr.uspto.gov`) by its serial number, and open the documents.
4. Look at each document with the label "specimen", and at the drawing of the mark.

- Both sites are web applications, so a script gets the page but not the results (checked 2026-12).
  The TSDR API needs a key of the USPTO (HTTP 401, checked 2026-12), so do not use it.
  Use the browser of the harness, or give the steps and the serial number to the user.
- The date of a document in TSDR can be the date when the office scanned an old paper file.
  For the age of the media, use the filing date and the dates of first use in the application.
- Other countries have their own trademark databases, which work in the same way.
  The Global Brand Database of WIPO (`branddb.wipo.int`) searches the records of more than 80 national and regional offices at the same time (checked 2026-12).

## Patents

A patent uses a formal description, and not the name on the box.
For example, the patent of the toy Panic Pete is US 2,668,394, "Squeezable pop-out action toy", filed in 1947 (checked 2026-12).
So a search for the product name often fails.

1. Search by the company, the inventor and the years, and not by the product name.
   Open all the patents of the company in the years of the media, and read their drawings.
   Give the user a Google Patents link in this form, or open it in the browser of the harness: `https://patents.google.com/?assignee=Kenner&before=priority:19900101&after=priority:19800101`.
2. When you know the number, read the patent page.
   A Google Patents page of one patent works with a plain client (checked 2026-12):

```bash
curl -s -A "generic-research-client/1.0" "https://patents.google.com/patent/US2668394A/en" | grep -oE '<title>[^<]*|<meta name="DC\.(date|contributor)"[^>]*>|<meta name="citation_pdf_url"[^>]*>'
```

- The result gives the title, the filing date, the issue date, the inventor, the assignee and the link of the PDF.
- The search page of Google Patents needs JavaScript, so a script gets no results from it.
  Use the built-in web search with `site:patents.google.com` and the company name.
- A patent of a game, a toy or a device can show its screens, parts or packaging in the drawings.

## Copyright records

United States copyright records are incomplete.
Since 1978, a work has copyright from the time someone fixes it, and registration is voluntary.
Since 1 March 1989, a work also needs no copyright notice (checked 2026-12).
So the absence of a registration proves nothing.

- **The Copyright Public Records System** (`publicrecords.copyright.gov`) covers records from 1978 to now, and some records from 1898 to 1945 (checked 2026-12).
  It is a web application, so use the browser of the harness, or give the link to the user.
  Its service behind the page has no public documentation, so do not call it.
- **The Catalog of Copyright Entries** covers the years 1891 to 1978.
  The Internet Archive holds its scanned volumes in the collection `copyrightrecords` (669 items, checked 2026-12), and its full-text search reads them.
- The Virtual Card Catalog of the Copyright Office is offline (checked 2026-12).
- A registration gives the title, the claimant, the date and often the authors.
  A record of a transfer gives the next owner, who can still hold the media.
