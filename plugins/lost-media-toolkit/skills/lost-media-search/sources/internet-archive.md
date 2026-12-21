# Internet Archive

This file tells how to search, list, read and download Internet Archive items with the `ia` command, and how to search inside disc images with Discmaster.

- Search the metadata
- Search the text of books and magazines
- Read an item
- Download
- Discmaster
- Traps

Run `ia` with `uvx --from internetarchive ia`, as each line below shows.
It needs no login to search, read or download public files.
Run it in the investigation folder: `--destdir files` puts each item in `files/<identifier>/`, and the folder must exist.

## Search the metadata

Search the metadata first, because the media can already be on the Internet Archive with a clear title.
Users upload home recordings, tape captures and scans to the community collections: `opensource_movies` (Community Video), `opensource_audio` (Community Audio) and `opensource` (Community Texts).
Many of these items are in no other collection.

```bash
uvx --from internetarchive ia search '"Max Headroom" AND mediatype:movies AND year:[1985 TO 1989]' -f title -f date -s 'date asc' -p rows:50 -p page:1
```

- The result is one JSON line for each item, and the page of an item is `https://archive.org/details/<identifier>`.
- Useful fields: `title`, `description`, `subject`, `creator`, `date`, `year`, `mediatype` (`movies`, `audio`, `texts`, `software`, `image`), `collection`, `uploader` and `addeddate` (the upload date).
- To get the count of results, use this line:

```bash
uvx --from internetarchive ia search '"Max Headroom" AND mediatype:movies AND year:[1985 TO 1989]' -n -p rows:0 -p page:1
```

A person who uploaded one item of your subject often uploaded more of the same kind, such as other tapes from the same station.
The field `uploader` of an item is an e-mail address, so this line reads it from one item and searches all items of that uploader:

```bash
uvx --from internetarchive ia search "uploader:\"$(uvx --from internetarchive ia metadata 1985Commercials | grep -o '"uploader": "[^"]*"' | cut -d'"' -f4)\" AND title:(commercials)" -f title -f date -s 'date asc' -p rows:50 -p page:1
```

The address is personal data, so write it in no file of the investigation.
In the search log, write the query as "the items of the uploader of `<identifier>`".

## Search the text of books and magazines

The full-text search reads the OCR text of the `texts` items: magazines, newspapers, books, trade papers and company reports.
On the site, it is the option "search text contents".
Search two exact names together, and narrow by the year of publication:

```bash
uvx --from internetarchive ia search --fts '"Max Headroom" AND "New Coke" AND year:[1985 TO 1987]'
```

- Each JSON line gives the `identifier`, the `page_num` and a `highlight` with the words around each match.
  Read the highlight first, because it often holds the fact that you need.
- The full-text search does not read the speech of videos.
  To search speech, read the transcripts of the items.

## Read an item

```bash
uvx --from internetarchive ia metadata DuckandC1951
uvx --from internetarchive ia list -c name,size,format,source DuckandC1951
```

- The column `source` tells an original from a derivative.
  An original is the file that the uploader gave, and it has the best quality.
  The Internet Archive makes the derivatives from it, such as smaller `.mp4` and `.ogv` copies, OCR text and frames.
- Many video items have a speech-to-text transcript, `<identifier>.asr.srt`.
  Read it before you download the video, because it is small and it tells what the video holds.
  A machine made it, so names and rare words are often wrong.

```bash
uvx --from internetarchive ia download DuckandC1951 DuckandC1951.asr.srt --stdout
```

- To search the speech of many items, download the transcripts of a search, and search the files with `grep`:

```bash
uvx --from internetarchive ia download --search 'collection:prelinger AND title:(duck and cover)' --glob='*.asr.srt' --destdir files
```

- Many video items have a folder of frames, `<identifier>.thumbs/`, 160 pixels wide, with the time in seconds in each file name.
  A short video has a frame for each 30 seconds, and a long video has about 60 frames in total (checked 2026-12).
  Look at the frames to check the content of a video before a large download:

```bash
uvx --from internetarchive ia download DuckandC1951 --glob='*.thumbs/*' --destdir files
```

- For a sharp frame at an exact time, download the video and extract the frame at that time.

## Download

Download an item over HTTP with `ia`, and not through its `.torrent` file.
The torrent of an item gets its data from the same servers, so it is not faster.

```bash
uvx --from internetarchive ia download DuckandC1951 DuckandC1951.ogv --destdir files
```

- Before a large download, get the sizes with `ia list -c name,size`, and tell the user the size.
  Add `--dry-run` to a download line to see the addresses of the files that it selects.
- A large download from the Internet Archive is often slow.
  If it stops, run the same line again.
  `ia` continues a partial file from its end, and it skips each complete file (checked 2026-12).
- If `ia` is not available, use plain HTTP, which also continues a partial file:

```bash
curl -L -C - -A "generic-research-client/1.0" -o files/DuckandC1951.ogv https://archive.org/download/DuckandC1951/DuckandC1951.ogv
```

## Discmaster

Discmaster, at `discmaster.textfiles.com`, searches the files inside the CD-ROM, disk and FTP images of about 44,000 Internet Archive items, also files inside archives such as `.zip` (checked 2026-12).
The Internet Archive search does not see these files, because it reads only the metadata of an item.
Use it for a game, a demo, a clip, a sound or a document that can be on an old magazine disc or a shareware collection.

```bash
curl -sG -A "generic-research-client/1.0" "https://discmaster.textfiles.com/search" --data-urlencode "q=teletubbies" --data-urlencode "qfields=name" --data-urlencode "outputAs=json" --data-urlencode "limit=50"
```

- `qfields=name` searches file names, and `qfields=t` searches the text inside the files.
  Add `family=video` (or `audio`, `image`, `document`) to get one kind of file.
- The `robots.txt` of Discmaster allows automated requests only when they are few and targeted (checked 2026-12).
  So send few searches, each for one target.
- The page `https://discmaster.textfiles.com<href>` of a result shows the file and links to the Internet Archive item.

## Traps

- Without `-p page:1`, `ia search -n` gives a wrong count (checked 2026-12), so use the count line above.
- Without `-p page:1`, `ia search` gives all results, which can be millions of lines.
- The query uses the advanced search syntax: `AND`, `OR` and `NOT` in capitals, `field:value`, quotes for an exact phrase, and `[1985 TO 1989]` for a range.
  Many items have no date, and a date filter drops them, so search again without it before you write a dead end.
- An item that does not exist gives `{}`, and `ia list` then prints nothing.
  A dark item gives `"is_dark": true` and no files: the Internet Archive closed it, so nobody can download it.
- Files of the lending library (`inlibrary`) have `private` set to true, and a download gives 401 or 403 (checked 2026-12).
  Borrowing needs the user's account in a browser, so give the link to the user.
- `ia` tries a request again after HTTP 429 or 5xx, and waits for the time in `Retry-After` (checked 2026-12).
  If it still fails, stop for some minutes, because the Internet Archive blocks heavy automated traffic.
