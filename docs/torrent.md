# The torrent commands

`lmt torrent search`, `lmt torrent info` and `lmt torrent get` are commands of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the three torrent commands work.

## The commands

`commands/torrent.py` holds the options and the results of the three commands, and `commands/torrent_text.py` holds the plain text of the search.
`services/torrent_indexes.py` and `services/torrent_rows.py` hold the search, as the section "The search" tells.
`services/torrent.py` holds the jobs of `info` and `get`: the checks before a download, the attempts, the lock and the end of a download.
`client/bittorrent.py` holds each call to libtorrent.
`models/torrent_files.py` holds the file list, the flags and the sizes, with no libtorrent.

- `libtorrent` comes from the extra `torrent`.
  `bittorrent.py` imports it at the top of the module in a `try` block and keeps the `ImportError` in `LOAD_ERROR`, so each other command works in the base install.
- With no libtorrent, `info` and `get` stop with exit code 3, and the code `extra_missing` gives the start command with the extra.
  The code `libtorrent_not_loaded` is for a library that does not load on the platform, for example when `MSVCP140.dll` is missing on Windows.
  The wheel does not hold this file, so the remedy on Windows is the install of the Microsoft Visual C++ Redistributable.
- `load_torrent_file` reads a `.torrent` file, and `parse_magnet_uri` reads a magnet.
  A path with no file gives `no_file`, and another source gives `invalid_source`, each with exit code 2.
- The libtorrent wheels need macOS 15 or later, so uv cannot install the extra on an older macOS.
  There is no wheel for Windows on an ARM processor.
- The session listens on a port that is free for TCP and for UDP, which `ports.free_port` finds, so two runs do not collide.
  With port 0, the system looks only at TCP.
  When the number is not free for UDP, libtorrent listens on no port and asks no tracker.
  The command would then wait for its full time.
  Windows gives the TCP ports one after the other, and it can reserve adjacent blocks of ports for UDP.
  So `ports.free_port` tries up to 16,384 ports, which is the number of ports that Windows gives by default.
  It stops at once when the system has no TCP port to give.
  A computer with no free port gives `no_free_port` with exit code 3.
  The DHT has fixed bootstrap nodes, because an empty DHT gives no metadata for a magnet with no tracker.
  The settings `enable_lsd`, `enable_upnp` and `enable_natpmp` are off, so the session does not announce itself on the local network or open a port on the router.
- The session asks one tracker at a time, which is the default of libtorrent.
  The settings `announce_to_all_trackers` and `announce_to_all_tiers` ask all trackers, and they stay off.
  In 74 runs with five torrents that have few seeds, they gave more known addresses.
  They gave no clear gain in the connected peers, in the time to the first peer or in the metadata of a magnet with one seed.

`lmt torrent info <FILE.torrent|MAGNET> [--timeout 1:30]`:

- The torrent has the flag `upload_mode`, so no content arrives, and its folder is a temporary folder.
  The session gets no web seed, because a web seed gives only content.
  The field `downloaded` gives the bytes of content, which is 0.
  The setting `unchoke_slots_limit` stays at its default, because 0 makes the metadata slow.
- A magnet waits for its metadata until the time limit.
  With no metadata, the command stops with `no_metadata` and exit code 4, and the result holds what the magnet gives.
  A dead magnet gives only this time-out, and spy peers on the DHT look like life, so only metadata is proof.
- The scrape asks each tracker for its seeds and leechers, for up to 10 s.
  A tracker gives one answer for each local address, so only a reply ends the wait, and a failure stays in the result as `error`.
- When a tracker or a web seed is on `archive.org`, the result names the item in `archive_item`, and the text tells the agent to get the files over HTTP.
  There is no scrape, because a scrape of such a torrent says "dead", and its direct web seeds are stale.
  A `.torrent` file of the Internet Archive needs no swarm.
- The result has `name`, `infohash` (version 1, or the first 20 bytes of the version 2 hash), `metadata`, `private`, `total_size`, `files`, `trackers`, `web_seeds`, `scrape`, `archive_item` and `downloaded`.
  Each row of `scrape` has `seeders` and `leechers`, as in `lmt torrent search`.
  Each file has `index` (from 0, as in libtorrent), `path` (with `/` on each system, and where libtorrent changes each `..` to `_`), `size` and `flag`.
- `flag` is `pad`, `unsafe path` (absolute, or with `..`), `double extension` (for example `x.mp4.exe`, but not `Setup 1.2.exe`), `executable` (`.exe`, `.scr`, `.bat`, `.lnk`, `.js`, `.cmd`, `.com`, `.msi`, `.ps1`, `.vbs`), `archive` (`.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.tgz`, `.bz2`, `.xz`, `.zst`, `.cab`) or null.

`lmt torrent get <FILE.torrent|MAGNET> --files 0,2 --out DIR [--idle-timeout 10:00] [--max-size 10GB]`:

- `DIR` is a new folder, or the folder of an earlier attempt for the same torrent.
  A folder with other files gives `folder_exists`.
- The command checks the selection before the download.
  An index that is not in the list, a pad file, or a file with the flag `unsafe path` gives `invalid_index`.
  A torrent of the Internet Archive gives `use_http` with the HTTP URL of each selected file, because its web seeds stop a download of selected files at 96 to 98%.
  More than `--max-size` gives `too_large`.
  Each of these has exit code 2.
  A `.torrent` file gets the check before the swarm, and a magnet after its metadata.
- A magnet gets its metadata for up to the time of `--idle-timeout`, in a torrent with the flag `upload_mode` and a temporary folder, because libtorrent makes each empty file when the metadata arrives.
  That torrent gets no web seed also.
  The command then removes that torrent, or stops with `session_stuck` and exit code 4 when libtorrent does not confirm the removal in 10 s.
  The download is a new torrent with the file priorities from the start.
  A seed closes the connection to a peer that wants no data, so `upload_mode` and `default_dont_download` cannot stay during the download.
- A lock in the state folder lets one `get` run for each torrent, and a second run gives `torrent_busy` with exit code 2.
- After the check, the command writes `.lmt-torrent.json` in `DIR` with the infohash, the indexes and the date of each attempt, so that the agent calls a torrent dead only after attempts over 7 days.
  A `DIR` that cannot be written, or a disk error during the download, gives `not_writable` with exit code 2, also when the last piece is complete in memory and the write of it fails.
- When no byte arrives in the time of `--idle-timeout`, the command saves the resume data in `.lmt-torrent.resume` and stops with `no_peers` and exit code 4.
  It counts bytes and not pieces, because one large piece can take longer than the idle time.
  A magnet with no metadata stops with `no_metadata`, and Ctrl-C and SIGTERM also save the resume data.
  On Windows, a harness ends a process with no signal, so only Ctrl-C saves the resume data there.
  The next attempt with the same `DIR` uses the resume data, and it ignores a damaged file.
- At completion, the command writes the disk cache to the files, then removes the torrent with no resume data, so it does not seed.
  Then it removes the executable bits of each downloaded file, because libtorrent sets them for a file that the torrent marks as executable.
  It deletes the `.parts` file, which holds the bytes of the edge pieces of the other files, and the resume file.
  It never runs or extracts a file.
- `info` and `get` announce to the trackers and the DHT, so other peers can see the IP address, and during a download the client also uploads.
  A progress line goes to stderr each 10 s.
- The result has `path` (the folder), `files` (`index`, `path`, `size`, `done`), `progress`, `complete`, `attempts` and `stopped_reason` (`complete`, `no_peers` or `no_metadata`), and the envelope `files` give the absolute paths.

## The search

`lmt torrent search WORDS [--index NAME[,NAME...]] [--pages N]` asks each torrent index at the same time, and joins the rows by info hash.
It works in the base install with no libtorrent.
It sends nothing to a swarm, so no peer sees the IP address of the user.
`services/torrent_indexes.py` holds the table of the indexes, the questions, the join and the check of `lmt doctor`.
`services/torrent_rows.py` holds one reader for the answer of each index.

| Index | Address | Form | Trap |
| --- | --- | --- | --- |
| `piratebay` | `https://apibay.org/q.php?q=<words>&cat=0` | JSON, up to 100 rows | With no result it gives one false row, with the ID 0 and a hash of zeros |
| `bt4g` | `https://bt4gprx.com/search?q=<words>&page=rss` | RSS with a magnet, 15 rows | It gives no seeds, and the size is a text in the description. `&p=2` gives the same rows |
| `bitsearch` | `https://bitsearch.eu/search?q=<words>` | HTML with a magnet, 20 rows | Each result has two equal magnet links. The date is month, day, year. `&page=2` gives the next page |
| `nyaa` | `https://nyaa.si/?page=rss&q=<words>` | RSS with a hash, up to 75 rows | Japanese media. `&p=2` gives the same rows |
| `filemood` | `https://filemood.com/result?q=<words>` | HTML, 20 rows | It searches the names of the files inside a torrent. The hash is the end of the address of the page. It redirects a query with a hyphen or a quotation mark to one with only the words, and it left out the word "no". `&f=20` gives the next page |

- **The pages.**
  `--pages` is 1 to 10, with 1 as the default, and it changes only Bitsearch and Filemood.
  Each of the two gives 20 torrents on a full page, and the text of the page gives the number of results.
  The command calculates the last page from this number, because a page after the last one has another form.
  `total` gives the number of results, and `more` tells if the index has pages that the command did not read.
  They are null for the other indexes, which do not give the number.
  Bitsearch gives at most 20 pages, also when its number is larger.
  Filemood says "about", and a common word gives a round number such as 5,000.
  `count` has each torrent of an index one time, because a list can change between two requests.
  When page 2 or later fails, the rows of the earlier pages stay, the state is `ok`, and `reason` and a warning tell the failure.
- **The size.**
  The Pirate Bay gives bytes.
  BT4G, Bitsearch and Nyaa count in units of 1,024, also when they write MB, and Filemood counts in units of 1,000.
  A row takes the size with the most exact last digit.
- **Different values.**
  The row takes the highest count of seeds and of leechers, and the oldest date.
  The name, the number of files and the address of the `.torrent` file come from the first index that has them.
  A value that no index gives is null.
- **The date** is the day when an index got the torrent.
- **The order.**
  The first row of each index comes first, then the second ones, because stdout shows only five rows of a long list.
  The order does not use the seeds: BT4G gives none, and a count of seeds is no proof.
- **`torrent_url`** comes from Nyaa and from Bitsearch, and the two give the file to a plain request.
- **`matched_files`** has at most five names, because the page of Filemood shows no more for one torrent.
- **`magnet`** has the hash, the name and each tracker that the indexes gave.
  Plain text shows the hash, and its last line gives the short form of a magnet link.
- **The state of an index** is `ok`, `empty`, `refused` or `failed`.
  A page with another form is `failed` and not `empty`, because an agent would otherwise record a false dead end.
  So a reader of HTML looks for the text that gives the number of results.
  A warning names each index that refused or failed with its `search_url`, the search page for a browser.
- **The errors.**
  An index that fails does not stop the others.
  `indexes_failed` with exit code 4 means that no index answered, and its partial result has `indexes`.
  `unknown_index` has exit code 2 and gives the names.
  A rate limit of each index also gives `indexes_failed`, because the next step is to open the search pages in a browser.
  A certificate that is not trusted is a failure of one index, because one site can have a wrong certificate.
  When each index has it, the command stops with `certificate_not_trusted` and its next step.
  A dead proxy at the first page stops the command, because each index has the same cause.
- **The pace.**
  Each host gets one request in 5 s and one retry, as `docs/http.md` tells.
  Filemood gives 429 at some second requests, with `Retry-After: 0`.
  The same request got its answer 7 s later in most tests, so the retry waits 7 s.
  In one test, the retry got a 429 too, and the index is then `refused`.
- **RSS** goes through `defusedxml`, because the XML comes from an unknown site.
- **Knaben** is not in the list.
  Its interface `https://api.knaben.org/v2/search` gave only rows of The Pirate Bay, Nyaa and YTS for two free films, and none of Rutracker or 1337x.

## The tests

- The torrent tests use the local swarm of `tests/toolkit/swarm.py`: a seeder and an HTTP tracker on 127.0.0.1, with no DHT, so they use no network.
  The fixture `local_network` gives the settings of `swarm.local_settings`, with a free port on 127.0.0.1, to each `lt.session` of the toolkit.
  A torrent test replaces only libtorrent, its import, the clock, or the name of the platform, and not a function of the toolkit.
  For example, a subclass of `lt.session` gives an alert late and moves the clock past the wait, or sends SIGTERM during the download.
  The live tests use the free film Sintel of the Blender Foundation.
- The stub file of libtorrent declares its classes with a metaclass that ty does not accept.
  Thus ty refuses each property of `torrent_status`, `info_hash_t` and `stats_metric`, and the toolkit uses methods in their place, for example `torrent_file()` and `file_progress()`.
