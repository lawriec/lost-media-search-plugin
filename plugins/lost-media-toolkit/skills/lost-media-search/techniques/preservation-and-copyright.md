# Preservation and copyright

This file tells what to do after a find, how to copy a physical item, and how to save media before a deletion.
It also tells how copyright changes where copies survive and what the user can share.

- After a find
- Copy a physical item
- Upload a copy
- Archive at once
- A holder who sets conditions
- The ethics of sharing
- Copyright and where copies survive
- Takedowns and fair use
- United States public domain
- Sound recordings in the United States

This file gives facts, and it gives no legal advice.
For a legal decision, give the user the facts and the source, and the user decides.

## After a find

1. **Record the method chain**, with an archived copy of the source page.
2. **Archive the source at once** when it can go, with the steps in "Archive at once".
3. **Upload a copy**, with the steps in "Upload a copy".
   The user does the upload.
4. **Update the wiki or the thread.**
   Write a draft in `posts/` that gives the find, the link to the upload and the method in short form.
   The user posts it, or edits the wiki article.
5. **Update the status word** in `INVESTIGATION.md`, and count the distinct parts that are now found.

## Copy a physical item

Use this section when the user or a holder has the only copy.
The first play can be the last one, so look at the item before you play it.

- **A tape.**
  Look for dust, dirt, white crystals and mould.
  If you see them, do not play the tape, and ask a specialist in audio and video preservation.
  Use a clean player of the correct format, and play the tape as few times as possible.
  Record the full tape, with its commercials, as interlaced video with lossless compression, such as FFV1.
  Capture the lines above the picture too: the file about media forensics tells what they hold.
  Trap: do not open a cassette with mould and do not join a broken tape, because this work needs training.
- **A film.**
  Do not project it, because a projector can tear an old film.
  Trap: a 35 mm film from before the early 1950s can be nitrate, which burns very easily.
  Do not send such a film by post, and ask a film archive first.
  The file about media forensics tells how to know it.
  Ask a transfer company for a scan of each frame.
  Trap: a smell of vinegar shows that the film decays, so ask for a copy at once.
- **A record.**
  Do not play a record that is dirty or warped, or that has a white, oily layer.
  Ask a specialist for the transfer.
- **A CD or a DVD.**
  Make a disc image, and do not copy only its files.
  On Linux, GNU ddrescue does this: `ddrescue -b 2048 "/dev/<drive>" disc.iso disc.map`.
  Trap: it cannot read an audio CD.
  Use a program for audio CDs, such as Exact Audio Copy or cdparanoia.
- **Print, packaging and small items.**
  Scan each page and both sides on a flatbed scanner, and save the scans as TIFF or PNG.
  Trap: a flatbed scanner can break the spine of a book, so ask a library for a book scanner.
- **A transfer company.**
  Tell it about mould before you send the item.
  Ask what it does when a tape breaks, and ask for the raw file with no noise removal.
- **After the copy.**
  Keep the item, because a later method can get more from it.

## Upload a copy

The user uploads, because an upload needs an account of the user.
Give the user the files, the target site and a draft of the description.

| Media | Upload to | Reason |
| --- | --- | --- |
| Audio and video | The Internet Archive | Copyrighted media survives longer there than on YouTube. |
| Scans of menus, packaging, stickers and print | Flickr or the Internet Archive | Both keep the full image and its description. |

Upload the unmodified original.
Put a restored or a cut version next to it, and not in its place.

- **A copy for viewing.**
  Remove the interlacing in a second file only, and keep the interlaced original.
  The file about audio and video gives the ffmpeg line.
  Trap: noise removal also removes high sounds and fine detail, so use little of it or none.

The description of an upload gives:

- the title, the date and the format of the media;
- the origin of the copy, such as "off-air VHS recording, Cleveland, 1987", without the name of a private person;
- how the copy was made: the device, the capture and the conversions;
- what is missing, such as the first minutes or a commercial break;
- the link to the wiki article or the thread;
- thanks to the searchers whose work led to the find.

## Archive at once

Use these steps when a channel or a site tells that it closes.
Use them also for each live page or file that a finding uses.

1. Download the videos with `yt-dlp`, with their metadata.
   Tell the user the size first.
2. Save each important page with Save Page Now, at `https://web.archive.org/save/`.
   Ask the user first when the address is not public, such as an unlisted link, because the capture is public.
   Save Page Now often gives a script no answer (checked 2026-12), and then the user saves the page in a browser.
   Trap: a capture can hold the page without its video or its download.
   So open the capture, and keep the file too.
3. Record the title, the ID, the date and the description of each video or file.
   These facts identify a copy that appears later.
4. Give the files to the user to upload to the Internet Archive.

## A holder who sets conditions

A collector, an heir or a company can have a copy and give it only on conditions.

1. Ask for the conditions, and give them to the user, who decides.
2. Write a draft of the agreement.
   It tells which version, who publishes it, where, from which date, which credit, and what stays private.
   Send it as a message, so that the two sides have the terms in writing.
3. Keep the lead private until the date: no post, no wiki edit and no name.
4. Write the terms and the next date in the contact record, and wait.
   An agreement can take months, so go on with the other leads.

Trap: a post about the copy before the agreement can end the talk.

## The ethics of sharing

- **Watermarks.**
  Do not put a watermark on media that you do not own, because that version can become the only copy.
  If the user wants credit for a restored copy, upload a clean version too.
- **Trading circles.**
  Collectors trade film prints, workprints and tapes in private.
  A person who shares traded material in public loses access to the circle.
  Tell the user this fact before a post about such a copy.
- **Corporate leaks.**
  Do not promote a leak of internal company material in a community, because companies take legal action against leaks.
- **The person who gave a copy.**
  Do not name this person in a post or in the description of an upload.
  Keep the name in the contact record only.
- **Sales.**
  Do not sell copies of media that the user does not own.
  A sale gives the rights holder a strong reason to sue.

## Copyright and where copies survive

Sharing media without the rights is infringement, and some uploads survive only days.
So save a copy when you find one.

| Place of origin | Where to look |
| --- | --- |
| A country with strict enforcement, such as Japan | Few unofficial copies are online: search the official channels, the archives and the physical copies. Expect facts about the media more often than the media. |
| A country with lax enforcement, such as Russia | The public video sites, the trackers and the file hosts of the region, in its language, also for media of other countries. |
| A former socialist country | The state owned the studios. Ask the national film institute, the successor of the studio and the heirs of the maker. They can share the rights. For example, the National Film Institute of Hungary holds the animation of the Pannónia studio. |

## Takedowns and fair use

- **A takedown as a lead.**
  The notice in the place of a removed video can name the company that made the claim.
  This company says that it has the rights, so it is a possible contact.
- **A wrong takedown.**
  A TV station that has only the broadcast rights sometimes takes down uploads of a film as if it owned the film.
  In the United States, the uploader can send a counter-notification.
  The site puts the video back after 10 to 14 business days, if the claimant does not sue.
  The rule is in the United States Code, title 17, section 512(g) (checked 2026-12).
  This appeal does not cause a copyright strike.
  Trap: it is a statement under penalty of perjury, and it gives the name and the address of the uploader to the claimant.
  So prove who holds the rights first.
- **Fair use** is a doctrine of United States law, for education, parody, criticism and commentary.
  It has no fixed limit, so do not promise the user that a use is fair.
- **Characters and logos** can stay protected as trademarks when the work is in the public domain.

## United States public domain

These rules are not for sound recordings fixed before 1972-02-15.
Sources: `https://www.copyright.gov/circs/circ15a.pdf` (revised 2026-04) and `https://www.copyright.gov/circs/circ03.pdf` (checked 2026-12).

- The maximum term of a work published before 1978 is 95 years, to the end of the last calendar year.
  So on 1 January of a year Y, the works published in the year Y − 96 enter the public domain.
  In 2026, each work published in the United States before 1931 is free.

| Work | Status |
| --- | --- |
| Published before 1978 without a notice | Public domain. |
| Published from 1931 to 1963 with a notice, not renewed in its 28th year | Public domain at the end of the 28th year. |
| Published from 1931 to 1963 with a notice, renewed | 95 years from publication. |
| Published from 1964 to 1977 with a notice | 95 years from publication; the renewal is automatic. |
| Published from 1978 to 1989-02-28 without a notice | Public domain, with two exceptions. The owner registered the work within five years and tried to add the notice to later copies. Or the notice was missing from only a few copies. |
| Created from 1978 on, by a person | The life of the author plus 70 years. |
| Created from 1978 on, for hire or anonymous | 95 years from publication or 120 years from creation, whichever is shorter. |
| Created before 1978, but not published or registered before 1978 | Like a work of 1978; the term did not end before 2002-12-31, and if the work was published before 2003, not before 2047-12-31. |

- Trap: a broadcast or a screening alone is not a publication (United States Code, title 17, section 101, checked 2026-12).
  So a TV programme with no notice is not free only because it aired.
  The offer of copies to a group of stations for broadcast is a publication.
- Trap: the rules on notice and renewal are mainly for works of the United States.
  On 1996-01-01, the law restored the copyright of many foreign works that lost it for no notice or no renewal.
- To check a renewal, use the copyright records in the file about libraries and records.

## Sound recordings in the United States

Music has two copyrights with different terms: the composition (the melody and the words) and the sound recording (one performance).
Check each one, because a free composition does not make its recording free.
A recording fixed from 1972-02-15 on has the terms of the table above.
An older recording has its own terms, in section 1401(a)(2) of title 17: `https://www.copyright.gov/title17/92chap14.html` (checked 2026-12).

| Recording fixed before 1972-02-15, first published | Protection ends |
| --- | --- |
| Before 1923 | 2021-12-31: it is in the public domain. |
| From 1923 to 1946 | At the end of the 100th year after publication. In 2026, a recording of 1925 is free, and one of 1926 is not. |
| From 1947 to 1956 | At the end of the 110th year after publication. |
| From 1957 on, or not published | 2067-02-15. |

- The terms count from the first publication, not from the date of the recording.
- **An old recording that nobody sells.**
  For a recording from before 1972-02-15, a person can file a notice of noncommercial use with the Copyright Office.
  The person must first search for a commercial release, and the owner has 90 days to object.
  If the owner does not object, the person can use the recording for a noncommercial purpose.
  The user does this step, with `https://www.copyright.gov/music-modernization/pre1972-soundrecordings/` (checked 2026-12).
