# Internet Archive

This file tells how to search, read and download Internet Archive items with the `ia` command, and which collections to search.
It also tells how to search inside disc images with Discmaster.

- Search the metadata
- Collections by kind
- Find a collection
- Search the text of books and magazines
- Read an item
- Download
- Discmaster
- Traps

Run `ia` with `uvx --from internetarchive ia`, as each line below shows.
It needs no log-in to search, read or download public files.
`ia --help` and `ia <command> --help` give each option.
Run it in the investigation folder: `--destdir files` puts each item in `files/<identifier>/`, and the folder must exist.

## Search the metadata

- **The first search.**
  Use the title, the kind of media and the years.
  The result is one JSON line for each item, and the page of an item is `https://archive.org/details/<identifier>`.

```bash
uvx --from internetarchive ia search '"Max Headroom" AND mediatype:movies AND year:[1985 TO 1989]' -f title -f date -s 'date asc' -p rows:50 -p page:1
```

- **The syntax of the query.**
  Use `AND`, `OR` and `NOT` in capitals, and `field:value` for one field.
  Use quotes for an exact phrase, `*` at the end of a value, and `[1985 TO 1989]` for a range.
  Useful fields: `title`, `description`, `subject`, `creator`, `date`, `year`, `mediatype` (`movies`, `audio`, `texts`, `software`, `image`), `collection`, `uploader` and `addeddate` (the upload date).
  Trap: many items have no date, and a filter on `year` or `date` drops them.
  So search also with the year as a word of the title, `title:(1988)`, before you write a dead end.
- **The count of results.**
  Use this line before you read a long list.
  Trap: without `-p page:1`, the count is wrong (checked 2026-12).

```bash
uvx --from internetarchive ia search '"Max Headroom" AND mediatype:movies AND year:[1985 TO 1989]' -n -p rows:0 -p page:1
```

- **The uploads of users.**
  Home recordings, tape captures and scans are in `opensource_movies` (Community Video), `opensource_audio` (Community Audio) and `opensource` (Community Texts).
  Many of these items are in no other collection, so do not search only the collections of the table below.
- **More items of the same uploader.**
  A person who uploaded one item of your subject often has more, such as other tapes from the same station.
  This line reads the field `uploader` of one item, and searches all items of that uploader.
  Trap: the field is an e-mail address, which is personal data, so write it in no file of the investigation.
  In the search log, write "the items of the uploader of `<identifier>`".

```bash
uvx --from internetarchive ia search "uploader:\"$(uvx --from internetarchive ia metadata 1985Commercials | grep -o '"uploader": "[^"]*"' | cut -d'"' -f4)\" AND title:(commercials)" -f title -f date -s 'date asc' -p rows:50 -p page:1
```

## Collections by kind

A search in one collection gives fewer wrong results than a search of the full archive.
Put the query of the table in the search line above (all checked 2026-12).

| Collection | What it holds | How to search it | Trap |
| --- | --- | --- | --- |
| `vhsvault` | About 134,000 captures of home tapes | The station, the date and the word "commercials": `collection:vhsvault AND title:(WGN AND commercials AND 1988)` | A tape has the title of its main programme, so a commercial or a bumper in it has no title. Search what was on the air before and after it, and `title:("with commercials")` |
| `vhscommercials`, `vhstrailers`, `vhsopenings`, `vhskids`, `vhstvshows`, `vhsmovies`, `vhssports`, `vhsconcerts_music`, `vhsinstructionals`, `vhsmisc` | Parts of `vhsvault`: commercial breaks, trailers and promos, the logos and openings of tapes, and tapes by kind | The brand, the label or the title | `vhsmisc` holds tapes with mixed content, so search it too |
| `vhsnews_1970s` to `vhsnews_2010s` | Parts of `vhsvault`: news, by decade | The station and the date | In all of `vhsvault`, the titles write a date in many forms: `11/30/1988`, `1988-11-30`, `November 1988` |
| `classic_tv_commercials`, `videogamecommercials`, `computercommercials` | Single commercials | The brand and the product | Some items are full commercial breaks, with the channel and the date as the title and no brand |
| `movie_trailers` | About 63,000 trailers and TV spots | The title and the year of the film | Some items are copies from other sites or full films, so do not use one as proof of the source |
| `community_media` | Public access stations and other local media, many in the United States: local shows, parades, school events, council meetings | Find the station of the town with `mediatype:collection AND title:("cable access" OR "public access")`, then search `collection:<identifier>` | Only about 4,500 items have a date from 1975 to 1999, so search the title and not the date |
| The items of one station with no collection of its own | As above | Some stations start each identifier with the same letters, so `identifier:<prefix>*` gives all of them, for example `identifier:vvaa_mctv_*` | Other stations use random identifiers, so read some identifiers first |
| `tvarchive` | About 4.9 million broadcasts, most from 2009 on, and about 5,000 from 2001 to 2008 | One station on one day: `collection:tvarchive AND identifier:WJZ_20100502*`. Many stations have a collection, such as `TV-WJZ`. `subject` holds names and places from the captions | The video and the captions are closed (401), but the frames are public. The date and the time in the identifier are UTC. So an evening broadcast in the United States can have the date of the next day. The title gives the local time |
| `netlabels` | About 81,000 free releases of net labels | The artist, the title or the catalogue number. Each label can have a collection: `mediatype:collection AND collection:netlabels AND title:(<label>)` | Some items have no `creator` |
| `hiphopmixtapes` | About 8,400 mixtapes | The artist in the title: `title:(gucci)` | Most items have no `creator`, so do not search that field |
| `tucows` | About 32,000 programs of the download site Tucows, for example screensavers and small games | The name of the program | It is one site, so search the shareware discs with Discmaster too |
| `stage6` | 789 videos of the video site Stage6 (2006 to 2008) | The title, the tags, or the user name with `creator:<name>` | The video is closed, but the small animated `<number>.gif` is public. `original_url` gives the address for a web archive |
| `yahoovideo_rewind` | About 24,000 videos of Yahoo Video | A word of the title. The number at the start of the title seems to be the user, so try `title:(<number>)` for more of their videos | The files are closed. The title is evidence, and words for a search on other sites |

The frames of a broadcast are 30 seconds apart.
To look at them, use the line for `*.thumbs/*` in the section "Read an item".

## Find a collection

- **A collection for a country, a channel, a format or a kind of programme.**
  Search for collections and not for items, then search in one of them with `collection:<identifier>`.
  Change the words of the title, and add the name of the country in its own language.
  Trap: the list has local public channels, and collections `ArchiveIt-...`, which hold captures of web pages.

```bash
uvx --from internetarchive ia search 'mediatype:collection AND title:(television OR commercials)' -f title -s 'downloads desc' -p rows:50 -p page:1
```

- **The parts of a large collection.**
  Search `mediatype:collection AND collection:vhsvault`.
- **The collections of one good item.**
  The item is often near others of its kind.
  Read its collections with `uvx --from internetarchive ia metadata <identifier> | jq '.metadata.collection'`.

## Search the text of books and magazines

- **The full-text search.**
  It reads the OCR text of the `texts` items: magazines, newspapers, books, trade papers and company reports.
  On the site, it is the option "search text contents".
  Search two exact names together, and narrow by the year of publication.
  Each JSON line gives the `identifier`, the `page_num` and a `highlight` with the words around each match, so read the highlight first.
  Trap: it does not read the speech of videos, so read the transcripts of the items for that.
  Trap: "temporarily unavailable" is an error of the service and not a dead end, so try again later (it gave this on 2026-12-22).

```bash
uvx --from internetarchive ia search --fts '"Max Headroom" AND "New Coke" AND year:[1985 TO 1987]'
```

## Read an item

- **The data and the file list.**
  The first line gives the data of the item, and the second line gives its files.
  Trap: the data can hold the e-mail address of the uploader or of a curator, so keep `del(...)` in the line.
  With no `jq`, do not run the first line, and read the page of the item.

```bash
uvx --from internetarchive ia metadata DuckandC1951 | jq 'del(.metadata.uploader, .metadata.curation)'
uvx --from internetarchive ia list -c name,size,format,source DuckandC1951
```

- **Original or derivative.**
  The column `source` tells it.
  The original is the file that the uploader gave, and it has the best quality.
  The Internet Archive makes the derivatives from it, such as smaller `.mp4` and `.ogv` copies, OCR text and frames.
- **The transcript of a video.**
  Many video items have a speech-to-text file, `<identifier>.asr.srt`.
  Read it before you download the video, because it is small.
  Trap: a machine made it, so names and rare words are often wrong.

```bash
uvx --from internetarchive ia download DuckandC1951 DuckandC1951.asr.srt --stdout
```

- **The speech of many items.**
  Download the transcripts of a search, and search the files with `grep`.
  Get the count of the search first.

```bash
uvx --from internetarchive ia download --search 'collection:prelinger AND title:(duck and cover)' --glob='*.asr.srt' --destdir files
```

- **The frames of a video.**
  Many video items have a folder `<identifier>.thumbs/` with frames that are 160 pixels wide, and the file name gives the time in seconds.
  Look at them to check the content before a large download.
  A short video has a frame for each 30 seconds, and a long video that a user uploaded has about 60 frames in total (checked 2026-12).
  Trap: a short item in a long tape can be between two frames.
  So for an exact time, download the video and extract the frame.

```bash
uvx --from internetarchive ia download DuckandC1951 --glob='*.thumbs/*' --destdir files
```

## Download

- **One file of an item.**
  Before a large download, get the sizes with `ia list -c name,size`, and tell the user the size.
  Add `--dry-run` to see the addresses of the files that a line selects.
  Trap: a large download is often slow, and it can stop.
  Run the same line again: `ia` continues a partial file, and it skips each complete file (checked 2026-12).

```bash
uvx --from internetarchive ia download DuckandC1951 DuckandC1951.ogv --destdir files
```

- **All original files of an item, as evidence.**
  Add `--source original`, because with no file name `ia` also gets each derivative.
  Then save the data of the item next to it.
  The data has the dates, the description and the checksum of each file:

  ```bash
  uvx --from internetarchive ia download DuckandC1951 --source original --glob='*' --exclude='*_meta.xml|*_meta.sqlite' --destdir files
  uvx --from internetarchive ia metadata DuckandC1951 | jq 'del(.metadata.uploader, .metadata.curation)' > files/ia-DuckandC1951.json
  ```

  Trap: the two files that `--exclude` names can also hold the e-mail address of a person.
  So keep `--exclude` and `del(...)` in these lines.

- **A check of a complete folder.**
  Run the same download again with `--checksum`, which gets each file again that is different from the original.
  Trap: with this option, `ia` does not continue a partial file, so do not use it to complete a download that stopped.

- **With no `ia`.**
  Plain HTTP also continues a partial file:

```bash
curl -L -C - -A "lost-media-toolkit" -o files/DuckandC1951.ogv https://archive.org/download/DuckandC1951/DuckandC1951.ogv
```

- **The `.torrent` file of an item.**
  Do not use it, because it gets its data from the same servers and is not faster.

## Discmaster

- **Files inside discs.**
  Discmaster, at `discmaster.textfiles.com`, searches inside about 44,000 Internet Archive items (checked 2026-12).
  It reads the files in CD-ROM, disk and FTP images, and also in archives such as `.zip`.
  The search of the Internet Archive does not see these files.
  Use it for a file that can be on a magazine disc or in a shareware collection.
  Examples are a game, a demo, a clip, a sound, a picture and a document.
  Use it also when no web archive has the site of the file.

```bash
curl -sG -A "lost-media-toolkit" "https://discmaster.textfiles.com/search" --data-urlencode "q=teletubbies" --data-urlencode "qfields=name" --data-urlencode "outputAs=json" --data-urlencode "limit=50"
```

- **Names or text.**
  `qfields=name` searches file names, and `qfields=t` searches the text inside the files, such as a `readme`.
- **One kind of file.**
  Add `family=video`, `audio`, `music`, `image`, `document`, `executable` or `archive`.
- **The page of a file.**
  `https://discmaster.textfiles.com<href>` shows a result and links to the Internet Archive item.
- **Other names of the file.**
  A disc often has a short name of at most 8 characters, a version number, or the name of the archive file.
  So search also for a part of the title, such as `teletub`.
  Search also for the name of the author and for a line of the text.
  Trap: the site is small, so send few searches, each for one target.

## Traps

- Without `-p page:1`, `ia search` gives all results, which can be millions of lines.
- An item that does not exist gives `{}`, and `ia list` then prints nothing.
  A dark item gives `"is_dark": true` and no files: the Internet Archive closed it, so nobody can download it.
- An item with `access-restricted-item: true` shows its titles, but its files have `private` set to true, and a download gives 401 or 403 (checked 2026-12).
  Look at its file list, because a preview picture can be public.
  - For an item of the lending library (`inlibrary`), give the link to the user.
    Borrowing needs the user's account in a browser.
  - For an item of an Archive Team collection, look for the original address in the Wayback Machine.
    It can play the capture.
- `ia` tries a request again after HTTP 429 or 5xx, and waits for the time in `Retry-After` (checked 2026-12).
  If it still fails, stop for some minutes, because the Internet Archive blocks heavy automated traffic.
