# 2026-12-21: research on avenues, music, radio and other audio

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, `media/music-and-audio.md`, `techniques/identifying-media.md`, `techniques/audio-and-video.md`, `techniques/media-forensics.md`.
- The old skill: `references/audio-techniques.md` and the music parts of `references/platform-directory.md`.
- The wiki "Lostwave's Finest", through its API: the full text of the 2,203 pages in the categories "Solved in 2023" to "Solved in 2026".
  I counted the methods in this text with word patterns.
  The counts are approximate, because fans write the wiki, some pages share text, and the wiki prefers difficult songs.
- The Lost Media Wiki, through its API with `srwhat=text`: 14 searches about songs, radio, registries and podcasts.
- Wikipedia, "Lostwave".
  The README of WerZatSong.
  The FAQ and the web service page of AcoustID.
  The API manual of AudioTag.
- Live checks of about 150 addresses with curl.
- Four small tests on this computer with generated sound (see "The old audio topics").
- WebSearch gave 5 results before the common budget of 200 ended.
  I did not use `lmt search` after that, because the notice forbids a search engine from the shell.

In the tables, "the solved pages" are the 2,203 pages, and "LFW" is `lostwaves-finest.fandom.com`.

## Candidates

### Unidentified songs

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| MA1 | Lostwave's Finest wiki, through its API (high) | The index of unidentified songs: 4,889 articles, 2,988 of them identified, with lyrics, all snippets, false leads and the solve method. Search a lyric line with `list=search`, because the lyrics are in the page text. Check here before a new search. | `https://lostwaves-finest.fandom.com/api.php?action=query&meta=siteinfo&siprop=statistics&format=json` | 200, the API works. The search gives no snippet text, so read the page. | `media/music-and-audio.md`, `sources/lost-media-community.md` | no |
| MA2 | WerZatSong with community fingerprints (high) | It compares a snippet with fingerprints of audio that Shazam does not have: SoundClick, ReverbNation, WFMU, stock music, WatZatSong posts. 249 solved pages name it, and 146 of the 546 pages of 2026. | `https://github.com/Nel80s/WerZatSong`; LFW page "WerZatSong" | Repo changed 2026-12-21, MIT. `wzs.cosine.club`: 5,289 files, 893.4 GB. See the risks below. | `techniques/identifying-media.md` | no |
| MA3 | Fingerprint again at other speeds (high) | A tape or radio copy with a wrong speed does not match. Make copies at small speed steps and search each one. "War" was solved with 11 versions. "Commedia D'Amore" was solved after a slower copy went to AudioTag. | LFW pages "War (by Mass Murderers)", "Commedia D'Amore", "Oblique" | My test: a 5.6% speed change gave 38% different bits in a Chromaprint fingerprint, where 50% is chance. | `techniques/identifying-media.md` | thin |
| MA4 | Songwriting registries (high) | Works of a writer that were never released, with writers, publisher and performer. Search a guessed title from the chorus, then read all works of the writer. SOCAN gave "How Long". SIAE gave "Colder". GEMA gave "Somewhere In The Night". | LFW pages of these three songs; `https://www.cbc.ca/news/canada/british-columbia/mystery-singer-discovered-vancouver-1.7061677` | 200: SOCAN, SIAE, APRA AMCOS, GEMA, J-WID, ISWC, The MLC. ASCAP and SACEM: 403. The BMI page is a script challenge. | `media/music-and-audio.md` | no |
| MA5 | Copyright registration, then the living writer (high) | A registration gives a legal name to contact. "Ready 'n' Steady" had a 1986 registration, and the co-writer had the recording. "Shake Up Your Engines" was solved from the same catalogue. | Lost Media Wiki, "Ready 'N' Steady (found D.A. song; 1979)"; LFW, "Shake Up Your Engines" | `publicrecords.copyright.gov`: 200. The skill has the catalogue, but not this use for songs. | `sources/libraries-and-records.md` | no |
| MA6 | YouTube copyright check (medium) | The user uploads the snippet to their own channel, and the claim names the recording. 17 solve sentences name it. It can be wrong: "Celestial Spirit" got a false name. RISK: the upload can give the user a copyright strike (community record). | LFW pages "Piping", "Simple Hurt", "Celestial Spirit" | Not checked, because it needs an account. It is an act of the user. | `techniques/identifying-media.md` | no |
| MA7 | AudioTag (`audiotag.info`) (high) | A web page and an official API for a recorded snippet. The site states 48,102,724 tracks. 18 solve sentences name it. | LFW pages "9:35 AM", "Rhymes", "Without Struggle There Is No Progress" | 200. The web page is free. The API needs a free account and a key. The user uploads, or gives a key. | `techniques/identifying-media.md` | no |
| MA8 | AcoustID, with the ffmpeg of the skill (medium) | `ffmpeg -i in.flac -f chromaprint -` prints the fingerprint, so no other program is necessary. It suits a full file with a wrong or no title. | `https://acoustid.org/webservice`, `https://acoustid.org/faq` | I made a fingerprint with the packaged ffmpeg 9.0.2. A lookup needs a free application key. The FAQ says that it cannot identify short snippets. | `techniques/identifying-media.md` | yes |
| MA9 | WatZatSong (`watzatsong.com`) (medium) | The largest place where people post an unknown sample, and an archive of old posts. 1,161 solved pages link to it. | LFW solved pages; `https://en.wikipedia.org/wiki/WatZatSong` | 403 with a challenge. Give the link to the user. | `techniques/public-posts.md`, `techniques/identifying-media.md` | no |
| MA10 | Other songs of the same tape or uploader (high) | Identify each other song of the tape. This gives the station, the date range, the speed error and sometimes one common source. One playlist was solved as one licence programme of MP3.com, so at least 12 songs have the same solve text. | LFW pages "As Good As", "Hold On To You", "War (by Mass Murderers)" | Read 2026-12-21. | `techniques/identifying-media.md` | no |
| MA11 | Last.fm profile of a person with the same taste (medium) | A profile that played several solved songs of one uploader also shows the titles of the unsolved ones. | LFW pages "I'm Coming Back For You", "Luv Dup" | Read on the wiki. The live site gave 200 for its `robots.txt` only (2026-12-22). | `media/music-and-audio.md` | no |
| MA12 | Track length in CD databases (`gnudb.org`) (medium) | Lists of track lengths of private and promotional CDs. Compare the exact length of the file. "Nausea" and "Clutch" matched in this way. | LFW pages "Nausea", "Clutch"; `https://gnudb.org/cd/87091684` | 200. | `media/music-and-audio.md` | no |
| MA13 | Stock and production music libraries (medium) | Songs with singers that were sold only to TV, films and shops, so no store has them. "Toxic" was in a library catalogue. A fitness mix, an adult film, a foreign TV documentary and a licensed background playlist are typical sources. | LFW pages "Toxic", "I Miss You Again", "All I'm Missing Is You", "Colder" | `apmmusic.com`, `extrememusic.com`: 200. `universalproductionmusic.com`: 403. `librarymusicthemes.com`: 200. | `media/music-and-audio.md` | no |

### Dead music sites and deleted releases

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| MA14 | MySpace Dragon Hoard (high) | 490,000 MP3 files of MySpace from 2008 to 2010. The file `metadata.tsv` (82 MB) has title, artist, page and file name. Load it one time and search it with `grep`. | `https://archive.org/details/myspace_dragon_hoard_2010`; LFW pages "Ooh La La", "Los Scandalous" | 200. I read the first lines of `metadata.tsv`. `http://lostmyspace.com/` (200, HTTP only) searches it too. | `media/music-and-audio.md` | no |
| MA15 | IUMA collection, `collection:iuma-archive` (high) | 44,956 items of the Internet Underground Music Archive. "Alien" was solved from it. | `https://archive.org/details/iuma-archive`; LFW page "Alien" | 44,956 results in the search API of the Internet Archive. | `media/music-and-audio.md` | no |
| MA16 | The MP3.com 2003 Project (high) | A static copy of the MP3.com artist pages of November 2003, with an artist list. Solved pages use it as proof 32 times. | `http://mp3-2003.computer-legacy.com/`; LFW page "As Good As" | 200 with HTTP. HTTPS does not connect. | `media/music-and-audio.md` | no |
| MA17 | Audio streams in the Wayback Machine (high) | The skill has only Spotify previews. The index also has full tracks of Bandcamp (`t4.bcbits.com/stream/`), full SoundCloud files (`cf-media.sndcdn.com`) and Apple previews (`audio-ssl.itunes.apple.com`). | The capture index: `https://web.archive.org/cdx/search/cdx?url=t4.bcbits.com/stream/*&filter=mimetype:audio.*&limit=4` | Captures with status 200 and sizes of 2 to 140 MB. The step from an archived page to its stream is not confirmed, because the archive went offline during the test. | `media/music-and-audio.md` | no |
| MA18 | iTunes Search API and Deezer API (high) | Both answer with no key. The terms of Deezer speak of approved developers and forbid local copies, so its use is a decision (tools record). Apple gives the release date, the copyright line and a preview. Deezer gives the ISRC, the length and a preview, and `api.deezer.com/track/isrc:<code>` finds a track by its ISRC. | `https://api.deezer.com/track/isrc:GBAYE9701274`; `https://itunes.apple.com/search?term=radiohead&entity=song&limit=1` | Both 200. A Deezer album number with no record gives error 800. | `media/music-and-audio.md` | no |
| MA19 | ISRC as a key after a removal (medium) | The code stays in MusicBrainz and in archived pages when a store removes the track. It then finds a second release with another title. | `https://musicbrainz.org/ws/2/isrc/GBAYE9701274?fmt=json` | 200, no key. `isrcsearch.ifpi.org`: 200, but it uses a captcha, so the user searches. | `media/music-and-audio.md` | no |
| MA20 | Netlabels and mixtapes on the Internet Archive (medium) | `collection:netlabels` (80,958 items) and `collection:hiphopmixtapes` (8,399 items) hold free releases of sites that are gone. | `https://archive.org/details/netlabels` | Counts from the search API. | `sources/internet-archive.md` | no |

### Radio, podcasts, concerts and old records

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| MA21 | World Radio History (`worldradiohistory.com`) (high) | Scans of Billboard, Radio & Records, Record World, ratings books and station papers. They give chart entries, playlists, advertisements and station addresses. | `https://www.worldradiohistory.com/Archive-All-Music/Billboard-Magazine.htm` | 200. The search script did not answer in the time limit. The crawler rules refuse ClaudeBot and CCBot, so give a large job to the user. | `media/music-and-audio.md`, `sources/libraries-and-records.md` | no |
| MA22 | Playlists of WFMU (high) | The station keeps the playlists and archived audio of its shows, with a search by artist and by song. 20 solve sentences name a WFMU playlist. | `https://wfmu.org/search.php`; LFW pages "Different View", "Carnal Knowledge" | 200. The form uses POST. | `media/music-and-audio.md` | no |
| MA23 | Other playlist logs (medium) | Spinitron holds the logs of many college stations. The KEXP API gives each song with its time, with no key. | `https://spinitron.com/`, `https://api.kexp.org/v2/plays/?limit=1&airdate_before=2005-01-01T00:00:00Z` | 200 for both. The KEXP call gave a song of 2004-12-31. | `media/music-and-audio.md` | no |
| MA24 | John Peel Wiki (high) | 21,580 articles with the track lists of the BBC shows of John Peel, and links to tapes of listeners. 77 solved pages name Peel. | `https://peel.fandom.com/api.php?action=query&meta=siteinfo&siprop=statistics&format=json`; LFW page "C.I.A. (by Der Riß)" | 200, the API works. | `media/music-and-audio.md` | no |
| MA25 | MixesDB (`mixesdb.com`) (medium) | 106,132 articles with the track lists of DJ mixes and radio mix shows, through a MediaWiki API. | `https://www.mixesdb.com/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json` | 200, the API works. | `media/music-and-audio.md` | no |
| MA26 | Festival and contest line-ups in local newspapers (medium) | "Subways Of Your Mind" was solved with a line-up of a radio festival and then a local newspaper archive. The fingerprint services had nothing. | Lost Media Wiki, "Subways Of Your Mind aka "Like The Wind" (found full version of FEX song; 1984-1985)" | Read through the API. | `techniques/identifying-media.md` | no |
| MA27 | Podcast Index database (high) | A free SQLite file of all known podcast feeds, with a `dead` field and the `original_url`. The address of a dead feed is the key for the web archives. | `https://github.com/Podcastindex-org/database` | `public.podcastindex.org/podcastindex_feeds.db.tgz`: 200, 1.86 GB, dated 2026-12-19. I read only the header. | `media/music-and-audio.md` | no |
| MA28 | iTunes Search API for podcasts (medium) | `media=podcast` gives the `feedUrl` of a show with no key. The feed gives the audio addresses, and an old capture of the feed gives removed episodes. | `https://itunes.apple.com/search?term=lost+media&media=podcast&limit=2` | 200. The capture step is not checked, because the web archive went offline. | `media/music-and-audio.md` | no |
| MA29 | Live concerts: `collection:etree` and `etreedb.org` (medium) | 308,702 concert recordings, and a database of tapes that circulate, also with no download. | `https://archive.org/details/etree`, `https://etreedb.org/` | 200 for both. `etree.org` and the setlist.fm API: 403. | `media/music-and-audio.md` | no |
| MA30 | 78 rpm records (medium) | `collection:78rpm` has 334,183 items with audio. The Online 78 rpm Discographical Project lists labels by catalogue number, so a gap shows a missing record. | `https://archive.org/details/78rpm`, `https://78discography.com/` | 200 for both. DAHR (`adp.library.ucsb.edu`): 405 with a human check, so the user opens it. | `media/music-and-audio.md` | no |
| MA31 | Old time radio (medium) | The RadioGOLDINdex describes recordings that exist, by programme, date and artist. `collection:oldtimeradio` has 57,652 items. RadioEchoes lists episodes by series. | `https://radiogoldin.library.umkc.edu/`, `https://radioechoes.com/` | 200 for both. `otrr.org`: 200, but the page needs JavaScript. | `media/music-and-audio.md` | no |
| MA32 | Pirate radio (medium) | Large item sets on the Internet Archive ("Shortwave Pirate Radio", 53 GB, and a second set of 70 GB). The Pirate Radio Hall of Fame covers the offshore stations. | `https://archive.org/details/ShortwavePirateRadio`, `https://www.offshoreradio.co.uk/` | Both exist. `thepiratearchive.net`: 403. | `media/music-and-audio.md` | no |
| MA33 | Telephone recordings (low) | Phone Trips and Evan Doorbell hold tapes of old telephone networks, recorded lines and announcements. | `http://www.wideweb.com/phonetrips/`, `https://evan-doorbell.com/` | 200 for both. | `media/music-and-audio.md` | no |
| MA34 | Sound effects libraries (low) | A sound in a "lost" clip can be a library effect, which explains why it is in many works. BBC Sound Effects and Freesound have public searches. | `https://sound-effects.bbcrewind.co.uk/`, `https://freesound.org/` | 200 for both. | `media/music-and-audio.md` | no |

Facts for MA2, which the skill must give with it:

- Its Shazam mode uses `shazamio`, which its README calls an unofficial client.
  The rules of this project do not permit that mode.
- The Audfprint mode works on this computer only, and it needs no key.
  The AudioTag and MusicBrainz modes need a free key each.
- A `.pklz` file is a Python pickle, so a plain load of a downloaded file can run code.
  The README of `EierkuchenHD/pklz-viewer` says that the loader of WerZatSong accepts only hash table data.
- One theme folder is some GB, so select a folder that fits the song, and tell the user the size first.
- The install needs Node.js, Rust and C++ build tools, so it is a task for the user or for a later toolkit decision.

## The old audio topics

| Topic | What is still true (checked 2026-12-21) | Worth a return |
| --- | --- | --- |
| Search by lyrics | The method is true. 41 solve sentences name a lyric or Google search, and 95 name a search for a guessed title. Genius: 403. AZLyrics and Musixmatch: 200. LRCLIB (`lrclib.net/api/search`, no key) gave 0 results for three lyric lines, so it finds titles and not lines. | Yes: guess the title from the chorus, and search it on each platform, with `before:<year>` on YouTube. "Katonda Alinawe" was solved with `east ugandan gospel before:2013`. |
| Search by humming | `midomi.com` opens SoundHound. No service has an official public interface with no key. In the solved pages, no solve sentence names humming as the method. Musipedia and FolkTuneFinder: 403. | One line only. It helps with a tune in the head of the user, and not with rare music. |
| Tempo and key | Tunebat, SongBPM and SONOTELLER are live. No solve sentence names tempo as the method. AcousticBrainz has a page, but I did not check its data. GetSongBPM has an API page for webmasters. | Yes, but for another use: to compare two versions and to measure a wrong speed. A script with `librosa` gave 112.3 for a true 112, and the correct key, in 23 seconds with the install. |
| Audio restoration | "Keep the original, and work on a copy" is true. The advice "noise reduction first, then fingerprint" is doubtful. | Yes, with the limits below. |
| Fingerprint services | See the next table. The old text says that AcoustID suits degraded audio and fragments. Its FAQ says that it cannot identify snippets. | Yes: the new skill names only Shazam and SoundHound. |
| Spectral traits, dates from formats | The new `media-forensics.md` has the useful part. | No. |

What helps, and what destroys evidence:

- Correct the speed first, because a wrong speed breaks each fingerprint.
  To change speed and pitch together, use the ffmpeg filter `asetrate=<rate>*<factor>,aresample=<rate>`.
  The filter `rubberband=pitch=<factor>` changes only the pitch, so it is wrong for a tape.
- Do not remove noise before a fingerprint search.
  In my test, white noise changed 1.2% of the Chromaprint bits, and the same file after `afftdn` changed 7.7%.
  The test used generated sound, so confirm it with a real tape before you write a rule.
- Separate the voice from the music to read the lyrics and to hear the words.
  "Can You Feel It" and "Medics Megahits Megamix" were solved after this step.
  `mvsep.com` is live (200), and Demucs works on this computer.
- Give the uncleaned file in a post, because hiss, hum and pilot tones show the source.
  In the search for "Subways Of Your Mind", a line at 10 kHz on some recordings of the tape separated one station from the others.
- An "extended" or "restored" snippet can be made by an AI program.
  The solved page "Dear, You're In My Headlights" records an AI extension, and "Give Me Love" a false longer snippet.

| Service | Official interface | Needs | Suits |
| --- | --- | --- | --- |
| AcoustID | Yes | Free application key | A full file, not a snippet |
| AudioTag | Yes, and a web page | Page: nothing. API: free account and key | A snippet of a recording |
| Shazam | No public interface with no key that I found | App, or the web page | A snippet of released music. Repeat it after months, because "Angel Of Chaos" became available later |
| SoundHound | App and web page | App | A recording or a hummed tune |
| ACRCloud, AudD | Yes, commercial | Account and token | Not for this skill, because of cost |
| AHA Music | Web page and browser add-on | Not checked | A snippet or a cover |
| Gracenote | Commercial | 9 solve sentences name it | Members of the community use it, and an agent cannot |
| Musipedia | Web page | Refused (403) | A tune that the user enters as notes |
| WatZatSong | People, not a machine | Account to post | A snippet that all machines missed |

No fingerprint service that I checked has an official public interface with no key.

## What the skill has too thin or wrong

- `techniques/identifying-media.md`, "A sound or a tune": it stops after Shazam and SoundHound.
  It needs an order of work: the wiki (MA1), other services (MA7), other speeds (MA3), the registries (MA4), then a post (MA9).
- The skill does not have the word "lostwave", although this community has solved about 3,000 songs.
- `media/music-and-audio.md` does not name a frequent real step: contact with the artist or the writer.
  332 of the 2,203 solved pages have words such as "contacted" or "messaged".
  A link to `techniques/contacts.md` is sufficient.
- `media/music-and-audio.md` has nothing on podcasts, live concerts, spoken word, old time radio or production music.
- The section "Radio" has two US aircheck sites and no playlist log, no trade magazine and no site outside the US.
- The section "Archived pages of streaming services" gives only Spotify (MA17).
- `sources/file-hosts-and-torrents.md` has SoulSeek, but the music file does not point to it.
  33 solve sentences name SoulSeek, usually to get the full song after somebody found the title.
- `sources/libraries-and-records.md` has the copyright records, but not their use for an unreleased song (MA5).
- `sources/wikis.md`: say that the search API of a Fandom wiki can give empty snippets and no `searchinfo`.
  On the Lost Media Wiki, a search without `srwhat=text` gave 0 results for 10 queries.
- Defects of `lmt`: none found.
  I ran no `lmt` command, so this is not a test result.

## Checked and not proposed

- Spoken word and audio books: `collection:librivoxaudio` (22,039 items) is easy to find.
  I found no documented find through a library for blind readers.
- National sound archives: `mediathek.at`, `memoriav.ch` and `americanarchive.org` are live (200).
  They belong in the region files, and I did not test their searches.
- `sounds.bl.uk` does not connect.
  The Wayback Machine has a capture of 2023-10-19.
- Rhythm games: `rhythmverse.co` (200) lists songs for many games.
  I found no documented find, so the skill has enough.
- `jinglemad.com`, `jingles.org` and `tapedeck.org` are live, but I found no documented find.
- `tuneid.com` and `spiritofradio.ca` are live.
  Old posts there appear in 46 and 34 solved pages, and the wiki (MA1) already links them.
- GarageBand.com: the web archive has pages from 2001, and my query showed no audio.
- `tvtunesonline.com` now redirects to a different site.
- `azanorak.com`, `pirateradioarchive.com`, `digitaldeliftp.com`, `podcastre.org`, `preservethispodcast.org`, `pams.com` and `kpm.com` do not connect.

## Not found, and refusals

- 403 or a challenge, not tried again by another route: `watzatsong.com`, `musipedia.org`, `folktunefinder.com`, `genius.com`, `45cat.com`, `45worlds.com`, `etree.org`, `ascap.com/repertory`, `repertoire.sacem.fr`, `rateyourmusic.com`, `discogs.com`, `vgmdb.net`, `nfsa.gov.au`, `gallica.bnf.fr`, `fonoteca.ch`, `genome.ch.bbc.co.uk`, `loc.gov`, `thepiratearchive.net`, `universalproductionmusic.com`, `boingboing.net`, and the setlist.fm API.
- `adp.library.ucsb.edu` (DAHR): 405 with the title "Human Verification".
  `charm.rhul.ac.uk`: a bot check.
- `setlist.fm` and `sgae.es`: 202 with an empty or very short answer.
- `nwoutpost.com`: 307 to a page that needs JavaScript.
- The Wayback Machine gave 503 and "Temporarily Offline" for a part of the tests, so MA17 and MA28 need one more test.
  A later test of MA17 read one archived track page of Bandcamp.
  The page gave the address of its stream, and the only capture of that address was an error (403).
  So the step works, but a page in the archive does not mean that its sound is there.
- A later search for lost podcast episodes gave a guide of one writer (`https://swyx.io/how-to-find-podcasts-that-have-been-deleted`, 200), and no documented find through an archived feed.
- Arctic Shift gave "Technical difficulties", so I read no post of r/Lostwave.
- PPL and KOSCAP: the addresses that I tried do not connect.
- I found no documented find through a phone line archive, a toy audio archive or a sound effects library.
- I found no Lost Media Wiki article that credits a podcast feed capture.
