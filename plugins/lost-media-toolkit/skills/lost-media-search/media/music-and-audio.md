# Music and audio

This file tells how to work on an unidentified song, and where songs, albums, radio, podcasts and other recordings survive.

- An unidentified song
- Registries of songwriters
- Where a recording survives
- Music and radio indexes
- Dead music sites
- Archived streams
- Music databases
- Rhythm game files
- Radio
- Podcasts
- Concerts, mixes, old records and sound effects

Each address below answered a script in 2026-12, if its entry does not say something else.

## An unidentified song

The community calls an unidentified song "lostwave".
Do these steps in this order.

1. **The wiki "Lostwave's Finest".**
   It is large, and it has a page for each known snippet, with the lyrics, the first post, the false leads and the answer.
   Search it for a line of the lyrics.
   Search it also for the placeholder name, which is the name that people gave the song:

   ```bash
   curl -sG -A "lost-media-toolkit" https://lostwaves-finest.fandom.com/api.php --data-urlencode action=query --data-urlencode list=search --data-urlencode 'srsearch="check it in check it out"' --data-urlencode srwhat=text --data-urlencode srlimit=20 --data-urlencode format=json | jq -r '.query.search[].title'
   ```

   Then read each page that fits, and change the title in `page`:

   ```bash
   curl -sG -A "lost-media-toolkit" https://lostwaves-finest.fandom.com/api.php --data-urlencode action=parse --data-urlencode "page=Subways Of Your Mind" --data-urlencode prop=wikitext --data-urlencode format=json --data-urlencode formatversion=2 | jq -r .parse.wikitext
   ```

   Trap: the search gives titles with an empty `snippet`, so only the page shows why it matches.
   It sometimes gives no list, and `jq` then shows an error, so send the request again.
   The page of an identified song has the real title, so search the text and not the titles.

2. **The first post of the snippet.**
   Go back past the famous upload to the first one.
   An earlier post can hold a longer part or a better copy.
   Read each answer to it.
   A person who downloaded the file then can still have it, so record that person as a contact.

3. **The recognisers.**
   Use them on the snippet.
   When they find nothing, use them on copies of it at other speeds.
   The file about identifying media gives them, and four more techniques for a recording.
   These are the words under the music, the copyright check, the film credits and the fingerprint sets.
   Write the date of each negative result.

4. **The other songs of the same source.**
   Songs from one tape, station, shop, film or uploader often have one origin, such as one band or one licence programme.
   Identify each other song of the source.
   They give the station, the years, the speed error of the tape, and sometimes the answer.

5. **The listening history of a person with the same taste.**
   A Last.fm profile that played several identified songs of the uploader can show the title of the unidentified one.
   `https://www.last.fm/user/<name>/library` gives a script a browser challenge (checked 2026-12), so give the user the link.

6. **A title from the chorus.**
   The line that the singer repeats is often the title.
   Search it on each platform and store, with the genre, the language and the country.
   Use also the words that sound the same.

7. **The registries of songwriters**, in the next section, with the same title.

8. **The names from events.**
   When no title helps, find the bands of that region and year.
   Look in the line-ups of festivals, contests and radio events.

9. **Libraries of stock and production music.**
   Use them for a song from a film, a TV programme, a shop, a fitness tape or a video.
   A library sells its songs to producers, so a store often does not have them.
   Search a title or a line of the chorus in `https://www.apmmusic.com/search/<words>` and `https://www.extrememusic.com/search?query=<words>`.
   Their results load with scripts, so use the browser of the harness.
   `https://www.universalproductionmusic.com/` can refuse a script (HTTP 403, checked 2026-12): then give the link to the user.
   For old library records, read the forum `https://librarymusicthemes.com/`.

10. **The track length.**
    Use it to test a candidate, and to find a song on a private or promotional CD.
    Remove the silence at the two ends of the full song, then compare its length to the second.
    MusicBrainz searches by length in milliseconds, such as `dur:[298000 TO 300000]` together with `artist:`, in the recording search of the section "MusicBrainz".
    `https://gnudb.org/` has track lengths of many small CDs, but it gives a script a browser check (checked 2026-12).
    So the user searches it for the artist.
    Trap: a snippet, or a tape at a wrong speed, does not have the correct length.

11. **Songs that sound similar.**
    For electronic music, the user searches `https://cosine.club/` with a similar track.
    It can give the label or the artist, and not a proof.

12. **Pictures of the sleeves.**
    A text search does not find a lyric sheet in a picture.
    When you know a probable label or genre, look at the pictures of its releases on Discogs.

13. **A community post.**
    The user posts the snippet with the list of your steps, as the file about public posts tells.
    Do not change the sound of the snippet.

At each resume of the investigation, do step 3 again.
Old songs come to the streaming services each month, and the recognisers then know them.

## Registries of songwriters

A society that collects money for songwriters has a public list of works.
It also lists songs that nobody released.

- **To find a song**: search the guessed title, then read all the works of each writer that fits.
- **To prove that an unreleased song exists**: the entry gives the title, the writers, the publisher and sometimes the performer.
- **To find the recording**: each writer is a contact.
  The film and TV credits of a writer can name the work that used the song.

Trap: many works have the same title, so an entry is a candidate until a writer, a recording or a second source confirms it.

| Registry | Address | State (checked 2026-12) |
| --- | --- | --- |
| SOCAN, Canada | `https://www.socan.com/repertoire-search/` | The page answers, and the search is a form |
| SIAE, Italy | `https://servizionline.siae.it/it/archivioOpere` | The page answers. Select "MUSICA" |
| APRA AMCOS, Australia and New Zealand | `https://www.apraamcos.com.au/works-search` | The page answers, and the search needs a browser |
| GEMA, Germany | `https://portal.gema.de/app/repertoiresuche/werksuche` | It needs a browser |
| J-WID of JASRAC, Japan | `https://www2.jasrac.or.jp/eJwid/` | It answers, and its first page asks people not to search with a script. The user searches |
| The MLC, United States | `https://portal.themlc.com/search` | It needs a browser |
| ISWC, works of all countries by title, writer or code | `https://iswcnet.cisac.org/` | It needs a browser |
| BMI, United States | `https://repertoire.bmi.com/` | It gives a script a captcha |
| ASCAP, United States | `https://www.ascap.com/repertory` | It refuses a script (HTTP 403) |
| SACEM, France | `https://repertoire.sacem.fr/` | It refuses a script (HTTP 403) |

Use the browser of the harness for a page that needs one.
For the others, give the user the link and the title.

## Where a recording survives

A recording often survives inside other media, so look for each of these.

- **A physical copy**: a record, a tape, a CD, or a promotional copy for radio stations.
- **An archived page of a streaming service or a dead music site**, with a preview or the full track.
- **SoundCloud and Bandcamp**: uploads of artists and fans, and late releases of lost music by the artist.
  The table in the next section gives their searches.
- **A video that used the song**: a fan upload, a TV performance, a commercial, or a slideshow with the song as background.
- **A sample, a cover or a remix**, which can hold a part of the recording and confirms that it existed.
- **A file of a rhythm game** that holds the song.
- **A recording of a radio programme, a concert or a DJ mix** that played the song.

## Music and radio indexes

Ask each index of this table that fits the media before you record a dead end for a recording.
In a web address, write the words in URL form.

| Index | Address | Answer | Trap | Checked |
| --- | --- | --- | --- | --- |
| SoundCloud: uploads of artists and fans | `scsearch10:<words>`, for yt-dlp with `--flat-playlist` | Titles with the artist and the length | New songs with the same title come first. | 2026-12-23 |
| Mixcloud: recordings of old radio stations, and DJ mixes | `https://api.mixcloud.com/search/?q=<words>&type=cloudcast&limit=10` | JSON, with the title, the address and the length. `&offset=10` gives the next results. | A larger list can cut the answer in a fetch tool. | 2026-12-23 |
| Bandcamp: late releases of lost music by the artist | `site:bandcamp.com <words>`, for `lmt search` | The results of the web search | The site has no search address for a script. | 2026-12-23 |
| Genius: lyrics, also of unreleased songs | `site:genius.com <words>`, for `lmt search` | The results of the web search | The site refuses a script (HTTP 403), and the web search of a harness can refuse it too. | 2026-12-23 |

## Dead music sites

| Site | Where its music is | How to search |
| --- | --- | --- |
| MySpace, songs of about 2008 to 2010 | The item `myspace_dragon_hoard_2010` of the Internet Archive | The list `metadata.tsv` (82 MB), or `http://lostmyspace.com/` in a browser |
| IUMA, bands of the 1990s and the early 2000s | The collection `iuma-archive` of the Internet Archive | One item for each artist, so search the artist and the words of its description |
| MP3.com, 1997 to 2003 | `https://buildism.net/mp3-search/`, which plays the audio from the Wayback Machine | By artist, song, genre, place and description |
| MP3.com, the artist pages of 2003-11 | `http://mp3-2003.computer-legacy.com/` | The list of artists. It has pages and no sound |
| MP3.com, files with their tags | `https://mp3.xo.tel/`, and the collection `mp3-com-rescue-barge` of the Internet Archive | By title and artist. Trap: the genres are often wrong |

- `http://lostmyspace.com/` and `http://mp3-2003.computer-legacy.com/` work only with `http://`.
- **Local bands of MP3.com.**
  The place field finds the bands of a city when you know no name:

```bash
curl -sG -A "lost-media-toolkit" https://buildism.net/mp3-search/ --data-urlencode "location=Winnipeg" --data-urlencode "description=live" --data-urlencode submit=Search -o files/mp3com-winnipeg.html
```

- **MySpace songs.**
  Get the list one time, and search it for a title, an artist or the name of a page.
  The columns 2, 4 and 5 are the title, the artist and the page.
  The last column is the old address of the file:

```bash
curl -sL -A "lost-media-toolkit" -o files/myspace.tsv https://archive.org/download/myspace_dragon_hoard_2010/metadata.tsv
grep -i "bill nelson" files/myspace.tsv | cut -f 2,4,5,9
```

- **One MySpace song from its ZIP file.**
  A ZIP file of the item has up to 26 GB, but you can get one song from it.
  Use the last two parts of the old address, here `59/std_db98343d3aaeecdb267624ed12443bfd.mp3`.
  Trap: the request can give HTTP 503, so send it again after some seconds.

```bash
curl -sL -A "lost-media-toolkit" -o files/song.mp3 "https://archive.org/download/myspace_dragon_hoard_2010/59.zip/59%2Fstd_db98343d3aaeecdb267624ed12443bfd.mp3"
```

## Archived streams

The Wayback Machine holds pages of releases that a streaming service removed.
A page can give the track list, the cover art and the address of the sound.

1. Get a capture of the page of the release from a time when it was online.
2. Search its HTML for the address of the sound:

| Service | The address of the sound | What it is |
| --- | --- | --- |
| Spotify | `preview_url` in an album page of about 2019, with `p.scdn.co/mp3-preview/<id>` | A preview of 30 seconds |
| Bandcamp | `mp3-128`, with `t4.bcbits.com/stream/<hash>/mp3-128/<track id>` | The full track |
| Apple | `audio-ssl.itunes.apple.com/<path>.m4a` | A preview |

3. The end of the address, from `?` on, is a key that changes at each visit.
   So list the captures of the address without that end:

```bash
lmt archive list "t4.bcbits.com/stream/47e8ca6f43a58712422862a1d9afad35/mp3-128/3232383425" --match prefix --in wayback --json
```

4. Get the capture from its `playback_url`, and copy that address with no change.
   Trap: the address of a Bandcamp capture can hold the text `&amp;`, and a plain `&` in its place gives 404 (checked 2026-12).
5. Confirm that the capture holds sound before you tell the user that the recording survives.
   Trap: the sound can have no capture, or its capture can be an error page.
   Record the address as a dead end then.

- **SoundCloud.**
  The archived page of a track gives its title, date and length, but not the address of its sound (checked 2026-12).
  The archive holds full tracks under `cf-media.sndcdn.com/<id>.128.mp3`, so you can look for one only when another page gives that address.
- To find the captured pages of an artist, list `<artist>.bandcamp.com/` or `soundcloud.com/<artist>/` with `--match prefix --collapse urlkey` in the same command.

## Music databases

### MusicBrainz

MusicBrainz gives the label, the catalogue number, the barcode, the country and the date of each release, and links to other databases.
Its API needs no key:

```bash
curl -s -A "lost-media-toolkit" "https://musicbrainz.org/ws/2/recording?query=recording:%22Let%20Down%22%20AND%20artist:Radiohead&limit=3&fmt=json"
```

- For a release, use `ws/2/release` with fields such as `release:`, `artist:`, `label:`, `catno:` and `barcode:`.
- **The ISRC, the code of one recording.**
  It stays in MusicBrainz and in archived pages after a store removes the track, and it can find a second release with another title.
  `https://musicbrainz.org/ws/2/isrc/<code>?fmt=json` gives its recordings.
  The user can also search `https://isrcsearch.ifpi.org/`, which has a captcha.
- Send at most one request each second.
  Send also a User-Agent, as the line above does, because MusicBrainz can refuse a request without one.
- **Status 503.**
  It means that the server limits you or is busy, and not that a record is missing.
  Wait and send the request again, because the 503 results can continue for some minutes (checked 2026-12).
- **Gaps.**
  MusicBrainz has gaps for self-released, local and non-Western music.
  So a missing entry is not evidence that the recording did not exist.

### Apple

The iTunes Search API needs no key:

```bash
curl -sG -A "lost-media-toolkit" https://itunes.apple.com/search --data-urlencode "term=radiohead let down" --data-urlencode entity=song --data-urlencode country=us --data-urlencode limit=5
```

- `entity=song` gives the `releaseDate`, the length and a `previewUrl`.
- `entity=album` gives the `copyright` line, which names the owner.
- **The country.**
  Each country has its own store, so change `country`, for example to `jp`, before you record a dead end.

### Discogs

Discogs lists each pressing and each edition of a release.
An entry can have the label, the catalogue number, the text in the run-out groove, the credits, and photos of the sleeve and the labels.

- **The photos and the notes.**
  They can name the studio, the producer or the pressing plant.
- **The members who have it.**
  `https://www.discogs.com/release/stats/<release id>` lists the members who have the release in their collection (checked 2026-12).
  A message to a member goes from the Discogs account of the user, and the member is a contact.
- Discogs refuses a script, and its API needs authentication for release data (checked 2026-12).
  So read archived copies, or give the links to the user.
- **The facts of an entry.**
  Members write the entries, so check each fact against the photos.

### The codes on a CD

Use them to tell a first pressing from a later one.

- A CD made after 1994-04 usually has two codes with the word "IFPI" near its centre.
  The code with an `L` after "IFPI" gives the mastering machine, and the other one, the mould code, gives the plant.
  So a disc with the date 1989 and such a code is a later pressing.
  Trap: a plant can change its owner and keep the code.
- `http://pinkfloydarchives.com/IFPI.htm` lists the codes with their plants, and `https://wiki.musicbrainz.org/CD_Manufacturing_and_Matrix_Guide` shows where to look.

### Other databases

| Database | What it gives | Access (checked 2026-12) |
| --- | --- | --- |
| RateYourMusic, `rateyourmusic.com` | Cover art and data of self-released and small releases that other databases do not have | It refuses a script: read archived copies, or give the link to the user |
| WhoSampled, `whosampled.com` | Samples, covers and remixes | It refuses a script: read archived copies, or give the link to the user |
| VocaDB, `vocadb.net` | Songs of Vocaloid, UTAU and other voice synthesizers, with the producer and each video of the song | It answers a script |

- VocaDB gives the service, the date and the type of each video, and tells an original upload from a reprint.
  So it gives the original upload also when that video is gone:

```bash
curl -sG -A "lost-media-toolkit" https://vocadb.net/api/songs --data-urlencode "query=メルト" --data-urlencode sort=FavoritedTimes --data-urlencode maxResults=3 --data-urlencode fields=PVs
```

## Rhythm game files

Players of rhythm games make maps for songs, and a map package often holds the song itself.

- **osu!**
  Search `https://osu.ppy.sh/beatmapsets?q=<words>` by title or artist.
  A package, a file that ends in `.osz`, is a ZIP archive with the song as an MP3 or Ogg file (checked 2026-12).
  The site gives downloads only to signed-in users, so the user downloads the package.
- **StepMania.**
  A pack of simfiles usually holds each song with its step data.
  `https://zenius-i-vanisher.com/` lists many packs.
- **Beat Saber.**
  Search `https://beatsaver.com/?q=<words>` in a browser, or use the line below.
  The line gives the name, the length in seconds and the address of the package.
  A package is a ZIP archive with the song as an Ogg file that ends in `.egg` (checked 2026-12).
  The download needs no account.

```bash
curl -sG -A "lost-media-toolkit" https://api.beatsaver.com/search/text/0 --data-urlencode "q=radiohead" | jq -r '.docs[] | [.name, .metadata.duration, .versions[0].downloadURL] | @tsv'
```

Trap: a map can use a short cut of the song, or a version with a changed speed or pitch.
Compare the length and the pitch with the facts about the original.

## Radio

- **Airchecks**, which are recordings of radio programmes by listeners and disc jockeys.
  Search for the call sign or the name of the station, with the year and the word "aircheck".
  Trap: an aircheck often cuts the music and keeps the voice of the disc jockey.
  So it can confirm that a song aired, also when it does not hold the full song.

| Collection of airchecks | What it holds |
| --- | --- |
| The collection `airchecks` of the Internet Archive | Radio of many countries, with sub-collections, also of pirate and shortwave radio. It is large, so search inside it |
| REELRADIO, `https://reelradio.ncbhp.com/` | US Top 40 radio of 1955 to 1989. The collection moved here from `reelradio.com`, which can close |
| RadioTapes, `radiotapes.com` | Minneapolis and Saint Paul. Other cities have their own collections |

- **Logs of the songs that a station played.**
  Use them to find a song when you know the station and the time.
  They also prove that a song aired.

| Log | What it holds | How to search |
| --- | --- | --- |
| WFMU, `https://wfmu.org/playlists/` | Playlists and archived audio of a US free-form station, mostly from 2002 on | The form `https://wfmu.org/search.php` told a script that it "cannot run searches at this time" (checked 2026-12). Use `site:wfmu.org/playlists`, or open the page of a disc jockey |
| KEXP, `https://api.kexp.org/v2/plays/` | Each song of a Seattle station with its time, artist, album and label | The line below |
| Spinitron, `https://spinitron.com/` | Logs of many US college and community stations | Open the page of the station |
| The John Peel Wiki, `https://peel.fandom.com/api.php` | Track lists of the BBC shows of John Peel, with links to the tapes of listeners | `list=search` with `srwhat=text`, as for Lostwave's Finest |
| MixesDB, `https://www.mixesdb.com/w/api.php` | Track lists of DJ mixes and radio mix shows | `list=search` with `srwhat=text` |

```bash
curl -sG -A "lost-media-toolkit" https://api.kexp.org/v2/plays/ --data-urlencode "airdate_after=2005-01-01T20:00:00Z" --data-urlencode "airdate_before=2005-01-01T21:00:00Z" --data-urlencode limit=50 | jq -r '.results[] | "\(.airdate) \(.artist) - \(.song)"'
```

- **Old time radio.**
  `https://radiogoldin.library.umkc.edu/` describes recordings that exist, by programme, artist and date, so it proves that a copy survives.
  To hear episodes, search `https://radioechoes.com/?page=search&q=<words>` and the collection `oldtimeradio` of the Internet Archive.
- **Pirate radio.**
  For shortwave pirates, search the Internet Archive for "shortwave pirate" with the name of the station.
  The item `ShortwavePirateRadio` has 53 GB, so list its files first.
  For the ships and forts off the coast of Europe, read `https://www.offshoreradio.co.uk/`.
  `https://www.thepiratearchive.net/` refuses a script (HTTP 403, checked 2026-12), so give the link to the user.
- **Jingles.**
  `https://www.jinglesamplers.com/` has free montages of jingles by PAMS and other companies.
  So a station jingle can lead to the company that made it.
- **Test card music, and the music before programmes, between schools programmes and of Ceefax, UK.**
  The Test Card Circle, `https://www.testcardcircle.org.uk/`, documents it, and its front page gives an address for questions.
- **The Weather Channel.**
  `https://twcclassics.com/audio/playlists.html` gives the playlists of its forecasts, bumpers and promos from 1983 on.
  `https://twcclassics.com/name-that-tune.html` has its unidentified songs.

## Podcasts

The feed of a podcast is a file with the address of the sound of each episode.
An old copy of the feed names the episodes that are gone.

1. **Find the feed address of a show that Apple lists**, in `feedUrl`:

```bash
curl -sG -A "lost-media-toolkit" https://itunes.apple.com/search --data-urlencode "term=lost media" --data-urlencode media=podcast --data-urlencode limit=10 | jq -r '.results[] | "\(.collectionName) \(.feedUrl)"'
```

2. **Find the feed address of a dead show** in the database of the Podcast Index, `https://public.podcastindex.org/podcastindex_feeds.db.tgz`.
   It is an SQLite file of all known feeds, with a field `dead` and the `original_url`.
   It has 1.9 GB as an archive.
3. **Read old captures of the feed.**
   A feed often names only its newest episodes, so get several captures:

```bash
lmt archive list "feeds.gimletmedia.com/hearreplyall" --collapse digest
```

4. Take the address of the sound from the `url` of each `enclosure`.
   Test it on the live site, because the host can still have the file, and then list its captures.
   Trap: a tracker can stand in front of the address.
   Then use also the part that starts with the last host name.

## Concerts, mixes, old records and sound effects

- **Live concerts.**
  Search the collection `etree` of the Internet Archive by artist, date and place.
  `https://etreedb.org/` also lists tapes with no download, and `https://www.setlist.fm/` tells on which dates a band played a song.
  Both give a script a challenge (checked 2026-12), so give the user the links.
- **DJ mixes.**
  Find the track list in MixesDB, in the table of the logs above.
- **78 rpm records.**
  Search the collection `78rpm` of the Internet Archive, which has the sound.
  `https://78discography.com/` lists the records of each label by catalogue number, so a gap shows a record that nobody described.
  The Discography of American Historical Recordings, `https://adp.library.ucsb.edu/`, gives the sessions and the matrix numbers.
  It gives a script a human check (checked 2026-12), so give the user the link.
  The National Jukebox of the Library of Congress, `https://www.loc.gov/collections/national-jukebox/`, plays early records.
  It refuses a script (HTTP 403, checked 2026-12), so give the user the link.
- **Popular music in a library.**
  The ARChive of Contemporary Music in New York has more than three million recordings.
  Its catalogue is at `https://arcmusic.org/catalogs/recordings/` (checked 2026-12).
  Trap: the catalogue lists only a part of them, so ask the archive when a title is absent.
- **A sound effect in a clip.**
  The same library effect can be in many works, so it does not prove that two clips have one source.
  Compare it with `https://sound-effects.bbcrewind.co.uk/`, which needs a browser, and `https://freesound.org/search/?q=<words>`.
