# Small kinds of media

This file gives the catalogues, the holders and the online copies for kinds of media that have no large database.

- The order of the search
- School films
- Filmstrips
- Medical films
- Stage recordings
- Theme park media
- Ride films
- Planetarium shows
- Training videos and shop music
- Telephone recordings
- More kinds, each with a place to start
- A kind with no list

Each address and each collection below answered a script in 2026-12, if its entry does not say something else.
A name such as `filmstrip_archive` is a collection of the Internet Archive.
Search in it with `collection:filmstrip_archive AND title:(<words>)`.

## The order of the search

1. **The catalogue.**
   Find the exact title, the maker and the year in a printed or an online catalogue.
   A person remembers the subject, and a catalogue lists titles by subject.
2. **The holder.**
   Search the catalogue of an archive for the title, and then for the maker.
3. **The online copies.**
   Search the collections of the kind, and then the full Internet Archive and the video sites.
   Trap: the title of an upload is often the subject or the name of the company, so search for these too.
4. **The people.**
   Ask the maker, the venue or the collectors.

## School films

A school film is usually a 16 mm film that a company sold or lent to schools.

- **The printed catalogues, for the title, the maker and a summary.**
  Search the Internet Archive for the scans of these titles, then search the text of the volume for the subject:
  - *Educational Film Catalog*, 1936 to 1944, and its successor *Educational Film Guide*, 1945 to 1962.
  - *Index to 16mm Educational Films*, 1967 to 1984, but not every year.
- **The catalogues with no scan on the Internet Archive.**
  *Educational Film Locator* names the university film libraries that lent each title, and its edition of 1990 to 1991 is the largest.
  *Landers Film Reviews*, 1960 to 1989, gives the credits.
  Find a library that has them, through the library catalogues.
  Trap: *Landers Film Reviews* has no index of all years, so get the year of the film first.
- **The trade magazines, for reviews and advertisements of the makers.**
  Search the Internet Archive for the titles *Educational Screen*, *See and Hear* and *Business Screen*.
  Trap: the collection `pub_business-screen-magazine` gives no items, so search for the title of the magazine.
- **Indiana University, for school films and school television online.**
  Search `https://media.dlib.indiana.edu/catalog?q=<words>`, put a phrase in quotation marks, and write `AND` between words.
  It also has the films of National Educational Television and of the Agency for Instructional Technology.
  Trap: without `AND`, the search also gives the items that have only one of the words.
  For a film that is not online, ask its Moving Image Archive, `https://libraries.indiana.edu/moving-image-archive`.
- **The Academic Film Archive of North America (AFANA), now at Johns Hopkins University.**
  Its site `https://www.afana.org/resources.htm` gives makers, directors and lists of old film shows.
  `https://guides.library.jhu.edu/AFANA/searchforfilms` tells how to search its films, and it names more film collections.
  Trap: AFANA has art, history, literature and science, and not films about health, safety or conduct.
- **The online copies.**
  Search `educationalfilms`, `academic_films`, `avgeeks` and `prelinger`.
  Look also at the channel of AV Geeks, `https://www.youtube.com/@avgeeks/videos`.
  Its site, `https://www.avgeeks.com/`, has more than 37,000 films on 16 mm, and it answers a script (checked 2026-12).
- **The owner now.**
  A school film company often sold its films to another company.
  Follow the name of the maker through the sales to the present owner, and ask there for a master.

## Filmstrips

A filmstrip is a roll of still pictures, often with its sound on a separate record or cassette.

1. Find the title and the maker.
   Search the Internet Archive for "Motion Pictures and Filmstrips".
   This gives the lists of the Copyright Office and of the Library of Congress.
2. Search `filmstrip_archive`, which is large.
   It holds films of the pictures with their sound, and also separate sound items.
   So do the search with no limit on the kind of file.
   Trap: `uncommon-ephemera-filmstrips` gives no items, so search `uncommon-ephemera`.
3. Search `educationalfilmstrips`.
   For the Soviet Union, search `soviet_diafilm` in Russian, because its titles are in Russian.
4. Look for the two halves apart.
   A title with "Missing Soundtrack" is a filmstrip with no sound, and its record can be for sale or in a music collection.
   Trap: a sale of a "filmstrip" can be the record only or the pictures only.
   So ask the seller for the frame count and the number on the label.

## Medical films

- **The National Library of Medicine of the United States.**
  Its page `https://www.nlm.nih.gov/hmd/collections/films-about.html` tells how to search its films and how to get a copy.
  The digital films are at `https://collections.nlm.nih.gov/`, which gives a script an empty page (HTTP 202, checked 2026-12).
  Search with `site:collections.nlm.nih.gov`, or give the link to the user.
  `https://medicineonscreen.nlm.nih.gov/` gives a selection of the films, with essays.
  Trap: the older page "Medical Movies on the Web" is closed and sends you there.
- **The Wellcome Collection in London.**
  Its public API finds the films that a person can watch online:

```bash
curl -sG -A "lost-media-toolkit" https://api.wellcomecollection.org/catalogue/v2/works --data-urlencode 'query="tropical diseases"' --data-urlencode workType=g --data-urlencode availabilities=online --data-urlencode pageSize=20 | jq -r '.results[] | "\(.id) \(.title)"'
```

- In this request, `workType=g` is for videos.
  Remove `availabilities=online` to see also the films in the store.
- The page of a film is `https://wellcomecollection.org/works/<id>`.

Warning: these films can show surgery, wounds and death.

## Stage recordings

A theatre or an archive can have a recording of a show that has no release.
Do these steps in this order.

1. Find the production: the venue, the dates, the cast and the producer.
   The same title has many productions, so write down which one the user wants.

   | Database | Search address | What it has |
   | --- | --- | --- |
   | IBDB | `https://www.ibdb.com/` | Broadway, with the full staff |
   | Ovrtur | `https://ovrtur.com/search-results?search=<words>` | Musicals: Broadway, London, tours and regional stages, with their recordings |
   | Theatricalia | `https://theatricalia.com/search?q=<words>` | Productions that visitors add, also small and amateur ones |

2. Search the archive of the city.

   | Archive | What it has | How to search it |
   | --- | --- | --- |
   | Theatre on Film and Tape Archive, New York Public Library | Broadway, off-Broadway and some regional shows from 1970 | `nypl.org` refuses a script (checked 2026-12). Search with `site:nypl.org "Theatre on Film and Tape Archive" "<title>"`, or give the link to the user. |
   | Washington Area Performing Arts Video Archive | Shows in Washington, D.C. | The list at `https://www.wapava.org/index.php/search-data-base/` |
   | National Video Archive of Performance, V&A, London | Shows in the UK from 1992 | `https://www.vam.ac.uk/info/theatre-performance-archives` links the search and the appointments. |
   | Museum of Performance + Design, San Francisco | Records of the performing arts | `https://www.mpdsf.org/`. It is closed for a move (checked 2026-12), so ask it by letter or e-mail. |

   Trap: such an archive usually shows the recording on site and gives no copy.
   The Theatre on Film and Tape Archive lets in only people with a professional or a research interest.
   Thus tell the user where the recording is.

3. Ask the theatre, the company, the director and the designers.
   A theatre can have a tape with one camera for its own files.

4. For sound, search `theatreaudioarchive`.
   It has stage recordings, cast albums and radio plays.
   The title of an item gives the author, the play, the year and the actors.
   Trap: a radio play with the same cast is not a recording of the stage show.

5. For a television version of the show, search as for a TV programme.

## Theme park media

This kind has the music of a ride or an area, the announcements, the films before a ride, and the films for the staff.

- **The exact name first.**
  Find the ride, the park, the version and the years.
  A ride of one name can have a different sound in each park and after each change.
- **The words of the collectors.**
  Use "area music", "area loop", "queue music", "pre-show", "on-ride audio" and "source audio".
  "Source" is for a copy from the files of the park, and "live" is for a recording by a visitor.
- **The online copies.**
  Search `themeparkfootage` for video.
  For sound, search all audio items of the Internet Archive.
  Use the name of the area with "area music" or "loop".
  Trap: a file with the name of a loop can be a recreation from commercial records.
  So compare its length and its changes with a recording by a visitor of that time.
- **The forums.**
  Inside Universal has a thread for lost park media: `https://forums.insideuniversal.net/threads/theme-park-historical-preservation-lost-media.16931/`.
  The forum of the collectors is MouseBits, `https://forums.mousebits.com/`.
  A script can read its front page, but a thread asks for a log-in (HTTP 403, checked 2026-12).
  So give the link to the user.
  Trap: its old torrent tracker at `https://www.mousebits.com/` is read-only, and a member from after 2023-12-28 cannot use it.
  An older member can look there for the user.
- **The makers.**
  A park often gives no public credits.
  So ask the composer, the voice actor and the company that made the show.

## Ride films

A ride film is a short film for a motion simulator or a special cinema.

- **Which film it was.**
  `Category:Simulator rides` on Wikipedia gives rides.
  `https://in70mm.com/presents/1984_showscan/film/index.htm` lists the films in Showscan, with the year, the length and notes about each one.
- **The holder.**
  The Academy Film Archive has the Showscan Collection, `https://www.oscars.org/film-archive/collections/showscan-collection`, with negatives and sound elements.
  The page refuses a script (HTTP 403, checked 2026-12), so give the link to the user.
  For another film, ask the maker, or SimEx-Iwerks, which has a library of ride films.
- **The copies.**
  Search with the title of the film, and also with the name of each venue and its years.
  Trap: one film can have a different name at each venue.

## Planetarium shows

- **The title, the maker and the venues.**
  Search the shows of the Fulldome Database, `https://fddb.org/shows`.
  Trap: it is for digital dome shows, so use the next entry for a show with slides.
- **The older shows.**
  Search `glpa-newsletters-proceedings`, the newsletters of a planetarium association from 1966.
- **The copy.**
  Ask the maker first, and then each venue that had a licence.
  A show with slides has a script, a sound tape and a set of slides, so ask for each part.

## Training videos and shop music

Search for the company and the word "training", because few people know the title.

- **The online copies.**
  Search the videos of the Internet Archive for the name of the company.
  Add each of these words in turn: "training video", "training tape", "orientation", "sales training" and "employee".
  Search `prelinger` and `avgeeks` for older films of companies.
- **The library of a company.**
  A museum or a university can have the records of the company, with a list of its tapes.
  Search for the name of the company with "finding aid" and "videotapes" or "training films":
  - The Hagley Library has the records of many companies in the United States.
    Its lists refuse a script (checked 2026-12), so search with `site:findingaids.hagley.org`.
  - The Computer History Museum has tapes of computer companies.
    Its catalogue, `https://www.computerhistory.org/collections/catalog`, needs JavaScript, so search with `site:computerhistory.org`.
  - For another company, search the library of the city or the state of its head office.
- **The maker.**
  A production company often made the video.
  Look for its name at the end of the tape and in *Business Screen*.
- **The workers.**
  Ask former workers, in the groups of the staff of that company, because they kept tapes that the shop discarded.
- **Shop music.**
  Search `attentionkmartshoppers` for Kmart.
  For another shop, search the audio items of the Internet Archive.
  Use "in-store music", "Muzak" and the name of the chain.
  Use also the month and the programme number.
  The title of an upload often comes from the label of the tape, which has them.

## Telephone recordings

These are the sounds of the old telephone networks, recorded announcements, and lines that a person called to hear a message.

- **Networks and announcements.**
  Phone Trips, `http://www.wideweb.com/phonetrips/`, has recordings from 1968 and later, by place.
  Evan Doorbell's Phone Tapes, `https://evan-doorbell.com/`, has narrated tapes and raw tapes, with a section for intercept messages.
  Search also `phonephreaking`.
- **Facts and people.**
  Telephone World, `https://telephoneworld.org/`, has sounds and the history of the telephone companies.
- **A line with a message, a story or a joke.**
  Search newspaper advertisements for the telephone number and the name of the line.
  They give the sponsor and the years.
  Then ask the sponsor or the company that made the message.
  Trap: the number had another owner later, so do not take the owner of today as a contact.

## More kinds, each with a place to start

| Kind | Where to start | What it gives, and the trap |
| --- | --- | --- |
| Artists' video | `https://www.eai.org/title-search`, `https://www.vdb.org/collection/browser-artist-list`, `https://lux.org.uk/collection/works/`, `https://vtape.org/video-catalogue-basic-search` | Catalogues of distributors, by artist and title. A work in them is for rent or on site, so it is not lost. For another work, ask the artist, the gallery and the museum of the exhibition. |
| Lost and stolen art | `https://www.lostart.de/en`, `https://artcrimes.fbi.gov/` | The first has art that the Nazi state took. The second has stolen art, and the FBI removes an item when somebody recovers it. |
| Fonts | `https://fontsinuse.com/search?terms=<words>`, `https://luc.devroye.org/fonts.html` | The first shows a font on real things, and names it. The second has makers and history, but it is closed to new entries since 2022. |
| Stage magic | `https://www.conjuringarchive.com/list/search?keyword=<words>`, `https://www.conjuringcredits.com/` | The first finds a trick in books and magazines. The second gives its inventor. They give references, and not recordings. |
| Puppet shows | `https://wepa.unima.org/en/`, `https://www.puppet.org/`, `pub_puppetry-journal` | An encyclopedia by country and person, a museum with a research library, and a magazine from 1949. The Lost Media Wiki has the categories `Lost puppetry` and `Found puppetry`. For a company, ask its members or its family. |
| Children's records of 78 rpm | `https://www.kiddierekordking.com/library.html` | Pictures and sound clips from one collector, who also answers requests. The site shows only a small part of the collection. Search also `78rpm`. |
| Karaoke | `https://www.karaokenerds.com/Search?query=<words>`, `karaokevideos` | The first gives each version of a song with its brand. The second is a large set of videos. Search by the brand and the disc number, because each brand made its own video. |
| Sport | `https://digital.la84.org/digital/search/searchterm/<words>` | Olympic reports, sport magazines and interviews, for dates and names. It is mostly text, and the page needs JavaScript. For a recording, ask the league, the club and the broadcaster. |

## A kind with no list

Use these steps for a kind that has no good catalogue.
Examples are in-flight audio, greeting cards with sound, talking toys, View-Master reels and church films.

1. **A collection of the kind.**
   Search the Internet Archive with `mediatype:collection AND title:(<name of the kind>)`, for each name of the kind.
   Then search the single items by title, because many kinds have items and no collection.
2. **The list of a collector.**
   Search for "checklist", "discography", "price guide" or "database" with the name of the kind.
   For View-Master, the list is `https://viewmasterinfo.com/`, which gave a server error (HTTP 500, checked 2026-12), so read it in the web archives.
3. **The maker and the trade press.**
   Find the company that made the thing for the brand, because one supplier often worked for many brands.
   A trade magazine, a patent or the small text on the object names it.
4. **The museum of the industry.**
   Search the finding aids of university, company and computer museums.
   Use the name of the company, and not the title.
   For in-flight audio, search the SFO Museum, `https://collection.sfomuseum.org/search/?q=<words>`, and the Museum of Flight, `https://archives.museumofflight.org/`.
   For church films, search the archive of the church and of its film office.
5. **The listings for sale.**
   Search for the object and not for its sound, because a seller writes the brand, the year and the number.
   The photos of a listing give the exact title, the maker and the catalogue number, also when the item is sold.
   Trap: a chip or a tape in a toy or a card fails with age.
   So ask the seller for a recording before the user buys it.
