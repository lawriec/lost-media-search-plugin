# File hosts and torrents

This file tells how to find media on file hosts, in open web folders, on FTP servers, on Usenet and on peer-to-peer networks.
It also tells how to examine and get a torrent safely.

- The words of a file name
- File hosts
- Dead file hosts
- Open web folders
- FTP servers
- Dead FTP servers
- Find a torrent
- Large data sets as torrents
- Examine a torrent
- Get files from a torrent
- When a torrent has no seeds
- Usenet binaries
- Routes for the user
- Traps

## The words of a file name

A file in these places has a file name and often no title.

- **The form of a file name.**
  Search with short words, underscores, dots, the year and a part of the title.
  Add a channel code, "rip", "VHS" or "TVrip".
- **The language of the country of origin.**
  Search the hosts and the trackers of that country, with the local title.
  Write the title also with no accents, as in `vecernicek` for "Večerníček".
- **A known file name.**
  People put one file in many places, so search the exact name on hosts, FTP servers and torrent sites.
- **A known size.**
  Two files with the same size in bytes are probably one file with two names.

## File hosts

Most hosts have no search of their own, so the default route is a web search for a link that a person shared.
Put the title or the file name with the host name: `"mega.nz" "<title>"` or `site:drive.google.com "<title>"`.

| Host | Search | What to know |
| --- | --- | --- |
| MEGA (`mega.nz`) | None, because the files are encrypted | Shared links often stay online for years. |
| Google Drive (`drive.google.com`) | A web search | A shared folder shows its other files too. |
| Dropbox (`dropbox.com`) | A web search with `"dropbox.com/s/"` or `"dropbox.com/scl/"` | `dl=1` in the query of a shared link gives the file and not the page. Links of the form `dl.dropboxusercontent.com/u/<number>/` are dead, so look for them in the web archives. |
| MediaFire (`mediafire.com`) | MediaFireTrend, below | It can delete the files of a free account that its owner stopped using, so old links often fail. |
| 4shared (`4shared.com`) | `https://www.4shared.com/web/q?query=<words>` | It answers a plain request (checked 2026-12), and `&offset=12` gives the next page. Most results are of low quality. It deletes a free account and its files after 180 days with no log-in. |
| Webshare (`webshare.cz`), Czech | Its API, below | It answers a plain request (checked 2026-12). |
| Datoid (`datoid.cz`), Czech and Slovak | `https://datoid.cz/s/<words>` | It answers a plain request with names, sizes and run times (checked 2026-12). A download costs credits. |
| Přehraj.to (`prehraj.to`), Czech and Slovak | `https://prehraj.to/hledej/<words>` | The page gives a script and a browser no results (checked 2026-12). So give the user the link. With no account, a video plays for 5 minutes only. |
| Chomikuj (`chomikuj.pl`), Polish | By file name, with a free account that the user makes | Each download costs paid credits, and many files are scams, so tell the user both facts. |
| Uloz.to (`uloz.to`), Czech | None: it is now a private backup service (checked 2026-12) | An old link still gives the file name. |

- **MediaFireTrend.**
  `https://mediafiretrend.com/?q=<words>` lists MediaFire links from public pages, and answers a plain request (checked 2026-12).
  Each result gives the file name, the size and the page where a person shared the link.
  That page is a lead, because it can name the uploader and other files.

- **The API of Webshare.**
  Its site documents it at `https://webshare.cz/apidoc/`, and the search needs no account:

  ```bash
  curl -s -A "lost-media-toolkit" https://webshare.cz/api/search/ --data-urlencode "what=vecernicek" --data limit=50 | grep -oE '<ident>[^<]*|<name>[^<]*|<size>[^<]*'
  ```

  Add `--data category=video` (or `audio`, `images`, `docs`, `archives`) for one kind of file, and `--data offset=50` for the next results.
  Trap: a result can match only a part of your words, so read each name.

- **The Czech hosts and the law.**
  Many files there are copies with no permission of the owner, and a download can be illegal in the country of the user.
  Give the user this fact with the link, and the user decides.

- **A file that was on Uloz.to.**
  Ask for it by its exact file name in the communities of the country.
  A person who downloaded it before the search closed can still have it.

- **A found file.**
  Tell the user at once, because these hosts delete files.

## Dead file hosts

- **Zippyshare.**
  The host is dead, and the Wayback Machine excludes it.
  A list of about 3 million saved links on the Internet Archive still shows that a file existed, with its exact name.
  Search it on the page `https://predatoriwd.github.io/ArchiveTeam-Data-Finder/`, which needs scripts and loads 28 MB.
  Without a browser, get the list as text (422 MB) and search in it:

  ```bash
  curl -sL -A "lost-media-toolkit" -o files/zippyshare.txt "https://archive.org/download/ZippyShare-Compiled-Archived-Links-from-ArchiveTeam.org/zippyshare-archived-files-metadata-scraper/ZIPPYSHARE_LINKS_AND_IDs_MERGED.txt"
  grep -i "teletubbies" files/zippyshare.txt | cut -d'|' -f2
  ```

  Trap: the saved content is in closed items, so a match is evidence and a file name to search elsewhere, and not a copy.
  A link that ends with `/file.html` gives no name.

- **Another dead host.**
  Search forums and blogs for its old links.
  Take the file name from the link or the post, and search that name on the live hosts.
  The person who posted the link is a contact.

## Open web folders

- **ODCrawler.**
  `https://odcrawler.xyz/search/<words>` searches the file names in open web folders.
  The page needs scripts (checked 2026-12), so use a browser.

- **The folder above a found file.**
  Remove the file name from the address and open the folder, because a server often lists the other files.

- **Folders in the index of a search engine.**
  They have the words "index of" in their title, so add a file name or a file type that you expect:

  ```bash
  lmt search 'intitle:"index of" "nickelodeon" mp4'
  ```

## FTP servers

Universities, companies and people put files on FTP servers with an anonymous log-in, and an FTP search reads the file names.

| Search | Address | State (checked 2026-12) |
| --- | --- | --- |
| Mamont | `https://www.mmnt.ru/int/get?st=<words>` | It answers a plain request. After some requests it can stop for minutes, so send few, and try again later. |
| NAPALM FTP Indexer | `https://www.searchftps.net/` | It blocks a script and a browser, so give the user the link. |
| FileSearching | `http://www.filesearching.com/cgi-bin/s?q=<words>&t=f&w=a` | It refuses a script and a browser (HTTP 403), so give the user the link. |

- **Mamont.**
  It matches the words in the path and in the file name.
  Each result has the links "Find same size files", which finds a copy with another name, and "Search this site only".

- **The folder of a found file.**
  List it and the folders next to it, because they often hold other episodes or files of the same person:

  ```bash
  curl -s -m 30 --list-only "ftp://ftp.gnu.org/gnu/emacs/"
  ```

  Trap: many servers in the results are offline, so a server that does not answer is a dead end for that date only.
  A server that asks for a password is not open to the public, so do not try to log in.

- **The server of a company.**
  Developers, studios and distributors put builds, trailers and press pictures on their own FTP servers.
  Search forums, Usenet and old press pages for `"ftp://ftp.<company>"` or `"ftp.<company>.com"`, and keep each path and file name.
  Try the address, then look for the server in the dead FTP servers below, and search each file name everywhere.
  `lmt archive list "ftp.idsoftware.com" --match host` lists the web pages that such a host name also had.

## Dead FTP servers

The collection `ftpsites` of the Internet Archive holds copies of 974 dead FTP servers of companies, schools and universities (checked 2026-12).
You can read their file names with no download of the copy.

1. Find the server by a part of its name, and remember that some copies have only the IP address:

   ```bash
   uvx --from internetarchive ia search 'collection:ftpsites AND identifier:*sunet*'
   ```

2. List the files of the item:

   ```bash
   uvx --from internetarchive ia list ftp.sunet.se-games
   ```

3. When the list has a `.tar.txt` file, that file holds all the names.
   Get it from `https://archive.org/download/<item>/<file>`, and search in it.

4. When the item has only a `.tar` or `.zip` file, put `/` after its address.
   The Internet Archive then lists the names inside it:

   ```bash
   curl -sL -A "lost-media-toolkit" "https://archive.org/download/ftp-198.61.129.235/198.61.129.235.tar/" -o files/ftp-198.61.129.235.html
   ```

5. Get one file with its link in that list, and not the full copy, which can have many GB.

To look for a file name in many copies at one time, search the files inside disc images.
The file about the Internet Archive tells how, and that search also reads FTP images.

## Find a torrent

```bash
lmt torrent search "sintel" --json
```

The command asks The Pirate Bay, BT4G, Bitsearch, Nyaa and Filemood at the same time, and gives one row for each info hash.
Use it early, because a web search shows few torrents.

- **The words.**
  Search with the title, then with each known file name, and with fewer words after an empty list.
- **A file inside a collection.**
  Filemood reads the names of the files inside a torrent.
  This helps most for lost media, because the torrent can have the name of a collection.
  Trap: it shows only the first files that match, so get the full list with `lmt torrent info`.
- **Japanese media.**
  Nyaa has anime, music, games and live action.
  Search also with the title in Japanese script.
- **An index that refused or failed.**
  Open its `search_url` in a browser, or run the command again later with `--index <name>`.
  Record the index as "not checked", and not as a dead end.
- **Many results.**
  When `more` is true for an index, read more with `--pages 5`.
  The command reads more pages only from Bitsearch and Filemood.
  For a long list of another index, add a year, a format or a group name.
- **Results that do not fit.**
  Filemood finds a part of a word, such as "sintel" in "macosintel".
  It reads a hyphen as a space, ignores quotation marks, and can leave out a short word such as "no".
- **A tracker that these indexes do not cover.**
  Do a web search with the title or the file name and the word "torrent" or "magnet".
- **Advertisements.**
  The pages of these indexes can have harmful ones, so warn the user before you give a link.
- **The form of the torrent.**
  Use the `.torrent` file when its site gives it to a plain request, for example the one in `torrent_url`.
  The file list then does not wait for other peers.
- **Another torrent site that does not answer.**
  Record the site as "not checked" for that date.
  A site can be blocked in the country of the user.
  Do not look for another address of it, and give the user the facts.
  Do not use a mirror of unknown origin.

## Large data sets as torrents

Academic Torrents (`academictorrents.com`) holds data sets that help a search.
Its full list is one file, so search in that file and not on the site:

```bash
curl -s -A "lost-media-toolkit" https://academictorrents.com/database.xml -o files/academictorrents.xml
grep -i -A2 '<title>.*subreddit' files/academictorrents.xml
```

- **Reddit by subreddit.**
  Use it when the Reddit archive does not answer, or when you must read all of one subreddit.
  Take the newest item with "Subreddit comments/submissions" in its title.
  It has two files for each of about 40,000 subreddits: `<subreddit>_comments.zst` and `<subreddit>_submissions.zst`.
  Read a file with `zstd -dc --long=31 "<file>" | grep -i "<words>"`, which gives one JSON line for each post.
  Trap: the full item has about 4 TB, so select only the files of one subreddit, and never the full torrent.
- **Reddit by month.**
  Use it for a period after 2025-12, which is the last month of the item by subreddit (checked 2026-12-24).
  The months go up to 2026-11, and `https://github.com/ArthurHeitmann/arctic_shift/blob/master/download_links.md` lists their torrents.
  `RS_<month>.zst` has the posts, and `RC_<month>.zst` has the comments.
  Trap: a month has all of Reddit (72 GB for 2026-11), so filter the lines also by the name of the subreddit.
- **Lists of old torrents.**
  "RARBG torrent database" (394 MB) and "MagnetDB" (28 GB) hold names of torrents whose sites can be dead.
  A name with its info hash is evidence of a copy, and you can then examine the hash.
- **GeoCities.**
  "Geocities - The Torrent" (689 GB) is a full copy, so use the web archives and the mirrors first.
- **The size trap.**
  Read `<size>` of the item, in bytes, before you plan a download.

## Examine a torrent

Examine each torrent that can hold the media with `lmt torrent info`.

```bash
lmt torrent info "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --json
```

- **Is the torrent alive?**
  Only `metadata: true` for a magnet link proves that a peer shares it.
  Examine the info hash of a `.torrent` file as a magnet link too.
  Trap: a count of peers is not proof, because peers on the DHT can be crawlers with no data.
  The counts of a tracker can also be out of date.
- **The torrent comes from the Internet Archive** (`archive_item`).
  Get its files over HTTP from the item.
- **The torrent comes from a private tracker** (`private: true`).
  Only the members of the tracker get its peers, so tell the user its name and its file list.
- **The record.**
  Write each torrent that you examined into `INVESTIGATION.md`, with its info hash, its name and the result.

| Flag of a file | What to do |
| --- | --- |
| `executable` or `double extension` | Do not select it, and tell the user: a video torrent with a program, such as `episode.mp4.exe`, is often malware. |
| `archive` | It can hide a program, so do not extract it, and tell the user its name and size. A `.zst` file of a data set is only compressed text. |
| `unsafe path` | Do not select it, and tell the user. |
| `pad` | Ignore it, because it holds no media. |

## Get files from a torrent

1. Select only the files that you need.

2. With no standing approval, give the user the file list, the size and the folder in an entry of `## For the user`.
   Say that without a VPN, the internet provider can see which files the computer downloads.

3. With the approval, get the files into a new folder in `files/`.
   Put the date and the source in the name of the folder:

   ```bash
   lmt torrent get "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --files 1 --out "files/<date>-torrent-sintel" --json
   ```

- Give a higher `--max-size` only after the user approves the size, or when a standing approval covers it.

## When a torrent has no seeds

A torrent of obscure media often has one or two seeds, who are online only at some hours.
So a download can stop for days and then complete.

1. After `no_metadata`, run `lmt torrent info` again on different days and at different hours.
2. After `no_peers`, run `lmt torrent get` again with the same `--out`, on different days and at different hours.
3. Call the torrent a dead end only after attempts over at least 7 days.
   Write the info hash, the dates of the attempts and the best progress in the dead end.
   Another person can then try again later.
4. Use the torrent as evidence.
   Its name, its file list and its date show that a copy existed and what it was.
   Search the same file names on the other routes of this file.

## Usenet binaries

- **Binsearch.**
  `https://www.binsearch.info/search?q=<words>` answers a plain request (checked 2026-12), and gives the file name, the size, the group, the poster and the age.
  The links of a result list the other posts of the same group and of the same poster.
- **NZBKing** (`nzbking.com`): its search is offline (HTTP 503, checked 2026-12).
  Its notice says that it does not permit scripts, and that a return needs a subscription.
- **The download.**
  It needs a paid Usenet provider, and a full search needs a paid indexer, so the user decides.
  Trap: many old binary posts are spam or malware, so tell the user this risk with the cost.

## Routes for the user

The toolkit has no client for these networks.
Do not install or run such a program, because it shares files from the computer, and the user decides that.
Give the user each route that matches the media, with the facts below.

- **SoulSeek** (`slsknet.org`), a network of music collectors with a desktop client.
  Use it for obscure and deleted songs, albums, film music and music videos.
  Use it also to get a full song after its title is known.
  Tell the user to search the artist, the title and the file name.
  Then the user opens the full shared folder of each person who has one track.
  That folder can hold all the tracks of the same source.
  Trap: a person shows only while online, so search again at other hours.
- **eD2K** (the eMule client, `emule-project.com`) and **Gnutella** (the Shareaza client, `shareaza.sourceforge.net`), older networks with a search in the client.
  Files on eD2K can stay available for a long time.
  Trap: a search finds only the files of peers that are online, so search again at other times.
- **Private trackers**, such as MySpleen, TV Vault and Cinemageddon, for obscure transfers of film, TV and VHS.
  Membership needs an invitation and usually a share ratio, so ask if the user or a contact is a member.
- **An old ZIP file with a lost password.**
  The program bkcrack (`https://github.com/kimci86/bkcrack`) can open it when the ZIP has the old encryption ZipCrypto.
  `bkcrack -L <file>.zip` lists the files in the ZIP and their encryption.
  It needs at least 12 known bytes of one file inside, and 8 of them must be together.
  They can be the start of a file that you have from another place.
  The user runs it, and only for a file that the user can lawfully open.
  Trap: it cannot open a ZIP with AES encryption.

## Traps

- **A free file site that asks for card details** is usually a scam, so tell the user.
- **"Direct Download" on a torrent site** is usually an advertisement for a scam or for malware.
  Use only the magnet link or the `.torrent` file.
- **Adult advertisements** are common on torrent sites and file hosts, so tell the user before you give such a link.
- **A host that asks you to install a program** before a download usually gives malware.
- **A correct name with other content.**
  Examine the file with a media tool before you call it a find.
  Do not open it with another program.
  Look for a second copy with the same size.
