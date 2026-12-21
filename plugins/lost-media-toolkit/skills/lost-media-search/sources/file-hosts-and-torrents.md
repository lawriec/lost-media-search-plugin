# File hosts and torrents

This file tells where media can still be on a file host, an FTP server or a peer-to-peer network.
It also tells how to examine and get a torrent safely.

- Why these places
- File hosts
- FTP servers
- Find a torrent
- Examine a torrent
- Get files from a torrent
- When a torrent has no seeds
- Routes for the user
- Traps

## Why these places

People who shared files from 2002 to about 2010 often used file hosts and peer-to-peer networks.
A file in these places has a file name and often no title, and a web search does not show it.
So a file can stay on a host for years while the community calls the media lost.

- *O Parádivé Sally* (Clockman) was on the Czech file host Uloz.to from 2014, while many people searched for it.
  The found episodes of *Slniečko* also came from Uloz.to.
- Search the file hosts and the trackers of the country of origin, in its language.
  The people who recorded the media usually shared it there.
- Search with the words of a file name too: short words, underscores, dots, the year, a channel code, "rip", "VHS" or "TVrip".
  A file name seldom has the full title.

## File hosts

Most file hosts have no public search.
The default route is the built-in web search.
Find a link that a person shared on a forum, a blog or a social post.
Search for the title or the file name together with the host name, for example `"mega.nz" "<title>"` or `site:drive.google.com "<title>"`.

| Host | What to know |
| --- | --- |
| MEGA (`mega.nz`) | No search, because the files are encrypted. Shared links often stay online for years. |
| MediaFire (`mediafire.com`) | No search of its own. MediaFire can delete the files of a free account that its owner stopped using, so old links often fail (checked 2026-12). |
| 4shared (`4shared.com`) | It has a search by file name. The search runs in a script of the page, so a plain read gives no results (checked 2026-12). Use the browser of the harness, when it has one, or give the link to the user. Most results are of low quality, and a good result is usually on the first page. |
| Uloz.to (`uloz.to`) | It is a private backup service, with no public search and no public links (checked 2026-12). An old link shows only that the file is private. |
| Chomikuj (`chomikuj.pl`) | A Polish host with a search by file name. The search needs a free account, which the user makes, and each download costs paid transfer credits (checked 2026-12). |

- Tell the user about a found file at once, because these hosts delete files.
  Before a large download, give its size.
  4shared deletes a free account and all its files when the owner does not log in for 180 days (its terms, checked 2026-12).
- An old Uloz.to link still gives the file name.
  Search that name on the other hosts, on FTP servers and on the torrent sites.
- MediaFireTrend collects MediaFire links from public pages.
  Its `robots.txt` disallows its search for automated readers (checked 2026-12), so give the user the search link: `https://mediafiretrend.com/?q=<words>`.
  Each result gives the file name, the size and the page where a person shared the link.
  That page is a lead, because it can name the uploader and other files.
- Chomikuj is a paid route, so the user decides.
  Many files on Chomikuj are scams, so tell the user this before the user pays.

## FTP servers

Many universities, companies and people put files on FTP servers, and some servers allow an anonymous login.
An FTP search engine reads the file names on these servers.

Mamont is the largest FTP search (checked 2026-12).
It matches the words in the path and in the file name, not in the content.
Its `robots.txt` disallows its search for automated readers (checked 2026-12), so give the user the search link: `https://www.mmnt.ru/int/get?st=<words>`.
NAPALM FTP Indexer (`searchftps.net`) refuses automated readers with a Cloudflare challenge (HTTP 403, checked 2026-12), so give the user the link of its search too.

When the user gives you the address of a found file, list its folder.
The files around it are often related, such as other episodes of the same programme:

```bash
curl -s -m 30 --list-only "ftp://ftp.gnu.org/gnu/emacs/"
```

- When the host also has a website, read its `robots.txt` first.
  When it disallows automated readers, give the user the link, because the owner does not want automated reading.
- Many servers in the results are offline.
  The time limit `-m 30` stops the wait, and a server that does not answer is a dead end for that date only.
- With no user name, curl logs in as the anonymous user.
  A server that asks for a password is not open to the public, so do not try to log in.

## Find a torrent

The default route is the built-in web search with the title or the file name and the word "torrent" or "magnet".

- BT4G (`bt4gprx.com`) collects the names and sizes of torrents from the DHT, so it shows torrents that no tracker site lists.
  It refuses automated readers with a Cloudflare challenge (checked 2026-12), so give the user the link of the search.
- Nyaa (`nyaa.si`) is a public tracker for Japanese anime, music, games and live action.
  Its RSS search works with a plain request, and it gives the seeds and the info hash of each torrent (checked 2026-12).
  Its `robots.txt` asks for 5 s between requests and disallows the `/download/` links, so make a magnet link from the info hash:

```bash
curl -sG -A "generic-research-client/1.0" "https://nyaa.si/" --data-urlencode "page=rss" --data-urlencode "q=sintel"
```

- Filemood (`filemood.com`) searches by the names of the files inside a torrent, and not only by the name of the torrent.
  This helps most for lost media, because a lost file often has a file name and no title.
  It refuses automated readers with a challenge page and HTTP 429 (checked 2026-12), so give the user the link.
- When a site does not answer, record a dead end for that date.
  A site can be blocked in the country of the user, so do not look for another address of it, and give the user the facts.
  Do not use a mirror of unknown origin.
- A torrent comes in three forms: a `.torrent` file, a magnet link, or an info hash alone.
  Give the toolkit a hash alone as a magnet link: `magnet:?xt=urn:btih:<info hash>`.
  A `.torrent` file starts faster, because the client does not wait for the metadata from other peers.
  Use a `.torrent` file only when its site allows automated readers to get it.

## Examine a torrent

Before the first torrent command of an investigation, tell the user one time that other peers can see the IP address of the user.
Then examine each torrent that can hold the media with `lmt torrent info`.
It gets the file list and asks the trackers for the count of seeds, and it downloads no content:

```bash
lmt torrent info "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --json
```

- Each file has an `index` (from 0), a `path`, a `size` and a `flag`.
  Without `--json`, the command gives the same list as text, which you can give to the user.
  A long list goes to a file in `files/`, and the output gives its path.
- `metadata: true` is the only proof that peers share the torrent.
  A dead magnet gives no error of its own: the command waits 90 s, then stops with `no_metadata` and exit code 4.
- Peers on the DHT can be crawlers that hold no data, so a count of peers is not proof that the torrent has data.
  The `scrape` counts of the trackers are advice only, because a tracker can be out of date, or not answer.
- `private: true` means that the torrent comes from a private tracker.
  Its peers come only through that tracker, which gives them only to its members.
- When the result names an `archive_item`, the torrent comes from the Internet Archive.
  Get its files over HTTP, as the result tells.
- The command joins the swarm to get the metadata, so other peers see the IP address, but no content goes in or out.
- Write each torrent that you examine in the search log, with its info hash, its name and the result.

## Get files from a torrent

Before a download, give the user the file list, the indexes that you selected, their size and the folder.
Select only the files that you need, because a full torrent can be large and can hold harmful files.
When the user agrees, get the files into a new folder in `files/`:

```bash
lmt torrent get "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel" --files 1 --dest files/20261221-torrent-sintel --json
```

- `--dest` is a new folder, or the folder of an earlier attempt for the same torrent.
  Give the folder a name with the date and the source, as the toolkit names its files.
- The limit is 10 GB.
  A larger selection stops with `too_large` before the download, and a higher `--max-size` needs the user's approval of the size.
- In the question before the download, also tell the user that the internet provider can see which files the computer downloads.
- When no data arrives for 600 s, the command saves its state, and stops with `no_peers` and exit code 4.
  The same line with the same `--dest` continues the download later.

## When a torrent has no seeds

A torrent of rare media often has one or two seeds, who are online only at some hours.
A download can stay at one percentage for days, and then complete.
So wait at least 7 days before you call a torrent a dead end.

1. When `lmt torrent info` gives `no_metadata`, run it again on different days and at different hours.
   It downloads no content, so it needs no approval.
   Write each attempt in the search log.
2. When a download stops with `no_peers`, run `lmt torrent get` again with the same `--dest`, on different days and at different hours.
   Seeds in other time zones come online at other times.
   The file `.lmt-torrent.json` in the folder keeps the date of each attempt, and the search log gets each attempt too.
3. Call the torrent a dead end only after attempts over at least 7 days.
   Write the info hash, the dates of the attempts and the best progress in the dead end.
   Then another person can try again later.
4. A torrent with no seeds is still evidence: its name, its file list and its date show that a copy existed and what it was.
   Look for the same file names with the other routes above.

## Routes for the user

The toolkit has no client for these networks.
Do not install or run such a program, because it shares files from the computer, and the user decides that.
Give the user each route that matches the media, with the facts below.
Each one is the user's decision.

- **SoulSeek** (`slsknet.org`) is a peer-to-peer network of music collectors, with a desktop client from its site (checked 2026-12).
  It is useful for rare and deleted songs, albums and music videos.
  Each user shares a personal collection and can have the only copy.
  The user can browse the full shared folder of a peer, so one find can lead to other tracks of the same source.
- **eD2K** (the eMule client, `emule-project.com`) and **Gnutella** (the Shareaza client) are older networks with a search in the client.
  Files on eD2K can stay available for a long time.
  A search finds only the files of peers that are online at that time, so tell the user to search again at other times.
- **Usenet binaries** are files that people posted to Usenet groups.
  The free search NZBKing gives HTTP 503 (checked 2026-12).
  A full search and the download need a paid indexer and a paid Usenet provider.
  Most old binary posts that a free search shows are spam or malware, so tell the user this risk with the cost.
- **Private trackers**, such as MySpleen, TV Vault and Cinemageddon, hold rare transfers of film, TV and VHS.
  Membership needs an invitation and usually a share ratio, so you cannot join (checked 2026-12).
  Tell the user that such a tracker can hold the media.

## Traps

- On a torrent site, a button such as "Direct Download" next to the torrent is usually an advertisement for a scam or for malware.
  Use only the magnet link or the `.torrent` file.
- The advertisements on torrent sites and file hosts can show adult content.
  Tell the user before you give such a link.
- A file host that asks you to install a program before a download usually gives malware.
- A file on a host or a torrent can have the correct name and other content.
  Examine it with a media tool before you call it a find, and do not open it with another program.
  Look for a second copy with the same size.
- In the result of `lmt torrent info`, the flag `executable` or `double extension` marks a program, for example `episode.mp4.exe`.
  A torrent of a video that holds a program is often malware, so do not select the program, and tell the user.
- The flag `archive` marks an archive, such as a `.zip`, `.rar` or `.7z` file.
  An archive can hide a program, so do not extract it, and tell the user its name and size.
- The flag `unsafe path` marks a path that points outside the folder, so do not select it, and tell the user.
- A file with the flag `pad` holds no media, so do not select it.
