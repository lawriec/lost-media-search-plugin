# File hosts and torrents

This file tells how to find media on a file host, in an open web folder, on an FTP server, on Usenet or on a peer-to-peer network.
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
  Search with short words, underscores, dots, the year, a channel code, "rip", "VHS" or "TVrip", and with a part of the title.
- **The language of the country of origin.**
  Search the hosts and the trackers of that country, with the local title.
  Write the title also with no accents, as in `vecernicek` for "Večerníček".
- **A known file name.**
  Search the exact name on the other hosts, on the FTP servers and on the torrent sites, because people put one file in many places.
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
| Přehraj.to (`prehraj.to`), Czech and Slovak | `https://prehraj.to/hledej/<words>` | The page gives a script no results (checked 2026-12), so give the user the link. With no account, a video plays for 5 minutes only. |
| Chomikuj (`chomikuj.pl`), Polish | By file name, with a free account that the user makes | Each download costs paid credits, and many files are scams, so tell the user both facts. |
| Uloz.to (`uloz.to`), Czech | None: it is now a private backup service (checked 2026-12) | An old link still gives the file name. |

- **MediaFireTrend.**
  `https://mediafiretrend.com/?q=<words>` lists MediaFire links from public pages, and answers a plain request (checked 2026-12).
  Each result gives the file name, the size and the page where a person shared the link.
  That page is a lead, because it can name the uploader and other files.

- **The API of Webshare.**
  Its site documents it at `https://webshare.cz/apidoc/`, and the search needs no account:

  ```bash
  curl -s -A "lost-media-toolkit" https://webshare.cz/api/search/ --data-urlencode "what=vecernicek" --data limit=50 | grep -o '<ident>[^<]*\|<name>[^<]*\|<size>[^<]*'
  ```

  Add `--data category=video` (or `audio`, `images`, `docs`, `archives`) for one kind of file, and `--data offset=50` for the next results.
  Trap: a result can match only a part of your words, so read each name.

- **The Czech hosts and the law.**
  Many files there are copies with no permission of the owner, and a download can be illegal in the country of the user.
  Give the user this fact with the link, and the user decides.

- **A file that was on Uloz.to.**
  Ask for it by its exact file name in the communities of the country, because a person who downloaded it before the search closed can still have it.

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
  Search forums and blogs for its old links, take the file name from the link or the post, and search that name on the live hosts.
  The person who posted the link is a contact.

## Open web folders

- **ODCrawler.**
  `https://odcrawler.xyz/search/<words>` searches the file names in open web folders.
  The page needs scripts (checked 2026-12), so use the browser of the harness, or give the link to the user.
- **The folder above a found file.**
  Remove the file name from the address and open the folder, because a server often lists the other files.
- **The web search.**
  Open folders have the words "index of" in their title, so search these words with the file name.

## FTP servers

Universities, companies and people put files on FTP servers with an anonymous login, and an FTP search reads the file names.

| Search | Address | State (checked 2026-12) |
| --- | --- | --- |
| Mamont | `https://www.mmnt.ru/int/get?st=<words>` | It answers a plain request. After some requests it can stop for minutes, so send few, and try again later. |
| NAPALM FTP Indexer | `https://www.searchftps.net/` | It refuses a script with a Cloudflare challenge, so give the user the link. |
| FileSearching | `http://www.filesearching.com/cgi-bin/s?q=<words>&t=f&w=a` | It refuses a script (HTTP 403), so give the user the link. |

- **Mamont.**
  It matches the words in the path and in the file name.
  Each result has the links "Find same size files", which finds a copy with another name, and "Search this site only".

- **The folder of a found file.**
  List it and the folders next to it, because they often hold other episodes or files of the same person:

  ```bash
  curl -s -m 30 --list-only "ftp://ftp.gnu.org/gnu/emacs/"
  ```

  `curl --help all` gives each option.
  Trap: many servers in the results are offline, so a server that does not answer is a dead end for that date only.
  A server that asks for a password is not open to the public, so do not try to log in.

- **The server of a company.**
  Developers, studios and distributors put builds, trailers and press pictures on their own FTP servers.
  Search forums, Usenet and old press pages for `"ftp://ftp.<company>"` or `"ftp.<company>.com"`, and keep each path and file name.
  Try the address, then look for the server in the dead FTP servers below, and search each file name everywhere.
  `lmt wayback "ftp.idsoftware.com" --match host` lists the web pages that such a host name also had.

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

3. When the list has a `.tar.txt` file, it holds all the names, so get it from `https://archive.org/download/<item>/<file>` and search in it.

4. When the item has only a `.tar` or `.zip` file, put `/` after its address, and the Internet Archive lists the names inside it:

   ```bash
   curl -sL -A "lost-media-toolkit" "https://archive.org/download/ftp-198.61.129.235/198.61.129.235.tar/" -o files/ftp-198.61.129.235.html
   ```

5. Get one file with its link in that list, and not the full copy, which can have many GB.

- `uvx --from internetarchive ia <command> --help` gives the options of each `ia` command.
- To search many copies at one time, search the file name in the disc images of the Internet Archive, because that search also reads FTP images.

## Find a torrent

The default route is a web search with the title or the file name and the word "torrent" or "magnet".
Then use `lmt search '<title>' --category files`, which asks torrent indexes.

- **Filemood** (`filemood.com`) searches the names of the files inside a torrent.
  This helps most for lost media, because the torrent can have the name of a collection.
  `https://filemood.com/result?q=<words>` answers a plain request (checked 2026-12), and the address of each result ends with the info hash.
  Trap: it can also answer with a challenge page or HTTP 429, and then give the user the link.

- **BT4G** (`bt4gprx.com`) collects names and sizes from the DHT, so it shows torrents that no tracker site lists.
  It refuses a script with a Cloudflare challenge (checked 2026-12), so give the user the link `https://bt4gprx.com/search?q=<words>`.

- **Nyaa** (`nyaa.si`) is a public tracker for Japanese anime, music, games and live action.
  Wait 5 s between requests.
  Its RSS search answers a plain request (checked 2026-12):

  ```bash
  curl -sG -A "lost-media-toolkit" "https://nyaa.si/" --data-urlencode "page=rss" --data-urlencode "q=sintel"
  ```

  Each result gives the seeds, the info hash and, in its `link`, the address of the `.torrent` file.

- **The form of the torrent.**
  Give the toolkit a hash alone as a magnet link: `magnet:?xt=urn:btih:<info hash>`.
  Use the `.torrent` file when its site gives it to a plain request, because the file list then does not wait for other peers.

- **A site that does not answer.**
  Record a dead end for that date, because a site can be blocked in the country of the user.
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
  Read a file with `zstd -dc --long=31 <file> | grep -i "<words>"`, which gives one JSON line for each post.
  Trap: the full item has about 4 TB, so select only the files of one subreddit, and never the full torrent.
- **Lists of old torrents.**
  "RARBG torrent database" (394 MB) and "MagnetDB" (28 GB) hold names of torrents whose sites can be dead.
  A name with its info hash is evidence of a copy, and you can then examine the hash.
- **GeoCities.**
  "Geocities - The Torrent" (689 GB) is a full copy, so use the web archives and the mirrors first.
- **The size trap.**
  Read `<size>` of the item, in bytes, before you plan a download, and tell the user the size of the selected files.

## Examine a torrent

Examine each torrent that can hold the media with `lmt torrent info`.
It downloads no content, but it joins the swarm, so other peers see the IP address of the user.

```bash
lmt torrent info "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --json
```

- **Is the torrent alive?**
  Only `metadata: true` for a magnet link proves that a peer shares it.
  For a `.torrent` file it is always true, so examine the info hash as a magnet link too.
  Trap: a count of peers is not proof, because peers on the DHT can be crawlers with no data, and the counts of a tracker can be out of date.
- **The torrent comes from the Internet Archive** (`archive_item`).
  Get its files over HTTP from the item.
- **The torrent comes from a private tracker** (`private: true`).
  Only the members of the tracker get its peers, so tell the user its name and its file list.
- **The log.**
  Write each torrent in the search log, with its info hash, its name and the result.

| Flag of a file | What to do |
| --- | --- |
| `executable` or `double extension` | Do not select it, and tell the user: a video torrent with a program, such as `episode.mp4.exe`, is often malware. |
| `archive` | It can hide a program, so do not extract it, and tell the user its name and size. A `.zst` file of a data set is only compressed text. |
| `unsafe path` | Do not select it, and tell the user. |
| `pad` | Ignore it, because it holds no media. |

## Get files from a torrent

1. Select only the files that you need.

2. Give the user their names, their size and the folder, and tell the user that the internet provider can see which files the computer downloads.

3. When the user agrees, get the files into a new folder in `files/`, with the date and the source in its name:

   ```bash
   lmt torrent get "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --files 1 --dest files/20261221-torrent-sintel --json
   ```

- Give a higher `--max-size` only after the user approves the size.

## When a torrent has no seeds

A torrent of rare media often has one or two seeds, who are online only at some hours, so a download can stop for days and then complete.

1. After `no_metadata`, run `lmt torrent info` again on different days and at different hours.
2. After `no_peers`, run `lmt torrent get` again with the same `--dest`, on different days and at different hours.
3. Call the torrent a dead end only after attempts over at least 7 days.
   Write the info hash, the dates of the attempts and the best progress in the dead end, so that another person can try again later.
4. Use the torrent as evidence: its name, its file list and its date show that a copy existed and what it was.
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
  Use it for rare and deleted songs, albums, film music and music videos, also to get a full song after its title is known.
  Tell the user to search the artist, the title and the file name, and then to open the full shared folder of each person who has one track.
  That folder can hold all the tracks of the same source.
  Trap: a person shows only while online, so search again at other hours.
- **eD2K** (the eMule client, `emule-project.com`) and **Gnutella** (the Shareaza client, `shareaza.sourceforge.net`), older networks with a search in the client.
  Files on eD2K can stay available for a long time.
  Trap: a search finds only the files of peers that are online, so search again at other times.
- **Private trackers**, such as MySpleen, TV Vault and Cinemageddon, for rare transfers of film, TV and VHS.
  Membership needs an invitation and usually a share ratio, so ask if the user or a contact is a member.
- **An old ZIP file with a lost password.**
  The program bkcrack (`https://github.com/kimci86/bkcrack`) can open it when the ZIP has the old encryption ZipCrypto.
  `bkcrack -L <file>.zip` lists the files in the ZIP and their encryption.
  It needs at least 12 known bytes of one file inside, and 8 of them must be together, such as the start of a file that you have from another place.
  The user runs it, and only for a file that the user can lawfully open.
  Trap: it cannot open a ZIP with AES encryption.

## Traps

- **"Direct Download" on a torrent site** is usually an advertisement for a scam or for malware.
  Use only the magnet link or the `.torrent` file.
- **Adult advertisements** are common on torrent sites and file hosts, so tell the user before you give such a link.
- **A host that asks you to install a program** before a download usually gives malware.
- **A correct name with other content.**
  Examine the file with a media tool before you call it a find, and do not open it with another program.
  Look for a second copy with the same size.
