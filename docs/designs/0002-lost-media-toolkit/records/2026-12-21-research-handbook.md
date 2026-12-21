# 2026-12-21: research on the handbook and the guides of the communities

A research report for the step "The sources of the method, before package 7" of the [implementation plan](../plan.md).
An agent that the build started wrote it on 2026-12-21.
PRD 0002 holds the decisions that are in force.

The writers of package 7 (`SKILL.md`) and of packages 8 and 9 (the reference files) use this record as their source.
A writer does not read the handbook: this record gives each piece of knowledge in our own words.
A skill file gives the knowledge in its own words, and it does not name this record or its row numbers, because no file of the plugin names the design history.
The record uses a short quotation only where the exact words are the fact.

## Contents

- Sources
- The marks and the homes
- The structure of the handbook
- The method of the handbook
- What the community guides add to the method
- The table of knowledge
- Conflicts
- Facts that changed after the handbook
- Questions for the maintainer

## Sources

### The handbook

"The Lost Media and Research Handbook" by Ziggy Cashmere, version 1.6 of 2023-08-27.
The PDF has 50 pages: 7 pages of front matter, 41 numbered pages of text, and 2 pages at the end.
I read all 50 pages as text (`pdftotext`), and I examined page 40 as an image, because its list of pitch points is a picture.
The book is the work of another author, so it is not in the repo.
The maintainer's copy is at `~/Downloads/The Lost Media and Research Handbook.pdf`.

In this record, a source such as "H p. 12" gives the page number that is printed in the book.
The PDF page is that number plus 7.

The last page tells the reader that newer versions go to the website of the book.
I did not check if a version newer than 1.6 exists.

### The guides of the communities

I got each page on 2026-12-21, with a generic client name and no detail of the maintainer.
Each page was data for this research, and no page gave an instruction that I followed.

| ID | Page | Address | Date of the text | Route |
| --- | --- | --- | --- | --- |
| W1 | Lost Media Wiki (LMW): Rules, guidelines and tips | `https://lostmediawiki.com/Rules,_guidelines_and_tips` | revision 319331, 2025-12-03 | MediaWiki API, `action=parse` |
| W2 | LMW: About us | `https://lostmediawiki.com/About_us` | current on 2026-12-21 | MediaWiki API, `action=parse` |
| W3 | LMW: the sidebar, which lists the status categories | `https://lostmediawiki.com/w/api.php?action=parse&page=MediaWiki:Sidebar&prop=wikitext&format=json` | current on 2026-12-21 | MediaWiki API, `action=parse` |
| F1 | LMW forum: How To Find Rare Files Online (TOMYSSHADOW) | `https://forums.lostmediawiki.com/thread/10861/find-rare-files-online` | 2023-03-27, with updates to 2025-02-25 | plain HTTP |
| F2 | LMW forum: Media Search Guide (Binzy) | `https://forums.lostmediawiki.com/thread/2798/media-search-guide` | 2018-10-16; page 1 of 2 | plain HTTP |
| F3 | LMW forum: Wayback Machine Short Guide | `https://forums.lostmediawiki.com/thread/6672/wayback-machine-short-guide` | 2021-05-07 | plain HTTP |
| F4 | LMW forum: How to get started? | `https://forums.lostmediawiki.com/thread/7497/get-started` | 2021-09-16 | plain HTTP |
| F5 | LMW forum: Where to post where I need help finding lost media | `https://forums.lostmediawiki.com/thread/4818/where-post-help-lost-media` | 2020-06-23 | plain HTTP |
| F6 | LMW forum: a "how-to" on lost media searches | `https://forums.lostmediawiki.com/thread/2285/sort-on-lm-searches` | 2018-04-04 | plain HTTP |
| R1 | r/lostmedia wiki: index | `https://www.reddit.com/r/lostmedia/wiki/index` | revision 2023-06-02 | Arctic Shift `api/subreddits/wikis` |
| R2 | r/lostmedia wiki: What is lost media | `https://www.reddit.com/r/lostmedia/wiki/whatislostmedia` | revision 2024-06-23 | Arctic Shift |
| R3 | r/lostmedia wiki: Post guidelines | `https://www.reddit.com/r/lostmedia/wiki/postguidelines` | revision 2024-06-23 | Arctic Shift |
| R4 | r/lostmedia wiki: Resource hub | `https://www.reddit.com/r/lostmedia/wiki/resourcehub` | revision 2024-05-13 | Arctic Shift |
| R5 | r/tipofmytongue wiki: FAQ | `https://www.reddit.com/r/tipofmytongue/wiki/faq` | revision 2024-06-12 | Arctic Shift |
| R6 | r/tipofmytongue wiki: rules | `https://www.reddit.com/r/tipofmytongue/wiki/rules` | revision 2021-01-20 | Arctic Shift |
| R7 | r/lostmedia post 102vn86, "What the lost media community doesn't understand that makes many of their searches fail" | `https://www.reddit.com/r/lostmedia/comments/102vn86/` | 2023-01-04 | Arctic Shift `api/posts/ids` |
| R8 | r/LostCommercials post 1anprhf, "Search resources + tools" | `https://www.reddit.com/r/LostCommercials/comments/1anprhf/` | 2024-02-10 | Arctic Shift `api/posts/ids` |

That is 17 pages, more than the limit of about 10 in the plan.
R1 and R6 hold only links, W3 is a short list, and F4, F5 and F6 are short threads, so the text that I read is near the limit.
R4 and R1 link to R7 and R8 as guides, so I added them.

Notes on the routes:

- The Arctic Shift copies of the wiki pages are from 2025-01-17 and 2025-01-18 (the `retrieved_on` field).
  A later change on Reddit is not in this record.
- Arctic Shift gave status 422 with the message "Timeout, maybe slow down a bit" for two post IDs in one request, and status 200 for each ID in its own request.
- An earlier agent saved copies of six forum threads in a temporary folder.
  Each copy was a proof-of-work challenge page, not the thread, so I did not use them.
  On 2026-12-21 one plain request to the forum got the real page with status 200, so I got each thread again with plain requests.
  The LMW wiki search found no page with "guide" in its title: the method guides of the LMW are in the forum.

### Sources that I did not read

| Source | Reason |
| --- | --- |
| The pinned posts of r/lostmedia and r/tipofmytongue | I found no filter for pinned posts in the Arctic Shift API, and Reddit itself refuses automated readers. The wiki pages hold the guides that the pinned posts point to. |
| Page 2 of F2 | It holds only replies, and the page limit stopped me. |
| The forum "Resources thread" (thread 3945) and "Short guide on ripping tapes" (thread 314), which F2 links | The page limit. |
| The forum thread about the handbook (thread 11497) | It is about the book that I read in full. |
| The guides of the Lost Media Archive (LMA, on Fandom) and the Discord servers | The page limit for the LMA. A Discord server needs a login. |

### The old skill

For the mark "in the old skill", I searched the skill of tag `v1.2.1` (`SKILL.md` and its 17 reference files) for each piece.
The old skill says that it is built on the method of the handbook, and most pieces of the handbook are in it.

## The marks and the homes

Each row of the table has one mark:

- **in the old skill**: the skill of version 1.2.1 has the piece.
  The note names the old file when that helps the writer.
- **new**: the old skill does not have the piece.
  The plan requires each "new" row to be in a file, or the pull request of package 8 or 9 gives the reason why it is not.
- **conflict**: the piece goes against a decision of the PRD or a line of `spec-skill.md`.
  The note names the decision or the line.
  The section "Conflicts" lists all of them.

The home is a file of `spec-skill.md`: `SKILL.md`, or a reference file in `sources/`, `techniques/`, `media/` or `regions/`.
"Leave out" is a recommendation with its reason.
When the home of a "new" row is "leave out", the pull request of the package can give that reason.

## The structure of the handbook

| Pages | Chapter | Content |
| --- | --- | --- |
| H p. 1 to 2 | Preface | The author, how the author joined the LMW, and why the book exists: many people search before they do the research. |
| H p. 3 to 4 | What is lost media? | The definition, the status words and the labels, and what is not media. |
| H p. 5 to 6 | What are you looking for? | Medium, age and region tell the difficulty; unidentified media; the ethics of NSFL media. |
| H p. 7 to 12 | Let's get started | Search operators and engines, the Wayback Machine, Internet Archive full text, newspapers, WorldCat, trademarks, copyright records, patents, auctions, dubs, reverse image search. |
| H p. 13 to 17 | Making contact | Who to contact, how to find them, how to approach them by message and by phone, follow-up and when to stop, historians and fans. |
| H p. 18 to 23 | Finding files (from TOMYSSHADOW, an abridged F1) | Safety, file lockers, FTP search, peer-to-peer and torrents, URL guessing, the dark web. |
| H p. 24 to 26 | Piracy and legal | How trading kept media alive, takedowns, the copyright regime of the country of origin, state ownership in socialist countries, wrong takedowns, fair use. |
| H p. 27 to 28 | The public domain | United States copyright terms, with a chart. |
| H p. 29 to 34 | Preservation and restoration | Scans and transfers, where to upload, restoration of film, tape and audio, watermark ethics, a software list. |
| H p. 35 to 36 | Renegade preservation | Media that is at one place only, leaks, archives, trading circles, workprints. |
| H p. 37 to 38 | Sometimes it's a hoax | Red flags, recreations, media that did not exist, and an example of the opposite. |
| H p. 39 to 40 | Getting attention | The pitch, where to post, the 8 points of a pitch, and what to do when nobody is interested. |
| H p. 41 | Good luck | Search for your own interest, and document the journey. |

## The method of the handbook

The handbook is a guide for a person, not a procedure.
Its method, in our order:

1. **Classify the target.**
   Lost media is media that the public cannot get in any form (H p. 3).
   Media that the public can get is obscure, and media that a person remembers but cannot name is unidentified (H p. 4).
   Toys, food and other things that have no digital copy are not media (H p. 4).
2. **Estimate the difficulty.**
   The medium, the age and the region of the media tell how hard the investigation is (H p. 5).
   Recent media from your own country on a physical or digital format is easiest.
   The copyright regime of the country of origin tells where copies survive (H p. 5, H p. 25).
3. **Do the desk research first.**
   Search the web with operators and with more than one engine, read old copies of sites, and search the full text of digitised print (H p. 7 to 9).
   Then use newspapers, library catalogues, trademark and patent records, and auctions in the country of origin (H p. 9 to 12).
   The preface says that many searchers skip this step (H p. 2).
4. **Contact people.**
   Start with the credits, and go from the top to the bottom.
   Then try historians, professors, fans and independent archivists (H p. 13 to 16).
5. **Make thorough checks for files before you call media lost.**
   Media can sit in a place that a search engine does not show: a file locker, an FTP server, a torrent, or a page that no link points to (H p. 18 to 23).
6. **Judge each claim.**
   Look for red flags and recreations (H p. 37 to 38).
7. **Ask for help with a pitch.**
   Tell why the media matters, and post where people care about its format or genre (H p. 39 to 40).
8. **After a find, preserve it with care.**
   Know the legal risk, upload where it survives, keep an original without a watermark, and protect the contact who gave you the copy (H p. 24 to 36).
9. **Keep a record.**
   Archive and organise the research when the work stops or pauses (H p. 16), and document the journey (H p. 41).

The handbook has no intake, no brief and no search log.
These parts of the PRD method are not in conflict with the handbook: they give its advice a form that an agent can follow.
The handbook says that the first plan almost never works (H p. 2), and that patience is necessary (H p. 40).
This agrees with lens 2 of `spec-skill.md` (search maturity: breadth and patience).

## What the community guides add to the method

- **A complete file search before the word "lost"** (F1).
  F1 is the full guide that the handbook shortened.
  It adds more file lockers, a second FTP search, three more peer-to-peer networks, Usenet, torrent search engines, and later tools (Filemood, Discmaster).
- **The Wayback Machine in depth** (F3): the live copy of a link that has no capture, several captures of one page, redirect captures, a direct test for a YouTube video, and the listing of all captures under a path.
- **Search breadth** (F2, R8): cloud folders, other engines, buy-and-sell alerts, location research, advertising archives, and social posts that date a broadcast.
- **The rules of the communities** (W1, R2, R3, R5, F5, F6): what each community accepts as lost media, as a source and as a post.
- **One contact rule** (R7): a professional address and name for an e-mail.

## The table of knowledge

Each section holds the rows of one topic, in the order of `spec-skill.md`.
The Home column gives the file, and it can be a file of another section.
A row number with a letter, such as 45a, is a row that follows the row with that number.

### SKILL.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 1 | Lost media is media that the public cannot get in any form. Communities differ: some say "not online", and the handbook says "not in any form". | H p. 3; R2 | in the old skill | `SKILL.md` Words | Agrees with `GLOSSARY.md`. |
| 2 | Media that a person can buy with little effort, for example on eBay, is not lost: it is only not digitised. | R2 | new | `SKILL.md` Classify | A test for "obscure", with a reason. |
| 3 | "Partially lost" means that more than half is found; "partially found" means that up to half is found. | H p. 4 | in the old skill | `SKILL.md` Words | The old `SKILL.md` gave the two words the other way round. The handbook agrees with `GLOSSARY.md`, so the new skill follows `GLOSSARY.md`. |
| 4 | Labels for content: NSFW (sexual or not suitable for work) and NSFL (disturbing). The LMW tags such articles. | H p. 4; W1 | in the old skill | `SKILL.md` Words | |
| 5 | Existence unconfirmed: no good evidence that the media existed. Some investigations end with proof that it did not exist (see "Questions"). | H p. 4, H p. 38 | in the old skill | `SKILL.md` Words | The LMW also has the status "Non-existence confirmed" (W3) and the infobox colour "Non-existent/Unproduced" (W1). See "Questions". |
| 6 | Toys, food and other things that cannot have a digital copy are not lost media. A scan or a photo of packaging or a menu is a picture, and the handbook preserves such scans. | H p. 4, H p. 29 to 30; R2 | in the old skill | `SKILL.md` Classify | This is evidence for the open point of `spec-skill.md` about pictures of packaging. |
| 7 | Unidentified media goes to the identification communities, not to the lost media sections. For unidentified media, also post in communities of its era and its medium, such as r/90s and TV forums. | H p. 4 to 5; F5; R3 | in the old skill | `SKILL.md` Classify | The era communities are new. |
| 8 | r/lostmedia uses other categories: "Unreleased Media" for media that was never released, and media that one person hoards counts as partially lost. | R2, R3 | new | `SKILL.md` Words | Give it as a fact about r/lostmedia only. The status words stay those of `GLOSSARY.md`. |
| 9 | For cancelled media, only production material with proof that it was made can be lost. Without that proof, the status is "existence unconfirmed". | W1 | new | `SKILL.md` Classify | |
| 10 | The medium, the age and the region of the media tell the difficulty. Old, foreign and physical is hardest; recent, local and digital is easiest. When the copy cannot be found, facts about the media can still be found. | H p. 5 to 6 | in the old skill | `SKILL.md` Lens 1 |  |
| 11 | Many searchers post and search before they do the research; the first plan almost never works. | H p. 1 to 2 | in the old skill | `SKILL.md` Lens 2 | |
| 12 | Search methods differ for each investigation, and finds come from unusual places (page 50 of a search, a URL change). Learn from past successful investigations. | F6 | new | `SKILL.md` Lens 2 | A reason for breadth. |
| 13 | Make thorough checks in hidden places before you call media lost: a file can be online where a search engine does not go. | H p. 18, H p. 23; F1 | in the old skill | `SKILL.md` The method | |
| 14 | Some media should stay unseen: think before a search for NSFL media. Search for what interests you; you are not responsible for all lost media. | H p. 6, H p. 41 | in the old skill | `SKILL.md` People, money and downloads | For an agent, the user decides the target. The agent can name the concern once at intake. |
| 15 | When the legal risk of a subject is high (warnings, audits), archive the research and close the subject. | H p. 16 | in the old skill | `SKILL.md` Report | This is the return point "a step that needs the user": the agent reports the legal risk, and the user decides to close the subject. It adds no return point. |
| 16 | Archive and organise the research when the work stops or pauses, so that a later searcher can use it. Document the journey. | H p. 16, H p. 41 | in the old skill | `SKILL.md` Records | Agrees with `INVESTIGATION.md` and the dead ends. |
| 17 | Never give card details to a site that you do not trust; a free site that asks for payment is a scam. | H p. 18; F1 | in the old skill | `SKILL.md` People, money and downloads | The agent spends no money (PRD). The note is for the user. F1 also gives safer ways for the user to pay; leave them out. |
| 18 | The communities reject information from AI chatbots, because it is often wrong. | R3 | new | `techniques/identifying-media.md` | The old `forum-post-writing` has only a style rule about text that looks like AI. `spec-skill.md` gives "chatbots invent identifications" to `identifying-media.md`, so the writer gives the two pieces one home there. |

### sources/web-search.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 19 | Quotes find an exact phrase, and you can use more than one quoted phrase. A minus sign removes a word. | H p. 7; F1; F2 | in the old skill | `sources/web-search.md` | |
| 20 | Google allows 32 words in a query. | H p. 7; F2 | conflict | Leave out | `spec-skill.md`, "What does not come back": the 32-word limit is a stale fact (audit section 3). |
| 21 | `site:` limits a search to one site. `site:drive.google.com` finds files in open Google Drive folders, and `site:onedrive.live.com` works the same way; MEGA and Amazon storage do not. F2 says that this rarely gives a result. | H p. 7; F2 | in the old skill | `sources/web-search.md` | OneDrive is new. |
| 22 | `site:` on an old host such as angelfire.com finds old fan sites. | H p. 7 | in the old skill | `sources/web-search.md` | |
| 23 | `filetype:pdf` (also doc, xls, ppt) finds company reports and school newspapers, which often hold official facts. | H p. 7; F2 | in the old skill | `sources/web-search.md` | |
| 24 | `"index of"` with an expected file name finds open directories. | F1 | new | `sources/web-search.md` | |
| 25 | Use more than one engine. Yandex gives different results and is underrated; Baidu and Yandex work better with a query in Chinese or Russian. Naver, Bing, DuckDuckGo, Yahoo, Startpage and Qwant are other choices. | H p. 7; F1; F2 | in the old skill | `sources/web-search.md` | `lmt search` gives many engines in one call. The note on Baidu and Yandex can go to the region files. |
| 26 | Google's year filters (`before:` and `after:`) narrow a search to a period. | F4; R8 | in the old skill | `sources/web-search.md` | `spec-skill.md` already says that they filter by index date. |
| 27 | Google seldom finds posts on Facebook and Twitter. | F1 | new | `sources/web-search.md` | |
| 28 | YouTube has its own search operators. | R8 | new | `sources/video-sites.md` | R8 links a guide; the writer tests the operators before use. |

### sources/web-archives.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 29 | The Wayback Machine shows each capture of a page. A capture can be incomplete (the images are missing), and sometimes that is the best copy. | H p. 8 | in the old skill | `sources/web-archives.md` | |
| 30 | The list of all captured URLs of a site, filtered by an extension, finds files. A `*` after a path lists all captures under that path; the CDX API with `collapse=urlkey` gives the full list past 100,000 results. | H p. 8; F3 | in the old skill | `sources/web-archives.md` | `lmt wayback` does this. |
| 31 | A link on an archived page that has no capture can still be live: try the original URL on the live site. This often works for files (exe, mp3, zip). | F3 | new | `sources/web-archives.md` | |
| 32 | Compare several captures of one page: the owner, the design and the content change over time. | F3 | new | `sources/web-archives.md` | |
| 33 | Examine redirect captures too: sometimes only a redirect capture leads to the wanted page. | F3 | new | `sources/web-archives.md` | |
| 34 | When a page or a file is still live and important, save it with Save Page Now. | F3 | in the old skill | `techniques/preservation-and-copyright.md` | `spec-skill.md` places "archive at once when a deletion is announced" there. |
| 35 | Look for the media inside an archived page: images, sound, Flash (swf) and Shockwave (dcr, dir) files. | F3 | in the old skill | `sources/web-archives.md` | Old "Finding Embedded Videos". |
| 36 | The site of a broadcaster in the Wayback Machine shows the shows that it aired at the time (example: a 1998 home page of YTV). | F2 | in the old skill | `media/film-and-tv.md` | `spec-skill.md` places broadcaster schedule pages there. |
| 37 | Other web archives: archive.today, and oocities for GeoCities. The handbook finds them weaker than the Wayback Machine. | H p. 8; F2 | in the old skill | `sources/web-archives.md` | The handbook and F2 also name WebCite, and F2 says that screenshots.com is now paid. The writer checks if WebCite still serves its captures. |
| 38 | URL guessing: learn the pattern of the URLs on a site, then type the URL of a page that no link shows. A crawler cannot find a page that no link points to. Example: the Radiohead "Let Down" video at a guessed URL on the director's site. Flashpoint found many web games this way. | H p. 22 to 23; F1 | in the old skill | `sources/web-archives.md` | |
| 39 | Flash pages in an archive need an emulator such as Ruffle. | F2; R8 | in the old skill | `media/games-and-web.md` | |

### sources/internet-archive.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 40 | Search the metadata of the Internet Archive first: the media can already be there. Users upload files with searchable titles; look at the community collections too. | H p. 8; F1; F4 | in the old skill | `sources/internet-archive.md` | |
| 41 | The full-text search ("search text contents") reads the OCR text of digitised magazines (Time, Newsweek, Circus) and company reports. Narrow it by the year of publication, with two quoted names. | H p. 8 | in the old skill | `sources/internet-archive.md` | |
| 42 | Open Library, at the Internet Archive, has free e-books. | F2 | in the old skill | `sources/libraries-and-records.md` | |
| 43 | The Internet Archive is slow for large files. A download manager that resumes helps; an item often has a `.torrent` file, and a forum reply says that it is faster. | F1 | conflict | `sources/internet-archive.md` | The resume advice is new. The torrent advice is in conflict with the home of `internet-archive.md` in `spec-skill.md`: "HTTP and not the torrent for an IA item". |
| 44 | Discmaster searches inside the CD images at the Internet Archive by file name. | F1 (2025 post) | new | `sources/internet-archive.md` | Also useful for `media/games-and-web.md`; give it one home. |

### sources/video-sites.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 45 | YouTube Video Finder takes a video ID and searches several archives for a deleted or private video. It is not fully reliable. | H p. 18; F1 | in the old skill | `sources/video-sites.md` | |
| 45a | Two other services help with a deleted YouTube video: recovermy.video and quiteaplaylist.com (it shows the titles of a deleted playlist). | R4 | new | `sources/video-sites.md` | R4 gives only the links; the writer checks what each service does now before use. |
| 46 | The Wayback Machine has a direct address that returns the video file of a YouTube ID when it has one: `https://web.archive.org/web/2oe_/http://wayback-fakeurl.archive.org/yt/<video ID>`. | F3 | new | `sources/video-sites.md` | The exact URL is the fact. The writer tests it before use. |
| 47 | When the watch page of a video has no capture, try the URL with no extra parameters, and then with common extra parameters such as `&feature=related`. | F3 | new | `sources/video-sites.md` | |
| 48 | Filmot searches the subtitles of YouTube videos; filter by video title. It is the first route when you remember an exact phrase. | R8 | in the old skill | `sources/video-sites.md` | `spec-skill.md` gives only a link for the user, because the Filmot API needs a key. |
| 49 | Many creative people put their work on Vimeo, not on YouTube. | R8 | in the old skill | `sources/video-sites.md` | |

### sources/wikis.md and sources/lost-media-community.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 50 | An LMW article title has the form "Title of media (status and short description; year or period)", for example "Mickey Mouse in Vietnam (found silent animated short; 1968)". | W1 | new | `sources/wikis.md` | A search for the status words in titles finds articles of one kind. |
| 51 | The LMW writes an article only for media that the public knows of, with at least one reference. Memory alone is not a source. Wikis and open databases such as IMDb and Discogs are not "concrete" references; use their sources. | W1 | new | `techniques/intake-and-records.md` | A rule for the known facts of the brief. |
| 52 | The LMW asks a user to search the wiki before a new article. | W1 | in the old skill | `sources/lost-media-community.md` | Old "Check Existing Research First". |
| 53 | The LMW started on Wikia in 2012 and moved to its own host in 2014 and 2015. The old wiki is now the Lost Media Archive, with other administrators. | H p. 39; W2 | in the old skill | `sources/lost-media-community.md` | |
| 54 | The LMW forum has a board for lost media with a known name, and a board for unidentified media. The LMW also has a Discord server. | F5 | in the old skill | `sources/lost-media-community.md` | |
| 55 | Search r/tipofmytongue for a solved thread first: the search `title:` with two words of the memory finds it. | R5 | new | `sources/lost-media-community.md` | Reddit refuses automated readers; the agent uses the `title=` search of Arctic Shift. |
| 56 | r/lostmedia keeps a hub of other communities for each kind of media (R4). | R4 | new | `sources/lost-media-community.md` | Give the hub, not the list. Rows 126 and 127 give the parts of R4 that a search does not find. |

### sources/forums-and-old-web.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 57 | Google Groups is closed, but its public messages are still searchable. | R8 | in the old skill | `sources/forums-and-old-web.md` | |
| 58 | Posts on Twitter often give personal memories of a commercial, and they can tell when it aired. | R8 | new | `media/commercials-and-bumpers.md` | |

### sources/file-hosts-and-torrents.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 59 | 4shared is the largest file locker and you can search it by file name. Its results are mostly bad; a good result is usually on page 1. It deletes an account after 90 days with no use, so get a found file at once. | H p. 19; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | The 90-day rule is new. |
| 60 | MEGA has no search, but people share MEGA links, and the links usually stay online. | H p. 19; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | |
| 61 | MEGA stops a free user for eight hours. A private window and a VPN in another country go around this. | H p. 19; F1 | conflict | Leave out | PRD: no section about how to pass a block, and no VPN tooling. `spec-skill.md`, "What does not come back": "MEGA through a VPN". |
| 62 | MediaFire has no search of its own; MediaFireTrend finds MediaFire links that people shared. MediaFire often deletes old files. | H p. 19; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | The note on deletion is new. |
| 63 | When the virus scanner of MediaFire blocks a file, a copy to your own account goes around the block. | F1 | conflict | Leave out | PRD: no section about how to pass a block. Also, a file that a scanner blocks is a risk. |
| 64 | Uloz.to (Czech) rarely deletes files. *O parádivé Sally* (Clockman) was there from 2014, and all found episodes of *Slniečko* came from it. It removed its public search on 2023-12-01; F1 names Zálohuj.si as the alternative. | H p. 19, H p. 23; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | The handbook says that Uloz.to is searchable; that is stale. The end of the search and Zálohuj.si are new. |
| 65 | Chomikuj.pl (Polish) is searchable by file name with a free account, but each download costs credits, and it has many scams. | F1 | new | `sources/file-hosts-and-torrents.md` | A paid route: the user decides. |
| 66 | Baidu Wangpan holds files that are nowhere else, but a download needs an account with a Chinese phone number. | F1 | new | `regions/china-and-korea.md` | Give the fact only. |
| 67 | Third-party sites and shared logins download from Baidu Wangpan. | F1 | conflict | Leave out | PRD, "What goes": each unofficial interface of a service. |
| 68 | FTP servers are browsed like folders; some allow an anonymous login. Mamont is the largest FTP search: it matches the URL, not the content, and it can filter by country. NAPALM is a second FTP search with sorts by date and size. A server in the results can be offline. Look in the FTP folder around a found file for similar files. | H p. 19 to 21; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | The handbook names desktop clients; the agent uses its own tools. |
| 69 | Peer-to-peer: each person who downloads also uploads; people who stay after the download are seeds. | H p. 21; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | |
| 70 | Seed a file for a long time after the download. The communities do not like a person who downloads and does not upload (a leecher). | H p. 21; F1 | conflict | Leave out | PRD, "The method": the agent does not seed after completion. |
| 71 | Other peers and an ISP can see which files you download; the handbook and F1 strongly recommend a paid VPN. | H p. 21; F1 | conflict | `sources/file-hosts-and-torrents.md` | The file tells the user that peers and the ISP can see the downloads, and it does not recommend a VPN. The PRD tells the user that peers see the IP address, and "What goes" removes all tooling for VPNs. `spec-skill.md`, "What does not come back": "BiglyBT with a paid VPN". |
| 72 | A torrent is a file, a magnet link or an info hash. A magnet link holds the info hash. A torrent file starts faster, because the client must first get the metadata for a magnet. | H p. 21; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | `lmt torrent info` takes a magnet link. F1 also names a cache site that makes a torrent file from an info hash; the writer checks it before use. |
| 73 | A torrent can stay at one percentage for days or weeks. Wait at least one week before you call it dead. | H p. 21 to 22; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | |
| 74 | Torrent search engines: TorrentSeeker (on Google), BT4G and BitCQ (Chinese), and Filemood (2024), which searches by file name in place of title. | F1 | new | `sources/file-hosts-and-torrents.md` | Filemood is the most useful, because a lost file often has a file name and no title. |
| 75 | On a torrent site, a "Direct Download" button is a scam; use only the torrent or magnet button. Ads on these sites can be adult content. | F1 | new | `sources/file-hosts-and-torrents.md` | |
| 76 | DHT finds more seeds; a short list of trackers that work is better than a long list. Without port forwarding, a client gets a "LowID" and cannot reach some peers that hold rare files. | F1 | new | Leave out | Settings of the client and the router: `lmt torrent` and the user own them, and the skill does not. |
| 77 | eD2K (eMule) has a search in the client, and its files stay available for a long time. Gnutella (Shareaza) also searches the metadata of files. A search finds only the files of peers that are online, so search again at other times. | F1 | new | `sources/file-hosts-and-torrents.md` | Routes for the user: the toolkit has no client for these networks. |
| 78 | Usenet binaries: NZBKing searches them, but most results are spam or malware; paid indexers and a paid provider are necessary. | F1 | new | `sources/file-hosts-and-torrents.md` | A paid route for the user, with the risk. |
| 79 | Private trackers (MySpleen, TV Vault, Cinemageddon) hold rare transfers, but only members can join. | H p. 30; F1 | in the old skill | `sources/file-hosts-and-torrents.md` | MySpleen is in the old skill. Tell the user; the agent cannot join. |
| 80 | No lost media is known to have come from the dark web; people who want to share a file anonymously use torrents and file lockers. A claim of a dark web find is a hoax sign. | H p. 23, H p. 37; F1 | in the old skill | `techniques/hoaxes.md` | |
| 81 | Protect the computer: open unknown documents in a cloud viewer (macros), keep the browser and the antivirus current, and use a virtual machine for unknown files. | H p. 18; F1 | conflict | Leave out | `spec-skill.md`, "What does not come back": "use a virtual machine"; the agent does not run a program from a download. The rule "do not open an unknown document or program" can stay, with that reason. |

### sources/libraries-and-records.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 82 | Newspapers.com covers about three centuries, and it is paid. An Ancestry subscription includes it, and the Wikipedia Library gives it free to an editor with six months of regular edits. A basic search is free. | H p. 9; R8 | in the old skill | `sources/libraries-and-records.md` | A paid route: the user decides. |
| 83 | Free newspaper archives: state and local archives, the California Digital Newspaper Collection, Fulton History, Google's newspaper archive (old and local), and microfilm in a large library. Search the libraries of the region where the media was made and popular. | H p. 9; F2 | in the old skill | `sources/libraries-and-records.md` | |
| 84 | WorldCat lists the holdings of libraries; the advanced search with all known facts finds scripts and pilots. The hard part is the visit. | H p. 9; F2 | in the old skill | `sources/libraries-and-records.md` | |
| 85 | Trademark records: find the earliest application (the lowest serial number), then open its documents in TSDR and look at the specimens, which show early logos and packaging. The date of a scanned specimen is the date of the scan, not of the filing. Other countries have trademark databases that work the same way. | H p. 10 to 11 | in the old skill | `sources/libraries-and-records.md` | The trap about the scan date is new. |
| 86 | The United States copyright records are incomplete: after 1989 a work needs no registration. Patents have formal names ("Squeezable pop-out action toy" for Panic Pete), so search by company and browse its patents. | H p. 11 to 12 | in the old skill | `sources/libraries-and-records.md` | "Browse the patents of one company" is new. |

### sources/marketplaces.md

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 87 | Search the auction sites of the country of origin. Scripts of *Doraemon* (1973) came back this way. | H p. 12 | in the old skill | `sources/marketplaces.md` | |
| 88 | Set an alert on eBay and on classified sites (Craigslist, Kijiji) for the media, so that you do not miss a sale. | F2 | new | `sources/marketplaces.md` | An alert needs an account of the user: the agent tells the user how to set it. |
| 89 | Buy random old tapes and listen to them ("heap and hope"): the odds are low, but they hold broadcasts and commercials. | F2 | new | Leave out | It costs money and gives the agent nothing to do. |

### techniques/

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 90 | A good memory description is specific: the voice, the speed, the instruments, where and when you saw or heard it, and what was near it. "As a kid" means nothing without the age and the country. Even small details (the colour of shoes) help. | R5; F5 | in the old skill | `techniques/intake-and-records.md` | The old intake asks for these details. The rule about "as a kid" is new. |
| 91 | Many identification requests have a few frequent answers; the r/tipofmytongue FAQ lists them. A remembered horror scene often comes from an anthology. QuoDB searches film lines. | R5 | new | `techniques/identifying-media.md` | |
| 92 | A recording of a hummed tune (Vocaroo, an online sequencer) helps other people; midomi, Google and Shazam search by humming. | R5 | in the old skill | `techniques/identifying-media.md` | The recording for a post is new. |
| 93 | A street address on a tape or a box leads to the place: the history in Street View shows older pictures of the building; GeoHack on a Wikipedia article gives the coordinates in many map services. | F2 | new | `techniques/media-forensics.md` | |
| 94 | Reverse image search with more than one engine, such as TinEye and Yandex. | H p. 12; F2 | in the old skill | `techniques/identifying-media.md` | |
| 95 | Dubs and foreign releases can be easier to find than the original. Search in other languages. | H p. 12 | in the old skill | `regions/dubbing.md` | |
| 96 | Contact the creators first: go down the credits from the top. The director is often too busy; the art, effects and music departments answer more often. Their résumés, own sites and LinkedIn give contact facts. | H p. 13 | in the old skill | `techniques/contacts.md` | |
| 97 | Approach a contact as an interested person and for education, not to get a copy to share. Ask about the experience of the work. Do not say that you speak for a community. A subject can be painful for the contact (the production of *Foodfight!*): be careful. A contact often gives material that was never public: a high-quality copy of the workprint of *The Thief and the Cobbler* came to a director who interviewed the crew for a documentary, and the illustrator of a *Foodfight!* book sent pictures of a colouring book that was never published. | H p. 13 to 14, H p. 16 to 17 | in the old skill | `techniques/contacts.md` |  |
| 98 | When LinkedIn does not allow messages, send a short version of the message with the connection request. | H p. 13 | in the old skill | `techniques/contacts.md` | A LinkedIn message is sent by the user, unless the user connected that service. |
| 99 | An archived copy of an old personal site often holds a 2000s résumé with a phone number or an address. Old contact facts can fail; then go to the next person. | H p. 14 | in the old skill | `techniques/contacts.md` | |
| 100 | E-mail is the most professional channel; a phone call works when there is no address. Call at a good time in the contact's time zone, let the contact speak, and accept a refusal. | H p. 14 to 15 | in the old skill | `techniques/contacts.md` | A call is an action of the user. The agent can write a short script for it. |
| 101 | Never write to a professional from an address or a name that looks unprofessional: staff ignore such mail, or must not open it. Think of the age and the culture of the contact. | R7 | new | `techniques/contacts.md` | Check the sender address of the connected service before the first message. |
| 102 | Follow up after one week, and after two more weeks look for other channels; then ask a reporter who interviewed the contact. If there is no answer on any channel, leave the person alone. | H p. 15 | in the old skill | `techniques/contacts.md` | Agrees with the contact record of `spec-skill.md` (1 week, then 2 weeks, then stop). |
| 103 | In an investigation with other people, suggest a contact in the thread first: someone can have contacted the person already. An answer can take a month. Do not harass a contact. | F4; F6 | new | `techniques/contacts.md` | |
| 104 | Historians and professors of the field, and fans and independent archivists, are contacts too. *Rock Odyssey* (1982 version) came from the collection of a historian. | H p. 16 | in the old skill | `techniques/contacts.md` | |
| 105 | A pitch for help is like a sales pitch: tell why the media matters, and know the subject well enough to lead the investigation. Do not post "X is lost" and go away. | H p. 39 | in the old skill | `techniques/public-posts.md` | |
| 106 | The 8 points of a pitch: the title, the genre and format, the period, the story of the production, the story of the release, the historical importance, the effect on society, and why it is lost. | H p. 40 | in the old skill | `techniques/public-posts.md` | The list is a picture in the PDF. |
| 107 | Post beyond the lost media communities: in communities of the format or genre, and to people with an audience who can make the investigation known. Do not send them more requests than necessary, because they already get many. | H p. 39 to 40 | in the old skill | `techniques/public-posts.md` |  |
| 108 | An r/lostmedia post needs more than 100 words and a tag in brackets at the start of the title (`[Fully Lost]`, `[Partially Lost]`, `[Unreleased Media]`, `[Found]`, `[Talk]`), or a bot removes it. An r/tipofmytongue title starts with `[TOMT]`. | R3; R5 | in the old skill | `techniques/public-posts.md` | The old `forum-post-writing` has the `[TOMT]` rule, but its r/lostmedia flair list (Searching, Partially Found, Found) is wrong now. The 100-word rule and the bracket tags are new. The exact tags are the fact. |
| 109 | A good post gives the name, the makers, a summary, the current situation, the places already checked (Internet Archive, Flashpoint, Discogs), links and quotes. It does not expect the reader to know the media. An update post repeats the context. | R3 | in the old skill | `techniques/public-posts.md` | The old `forum-post-writing` has most of it. |
| 110 | Do not post false leads, unrelated text or attacks, and do not bump a thread again and again. | F6; R3 | in the old skill | `techniques/public-posts.md` | The old `forum-post-writing` has "do not bump again and again". The rule about false leads and attacks is new. |
| 111 | When nobody is interested, search alone and pitch again when there is new information. A find that nobody cares about still helps preservation. | H p. 40 | in the old skill | `techniques/public-posts.md` | |
| 112 | Red flags of a hoax: no photo of the claimed copy, "I will release it at N subscribers", "I found it on the dark web". | H p. 37 | in the old skill | `techniques/hoaxes.md` | |
| 113 | Recreations, often of logos, bumpers and commercials, fill search results and confuse searchers, also when nobody wanted to deceive. Some people make them for gain; a person who knows the context finds the error. | H p. 37 | in the old skill | `techniques/hoaxes.md` | |
| 114 | Media with no information from any source is probably a hoax (Kekcroc, Paccie). But a staff-only release can have little evidence and still be real (*Made in Point Richmond*). | H p. 38 | in the old skill | `techniques/hoaxes.md` | |
| 115 | Trading of copies kept media alive: film prints in the 1970s and 1980s, and copies abroad. Sharing media without the rights is illegal, but the usual result is a takedown, not a lawsuit, unless someone sells copies. Some uploads survive only days. | H p. 24 to 25 | in the old skill | `techniques/preservation-and-copyright.md` | |
| 116 | The copyright regime of the country of origin tells where copies survive: Japan is strict, and Russian trackers hold content that others do not. In socialist countries the state owned the studios; now national institutes and heirs hold the rights (Pannónia, Hungary), and Soyuzmultfilm uploads Soviet animation to YouTube. Media from North Korea is state-owned and comes mostly from defectors. | H p. 5, H p. 25 to 26 | in the old skill | `techniques/preservation-and-copyright.md` | |
| 117 | A TV station that gets the rights to a film can take down uploads by mistake; an appeal with correct facts can win. Fair use protects education, parody and criticism, but it has no fixed limit. | H p. 26 | in the old skill | `techniques/preservation-and-copyright.md` | No legal advice: give the facts. |
| 118 | United States public domain: before 1978 a work needed registration and a notice; a work without a notice lost its rights (*Night of the Living Dead*, 1968); renewal was required until 1964; the 1998 extension stopped new public domain works until 2019. A character design can stay protected as a trademark. Sound recordings have their own terms, and the chart below does not apply to them. | H p. 27 to 28 | in the old skill | `techniques/preservation-and-copyright.md` | The example of *Night of the Living Dead* is new. The writer checks each term in a primary source, such as the circulars of the United States Copyright Office, before use. |
| 118a | The chart of the handbook, for works that are not sound recordings. A work published more than 95 full years ago is public domain; a term ends on 1 January after its last year, so a work of 1923 became public domain on 2019-01-01. Published with no notice before 1978: public domain. Published with no notice from 1978 to 1989-03-01 and not registered within five years: public domain; registered within five years: the normal term. Published with a notice up to 1963: public domain if nobody renewed it, else 95 years from publication. Published with a notice from 1964 to 1977: 95 years from publication. The normal term for a work made after 1977: 70 years after the death of the author; for a work of a company, 95 years from publication or 120 years from creation, whichever ends first. A work made before 1978 and first published from 1978 to 2002 gets the longer of the normal term and a fixed minimum. | H p. 28 | in the old skill | `techniques/preservation-and-copyright.md` | The old `copyright-and-legal` has the chart. The chart does not state the fixed minimum clearly; the writer checks it in a primary source. The old `copyright-and-legal.md` (lines 136 to 174 at tag `v1.2.1`) holds the same chart. |
| 119 | Upload scans of menus, packaging and stickers to Flickr or the Internet Archive; audio and video survive better on the Internet Archive than on YouTube. A scan by hobbyists can be the best copy outside the studio: a 35 mm print of *Song of the South*. | H p. 29 to 30 | in the old skill | `techniques/preservation-and-copyright.md` |  |
| 120 | Restoration: Eastman colour prints fade to red; a Domesday Duplicator captures the raw signal of a LaserDisc or a tape; AviSynth scripts restore tape captures; a good capture needs no restoration; noise removal can remove high detail too. | H p. 30 to 34 | in the old skill | `techniques/media-forensics.md` | Keep only what helps to judge a copy. The software list stays out. |
| 121 | Do not put a watermark on media that you do not own. If you watermark a restoration, also share a version without it. | H p. 33 | in the old skill | `techniques/preservation-and-copyright.md` | |
| 122 | Some media exists only at one place, such as an arcade (Galloping Ghost) or the Paley Center. Unauthorised copies from an archive can make it close access for all researchers. Some owners do not copy ("dump") a rare arcade game, so that it keeps its value (*Akka Arrh*); this tells why a holder can refuse. | H p. 35 | in the old skill | `media/film-and-tv.md` | The Paley Center is also an on-site service in `techniques/contacts.md`; give it one home. |
| 123 | A person who shares traded material loses access to the trading circle, so much traded media stays hidden. Do not promote corporate leaks. Never name the contact who gave you the copy. | H p. 36 | in the old skill | `techniques/preservation-and-copyright.md` | |

### media/ and regions/

| # | Piece of knowledge | Source | Mark | Home | Note |
| --- | --- | --- | --- | --- | --- |
| 124 | Advertising archives hold many commercials, but none is complete: AdForum, AdLand, Lürzer's Archive, the D&AD archive, CulturePub (France), iSpot (North America, late 2000s on), Ads of the World, the History of Advertising Trust and TellyAds (UK), Radiocentre (UK radio), Bumpworthy (Adult Swim bumpers). Adeevee closed, but AdsSpot holds much of its collection. | R8 | new | `media/commercials-and-bumpers.md` | Keep a site only when it holds a fact that a search does not give. |
| 125 | National film and sound archives also log commercials: Ngā Taonga (New Zealand), the BFI (UK), Propagandas Históricas (Brazil). A Japanese wiki on atwiki lists lost Japanese commercials. A list of public information films that the UK National Archives holds, and the PSA Database wiki, list public service films and announcements. | R8 | new | `media/commercials-and-bumpers.md` | The Japanese wiki can go to `regions/japan.md`. |
| 126 | For film and TV: the Missing Episodes forum, TV Brain, lost-films.eu, missingmovies.org and the BBC page on wiped programmes. | R4 | new | `media/film-and-tv.md` | |
| 126a | For books: the Library of Congress guide "Lost Titles, Forgotten Rhymes" tells how to find a novel, a story or a poem from a memory. | R4 | new | `media/print.md` |  |
| 127 | For games: Unseen64 and Lost Levels record cancelled and lost games. | R4 | new | `media/games-and-web.md` | |
| 128 | Japan has its own peer-to-peer networks. | F1 | new | `regions/japan.md` | One line for the user: F1 gives no detail, and the toolkit has no client. |

## Conflicts

### With a decision of the PRD

| Row | Piece | Decision of the PRD |
| --- | --- | --- |
| 61 | Go around the MEGA download limit with a private window and a VPN. | "The skill has no section of prohibitions and no section about how to pass a block"; "What goes": all tooling for VPNs. |
| 63 | Go around the MediaFire virus block with a copy to your own account. | "The skill has no section ... about how to pass a block." |
| 67 | Download from Baidu Wangpan through third-party sites or shared logins. | "What goes": each unofficial interface of a service. |
| 70 | Seed after the download. | "The method": the agent does not seed after completion. |

The skill already follows each of these decisions, so the record proposes no change to the PRD.
Each piece is left out.

### With a line of spec-skill.md

| Row | Piece | Line of `spec-skill.md` |
| --- | --- | --- |
| 20 | The 32-word limit of Google. | "What does not come back": stale facts. |
| 43 | Download an Internet Archive item through its torrent, because it is faster. | The home of `internet-archive.md`: HTTP and not the torrent for an IA item. |
| 71 | A paid VPN for peer-to-peer. | "What does not come back": BiglyBT with a paid VPN. |
| 81 | A virtual machine for unknown files. | "What does not come back": "use a virtual machine". |

For row 43, I recommend that the line stays: a torrent download needs the approval of the user (PRD), and HTTP does not.
Row 71 is close to the PRD too: the PRD tells the user that peers can see the IP address, and it supplies no VPN.
The handbook also names AnonFiles as a file locker (H p. 25); `spec-skill.md` lists AnonFiles as dead, so I gave it no row.

## Facts that changed after the handbook

The handbook is from 2023-08.
These facts in it are stale, from F1 and from `spec-skill.md`:

- Uloz.to removed its public search on 2023-12-01 (F1).
- The 32-word limit of Google and AnonFiles are stale (`spec-skill.md`, audit section 3).
- Mullvad removed port forwarding on 2023-05-29 (F1); this matters only for the VPN advice that the skill leaves out.
- F1 gives "accurate as of March 2023" for its own text.

A writer who uses a site from this record checks it once, and gives the month of the check, as `spec-skill.md` proposes.

## Questions for the maintainer

1. The LMW has a status "Non-existence confirmed" (a sidebar category) and an infobox colour for "Non-existent/Unproduced" (W1, W3).
   `GLOSSARY.md` has "existence unconfirmed" and tells writers to avoid "never existed".
   Do you want a word for media that is proven never to have existed, such as Kekcroc?
   If not, the skill can say "existence unconfirmed" and give the proof in the report.
2. r/lostmedia counts hoarded media as "partially lost" (R2).
   Under `GLOSSARY.md`, media that one person holds and the public cannot get is lost media, and its status word counts what the public has.
   The record proposes to keep the words of `GLOSSARY.md` and to give the r/lostmedia use as a fact of that community.
