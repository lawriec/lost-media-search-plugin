# The torrent commands

`lmt torrent info` and `lmt torrent get` are commands of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the two torrent commands work.

## The commands

`commands/torrent.py` holds the options and the results of the two commands.
`services/torrent.py` holds the jobs: the checks before a download, the attempts, the lock and the end of a download.
`client/bittorrent.py` holds each call to libtorrent.
`models/torrent_files.py` holds the file list, the flags and the sizes, with no libtorrent.

- `libtorrent` comes from the extra `torrent`.
  `bittorrent.py` imports it at the top of the module in a `try` block and keeps the `ImportError` in `LOAD_ERROR`, so each other command works in the base install.
- With no libtorrent, a torrent command stops with exit code 3, and the code `extra_missing` gives the start command with the extra.
  The code `libtorrent_not_loaded` is for a library that does not load on the platform, for example when `MSVCP140.dll` is missing on Windows.
  The wheel does not hold this file, so the remedy on Windows is the install of the Microsoft Visual C++ Redistributable.
- `load_torrent_file` reads a `.torrent` file, and `parse_magnet_uri` reads a magnet.
  Another source gives `invalid_source` with exit code 2.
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

`lmt torrent info <FILE.torrent|MAGNET> [--timeout 90]`:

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
  Each file has `index` (from 0, as in libtorrent), `path` (with `/` on each system, and where libtorrent changes each `..` to `_`), `size` and `flag`.
- `flag` is `pad`, `unsafe path` (absolute, or with `..`), `double extension` (for example `x.mp4.exe`, but not `Setup 1.2.exe`), `executable` (`.exe`, `.scr`, `.bat`, `.lnk`, `.js`, `.cmd`, `.com`, `.msi`, `.ps1`, `.vbs`), `archive` (`.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.tgz`, `.bz2`, `.xz`, `.zst`, `.cab`) or null.

`lmt torrent get <FILE.torrent|MAGNET> --files 0,2 --dest DIR [--idle-timeout 600] [--max-size 10]`:

- `DIR` is a new folder, or the folder of an earlier attempt for the same torrent.
  A folder with other files gives `dest_in_use`.
- The command checks the selection before the download.
  An index that is not in the list, or a pad file, gives `invalid_index`.
  A torrent of the Internet Archive gives `use_http` with the HTTP URL of each selected file, because its web seeds stop a download of selected files at 96 to 98%.
  More than `--max-size` GB (10^9 bytes) gives `too_large`.
  Each of these has exit code 2.
  A `.torrent` file gets the check before the swarm, and a magnet after its metadata.
- A magnet gets its metadata for up to `--idle-timeout` seconds, in a torrent with the flag `upload_mode` and a temporary folder, because libtorrent makes each empty file when the metadata arrives.
  That torrent gets no web seed also.
  The command then removes that torrent, or stops with `session_stuck` and exit code 4 when libtorrent does not confirm the removal in 10 s.
  The download is a new torrent with the file priorities from the start.
  A seed closes the connection to a peer that wants no data, so `upload_mode` and `default_dont_download` cannot stay during the download.
- A lock in the state folder lets one `get` run for each torrent, and a second run gives `torrent_busy` with exit code 2.
- After the check, the command writes `.lmt-torrent.json` in `DIR` with the infohash, the indexes and the date of each attempt, so that the agent calls a torrent dead only after attempts over 7 days.
  A `DIR` that cannot be written, or a disk error during the download, gives `dest_not_writable` with exit code 2, also when the last piece is complete in memory and the write of it fails.
- When no byte arrives for `--idle-timeout` seconds, the command saves the resume data in `.lmt-torrent.resume` and stops with `no_peers` and exit code 4.
  It counts bytes and not pieces, because one large piece can take longer than the idle time.
  A magnet with no metadata stops with `no_metadata`, and Ctrl-C and SIGTERM also save the resume data.
  On Windows, a harness ends a process with no signal, so only Ctrl-C saves the resume data there.
  The next attempt with the same `DIR` uses the resume data, and it ignores a damaged file.
- At completion, the command writes the disk cache to the files, then removes the torrent with no resume data, so it does not seed.
  Then it removes the executable bits of each downloaded file, because libtorrent sets them for a file that the torrent marks as executable.
  It deletes the `.parts` file, which holds the bytes of the edge pieces of the other files, and the resume file.
  It never runs or extracts a file.
- Both commands announce to the trackers and the DHT, so other peers can see the IP address, and during a download the client also uploads.
  A progress line goes to stderr each 10 s.
- The result has `dest`, `files` (`index`, `path`, `size`, `done`), `progress`, `complete`, `attempts` and `stopped_reason` (`complete`, `no peers` or `no metadata`), and the envelope `files` give the absolute paths.
